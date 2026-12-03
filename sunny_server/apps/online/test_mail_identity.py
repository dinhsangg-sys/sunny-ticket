from email.utils import parseaddr
from django.test import SimpleTestCase,override_settings
from .mail_identity import booking_sender,support_sender

class MailIdentityTests(SimpleTestCase):
    @override_settings(DEFAULT_FROM_EMAIL='booking@sunnygovn.com',SUPPORT_EMAIL='info@sunnygovn.com')
    def test_brand_names_preserve_mailboxes(self):
        self.assertEqual(parseaddr(booking_sender()),('Booking Sunny Go','booking@sunnygovn.com'))
        self.assertEqual(parseaddr(support_sender()),('Info Sunnygo','info@sunnygovn.com'))
    @override_settings(DEFAULT_FROM_EMAIL='Custom Booking <booking@example.test>',SUPPORT_SENDER_NAME='Sunny Support',SUPPORT_EMAIL='info@example.test')
    def test_explicit_names_are_retained(self):
        self.assertEqual(parseaddr(booking_sender()),('Custom Booking','booking@example.test'))
        self.assertEqual(parseaddr(support_sender()),('Sunny Support','info@example.test'))
