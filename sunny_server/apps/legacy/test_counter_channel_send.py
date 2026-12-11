import copy,json,uuid
from django.test import TestCase,Client
from django.contrib.auth.models import Permission
from apps.accounts.models import User
from apps.audit.models import AuditLog
from . import tests_counter_tickets as fixtures
from .models import CounterTicketBatch,CounterTicketChannelSend,Workspace


class CounterChannelSendTests(TestCase):
    setUp=fixtures.CounterTicketTests.setUp
    tearDown=fixtures.CounterTicketTests.tearDown
    upload=fixtures.CounterTicketTests.upload
    generate=fixtures.CounterTicketTests.generate

    def prepare(self):
        self.upload();self.generate();self.batch=CounterTicketBatch.objects.get()
        self.url=f'/api/counter/ticket-batches/{self.batch.pk}/channel-send/'
        response=self.client.get(self.url);self.assertEqual(response.status_code,200,response.content)
        data=response.json()
        return {'requestId':str(uuid.uuid4()),'channel':'whatsapp','recipient':'Guest account','message':data['message'],'outputHash':data['outputHash'],'confirmed':True}

    def post(self,body):return self.client.post(self.url,json.dumps(body),content_type='application/json')

    def test_prepare_is_private_and_never_records_a_send(self):
        self.prepare();response=self.client.get(self.url);data=response.json()
        self.assertIn('Dear Valued Guest',data['message'])
        self.assertTrue(data['pdfUrl'].endswith('/pdf/?download=1'))
        self.assertIn('no-store',response['Cache-Control'])
        self.assertFalse(CounterTicketChannelSend.objects.exists())
        self.batch.refresh_from_db();self.assertEqual(self.batch.email_state,'idle')

    def test_confirm_each_channel_records_actor_recipient_pdf_and_no_revenue_change(self):
        body=self.prepare();before=copy.deepcopy(Workspace.objects.get(pk=1).data)
        for channel in ('whatsapp','zalo','line'):
            response=self.post({**body,'requestId':str(uuid.uuid4()),'channel':channel})
            self.assertEqual(response.status_code,200,response.content)
            self.assertEqual(response.json()['status'],'staff_confirmed')
        self.assertEqual(CounterTicketChannelSend.objects.count(),3)
        row=CounterTicketChannelSend.objects.first()
        self.assertEqual(row.confirmed_by,self.user);self.assertEqual(row.output_hash,self.batch.output_hash)
        self.assertEqual(Workspace.objects.get(pk=1).data,before)
        self.batch.refresh_from_db();self.assertEqual(self.batch.email_state,'idle');self.assertIsNone(self.batch.emailed_at)

    def test_repeat_click_idempotent_but_changed_payload_not_reused(self):
        body=self.prepare();self.assertEqual(self.post(body).status_code,200)
        self.assertTrue(self.post(body).json()['alreadyConfirmed'])
        self.assertEqual(CounterTicketChannelSend.objects.count(),1)
        self.assertEqual(AuditLog.objects.filter(action__startswith='counter.tickets.manual_whatsapp:').count(),1)
        self.assertEqual(self.post({**body,'recipient':'Different guest'}).status_code,400)

    def test_confirmation_validation_and_stale_pdf(self):
        body=self.prepare()
        for changed in [{'confirmed':False},{'channel':'email'},{'recipient':''},{'outputHash':'bad'},{'message':''}]:
            self.assertEqual(self.post({**body,**changed}).status_code,400)
        self.assertFalse(CounterTicketChannelSend.objects.exists())
        self.batch.superseded_at=self.batch.created_at;self.batch.save()
        self.assertEqual(self.post(body).status_code,409)

    def test_other_staff_csrf_and_unpaid_are_blocked(self):
        body=self.prepare()
        csrf=Client(enforce_csrf_checks=True);csrf.force_login(self.user)
        self.assertEqual(csrf.post(self.url,json.dumps(body),content_type='application/json').status_code,403)
        other=User.objects.create_user('other-channel-staff',role='counter')
        other.user_permissions.add(*Permission.objects.filter(content_type__app_label='legacy',codename__in=['counter__view','counter__create']))
        self.client.force_login(other);self.assertEqual(self.client.get(self.url).status_code,404);self.assertEqual(self.post(body).status_code,404)
        self.client.force_login(self.user)
        obj=Workspace.objects.get(pk=1);obj.data['bookings'][0]['counterPaymentFlow']='manual_confirmation_v1';obj.data['bookings'][0]['counterPaymentConfirmedAt']=None;obj.save()
        self.assertEqual(self.client.get(self.url).status_code,409);self.assertEqual(self.post(body).status_code,409)
