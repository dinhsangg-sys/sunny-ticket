from django.conf import settings
from django.test import TestCase,Client,override_settings
from .models import User


@override_settings(ALLOWED_HOSTS=['testserver'])
class BrowserSessionTests(TestCase):
    def setUp(self):
        self.admin=User.objects.create_superuser('session-admin',password='test-session-password',role='admin')
        self.staff=User.objects.create_user('session-staff',password='test-session-password',role='counter')

    def test_regular_and_admin_login_issue_browser_length_cookie(self):
        for url,user in [('/login/',self.staff),('/admin/login/',self.admin)]:
            client=Client()
            response=client.post(url,{'username':user.username,'password':'test-session-password'})
            self.assertEqual(response.status_code,302)
            cookie=response.cookies[settings.SESSION_COOKIE_NAME]
            self.assertEqual(cookie['expires'],'')
            self.assertEqual(cookie['max-age'],'')
            self.assertTrue(cookie['httponly'])
            self.assertTrue(client.session.get_expire_at_browser_close())

    def test_existing_persistent_login_is_converted_on_next_request(self):
        self.client.force_login(self.admin)
        session=self.client.session;session.set_expiry(86400);session.save()
        response=self.client.get('/admin/')
        cookie=response.cookies[settings.SESSION_COOKIE_NAME]
        self.assertEqual(cookie['max-age'],'')
        self.assertEqual(cookie['expires'],'')
        self.assertTrue(self.client.session.get_expire_at_browser_close())
        self.assertEqual(self.client.get('/admin/').status_code,200)
        # Simulate discarding the session cookie at browser exit.
        del self.client.cookies[settings.SESSION_COOKIE_NAME]
        self.assertEqual(self.client.get('/admin/').status_code,302)

    def test_anonymous_customer_session_lifetime_is_preserved(self):
        session=self.client.session;session['sunny_cart_v1']={};session['checkout_marker']='saved';session.set_expiry(86400);session.save()
        self.client.get('/discover/')
        self.assertEqual(self.client.session.get_expiry_age(),86400)
        self.assertEqual(self.client.session['sunny_cart_v1'],{});self.assertEqual(self.client.session['checkout_marker'],'saved')
