import json,hashlib
import pymupdf
from django.test import TestCase,override_settings,Client
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.auth.models import Permission
from apps.accounts.models import User
from . import tests_counter_tickets as fixtures
from .models import CounterTicketBatch,Workspace
from .counter_tickets import directory


class OriginalTicketEmailTests(TestCase):
    setUp=fixtures.CounterTicketTests.setUp
    tearDown=fixtures.CounterTicketTests.tearDown
    upload=fixtures.CounterTicketTests.upload
    generate=fixtures.CounterTicketTests.generate

    def ready(self,blob=None,count=None):
        self.assertEqual(self.upload(blob).status_code,201)
        batch=CounterTicketBatch.objects.get()
        rows=batch.rows if count is None else batch.rows[:count]
        for row in rows:row.update(expiry='31/12/2027',package='ECO',park_time='16:00 - 22:00',show_time='20:00 - 21:00',ticket_code='TEST-'+str(row['page']),agent='TEST')
        self.assertEqual(self.generate(batch,rows).status_code,200)
        batch.refresh_from_db();return batch

    def send(self,batch,**extra):
        with override_settings(COUNTER_EMAIL_ENABLED=True):return self.client.post(f'/api/counter/ticket-batches/{batch.pk}/email/',json.dumps({'email':'guest@example.com','confirmed':True,'attachmentKind':'original','originalReviewed':True,**extra}),content_type='application/json')

    def test_full_original_pdf_is_exact_and_send_records_kind(self):
        batch=self.ready()
        preview=self.client.get(f'/api/counter/ticket-batches/{batch.pk}/originals/1/')
        self.assertEqual(b''.join(preview.streaming_content),self.source);preview.close()
        self.assertIn('no-store',preview['Cache-Control'])
        self.assertEqual(self.send(batch).status_code,200)
        message=mail.outbox[0];self.assertEqual(message.attachments[0].content,self.source)
        self.assertEqual(message.attachments[0].filename,'Hoi An Memories Show - TEST-1 + TEST-2.pdf')
        batch.refresh_from_db();self.assertEqual(batch.email_attachment_kind,'original')
        self.assertEqual(batch.email_attachment_manifest[0]['sha256'],hashlib.sha256(self.source).hexdigest())
        self.assertEqual(self.send(batch).status_code,200);self.assertEqual(len(mail.outbox),1)
        self.assertEqual(self.send(batch,attachmentKind='sunny').status_code,409)

    def test_subset_pdf_excludes_unselected_pages_and_preserves_original(self):
        raw=fixtures.source_pdf(count=3);batch=self.ready(raw,count=2)
        preview=self.client.get(f'/api/counter/ticket-batches/{batch.pk}/originals/').json()
        self.assertEqual(preview['files'][0]['pages'],[1,2])
        self.assertEqual(self.send(batch).status_code,200)
        with pymupdf.open(stream=mail.outbox[0].attachments[0].content,filetype='pdf') as doc:
            self.assertEqual(len(doc),2);self.assertGreater(doc[0].rect.width,500)
        self.assertEqual((directory(batch)/'original-1').read_bytes(),raw)

    def test_partial_ticket_selection_on_same_page_is_blocked(self):
        obj=Workspace.objects.get(pk=1);obj.data['bookings'][0]['qty']=1;obj.save()
        doc=pymupdf.open();page=doc.new_page();page.insert_image(pymupdf.Rect(50,50,200,200),stream=fixtures.qr_image('TICKET-A'));page.insert_image(pymupdf.Rect(350,50,500,200),stream=fixtures.qr_image('TICKET-B'));raw=doc.tobytes();doc.close()
        batch=self.ready(raw,count=1)
        response=self.send(batch);self.assertEqual(response.status_code,400,response.content)
        self.assertIn('không thuộc lựa chọn',response.json()['error'])
        batch.refresh_from_db();self.assertEqual(batch.email_state,'idle');self.assertFalse(mail.outbox)

    def test_original_integrity_review_and_legacy_verification(self):
        batch=self.ready()
        self.assertEqual(self.send(batch,originalReviewed=False).status_code,400)
        batch.source_manifest=[];batch.save()
        self.assertEqual(self.client.get(f'/api/counter/ticket-batches/{batch.pk}/originals/').status_code,200)
        batch.source_hash='0'*64;batch.save()
        self.assertEqual(self.send(batch).status_code,400)
        batch.refresh_from_db();self.assertEqual(batch.email_state,'idle')

    def test_tampered_original_is_not_sent(self):
        batch=self.ready();(directory(batch)/'original-1').write_bytes(b'%PDF-changed')
        self.assertEqual(self.send(batch).status_code,400)
        self.assertFalse(mail.outbox)

    def test_multiple_source_images_are_attached_individually(self):
        images=[fixtures.qr_image('ORIGINAL-IMAGE-'+str(i)) for i in (1,2)]
        response=self.client.post('/api/counter/booking/tickets/',{'files':[SimpleUploadedFile(str(i)+'.png',raw,'image/png') for i,raw in enumerate(images)]})
        self.assertEqual(response.status_code,201,response.content)
        batch=CounterTicketBatch.objects.get();rows=batch.rows
        for row in rows:row.update(expiry='31/12/2027',package='ECO',park_time='16:00 - 22:00',show_time='20:00 - 21:00',ticket_code='IMG-'+str(row['page']),agent='TEST')
        self.assertEqual(self.generate(batch,rows).status_code,200)
        self.assertEqual(self.send(batch).status_code,200)
        self.assertEqual([a.content for a in mail.outbox[0].attachments],images)
        self.assertTrue(all(a.mimetype=='image/png' for a in mail.outbox[0].attachments))

    def test_verified_legacy_sources_survive_replacement_copy(self):
        batch=self.ready();batch.source_manifest=[];batch.save()
        self.user.user_permissions.add(Permission.objects.get(codename='counter__replace_tickets'))
        response=self.client.post(f'/api/counter/ticket-batches/{batch.pk}/replace/','{}',content_type='application/json')
        self.assertEqual(response.status_code,201,response.content)
        replacement=CounterTicketBatch.objects.get(pk=response.json()['id'])
        self.assertTrue(replacement.source_manifest)
        self.assertEqual(self.generate(replacement).status_code,200)
        replacement.refresh_from_db();self.assertEqual(self.send(replacement).status_code,200)

    def test_original_endpoints_require_owner_payment_and_csrf(self):
        batch=self.ready();url=f'/api/counter/ticket-batches/{batch.pk}/originals/'
        csrf=Client(enforce_csrf_checks=True);csrf.force_login(self.user)
        self.assertEqual(csrf.post(f'/api/counter/ticket-batches/{batch.pk}/email/','{}',content_type='application/json').status_code,403)
        other=User.objects.create_user('original-other',role='counter')
        other.user_permissions.add(*Permission.objects.filter(codename__in=['counter__view','counter__create']))
        self.client.force_login(other);self.assertEqual(self.client.get(url).status_code,404);self.assertEqual(self.send(batch).status_code,404)
        self.client.force_login(self.user)
        obj=Workspace.objects.get(pk=1);obj.data['bookings'][0].update(counterPaymentFlow='manual_confirmation_v1',counterPaymentConfirmedAt=None);obj.save()
        self.assertEqual(self.client.get(url).status_code,409);self.assertEqual(self.send(batch).status_code,409)
