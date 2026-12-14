import uuid
from unittest.mock import patch
from django.test import TestCase,override_settings
from django.utils import timezone
from apps.accounts.models import User
from . import tests_counter as fixtures
from . import tests_sepay as sepay_fixtures
from .models import Workspace,CardFeeRate,CounterTicketBatch,SePayIntent

@override_settings(SEPAY_ENABLED=True,SEPAY_MODE='test',SEPAY_WEBHOOK_SECRET='test-only-webhook-secret-01234567890123456789',SEPAY_BANK_CODE='TestBank',SEPAY_GATEWAY='Test Bank',SEPAY_ACCOUNT_NUMBER='0123456789',SEPAY_ACCOUNT_NAME='SUNNY TEST',SEPAY_TTL_SECONDS=900)
class QuickCheckoutTests(TestCase):
    setUp=fixtures.CounterTests.setUp
    post=fixtures.CounterTests.post
    hook=sepay_fixtures.SePayTests.hook
    payload=sepay_fixtures.SePayTests.payload
    def checkout(self,**values):return self.post({**self.body,'checkout':True,'paymentMethod':'cash',**values})
    def test_cash_paid_once_and_legacy_unchanged(self):
        response=self.checkout();self.assertEqual(response.status_code,201,response.content)
        self.assertFalse(response.json()['booking']['paymentPending'])
        self.assertEqual(response.json()['booking']['paid'],1100000)
        self.assertTrue(self.checkout().json()['duplicate'])
        saved=Workspace.objects.get(pk=1).data['bookings'];self.assertEqual(len(saved),1);self.assertEqual(len(saved[0]['payments']),1)
        self.assertEqual(self.post({**self.body,'requestId':str(uuid.uuid4())}).json()['booking']['paid'],0)
    def test_card_server_fee_required_and_stored(self):
        self.assertEqual(self.checkout(paymentMethod='card').status_code,400)
        self.assertEqual(Workspace.objects.get(pk=1).data['bookings'],[])
        CardFeeRate.objects.create(scheme='visa',origin='domestic',rate='2.55',starts_on=timezone.localdate())
        response=self.checkout(paymentMethod='card',cardScheme='visa',cardOrigin='domestic');self.assertEqual(response.status_code,201,response.content)
        self.assertEqual(response.json()['booking']['cardFee'],28050)
        self.assertFalse(response.json()['booking']['paymentPending'])
        self.assertEqual(self.checkout(paymentMethod='card',cardScheme='visa',cardOrigin='foreign').status_code,400)
    def test_bank_qr_atomic_reuse_and_signed_payment(self):
        response=self.checkout(paymentMethod='bank_transfer');self.assertEqual(response.status_code,201,response.content)
        row=response.json()['booking'];self.assertTrue(row['paymentPending']);self.assertEqual(row['paid'],0)
        intent=SePayIntent.objects.get(pk=row['sepayIntentId']);self.assertEqual(intent.amount,1100000)
        self.assertTrue(self.checkout(paymentMethod='bank_transfer').json()['duplicate']);self.assertEqual(SePayIntent.objects.count(),1)
        self.assertEqual(self.hook(self.payload(intent)).json()['state'],'applied')
        saved=Workspace.objects.get(pk=1).data['bookings'][0];self.assertEqual(saved['status'],'completed');self.assertEqual(len(saved['payments']),1)
    def test_failed_checkout_leaves_no_orphan_intent(self):
        with patch('apps.legacy.counter.save_workspace',side_effect=RuntimeError('conflict')):
            self.assertEqual(self.checkout(paymentMethod='bank_transfer').status_code,409)
        self.assertFalse(SePayIntent.objects.exists());self.assertEqual(Workspace.objects.get(pk=1).data['bookings'],[])
        with override_settings(SEPAY_ENABLED=False):self.assertEqual(self.checkout(paymentMethod='bank_transfer').status_code,400)
        self.assertFalse(SePayIntent.objects.exists())
    def test_search_ticket_code_own_scope_and_older_than_100(self):
        row=self.checkout().json()['booking'];other=User.objects.create_user('other-counter',role='counter')
        obj=Workspace.objects.get(pk=1);own=obj.data['bookings'][0]
        obj.data['bookings']=[{**own,'id':'other','bookingCode':'OTHER-SECRET','counterSellerId':other.pk}]+[{**own,'id':'new-'+str(i),'bookingCode':'NEW-'+str(i),'createdAt':'2099-01-01'} for i in range(101)]+[own];obj.save()
        CounterTicketBatch.objects.create(owner=self.user,booking_id=row['id'],source_name='test',source_hash='a'*64,rows=[{'ticket_code':'ORIGINAL-123'}],selected=[])
        CounterTicketBatch.objects.create(owner=other,booking_id='other',source_name='test',source_hash='b'*64,rows=[{'ticket_code':'SECRET-123'}],selected=[])
        data=self.client.get('/api/counter/',{'q':'original-123'}).json();self.assertEqual([r['id'] for r in data['bookings']],[row['id']])
        self.assertEqual(len(self.client.get('/api/counter/',{'q':row['bookingCode']}).json()['bookings']),1)
        self.assertEqual(self.client.get('/api/counter/',{'q':'SECRET-123'}).json()['bookings'],[])
        self.assertEqual(self.client.get('/api/counter/',{'q':'x'*121}).status_code,400)
