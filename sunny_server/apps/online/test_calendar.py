from datetime import timedelta
from django.core.exceptions import ValidationError
from django.test import TestCase,override_settings
from django.utils import timezone
from apps.legacy.models import Workspace
from . import tests as legacy_tests,test_cart as cart_tests
from .models import Service,ServiceClosure,OnlinePrice
from .views import quote
from .calendar import public_calendar
from .card_prices import attach_card_prices

@override_settings(**legacy_tests.OnlineTests._overridden_settings)
class CalendarTests(TestCase):
    setUp=legacy_tests.OnlineTests.setUp
    add=cart_tests.CartTests.add
    cart_order=cart_tests.CartTests.cart_order
    hook=legacy_tests.OnlineTests.hook
    def close(self,start=None,end=None):return ServiceClosure.objects.create(service=self.service,starts_on=start or self.day,ends_on=end or self.day,reason='Internal incident details')
    def test_operating_range_and_closures_are_inclusive(self):
        self.service.available_from=self.day;self.service.available_until=self.day+timedelta(days=4);self.service.save()
        self.assertEqual(quote(self.service,self.day)[0],600000)
        self.assertEqual(quote(self.service,self.day+timedelta(days=4))[0],600000)
        for day in [self.day-timedelta(days=1),self.day+timedelta(days=5)]:
            with self.assertRaises(ValueError):quote(self.service,day)
        closed=self.close(self.day,self.day+timedelta(days=1))
        for day in [self.day,self.day+timedelta(days=1)]:
            with self.assertRaises(ValueError):quote(self.service,day)
        closed.active=False;closed.save();self.assertEqual(quote(self.service,self.day)[0],600000)
        self.service.available_until=self.day-timedelta(days=1)
        with self.assertRaises(ValidationError):self.service.full_clean()
        with self.assertRaises(ValidationError):ServiceClosure(service=self.service,starts_on=self.day,ends_on=self.day-timedelta(days=1),reason='x').full_clean()
    def test_calendar_price_api_and_cart_reject_closed_day(self):
        self.close();data=self.client.get('/services/hoi-an/prices/',{'date':str(self.day),'lang':'en'}).json()
        self.assertFalse(data['options'][0]['available']);self.assertIn('unavailable',data['message'])
        response=self.add();self.assertEqual(response.status_code,200);self.assertEqual(self.client.session.get('sunny_cart_v1',{}),{})
        calendar=public_calendar(self.service);self.assertNotIn('Internal',str(calendar))
        self.assertIn([str(self.day),str(self.day)],calendar['closed'])
    def test_closure_added_after_order_blocks_new_payment_but_preserves_order(self):
        order,_=self.cart_order();self.close();url='/cart/orders/'+str(order.pk)+'/'
        for body in [{'payment_method':'bank_transfer'},{'payment_method':'cash','cash_confirmed':'on'}]:
            self.client.post(url,body);order.refresh_from_db();self.assertIsNone(order.intent_id);self.assertIsNone(order.cash_requested_at);self.assertEqual(order.status,'pending')
        response=self.client.get(url);self.assertNotContains(response,'data-payment-methods');self.assertContains(response,'Lịch dịch vụ')
        self.assertTrue(self.client.get(url+'status/').json()['schedule_blocked'])
    def test_bank_receipt_after_closure_is_recorded_and_flagged(self):
        order,_=self.cart_order();self.client.post('/cart/orders/'+str(order.pk)+'/');order.refresh_from_db();self.close()
        with self.captureOnCommitCallbacks(execute=True):self.assertEqual(self.hook(order.intent).json()['state'],'applied')
        order.refresh_from_db();self.assertEqual(order.status,'paid');self.assertEqual(order.total,1200000)
        self.assertEqual(len(Workspace.objects.get(pk=1).data['bookings']),1)
        self.client.force_login(self.admin);self.assertContains(self.client.get('/online/staff/'),'Lịch dịch vụ đã khóa/thay đổi')
    def test_starting_price_finds_next_open_day_and_hides_when_no_open_day(self):
        self.service.available_from=self.day+timedelta(days=5);self.service.available_until=self.day+timedelta(days=10);self.service.save()
        self.close(self.day+timedelta(days=5),self.day+timedelta(days=7))
        self.assertEqual(attach_card_prices([self.service])[0].card_price,600000)
        self.assertEqual(public_calendar(self.service)['selected'],str(self.day+timedelta(days=8)))
        self.close(self.day+timedelta(days=8),self.day+timedelta(days=10))
        self.assertIsNone(attach_card_prices([self.service])[0].card_price);self.assertEqual(public_calendar(self.service)['selected'],'')
