from django.test import TestCase,override_settings
from django.core.files.uploadedfile import SimpleUploadedFile
from . import tests as fixtures,test_cart
from .models import SiteContact
from .customer_email import ticket_email
from .presentation import english_ticket_label


@override_settings(**{**fixtures.OnlineTests._overridden_settings,'ONLINE_ADMIN_EMAIL':'admin@example.test'})
class CustomerEmailBatchTests(TestCase):
    setUp=fixtures.OnlineTests.setUp
    hook=fixtures.OnlineTests.hook
    add=test_cart.CartTests.add
    cart_order=test_cart.CartTests.cart_order
    paid=test_cart.CartTests.paid

    def test_checkout_dots_in_both_languages(self):
        self.add()
        for lang in ('vi','en'):
            response=self.client.get('/cart/checkout/',{'lang':lang})
            self.assertContains(response,'1.200.000 đ')
            self.assertNotContains(response,'1200000 đ')

    def test_paid_page_and_repeat_post_are_clear(self):
        order=self.paid();url='/cart/orders/'+str(order.pk)+'/'
        self.assertContains(self.client.get(url,{'lang':'en'}),'Payment successfully')
        self.assertContains(self.client.get(url,{'lang':'en'}),'registered email address')
        self.assertContains(self.client.get(url,{'lang':'vi'}),'Booking đã thanh toán thành công.')
        response=self.client.post(url,{'payment_method':'bank_transfer'},follow=True)
        self.assertNotContains(response,'Order is no longer pending')

    def test_ticket_email_formal_html_safe_labels_signature_and_wish(self):
        order=self.paid();order.customer_name='<script>Guest</script>'
        line=order.lines.get();line.snapshot={**line.snapshot,'title_en':'Hoi An Memories Land','option_en':'High Clas · Adult'};line.save()
        message=ticket_email(order)
        self.assertIn('Dear Mr./Ms.',message.body)
        self.assertIn('High Class · Adult',message.body)
        self.assertIn('Please present your e-tickets for scanning at the entrance.',message.body)
        self.assertIn('wonderful and memorable experience at Hoi An Memories Land',message.body)
        self.assertNotIn('mobile device',message.body)
        self.assertNotIn('subject to the venue',message.body)
        self.assertNotIn('Hello ',message.body)
        html=message.alternatives[0].content
        self.assertIn('&lt;script&gt;',html);self.assertNotIn('<script>',html)
        self.assertIn('Sunny Go Vietnam',html);self.assertRegex(html,r'\b[0-9]{2} [A-Z][a-z]{2} 20[0-9]{2}\b');self.assertNotIn('Tháng',html)
        for label in ('WhatsApp','Zalo','Facebook','TikTok'):self.assertIn(label,html)
        self.assertNotIn('>LINE<',html)
        SiteContact.objects.update_or_create(pk=1,defaults={'line_url':'https://lin.ee/test-sunny'})
        self.assertIn('https://lin.ee/test-sunny',ticket_email(order).alternatives[0].content)

    def test_labels_preserve_custom_names_and_snapshots(self):
        for value,expected in [('High Clas · Adult','High Class · Adult'),('Eco Clas · Trẻ em','Eco Class · Child'),('VIP · Người cao tuổi','VIP Class · Senior'),('Private family package','Private family package')]:self.assertEqual(english_ticket_label(value),expected)

    def test_no_saved_ticket_disables_send_and_upload_error_is_visible(self):
        order=self.paid();self.client.force_login(self.admin)
        url='/online/staff/cart/'+str(order.pk)+'/'
        response=self.client.get(url)
        self.assertContains(response,'data-send-tickets disabled')
        response=self.client.post(url,{'action':'upload','tickets':SimpleUploadedFile('invalid.pdf',b'%PDF-invalid')})
        self.assertContains(response,'data-ticket-error')
        self.assertContains(response,'PDF không hợp lệ')
        self.assertEqual(order.tickets.count(),0)
        response=self.client.post(url,{'action':'send','confirmed':'on'})
        self.assertContains(response,'Đính kèm vé trước khi gửi.')
        order.refresh_from_db();self.assertEqual(order.email_state,'pending')
