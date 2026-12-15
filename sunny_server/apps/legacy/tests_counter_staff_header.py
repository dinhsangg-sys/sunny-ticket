from django.test import TestCase
from django.contrib.auth.models import Permission
from apps.accounts.models import User


class StaffHeaderTests(TestCase):
    def test_counter_has_named_account_icon_logout_and_no_template_menu(self):
        user=User.objects.create_user('nv1',role='counter',first_name='Mai',last_name='Nguyen')
        user.user_permissions.add(Permission.objects.get(codename='counter__view'))
        self.client.force_login(user)
        response=self.client.get('/counter/')
        self.assertContains(response,'Mai Nguyen')
        self.assertContains(response,'aria-label="Đăng xuất"')
        self.assertContains(response,'action="/logout/"')
        self.assertContains(response,'csrfmiddlewaretoken')
        self.assertNotContains(response,'href="/counter/email-template/"')
        self.assertContains(response,'data-user-role="counter"')

    def test_admin_retains_template_navigation(self):
        user=User.objects.create_superuser('admin-header',role='admin',password='test-only-password')
        self.client.force_login(user)
        self.assertContains(self.client.get('/counter/'),'href="/counter/email-template/"')
