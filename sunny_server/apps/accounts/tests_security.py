import os,tempfile
from pathlib import Path
from unittest.mock import patch
from django.test import TestCase,SimpleTestCase,Client,override_settings
from django.contrib.auth.models import Permission
from .models import User,RequestThrottle
from .security import reserve

@override_settings(ALLOWED_HOSTS=['testserver'],LOGIN_ACCOUNT_LIMIT=3,LOGIN_IP_LIMIT=20)
class AuthenticationSecurityTests(TestCase):
    def setUp(self):self.root=User.objects.create_superuser('root',password='test-root-password',role='admin')
    def test_login_and_admin_login_share_limit_even_with_new_cookies(self):
        for url in ['/login/','/admin/login/','/login/']:
            self.assertEqual(Client().post(url,{'username':'root','password':'wrong'}).status_code,200)
        blocked=Client().post('/login/',{'username':'ROOT','password':'wrong'})
        self.assertEqual(blocked.status_code,429);self.assertEqual(blocked['Retry-After'],'900')
        self.assertFalse(RequestThrottle.objects.filter(key__contains='root').exists())
    def test_successful_login_clears_account_attempts(self):
        self.client.post('/login/',{'username':'root','password':'wrong'})
        self.assertEqual(self.client.post('/login/',{'username':'root','password':'test-root-password'}).status_code,302)
        self.client.logout()
        for _ in range(3):self.assertEqual(self.client.post('/login/',{'username':'root','password':'wrong'}).status_code,200)
        self.assertEqual(self.client.post('/login/',{'username':'root','password':'wrong'}).status_code,429)
    def test_delegated_user_admin_cannot_take_over_or_delete_privileged_user(self):
        delegate=User.objects.create_user('delegate',password='test-delegate',is_staff=True)
        delegate.user_permissions.add(*Permission.objects.filter(content_type__app_label='accounts',codename__in=['change_user','delete_user','view_user']))
        self.client.force_login(delegate)
        counter=User.objects.create_user('cash-counter',role='counter',is_active=False)
        counter.user_permissions.add(Permission.objects.get(codename='collect_cash_orders'))
        for target in [self.root,User.objects.create_user('staff',is_staff=True),User.objects.create_user('admin-role',role='admin'),counter]:
            base='/admin/accounts/user/'+str(target.pk)
            self.assertIn(self.client.get(base+'/change/').status_code,[302,403,404])
            self.assertIn(self.client.post(base+'/password/',{'password1':'compromised-123','password2':'compromised-123'}).status_code,[302,403,404])
            self.assertIn(self.client.post(base+'/delete/',{'post':'yes'}).status_code,[302,403,404])
        self.client.post('/admin/accounts/user/',{'action':'delete_selected','_selected_action':[self.root.pk,counter.pk],'post':'yes'})
        self.assertTrue(User.objects.filter(pk=counter.pk,is_active=False).exists())
        self.root.refresh_from_db();self.assertTrue(self.root.check_password('test-root-password'))
    def test_internal_html_and_json_cannot_be_cached(self):
        self.client.force_login(self.root)
        for url in ['/management/','/api/state/','/api/operations/','/admin/']:
            response=self.client.get(url);self.assertEqual(response.status_code,200);self.assertIn('no-store',response['Cache-Control']);self.assertIn('Cookie',response['Vary'])
    def test_delegated_group_manager_cannot_modify_privileged_groups(self):
        from django.contrib.auth.models import Group
        delegate=User.objects.create_user('group-manager',is_staff=True)
        delegate.user_permissions.add(*Permission.objects.filter(content_type__app_label='auth',codename__in=['view_group','change_group','delete_group']))
        protected=Group.objects.create(name='protected');self.root.groups.add(protected)
        protected.permissions.add(Permission.objects.get(codename='collect_cash_orders'))
        self.client.force_login(delegate)
        self.client.post('/admin/auth/group/'+str(protected.pk)+'/change/',{'name':'hijacked','permissions':[],'_save':'Save'})
        self.client.post('/admin/auth/group/',{'action':'delete_selected','_selected_action':[protected.pk],'post':'yes'})
        protected.refresh_from_db();self.assertEqual(protected.name,'protected');self.assertTrue(protected.permissions.exists())
    def test_shared_throttle_uses_database_and_expires(self):
        self.assertFalse(reserve('test','address',2,60));self.assertFalse(reserve('test','address',2,60));self.assertTrue(reserve('test','address',2,60))
        from django.utils import timezone
        from datetime import timedelta
        RequestThrottle.objects.update(started_at=timezone.now()-timedelta(seconds=61));self.assertFalse(reserve('test','address',2,60))

class SecretSecurityTests(SimpleTestCase):
    def test_local_random_key_persists_without_public_default(self):
        from config.secret import load_secret
        with tempfile.TemporaryDirectory() as folder,patch.dict(os.environ,{'DJANGO_SECRET_KEY':'','DJANGO_SETTINGS_MODULE':'config.settings.development'}):
            one=load_secret(Path(folder));self.assertGreaterEqual(len(one),50);self.assertEqual(load_secret(Path(folder)),one)
    def test_live_requires_explicit_key(self):
        from config.secret import load_secret
        from django.core.exceptions import ImproperlyConfigured
        with tempfile.TemporaryDirectory() as folder,patch.dict(os.environ,{'DJANGO_SECRET_KEY':'','DJANGO_SETTINGS_MODULE':'config.settings.live'}):
            with self.assertRaises(ImproperlyConfigured):load_secret(Path(folder))
