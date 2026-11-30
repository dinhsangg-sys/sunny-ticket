from django.test import TestCase,Client
from django.contrib.admin.models import LogEntry,ADDITION
from django.contrib.contenttypes.models import ContentType
from django.db import transaction
from apps.accounts.models import User
from .models import AuditLog,NotificationRead
from .summary import workspace_details

class NotificationTests(TestCase):
    def setUp(self):
        self.admin=User.objects.create_superuser('admin',password='test',role='admin')
        self.other=User.objects.create_superuser('other',password='test',role='admin')
        self.worker=User.objects.create_user('staff',password='test',role='operator')
        self.event=AuditLog.objects.create(user=self.worker,action='counter.booking_create',details='Tạo ST-001')
    def test_access_and_per_user_read_state(self):
        self.assertEqual(self.client.get('/api/admin-notifications/').status_code,302)
        self.client.force_login(self.worker)
        self.assertEqual(self.client.get('/api/admin-notifications/').status_code,403)
        self.assertEqual(self.client.post('/api/admin-notifications/',{'id':self.event.pk}).status_code,403)
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get('/api/admin-notifications/').json()['unread'],1)
        self.assertFalse(NotificationRead.objects.exists())
        self.assertEqual(self.client.post('/api/admin-notifications/',{'id':self.event.pk}).status_code,200)
        self.client.post('/api/admin-notifications/',{'id':self.event.pk})
        self.assertEqual(NotificationRead.objects.count(),1)
        self.assertEqual(self.client.get('/api/admin-notifications/').json()['unread'],0)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get('/api/admin-notifications/').json()['unread'],1)
    def test_csrf_and_pagination(self):
        client=Client(enforce_csrf_checks=True);client.force_login(self.admin)
        self.assertEqual(client.post('/api/admin-notifications/',{'id':self.event.pk}).status_code,403)
        for i in range(35):AuditLog.objects.create(action='workspace.save')
        self.client.force_login(self.admin)
        first=self.client.get('/api/admin-notifications/').json()
        second=self.client.get('/api/admin-notifications/',{'before':first['next']}).json()
        self.assertEqual(len(first['items']),30);self.assertEqual(len(second['items']),6)
        self.assertFalse(set(x['id'] for x in first['items'])&set(x['id'] for x in second['items']))
    def test_admin_actions_and_rollback(self):
        LogEntry.objects.create(user=self.admin,content_type=ContentType.objects.get_for_model(User),object_id=self.worker.pk,object_repr='staff',action_flag=ADDITION)
        self.assertTrue(AuditLog.objects.filter(action='admin.change',user=self.admin).exists())
        count=AuditLog.objects.count()
        try:
            with transaction.atomic():
                AuditLog.objects.create(action='rolled_back')
                raise ValueError()
        except ValueError:pass
        self.assertEqual(AuditLog.objects.count(),count)
    def test_booking_summary_and_bell_template(self):
        summary=workspace_details({'bookings':[]},{'bookings':[{'id':'1','bookingCode':'ST-001','customerName':'secret'}]})
        self.assertIn('ST-001',summary);self.assertNotIn('secret',summary)
        self.client.force_login(self.admin)
        self.assertContains(self.client.get('/management/'),'notification-bell')
        self.assertContains(self.client.get('/admin/'),'notification-bell')
