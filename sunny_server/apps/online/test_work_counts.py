import uuid
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.utils import timezone
from .models import SupportRequest,CartOrder,OnlineOrder,Service
from .work_counts import online_pending

class WorkCountTests(TestCase):
    def setUp(self):
        self.admin=get_user_model().objects.create_superuser('manager',password='test',role='admin')
    def support(self,status='open'):
        return SupportRequest.objects.create(submission_id=uuid.uuid4(),name='Guest',email='guest@example.test',phone='+84932548145',subject='Help',status=status)
    def cart(self,**values):
        return CartOrder.objects.create(request_id=uuid.uuid4(),session_hash='private',fingerprint='test',customer_name='Guest',email='guest@example.test',phone='+84932548145',total=540000,**values)
    def test_support_counts_actual_pending_work_not_read_notifications(self):
        ticket=self.support();self.support('waiting');self.support('closed');self.client.force_login(self.admin)
        self.assertEqual(self.client.get('/api/pending-work/').json(),{'support':1,'online':0})
        ticket.status='waiting';ticket.save();self.assertEqual(self.client.get('/api/pending-work/').json()['support'],0)
        ticket.status='open';ticket.save();self.assertEqual(self.client.get('/api/pending-work/').json()['support'],1)
        ticket.status='closed';ticket.save();self.assertEqual(self.client.get('/api/pending-work/').json()['support'],0)
    def test_online_paid_cash_and_finished_states(self):
        paid=self.cart(status='paid');self.cart(status='pending');self.cart(status='cancelled');self.cart(status='paid',email_state='sent');self.cart(status='paid',email_state='external');self.cart(payment_method='cash');cash=self.cart(payment_method='cash',cash_requested_at=timezone.now())
        self.assertEqual(online_pending(),2)
        paid.email_state='uncertain';paid.save();self.assertEqual(online_pending(),2)
        paid.email_state='sent';paid.save();self.assertEqual(online_pending(),1)
        cash.status='cancelled';cash.save();self.assertEqual(online_pending(),0)
    def test_old_order_requires_review_and_cart_lines_are_not_counted_twice(self):
        service=Service.objects.create(title='Test',slug='test',summary='Test',body='Test')
        values={'service':service,'session_hash':'test','fingerprint':'test','customer_name':'Guest','email':'guest@example.test','phone':'+84932548145','visit_date':timezone.localdate(),'qty':1,'unit_price':100,'total':100,'snapshot':{},'status':'paid'}
        cart=self.cart(status='paid');OnlineOrder.objects.create(request_id=uuid.uuid4(),cart=cart,**values)
        self.assertEqual(online_pending(),1)
        OnlineOrder.objects.create(request_id=uuid.uuid4(),booking_id='missing-needs-review',**values);self.assertEqual(online_pending(),2)
        from apps.legacy.models import Workspace,CounterTicketBatch
        Workspace.objects.create(pk=1,data={'bookings':[{'id':'missing-needs-review','counterVersion':2}]})
        batch=CounterTicketBatch.objects.create(owner=self.admin,booking_id='missing-needs-review',source_name='test',source_hash='test',customer_email='GUEST@example.test',email_state='sent',booking_version=1)
        self.assertEqual(online_pending(),2)  # A superseded booking version is still pending.
        batch.booking_version=2;batch.save();self.assertEqual(online_pending(),1)
    def test_permissions_no_private_counts_leaked(self):
        self.support();self.cart(status='paid');self.assertEqual(self.client.get('/api/pending-work/').status_code,302)
        staff=get_user_model().objects.create_user('staff',password='test');self.client.force_login(staff);self.assertEqual(self.client.get('/api/pending-work/').status_code,403)
        staff.user_permissions.add(Permission.objects.get(codename='manage_support'));response=self.client.get('/api/pending-work/');self.assertEqual(response.json(),{'support':1});self.assertIn('no-store',response['Cache-Control'])
    def test_rendered_badges_exact_count_zero_hidden_and_99_plus(self):
        SupportRequest.objects.bulk_create([SupportRequest(submission_id=uuid.uuid4(),name='Guest',email='guest@example.test',phone='+84932548145',subject='Help') for _ in range(101)])
        self.client.force_login(self.admin)
        for url in ['/management/','/admin/']:
            response=self.client.get(url);self.assertContains(response,'data-work-count="support"');self.assertContains(response,'101 yêu cầu cần Sunny phản hồi');self.assertContains(response,'99+');self.assertContains(response,'data-work-count="online" hidden')
