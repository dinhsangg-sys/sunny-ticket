from unittest.mock import patch
from django.test import TestCase,override_settings
from django.core import mail
from django.utils import timezone
from apps.legacy.models import Workspace
from . import tests as legacy_tests,test_cart as cart_tests,test_methods as method_tests
from .cash_confirmation import send_confirmation

@override_settings(**{**legacy_tests.OnlineTests._overridden_settings,'ONLINE_ADMIN_EMAIL':'admin@example.test'})
class CashConfirmationTests(TestCase):
    setUp=legacy_tests.OnlineTests.setUp
    add=cart_tests.CartTests.add
    cart_order=cart_tests.CartTests.cart_order
    cash=method_tests.MethodTests.cash
    def test_customer_receives_confirmation_once_after_cash_choice(self):
        order,_=self.cart_order()
        with self.captureOnCommitCallbacks(execute=True):self.cash(order)
        customer=[message for message in mail.outbox if message.to==[order.email]]
        self.assertEqual(len(customer),1);message=customer[0];self.assertIn('Booking Sunny Go',message.from_email)
        self.assertIn(order.code,message.subject);self.assertIn('NOT PAID',message.body);self.assertIn('1,200,000 VND',message.body);self.assertNotIn('/online/staff/',message.body);self.assertNotIn(str(order.pk),message.body)
        order.refresh_from_db();self.assertEqual(order.cash_confirmation_state,'sent');self.assertIsNotNone(order.cash_confirmation_sent_at);self.assertEqual(order.status,'pending');self.assertEqual(order.email_state,'pending');self.assertFalse(Workspace.objects.get(pk=1).data.get('bookings'))
        with self.captureOnCommitCallbacks(execute=True):self.cash(order)
        self.assertFalse(send_confirmation(order.pk));self.assertEqual(len([m for m in mail.outbox if m.to==[order.email]]),1)
    def test_pending_qr_paid_and_cancelled_do_not_send_cash_ack(self):
        order,_=self.cart_order();self.assertFalse(send_confirmation(order.pk))
        order.payment_method='cash';order.cash_requested_at=timezone.now()
        for status in ['paid','cancelled']:
            order.status=status;order.save();self.assertFalse(send_confirmation(order.pk))
        self.assertFalse(mail.outbox)
    def test_smtp_failure_preserves_request_and_never_auto_retries(self):
        order,_=self.cart_order();order.payment_method='cash';order.cash_requested_at=timezone.now();order.save()
        with patch('apps.online.cash_confirmation.EmailMultiAlternatives.send',side_effect=TimeoutError) as sender:
            self.assertFalse(send_confirmation(order.pk));self.assertFalse(send_confirmation(order.pk))
        self.assertEqual(sender.call_count,1);order.refresh_from_db();self.assertEqual(order.status,'pending');self.assertEqual(order.cash_confirmation_state,'uncertain');self.assertEqual(order.email_state,'pending')
    def test_staff_can_send_first_ack_for_existing_cash_order_but_not_repeat(self):
        order,_=self.cart_order();order.payment_method='cash';order.cash_requested_at=timezone.now();order.delivery_note='<script>unsafe</script>';order.save()
        self.client.force_login(self.staff);url='/online/staff/cart/'+str(order.pk)+'/'
        self.assertContains(self.client.get(url),'Gửi xác nhận yêu cầu cho khách')
        with self.captureOnCommitCallbacks(execute=True):self.assertEqual(self.client.post(url,{'action':'cash_confirmation'}).status_code,302)
        self.assertEqual(len(mail.outbox),1);self.assertNotIn('<script>',mail.outbox[0].alternatives[0][0]);self.assertIn('&lt;script&gt;',mail.outbox[0].alternatives[0][0])
        with self.captureOnCommitCallbacks(execute=True):self.client.post(url,{'action':'cash_confirmation'})
        self.assertEqual(len(mail.outbox),1)
