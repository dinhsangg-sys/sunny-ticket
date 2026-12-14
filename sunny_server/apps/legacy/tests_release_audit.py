import copy,json,random
from unittest.mock import patch
from django.test import TestCase,override_settings,SimpleTestCase
from django.contrib.auth.models import Permission
from django.core import mail
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.utils import timezone
from django.core.files.uploadedfile import SimpleUploadedFile
import pymupdf
from . import tests_counter_tickets as fixtures
from .models import Workspace,CounterTicketBatch
from .operations import save_workspace
from .ticket_lifecycle import enforce_ticket_lifecycle,ticket_used

class CounterAuditTests(TestCase):
    setUp=fixtures.CounterTicketTests.setUp
    tearDown=fixtures.CounterTicketTests.tearDown
    upload=fixtures.CounterTicketTests.upload
    generate=fixtures.CounterTicketTests.generate
    def ready(self):
        self.assertEqual(self.upload().status_code,201)
        self.assertEqual(self.generate().status_code,200)
        return CounterTicketBatch.objects.get()
    def test_old_pdf_cannot_be_printed_after_replacement_or_version_change(self):
        batch=self.ready();url=f'/api/counter/ticket-batches/{batch.pk}/pdf/'
        batch.superseded_at=timezone.now();batch.save()
        self.assertEqual(self.client.get(url).status_code,409)
        batch.superseded_at=None;batch.save()
        obj=Workspace.objects.get(pk=1);obj.data['bookings'][0]['counterVersion']=2;obj.save()
        self.assertEqual(self.client.get(url).status_code,409)
    def test_bad_json_and_boolean_page_rejected_without_issuing(self):
        self.upload();batch=CounterTicketBatch.objects.get();url=f'/api/counter/ticket-batches/{batch.pk}/generate/'
        for body in ([],None,42,{'confirmed':True,'rows':[True,False]}, {'confirmed':True,'rows':[{'page':True},{'page':2}]}):
            self.assertEqual(self.client.post(url,json.dumps(body),content_type='application/json').status_code,400)
        batch.refresh_from_db();self.assertEqual(batch.output_hash,'')
    @override_settings(COUNTER_EMAIL_ENABLED=True)
    def test_email_revalidates_booking_before_reserving_send(self):
        batch=self.ready()
        from . import counter_tickets
        original=counter_tickets.checked_message
        def changed(*args,**kwargs):
            obj=Workspace.objects.get(pk=1);obj.data['bookings'][0]['counterVersion']=2;obj.save()
            return original(*args,**kwargs)
        with patch('apps.legacy.counter_tickets.checked_message',side_effect=changed):
            response=self.client.post(f'/api/counter/ticket-batches/{batch.pk}/email/',json.dumps({'email':'guest@example.com','confirmed':True,'subject':'Test','body':'Test message'}),content_type='application/json')
        self.assertEqual(response.status_code,409,response.content);self.assertFalse(mail.outbox)
        batch.refresh_from_db();self.assertEqual(batch.email_state,'idle')
    def test_sending_booking_changes_blocked_without_corrupting_other_rows(self):
        batch=self.ready();batch.email_state='sending';batch.save()
        obj=Workspace.objects.get(pk=1);changed=copy.deepcopy(obj.data);changed['bookings'][0]['note']='Changed'
        with self.assertRaisesMessage(ValueError,'Email vé đang được gửi'):save_workspace(obj,changed,self.user,obj.revision,'counter.booking_change')
        obj.refresh_from_db();self.assertNotEqual(obj.data['bookings'][0].get('note'),'Changed')
        other=copy.deepcopy(obj.data);other['bookings'].append({**other['bookings'][0],'id':'another','bookingCode':'OTHER'})
        save_workspace(obj,other,self.user,obj.revision,'counter.booking_create')
    def test_report_batch_query_count_does_not_grow_with_bookings(self):
        self.user.user_permissions.add(Permission.objects.get(codename='counter__report'))
        obj=Workspace.objects.get(pk=1);row=obj.data['bookings'][0]
        obj.data['bookings']=[{**row,'id':'booking-'+str(i),'bookingCode':'ST-'+str(i)} for i in range(30)];obj.save()
        with CaptureQueriesContext(connection) as queries:response=self.client.get('/api/counter/report/')
        self.assertEqual(response.status_code,200);self.assertEqual(response.json()['total'],30)
        batch_queries=[q for q in queries if 'legacy_counterticketbatch' in q['sql'].lower()]
        self.assertEqual(len(batch_queries),1)

    def test_multi_file_page_budget_rejects_before_expensive_extraction(self):
        doc=pymupdf.open()
        for _ in range(26):doc.new_page()
        raw=doc.tobytes();doc.close()
        files=[SimpleUploadedFile(name,raw,'application/pdf') for name in ('a.pdf','b.pdf')]
        with patch('apps.legacy.counter_tickets.extract_tickets') as extract:
            response=self.client.post('/api/counter/booking/tickets/',{'files':files})
        self.assertEqual(response.status_code,400);self.assertIn('50 trang',response.json()['error']);extract.assert_not_called()
        self.assertFalse(CounterTicketBatch.objects.exists())

class AgencySyncTests(TestCase):
    def test_preserves_ids_and_syncs_missing_renamed_without_per_agency_writes(self):
        from apps.agencies.models import Agency
        from apps.agencies.sync import sync_agencies
        initial=[{'id':str(i),'name':'Agency '+str(i)} for i in range(150)]
        sync_agencies(initial)
        ids=dict(Agency.objects.values_list('legacy_id','pk'))
        with self.assertNumQueries(1):sync_agencies(initial)
        changed=copy.deepcopy(initial);changed[7]['name']='Renamed';changed.append({'id':'new','name':'New'})
        sync_agencies(changed)
        self.assertEqual(Agency.objects.get(legacy_id='7').name,'Renamed')
        self.assertEqual(Agency.objects.count(),151)
        self.assertEqual(dict(Agency.objects.filter(legacy_id__in=ids).values_list('legacy_id','pk')),ids)

class LifecycleIndexTests(SimpleTestCase):
    def test_index_preserves_explicit_ids_legacy_names_and_history(self):
        rng=random.Random(37)
        tickets=[{'id':'T'+str(i),'name':'Shared' if i%3==0 else 'Name '+str(i),'hasActivity':i==19} for i in range(25)]
        before={'ticketTypes':copy.deepcopy(tickets),'bookings':[],'agentPrices':[],'costPrices':[],'priceListItems':[]}
        after=copy.deepcopy(before)
        for data in (before,after):
            for i in range(160):
                ticket=rng.choice(tickets);mode=rng.randrange(3)
                row={'ticketId':ticket['id'],'ticketType':'Shared'} if mode==0 else {'ticketCode':ticket['id']} if mode==1 else {'ticketType':ticket['name']}
                data[rng.choice(['bookings','agentPrices','costPrices','priceListItems'])].append(row)
        expected={t['id']:bool(ticket_used(after,t) or ticket_used(before,next(v for v in before['ticketTypes'] if v['id']==t['id']))) for t in after['ticketTypes']}
        enforce_ticket_lifecycle(before,after)
        self.assertEqual({t['id']:t['hasActivity'] for t in after['ticketTypes']},expected)
        protected=copy.deepcopy(after);protected['ticketTypes']=[]
        with self.assertRaises(ValueError):enforce_ticket_lifecycle(before,protected)
