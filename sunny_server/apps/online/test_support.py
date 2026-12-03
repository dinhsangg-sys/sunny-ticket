import uuid
from email.message import EmailMessage as ParsedMessage
from unittest.mock import patch,MagicMock
from django.test import TestCase,Client,override_settings
from django.core import mail
from django.core.cache import cache
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.urls import reverse
from django.utils import timezone
from apps.audit.models import AuditLog
from .models import SupportRequest,SupportMessage,SupportMailbox,CartOrder
from .support_mail import reply,ingest,sync_mailbox

@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',SUPPORT_EMAIL='info@sunnygovn.com',SUPPORT_IMAP_HOST='mail.example.test',SUPPORT_IMAP_USER='info@example.test',SUPPORT_IMAP_PASSWORD='fixture-only',PUBLIC_SITE_HOSTS=['testserver'])
class SupportTests(TestCase):
    def setUp(self):
        cache.clear();self.admin=get_user_model().objects.create_superuser('manager',email='manager@example.test',password='test')
        self.customer='guest@example.test'
    def create(self):
        data={'submission_id':str(uuid.uuid4()),'name':'Guest','email':self.customer,'phone':'+84932548145','subject':'Ticket help','body':'Please help with my booking.','website':''}
        response=self.client.post('/contact/?lang=en',data);self.assertEqual(response.status_code,200)
        return SupportRequest.objects.get(),data
    def raw(self,anchor,**values):
        message=ParsedMessage();message['From']=values.get('sender',self.customer);message['To']='info@sunnygovn.com';message['Subject']='Re: help';message['Message-ID']=values.get('identity','<customer-'+uuid.uuid4().hex+'@example.test>');message['In-Reply-To']=values.get('ref',anchor.header_id)
        if values.get('auto'):message['Auto-Submitted']='auto-replied'
        message.set_content(values.get('body','Thank you. One more question.\n\nOn Tuesday Sunny wrote:\n> Old text'))
        return message.as_bytes()
    def test_contact_ack_notification_and_duplicate_submit(self):
        ticket,data=self.create();self.assertEqual(ticket.messages.count(),2);self.assertEqual(len(mail.outbox),1)
        self.assertEqual(mail.outbox[0].reply_to,['info@sunnygovn.com']);self.assertEqual(mail.outbox[0].to,[self.customer]);self.assertIn(ticket.code,mail.outbox[0].subject)
        event=AuditLog.objects.get(action='support.new');self.assertEqual(event.target,reverse('support-process',args=[ticket.pk]))
        self.client.post('/contact/',data);self.assertEqual(SupportRequest.objects.count(),1);self.assertEqual(len(mail.outbox),1)
        self.client.force_login(self.admin);feed=self.client.get('/api/admin-notifications/?category=other').json();self.assertEqual(feed['unread'],1);self.assertEqual(feed['items'][0]['title'],'Yêu cầu hỗ trợ mới')
    def test_required_fields_phone_and_spam(self):
        response=self.client.post('/contact/',{'submission_id':uuid.uuid4()});self.assertTrue(response.context['form'].errors);self.assertFalse(SupportRequest.objects.exists())
        ticket,data=self.create();data['submission_id']=str(uuid.uuid4());data['website']='spam';self.client.post('/contact/',data);self.assertEqual(SupportRequest.objects.count(),1)
        data['website']='';data['phone']='abc';self.client.post('/contact/',data);self.assertEqual(SupportRequest.objects.count(),1)
    def test_permissions_and_csrf(self):
        ticket,_=self.create();url=reverse('support-process',args=[ticket.pk]);self.assertEqual(self.client.get(url).status_code,302)
        staff=get_user_model().objects.create_user('staff',password='test',is_staff=True);self.client.force_login(staff);self.assertEqual(self.client.get(url).status_code,403)
        staff.user_permissions.add(Permission.objects.get(codename='manage_support'));self.assertEqual(self.client.get(url).status_code,200)
        strict=Client(enforce_csrf_checks=True);strict.force_login(self.admin);self.assertEqual(strict.post(url,{'action':'close'}).status_code,403)
        self.assertEqual(strict.post('/contact/',{}).status_code,403)
    def test_reply_thread_and_idempotency(self):
        ticket,_=self.create();self.client.force_login(self.admin);url=reverse('support-process',args=[ticket.pk]);token=uuid.uuid4()
        for _ in range(2):self.assertEqual(self.client.post(url,{'action':'reply','reply_id':token,'body':'Your tickets are being prepared.'}).status_code,302)
        self.assertEqual(len(mail.outbox),2);ticket.refresh_from_db();self.assertEqual(ticket.status,'waiting')
        self.assertEqual(mail.outbox[-1].extra_headers['In-Reply-To'],ticket.messages.get(direction='system').header_id)
        self.assertEqual(mail.outbox[-1].from_email,'Info Sunnygo <info@sunnygovn.com>')
    def test_email_reply_returns_to_same_task_once_and_reopens(self):
        ticket,_=self.create();anchor=reply(ticket,self.admin,'We can help.',uuid.uuid4());ticket.status='closed';ticket.save()
        raw=self.raw(anchor);self.assertEqual(ingest(raw),'added');self.assertEqual(ingest(raw),'duplicate');self.assertEqual(SupportRequest.objects.count(),1)
        ticket.refresh_from_db();self.assertEqual(ticket.status,'open');incoming=ticket.messages.filter(direction='customer').last();self.assertEqual(incoming.body,'Thank you. One more question.')
        self.assertEqual(AuditLog.objects.filter(action='support.customer_reply').count(),1)
    def test_wrong_sender_unknown_thread_and_autoreply_ignored(self):
        ticket,_=self.create();anchor=ticket.messages.get(direction='system')
        for values in [{'sender':'other@example.test'},{'ref':'<unknown@example.test>'},{'auto':True}]:self.assertEqual(ingest(self.raw(anchor,**values)),'ignored')
        self.assertEqual(ticket.messages.count(),2)
    def test_html_reply_is_inert_and_display_escaped(self):
        ticket,_=self.create();anchor=ticket.messages.get(direction='system');message=ParsedMessage();message['From']=self.customer;message['In-Reply-To']=anchor.header_id;message['Message-ID']='<html@example.test>';message.set_content('<p>Question &amp; answer</p><script>bad()</script>',subtype='html')
        self.assertEqual(ingest(message.as_bytes()),'added');self.assertEqual(ticket.messages.last().body,'Question & answer')
        ticket.messages.create(direction='customer',body='<img src=x onerror=bad()>',header_id='xss-test');self.client.force_login(self.admin);response=self.client.get(reverse('support-process',args=[ticket.pk]));self.assertContains(response,'&lt;img src=x onerror=bad()&gt;');self.assertNotContains(response,'<img src=x')
    def test_failed_smtp_preserves_request_and_reply_without_automatic_resend(self):
        with patch('apps.online.support_mail.EmailMessage.send',side_effect=TimeoutError):ticket,_=self.create()
        self.assertEqual(ticket.messages.get(direction='system').delivery,'uncertain')
        token=uuid.uuid4()
        with patch('apps.online.support_mail.EmailMessage.send',side_effect=TimeoutError) as send:
            result=reply(ticket,self.admin,'Saved reply',token);again=reply(ticket,self.admin,'Saved reply',token)
        self.assertEqual(send.call_count,1);self.assertEqual(result.pk,again.pk);self.assertEqual(result.delivery,'uncertain');ticket.refresh_from_db();self.assertEqual(ticket.status,'open')
    def test_incoming_during_send_does_not_get_overwritten(self):
        ticket,_=self.create();anchor=ticket.messages.get(direction='system')
        def receive(*args,**kwargs):ingest(self.raw(anchor));return 1
        with patch('apps.online.support_mail.EmailMessage.send',side_effect=receive):reply(ticket,self.admin,'Answer',uuid.uuid4())
        ticket.refresh_from_db();self.assertEqual(ticket.status,'open')
    def order(self,**values):
        return CartOrder.objects.create(request_id=uuid.uuid4(),session_hash='private-session',fingerprint='x',customer_name='Private Name',email=self.customer,phone='+84900000000',total=540000,**values)
    def test_lookup_requires_matching_code_and_email_does_not_expose_private_link(self):
        order=self.order();self.client.get('/orders/lookup/');response=self.client.post('/orders/lookup/',{'code':order.code.lower(),'email':self.customer.upper()})
        self.assertContains(response,order.code);self.assertNotContains(response,'Private Name');self.assertNotContains(response,str(order.pk));self.assertEqual(response['Referrer-Policy'],'same-origin')
        wrong=self.client.post('/orders/lookup/',{'code':order.code,'email':'wrong@example.test'});self.assertIsNone(wrong.context['result']);self.assertTrue(wrong.context['searched'])
        self.assertIn('no-store',response['Cache-Control'])
    def test_lookup_reports_paid_sent_and_cancelled(self):
        order=self.order(status='paid',email_state='sent');response=self.client.post('/orders/lookup/',{'code':order.code,'email':self.customer});self.assertTrue(response.context['result']['sent']);self.assertTrue(response.context['result']['paid'])
        order.status='cancelled';order.email_state='pending';order.save();response=self.client.post('/orders/lookup/',{'code':order.code,'email':self.customer});self.assertEqual(response.context['result']['status'],'cancelled');self.assertFalse(response.context['result']['sent'])
    def test_https_lookup_preserves_same_origin_csrf_referer(self):
        order=self.order(payment_method='cash',cash_requested_at=timezone.now())
        client=Client(enforce_csrf_checks=True)
        page=client.get('/orders/lookup/',secure=True);self.assertEqual(page['Referrer-Policy'],'same-origin')
        token=client.cookies['csrftoken'].value
        data={'code':order.code,'email':self.customer,'csrfmiddlewaretoken':token}
        response=client.post('/orders/lookup/',data,secure=True,HTTP_REFERER='https://testserver/orders/lookup/')
        self.assertEqual(response.status_code,200);self.assertEqual(response.context['result']['status'],'cash_pending')
        rejected=client.post('/orders/lookup/',data,secure=True,HTTP_ORIGIN='https://other.example.test',HTTP_REFERER='https://testserver/orders/lookup/')
        self.assertEqual(rejected.status_code,403)
    def test_lookup_customer_wording_cash_processing_and_sent_email(self):
        order=self.order(payment_method='cash',cash_requested_at=timezone.now())
        data={'code':order.code,'email':self.customer}
        self.assertContains(self.client.post('/orders/lookup/?lang=vi',data),'Đang xử lý yêu cầu giao vé và thu tiền mặt')
        self.assertNotContains(self.client.post('/orders/lookup/?lang=vi',data),'Vé đã được gửi về email')
        order.status='paid';order.payment_method='bank_transfer';order.email_state='sent';order.save()
        self.assertContains(self.client.post('/orders/lookup/?lang=vi',data),'Vé đã được gửi về email đặt vé của bạn')
        self.assertContains(self.client.post('/orders/lookup/?lang=en',data),'Your tickets have been sent to your booking email')
        order.payment_method='cash';order.email_state='external';order.save()
        self.assertContains(self.client.post('/orders/lookup/?lang=vi',data),'Đã giao vé và thu tiền mặt')
        self.assertNotContains(self.client.post('/orders/lookup/?lang=vi',data),'Vé đã được gửi về email')
    def test_public_pages_and_footer_in_both_languages(self):
        for lang in ['vi','en']:
            for path in ['/contact/','/orders/lookup/','/help/complaints/','/discover/']:
                response=self.client.get(path+'?lang='+lang);self.assertEqual(response.status_code,200);self.assertContains(response,'/orders/lookup/');self.assertContains(response,'/help/complaints/');self.assertContains(response,'/contact/')
    def test_live_conversation_is_private_and_scoped(self):
        ticket,_=self.create();url=reverse('support-conversation',args=[ticket.pk]);self.assertEqual(self.client.get(url).status_code,302)
        self.client.force_login(self.admin);data=self.client.get(url).json();self.assertEqual(len(data['items']),2)
        last=data['items'][-1]['id'];anchor=ticket.messages.get(direction='system');ingest(self.raw(anchor,body='<b>Plain message</b>'))
        result=self.client.get(url,{'after':last});self.assertEqual(len(result.json()['items']),1);self.assertEqual(result.json()['items'][0]['body'],'<b>Plain message</b>');self.assertIn('no-store',result['Cache-Control'])
    def test_close_and_reopen_and_missing_imap_banner(self):
        ticket,_=self.create();self.client.force_login(self.admin);url=reverse('support-process',args=[ticket.pk]);self.client.post(url,{'action':'close'});ticket.refresh_from_db();self.assertEqual(ticket.status,'closed')
        with self.assertRaises(ValueError):reply(ticket,self.admin,'no',uuid.uuid4())
        self.client.post(url,{'action':'reopen'});ticket.refresh_from_db();self.assertEqual(ticket.status,'open')
        with override_settings(SUPPORT_IMAP_PASSWORD=''):self.assertContains(self.client.get('/online/support/'),'Chưa cấu hình nhận email trả lời tự động')
    @patch('apps.online.support_mail.imaplib.IMAP4_SSL')
    def test_imap_uid_cursor_peek_and_duplicate_handling(self,connection):
        ticket,_=self.create();raw=self.raw(ticket.messages.get(direction='system'));client=connection.return_value;client.select.return_value=('OK',[]);client.response.return_value=('UIDVALIDITY',[b'123'])
        def uid(command,*args):
            if command=='search':return 'OK',[b'1 2']
            if args[-1]=='(RFC822.SIZE)':return 'OK',[b'1 (RFC822.SIZE 500)']
            return 'OK',[(b'1 (BODY[] {500}',raw),b')']
        client.uid.side_effect=uid;result=sync_mailbox();self.assertEqual(result,{'added':1,'duplicate':1,'ignored':0});self.assertEqual(SupportMailbox.objects.get().last_uid,2);self.assertIsNone(SupportMailbox.objects.get().locked_until)
        self.assertEqual(sync_mailbox(),{'added':0,'duplicate':0,'ignored':0});client.select.assert_called_with('INBOX',readonly=True);self.assertIn(('fetch','1','(BODY.PEEK[])'),[call.args for call in client.uid.call_args_list])
    @patch('apps.online.support_mail.imaplib.IMAP4_SSL')
    def test_imap_failed_fetch_does_not_advance_cursor(self,connection):
        client=connection.return_value;client.select.return_value=('OK',[]);client.response.return_value=('UIDVALIDITY',[b'123']);client.uid.side_effect=[('OK',[b'1']),('NO',[])]
        with self.assertRaises(ValueError):sync_mailbox()
        self.assertEqual(SupportMailbox.objects.get().last_uid,0);self.assertIsNone(SupportMailbox.objects.get().locked_until)
