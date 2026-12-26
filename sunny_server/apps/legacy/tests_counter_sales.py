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

    def test_one_booking_contains_both_ticket_lines_and_exact_totals(self):
        response=self.post(self.sale);self.assertEqual(response.status_code,201,response.content)
        row=response.json()['booking'];self.assertEqual(row['qty'],3);self.assertEqual(row['revenue'],1370000)
        self.assertEqual([line['qty'] for line in row['counterLines']],[2,1])
        self.assertEqual([line['revenue'] for line in row['counterLines']],[1100000,270000])
        saved=Workspace.objects.get(pk=1).data['bookings'];self.assertEqual(len(saved),1)
        self.assertEqual(saved[0]['buyTotal'],1000000);self.assertEqual(saved[0]['profit'],314500)
        self.assertTrue(self.post(self.sale).json()['duplicate']);self.assertEqual(len(Workspace.objects.get(pk=1).data['bookings']),1)
        for hidden in ('buyPrice','profit','supplierId','costPriceId'):self.assertNotIn(hidden,response.content.decode())
        self.assertEqual(self.post({**self.sale,'note':'Changed'}).status_code,400)
        self.assertEqual(self.post({**{k:v for k,v in self.sale.items() if k!='lines'},**self.sale['lines'][0]}).status_code,400)

    def test_single_qr_single_receipt_covers_all_tickets(self):
        response=self.post({**self.sale,'paymentMethod':'bank_transfer'});self.assertEqual(response.status_code,201,response.content)
        row=response.json()['booking'];intent=SePayIntent.objects.get();self.assertEqual(intent.amount,1370000);self.assertTrue(row['paymentPending'])
        renewed=self.client.post('/api/counter/bookings/'+row['id']+'/sepay/','{}',content_type='application/json');self.assertEqual(renewed.status_code,200,renewed.content)
        event=self.payload(intent,transferAmount=int(intent.amount));self.assertEqual(self.hook(event).json()['state'],'applied');self.assertTrue(self.hook(event).json()['duplicate'])
        saved=Workspace.objects.get(pk=1).data['bookings'];self.assertEqual(len(saved),1)
        self.assertEqual(len(saved[0]['payments']),1);self.assertEqual(saved[0]['payments'][0]['amount'],1370000)

    def test_invalid_second_line_leaves_no_booking_or_intent(self):
        for lines in ([self.sale['lines'][0],{'ticketId':'other','qty':1,'sellPrice':100}], [self.sale['lines'][0],{'ticketId':'child','qty':1,'sellPrice':-1}], [self.sale['lines'][0]]*2):
            self.assertEqual(self.post({**self.sale,'lines':lines}).status_code,400)
            self.assertEqual(Workspace.objects.get(pk=1).data['bookings'],[])
        obj=Workspace.objects.get(pk=1);obj.data['costPrices']=obj.data['costPrices'][:1];obj.save()
        self.assertEqual(self.post(self.sale).status_code,400);self.assertEqual(Workspace.objects.get(pk=1).data['bookings'],[])
        self.assertFalse(SePayIntent.objects.exists())

    def test_card_fee_once_and_transaction_rollback(self):
        CardFeeRate.objects.create(scheme='visa',origin='domestic',rate='2.55',starts_on=timezone.localdate())
        response=self.post({**self.sale,'paymentMethod':'card','cardScheme':'visa','cardOrigin':'domestic'});self.assertEqual(response.status_code,201,response.content)
        row=response.json()['booking'];self.assertEqual(row['cardFee'],34935)
        saved=Workspace.objects.get(pk=1).data['bookings'][0];self.assertEqual(len(saved['payments']),1)
        self.assertEqual(sum(line['profit'] for line in saved['counterLines']),saved['profit'])
        sale={**self.sale,'requestId':str(uuid.uuid4()),'paymentMethod':'bank_transfer'}
        with patch('apps.legacy.counter.save_workspace',side_effect=RuntimeError('conflict')):self.assertEqual(self.post(sale).status_code,409)
        self.assertEqual(len(Workspace.objects.get(pk=1).data['bookings']),1);self.assertFalse(SePayIntent.objects.exists())

    def test_tampered_line_requires_payment_review(self):
        self.post({**self.sale,'paymentMethod':'bank_transfer'});intent=SePayIntent.objects.get()
        obj=Workspace.objects.get(pk=1);obj.data['bookings'][0]['counterLines'][1]['sellPrice']=1;obj.save()
        self.assertEqual(self.hook(self.payload(intent,transferAmount=int(intent.amount))).json()['state'],'review')
        self.assertFalse(Workspace.objects.get(pk=1).data['bookings'][0]['payments'])

    def test_permissions_and_cost_injection_rejected(self):
        bad=copy.deepcopy(self.sale);bad['lines'][1]['buyPrice']=0
        self.assertEqual(self.post(bad).status_code,400)
        viewer=User.objects.create_user('no-create',role='counter');self.client.force_login(viewer)
        self.assertEqual(self.post(self.sale).status_code,403)
        self.assertEqual(Workspace.objects.get(pk=1).data['bookings'],[])

    def test_mixed_cost_sources_preserved_and_supplier_debt_exact(self):
        from .bulk_receipts import supplier_balance,supplier_party_for
        obj=Workspace.objects.get(pk=1);obj.data['suppliers'].append({'id':'s2','name':'Other supplier','active':True});obj.data['costPrices'][1]['supplierId']='s2';obj.save()
        response=self.post(self.sale);self.assertEqual(response.status_code,201,response.content)
        obj.refresh_from_db();row=obj.data['bookings'][0]
        self.assertEqual({line['supplierId'] for line in row['counterLines']},{'s','s2'})
        self.assertEqual(supplier_balance(row),1000000);self.assertEqual(supplier_party_for(row,obj.data)[0],'booking:'+row['id'])

    def test_card_rounding_free_ticket_and_line_totals(self):
        CardFeeRate.objects.create(scheme='visa',origin='domestic',rate='2.55',starts_on=timezone.localdate())
        sale={**self.sale,'lines':[{'ticketId':'eco','qty':1,'sellPrice':19},{'ticketId':'child','qty':1,'sellPrice':19}],'paymentMethod':'card','cardScheme':'visa','cardOrigin':'domestic'}
        response=self.post(sale);self.assertEqual(response.status_code,201,response.content);self.assertEqual(response.json()['booking']['cardFee'],1)
        row=Workspace.objects.get(pk=1).data['bookings'][0];self.assertEqual(sum(line['profit'] for line in row['counterLines']),row['profit'])

    def test_all_original_tickets_print_and_email_under_one_code(self):
        import json
        from tempfile import TemporaryDirectory
        from django.core.files.uploadedfile import SimpleUploadedFile
        from django.core import mail
        from .tests_counter_tickets import source_pdf
        from .models import CounterTicketBatch,CounterIssuedQR
        import pymupdf
        with TemporaryDirectory() as folder,override_settings(COUNTER_PRIVATE_ROOT=folder,EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',COUNTER_EMAIL_ENABLED=True,DEFAULT_FROM_EMAIL='tickets@example.com'):
            row=self.post(self.sale).json()['booking'];key=row['id']
            with pymupdf.open(stream=source_pdf(3),filetype='pdf') as source:
                blobs=[]
                for start,end in [(0,1),(2,2)]:
                    with pymupdf.open() as document:
                        document.insert_pdf(source,from_page=start,to_page=end);blobs.append(document.tobytes())
            uploaded=self.client.post('/api/counter/'+key+'/tickets/',{'files':[SimpleUploadedFile('adults.pdf',blobs[0],content_type='application/pdf'),SimpleUploadedFile('child.pdf',blobs[1],content_type='application/pdf')]})
            self.assertEqual(uploaded.status_code,201,uploaded.content);batch=CounterTicketBatch.objects.get()
            self.assertEqual(batch.booking_id,key);self.assertEqual(len(batch.rows),3)
            generated=self.client.post('/api/counter/ticket-batches/'+str(batch.pk)+'/generate/',json.dumps({'rows':batch.rows,'confirmed':True}),content_type='application/json')
            self.assertEqual(generated.status_code,200,generated.content)
            self.assertEqual(CounterIssuedQR.objects.count(),3);self.assertEqual(CounterTicketBatch.objects.count(),1)
            response=self.client.get(generated.json()['pdfUrl']);blob=b''.join(response.streaming_content);response.close()
            with pymupdf.open(stream=blob,filetype='pdf') as document:self.assertEqual(len(document),3)
            sent=self.client.post('/api/counter/ticket-batches/'+str(batch.pk)+'/email/',{'email':'guest@example.com','confirmed':True,'attachmentKind':'original','originalReviewed':True},content_type='application/json')
            self.assertEqual(sent.status_code,200,sent.content);self.assertEqual(len(mail.outbox),1)
            self.assertIn(row['bookingCode'],mail.outbox[0].subject)
            self.assertIn('× 2',mail.outbox[0].body);self.assertIn('× 1',mail.outbox[0].body)
            self.assertEqual(len(mail.outbox[0].attachments),2)

    def test_edit_metadata_does_not_lose_lines_or_change_total(self):
        from django.contrib.auth.models import Permission
        self.user.user_permissions.add(Permission.objects.get(content_type__app_label='legacy',codename='counter__change'))
        row=self.post(self.sale).json()['booking'];url='/api/counter/bookings/'+row['id']+'/'
        response=self.client.post(url,{'version':1,'values':{'customerEmail':'new@example.com','note':'Updated note'}},content_type='application/json')
        self.assertEqual(response.status_code,200,response.content)
        self.assertEqual(response.json()['booking']['qty'],3);self.assertEqual(len(response.json()['booking']['counterLines']),2)
        self.assertEqual(response.json()['booking']['revenue'],1370000)
        response=self.client.post(url,{'version':2,'values':{'qty':1}},content_type='application/json')
        self.assertEqual(response.status_code,400)

    def test_disabled_sepay_does_not_create_mixed_bank_booking(self):
        with override_settings(SEPAY_ENABLED=False):
            response=self.post({**self.sale,'paymentMethod':'bank_transfer'})
            self.assertEqual(response.status_code,400,response.content)
        self.assertEqual(Workspace.objects.get(pk=1).data['bookings'],[]);self.assertFalse(SePayIntent.objects.exists())
