from django.test import TestCase
from django.contrib.auth.models import Permission
from apps.accounts.models import User


class CustomerScreenTests(TestCase):
    def setUp(self):
        self.user=User.objects.create_user('screen-staff',password='test-only',role='counter')

    def test_screen_requires_staff_permission_and_never_caches(self):
        url='/counter/customer-screen/'
        self.assertEqual(self.client.get(url).status_code,302)
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(url).status_code,403)
        self.user.user_permissions.add(Permission.objects.get(content_type__app_label='legacy',codename='counter__view'))
        response=self.client.get(url)
        self.assertEqual(response.status_code,200)
        self.assertContains(response,'screenVideoFile')
        self.assertContains(response,'data-screen-owner="'+str(self.user.pk)+'"')
        self.assertIn('no-store',response.headers['Cache-Control'])
        self.assertEqual(response.headers['Referrer-Policy'],'no-referrer')
        self.assertEqual(self.client.post(url).status_code,405)

    def test_employee_sales_page_has_screen_actions(self):
        self.user.user_permissions.add(Permission.objects.get(content_type__app_label='legacy',codename='counter__view'))
        self.client.force_login(self.user)
        response=self.client.get('/counter/')
        self.assertContains(response,'counterOpenCustomerScreen')
        self.assertContains(response,'counterHideCustomerQr')
        self.assertContains(response,'customer_screen_channel.js')
