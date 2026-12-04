import tempfile
from io import BytesIO
from unittest.mock import patch
from django.test import TestCase,override_settings
from django.core import mail
from django.core.files.storage import FileSystemStorage
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from PIL import Image
from . import tests as fixtures,test_cart
from .models import CartOrder,OrderTicket
from .payment_confirmation import send_confirmation


@override_settings(**{**fixtures.OnlineTests._overridden_settings,'ONLINE_ADMIN_EMAIL':'admin@example.test'})
class PaymentConfirmationTests(TestCase):
    setUp=fixtures.OnlineTests.setUp
    hook=fixtures.OnlineTests.hook
    add=test_cart.CartTests.add
    cart_order=test_cart.CartTests.cart_order
    paid=test_cart.CartTests.paid

    def test_webhook_sends_customer_receipt_once_and_keeps_tickets_pending(self):
        order=self.paid()
        receipts=[m for m in mail.outbox if m.to==[order.email]]
        self.assertEqual(len(receipts),1)
        self.assertIn('1,200,000 VND',receipts[0].body)
        self.assertIn('preparing your tickets',receipts[0].body)
        self.assertNotIn('/online/staff/',receipts[0].body)
        self.assertFalse(receipts[0].attachments)
        self.assertFalse(send_confirmation(order.pk))
        order.refresh_from_db()
        self.assertEqual(order.payment_confirmation_state,'sent')
        self.assertEqual(order.email_state,'pending')
        self.assertTrue(self.hook(order.intent).json()['duplicate'])
        self.assertEqual(len([m for m in mail.outbox if m.to==[order.email]]),1)

    def test_failure_preserves_paid_status_and_does_not_repeat(self):
        order,_=self.cart_order()
        self.assertFalse(send_confirmation(order.pk))
        CartOrder.objects.filter(pk=order.pk).update(status='paid')
        with patch('apps.online.payment_confirmation.EmailMultiAlternatives.send',side_effect=TimeoutError) as sender:
            self.assertFalse(send_confirmation(order.pk))
            self.assertFalse(send_confirmation(order.pk))
        self.assertEqual(sender.call_count,1)
        order.refresh_from_db()
        self.assertEqual(order.status,'paid')
        self.assertEqual(order.payment_confirmation_state,'uncertain')

    def test_external_order_reopen_upload_and_send_then_explicit_resend(self):
        order=self.paid();self.client.force_login(self.admin)
        url='/online/staff/cart/'+str(order.pk)+'/'
        CartOrder.objects.filter(pk=order.pk).update(email_state='external',emailed_at=timezone.now())
        self.assertContains(self.client.get(url),'Sửa / Gửi lại vé')
        self.client.post(url,{'action':'reopen','reason':'Customer needs email tickets'})
        order.refresh_from_db();self.assertEqual(order.email_state,'external')
        field=OrderTicket._meta.get_field('file');original=field.storage
        with tempfile.TemporaryDirectory() as folder:
            field.storage=FileSystemStorage(location=folder)
            try:
                self.client.post(url,{'action':'reopen','confirmed':'on','reason':'Customer needs email tickets'})
                raw=BytesIO();Image.new('RGB',(8,8),'white').save(raw,format='PNG')
                self.assertEqual(self.client.post(url,{'action':'upload','tickets':SimpleUploadedFile('ticket.png',raw.getvalue())}).status_code,302)
                self.assertEqual(self.client.post(url,{'action':'send','confirmed':'on'}).status_code,302)
                order.refresh_from_db();self.assertEqual(order.email_state,'sent')
                count=len(mail.outbox)
                self.client.post(url,{'action':'send','confirmed':'on'})
                self.assertEqual(len(mail.outbox),count)
                self.client.post(url,{'action':'reopen','confirmed':'on','reason':'Customer requested another copy'})
                self.assertEqual(self.client.post(url,{'action':'send','confirmed':'on'}).status_code,302)
                self.assertEqual(len(mail.outbox),count+1)
                self.assertEqual(len(mail.outbox[-1].attachments),1)
            finally:field.storage=original

    def test_active_send_cannot_be_reopened_and_unpaid_cannot_send(self):
        order=self.paid();self.client.force_login(self.admin)
        url='/online/staff/cart/'+str(order.pk)+'/'
        CartOrder.objects.filter(pk=order.pk).update(email_state='sending',send_started_at=timezone.now())
        self.client.post(url,{'action':'reopen','confirmed':'on','reason':'Customer requested another copy'})
        order.refresh_from_db();self.assertEqual(order.email_state,'sending')
        CartOrder.objects.filter(pk=order.pk).update(status='pending',email_state='external')
        self.client.post(url,{'action':'reopen','confirmed':'on','reason':'Customer requested another copy'})
        order.refresh_from_db();self.assertEqual(order.email_state,'external')
