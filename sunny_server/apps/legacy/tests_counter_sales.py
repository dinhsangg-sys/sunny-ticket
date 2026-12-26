import copy
import uuid
from unittest.mock import patch
from django.test import TestCase,override_settings
from django.utils import timezone
from apps.accounts.models import User
from . import tests_counter as fixtures
from . import tests_sepay as sepay_fixtures
from .models import Workspace,SePayIntent,CardFeeRate

@override_settings(SEPAY_ENABLED=True,SEPAY_MODE='test',SEPAY_WEBHOOK_SECRET='test-only-webhook-secret-01234567890123456789',SEPAY_BANK_CODE='TestBank',SEPAY_GATEWAY='Test Bank',SEPAY_ACCOUNT_NUMBER='0123456789',SEPAY_ACCOUNT_NAME='SUNNY TEST',SEPAY_TTL_SECONDS=900)
class CounterSaleTests(TestCase):
    post=fixtures.CounterTests.post
    hook=sepay_fixtures.SePayTests.hook
    payload=sepay_fixtures.SePayTests.payload
    def setUp(self):
        fixtures.CounterTests.setUp(self)
        obj=Workspace.objects.get(pk=1)
        obj.data['ticketTypes'] += [{'id':'child','name':'Eco trẻ em','product':'Hội An','active':True},{'id':'other','name':'Other','product':'Ba Na','active':True}]
        obj.data['costPrices'] += [{**obj.data['costPrices'][0],'id':'child-cost','ticketId':'child','price':200000}]
        obj.save()
        self.sale={'requestId':str(uuid.uuid4()),'checkout':True,'paymentMethod':'cash','hasVat':True,'note':'Khách tại quầy','customerEmail':'guest@example.com','lines':[{'ticketId':'eco','qty':2,'sellPrice':550000},{'ticketId':'child','qty':1,'sellPrice':270000}]}
    def test_cash_separate_prices_accounting_and_atomic_repeat(self):
        response=self.post(self.sale);self.assertEqual(response.status_code,201,response.content)
        rows=response.json()['bookings'];self.assertEqual([r['revenue'] for r in rows],[1100000,270000]);self.assertEqual(rows[0]['counterSaleTotal'],1370000)
        self.assertTrue(all(not r['paymentPending'] for r in rows))
        saved=Workspace.objects.get(pk=1).data['bookings'];self.assertEqual([r['buyPrice'] for r in saved],[400000,200000]);self.assertEqual([r['qty'] for r in saved],[2,1])
        self.assertTrue(self.post(self.sale).json()['duplicate']);self.assertEqual(len(Workspace.objects.get(pk=1).data['bookings']),2)
        for hidden in ('buyPrice','profit','supplierId','costPriceId'):self.assertNotIn(hidden,response.content.decode())
        self.assertEqual(self.post({**self.sale,'note':'Changed'}).status_code,400)
    def test_bank_one_qr_for_full_total_and_one_payment_per_booking(self):
        response=self.post({**self.sale,'paymentMethod':'bank_transfer'});self.assertEqual(response.status_code,201,response.content)
        rows=response.json()['bookings'];intent=SePayIntent.objects.get();self.assertEqual(intent.amount,1370000)
        self.assertTrue(all(r['paymentPending'] for r in rows));self.assertEqual({r['sepayIntentId'] for r in rows},{str(intent.pk)})
        child=rows[1];renew=self.client.post('/api/counter/bookings/'+child['id']+'/sepay/','{}',content_type='application/json');self.assertEqual(renew.status_code,200,renew.content);self.assertEqual(SePayIntent.objects.count(),1)
        event=self.payload(intent,transferAmount=int(intent.amount));self.assertEqual(self.hook(event).json()['state'],'applied');self.assertTrue(self.hook(event).json()['duplicate'])
        saved=Workspace.objects.get(pk=1).data['bookings'];self.assertEqual([len(r['payments']) for r in saved],[1,1]);self.assertEqual([r['payments'][0]['amount'] for r in saved],[1100000,270000]);self.assertTrue(all(r['status']=='completed' for r in saved))
    def test_invalid_second_line_rolls_back_first_and_bank_intent(self):
        for lines in ([self.sale['lines'][0],{'ticketId':'other','qty':1,'sellPrice':100}], [self.sale['lines'][0],{'ticketId':'child','qty':1,'sellPrice':-1}], [self.sale['lines'][0]]*2):
            self.assertEqual(self.post({**self.sale,'lines':lines}).status_code,400)
            self.assertEqual(Workspace.objects.get(pk=1).data['bookings'],[])
        obj=Workspace.objects.get(pk=1);obj.data['costPrices']=obj.data['costPrices'][:1];obj.save()
        self.assertEqual(self.post(self.sale).status_code,400);self.assertEqual(Workspace.objects.get(pk=1).data['bookings'],[])
        self.assertFalse(SePayIntent.objects.exists())
    def test_card_and_conflict_rollback(self):
        CardFeeRate.objects.create(scheme='visa',origin='domestic',rate='2.55',starts_on=timezone.localdate())
        response=self.post({**self.sale,'paymentMethod':'card','cardScheme':'visa','cardOrigin':'domestic'});self.assertEqual(response.status_code,201,response.content)
        self.assertEqual(sum(r['cardFee'] for r in response.json()['bookings']),34935)
        sale={**self.sale,'requestId':str(uuid.uuid4()),'paymentMethod':'bank_transfer'}
        with patch('apps.legacy.counter_sales.save_workspace',side_effect=RuntimeError('conflict')):self.assertEqual(self.post(sale).status_code,409)
        self.assertEqual(len(Workspace.objects.get(pk=1).data['bookings']),2);self.assertFalse(SePayIntent.objects.exists())
    def test_bank_tampered_child_requires_review_without_partial_credit(self):
        self.post({**self.sale,'paymentMethod':'bank_transfer'});intent=SePayIntent.objects.get()
        obj=Workspace.objects.get(pk=1);obj.data['bookings'][1]['sellPrice']=1;obj.save()
        self.assertEqual(self.hook(self.payload(intent,transferAmount=int(intent.amount))).json()['state'],'review')
        self.assertTrue(all(not r['payments'] for r in Workspace.objects.get(pk=1).data['bookings']))
    def test_permissions_and_hidden_cost_injection(self):
        bad=copy.deepcopy(self.sale);bad['lines'][1]['buyPrice']=0
        self.assertEqual(self.post(bad).status_code,400)
        viewer=User.objects.create_user('no-create',role='counter');self.client.force_login(viewer)
        self.assertEqual(self.post(self.sale).status_code,403)
        self.assertEqual(Workspace.objects.get(pk=1).data['bookings'],[])

    def test_card_rounding_allocates_zero_fee_to_free_ticket(self):
        CardFeeRate.objects.create(scheme='visa',origin='domestic',rate='2.55',starts_on=timezone.localdate())
        obj=Workspace.objects.get(pk=1);obj.data['ticketTypes'].append({'id':'free','name':'Gift','product':'Hội An','active':True});obj.data['costPrices'].append({**obj.data['costPrices'][0],'id':'free-cost','ticketId':'free','price':0});obj.save()
        lines=[{'ticketId':key,'qty':1,'sellPrice':price} for key,price in [('eco',19),('child',19),('free',0)]]
        response=self.post({**self.sale,'lines':lines,'paymentMethod':'card','cardScheme':'visa','cardOrigin':'domestic'})
        self.assertEqual(response.status_code,201,response.content)
        fees=[row['cardFee'] for row in response.json()['bookings']]
        self.assertEqual(sum(fees),1);self.assertEqual(fees[-1],0)

    def test_pending_group_cannot_be_manually_part_paid_and_missing_line_is_review(self):
        response=self.post({**self.sale,'paymentMethod':'bank_transfer'});rows=response.json()['bookings'];intent=SePayIntent.objects.get()
        result=self.client.post('/api/counter/bookings/'+rows[1]['id']+'/confirm-payment/',{'confirmed':True,'version':1,'paymentRevision':0,'paymentMethod':'cash'},content_type='application/json')
        self.assertEqual(result.status_code,400,result.content)
        obj=Workspace.objects.get(pk=1);obj.data['bookings']=obj.data['bookings'][:1];obj.save()
        self.assertEqual(self.hook(self.payload(intent,transferAmount=int(intent.amount))).json()['state'],'review')
        self.assertFalse(Workspace.objects.get(pk=1).data['bookings'][0]['payments'])
