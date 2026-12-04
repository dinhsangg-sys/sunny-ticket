from datetime import timedelta
from django.test import TestCase,override_settings
from django.core.exceptions import ValidationError
from django.utils import timezone
from apps.legacy.models import Workspace
from . import tests as legacy_tests,test_cart as cart_tests
from .models import ServiceOption,ServiceTicketGroup,ServiceClosure,OptionClosure,OnlinePrice,CartOrder
from .calendar import public_calendar,order_issues
from .views import quote
from .card_prices import attach_card_prices

@override_settings(**legacy_tests.OnlineTests._overridden_settings)
class OptionCalendarTests(TestCase):
    setUp=legacy_tests.OnlineTests.setUp
    cart_order=cart_tests.CartTests.cart_order
    add=cart_tests.CartTests.add
    def option(self,**values):
        group=ServiceTicketGroup.objects.create(service=self.service,name='ECO')
        return ServiceOption.objects.create(service=self.service,group=group,group_name='ECO',audience='adult',title='ECO adult',ticket_id='eco',online_price=540000,**values)
    def test_parent_calendar_always_overrides_ticket(self):
        opt=self.option(available_from=self.day-timedelta(days=5),available_until=self.day+timedelta(days=30))
        self.service.available_from=self.day;self.service.available_until=self.day+timedelta(days=10);self.service.save()
        self.assertEqual(quote(self.service,self.day,opt)[0],540000)
        with self.assertRaises(ValueError):quote(self.service,self.day-timedelta(days=1),opt)
        closed=ServiceClosure.objects.create(service=self.service,starts_on=self.day,ends_on=self.day,reason='Tết')
        with self.assertRaises(ValueError):quote(self.service,self.day,opt)
        closed.active=False;closed.save();self.assertEqual(quote(self.service,self.day,opt)[0],540000)
    def test_leaf_dates_and_closure_only_stop_one_ticket(self):
        opt=self.option(available_from=self.day,available_until=self.day+timedelta(days=3))
        child=ServiceOption.objects.create(service=self.service,group=opt.group,group_name='ECO',audience='child',title='Child',ticket_id='eco',online_price=270000)
        for day in [self.day-timedelta(days=1),self.day+timedelta(days=4)]:
            with self.assertRaises(ValueError):quote(self.service,day,opt)
        closure=OptionClosure.objects.create(option=opt,starts_on=self.day,ends_on=self.day+timedelta(days=1),reason='Private note')
        with self.assertRaises(ValueError):quote(self.service,self.day,opt)
        self.assertEqual(quote(self.service,self.day,child)[0],270000)
        closure.active=False;closure.save();self.assertEqual(quote(self.service,self.day,opt)[0],540000)
        opt.available_until=opt.available_from-timedelta(days=1)
        with self.assertRaises(ValidationError):opt.full_clean()
    def test_public_calendar_union_and_price_rows(self):
        opt=self.option(available_from=self.day+timedelta(days=3),available_until=self.day+timedelta(days=5))
        OptionClosure.objects.create(option=opt,starts_on=opt.available_from,ends_on=opt.available_from,reason='Internal')
        data=public_calendar(self.service);self.assertEqual(data['selected'],str(self.day+timedelta(days=4)));self.assertNotIn('Internal',str(data))
        prices=self.client.get('/services/hoi-an/prices/',{'date':str(self.day)}).json()
        self.assertFalse(prices['options'][0]['available']);self.assertEqual(prices['options'][0]['unavailable_reason'],'schedule')
        self.assertEqual(attach_card_prices([self.service])[0].card_price,540000)
    def test_leaf_closure_blocks_cart_and_pending_order_payment(self):
        order,_=self.cart_order()
        opt=self.option();line=order.lines.get();line.option=opt;line.save()
        OptionClosure.objects.create(option=opt,starts_on=line.visit_date,ends_on=line.visit_date,reason='Private incident')
        self.assertTrue(order_issues(order));self.client.post('/cart/orders/'+str(order.pk)+'/',{'payment_method':'bank_transfer'})
        order.refresh_from_db();self.assertIsNone(order.intent_id);self.assertEqual(order.status,'pending')
        self.client.post('/services/hoi-an/add/',{'visit_date':str(line.visit_date),'qty_'+str(opt.pk):'1'})
        self.assertEqual(self.client.session.get('sunny_cart_v1',{}),{})
    def test_option_calendar_admin_has_no_hidden_required_ticket_field(self):
        opt=self.option();self.client.force_login(self.admin)
        url='/admin/online/serviceoption/'+str(opt.pk)+'/change/'
        response=self.client.post(url,{'operating_days':['0','6'],'available_from':str(self.day),'available_until':str(self.day+timedelta(days=10)),'closures-TOTAL_FORMS':'1','closures-INITIAL_FORMS':'0','closures-MIN_NUM_FORMS':'0','closures-MAX_NUM_FORMS':'1000','closures-0-starts_on':str(self.day+timedelta(days=2)),'closures-0-ends_on':str(self.day+timedelta(days=3)),'closures-0-reason':'Seasonal break','closures-0-active':'on','_save':'Lưu'})
        self.assertEqual(response.status_code,302)
        opt.refresh_from_db();self.assertEqual(opt.available_from,self.day);self.assertEqual(opt.closures.count(),1);self.assertEqual(opt.operating_days,[0,6])

    def test_weekdays_block_ticket_checkout_and_calendar(self):
        from .calendar import ensure_available
        order,_=self.cart_order()
        opt=self.option(operating_days=[(self.day.weekday()+1)%7])
        with self.assertRaises(ValueError):ensure_available(self.service,self.day,opt)
        ensure_available(self.service,self.day+timedelta(days=1),opt)
        data=public_calendar(self.service)
        self.assertEqual(data['options'][0]['weekdays'],opt.operating_days)
        self.assertNotEqual(data['selected'],str(self.day))
        self.assertEqual(attach_card_prices([self.service])[0].card_price,540000)
        line=order.lines.get();line.option=opt;line.save()
        self.assertTrue(order_issues(order))
        self.client.post('/cart/orders/'+str(order.pk)+'/',{'payment_method':'bank_transfer'})
        order.refresh_from_db();self.assertIsNone(order.intent_id)
        opt.operating_days=[];opt.save()
        self.assertEqual(public_calendar(self.service)['selected'],'')
        self.assertIsNone(attach_card_prices([self.service])[0].card_price)

    def test_weekday_admin_form_saves_and_validates(self):
        from .admin import ServiceOptionForm
        opt=self.option()
        form=ServiceOptionForm(instance=opt)
        html=str(form['operating_days'])
        self.assertIn('Tất cả các thứ',html)
        self.assertEqual(html.count('checked'),7)
        field=form.fields['operating_days']
        self.assertEqual(field.clean(['0','6']),[0,6])
        with self.assertRaises(ValidationError):field.clean(['7'])
        opt.operating_days=['0']
        with self.assertRaises(ValidationError):opt.full_clean()
