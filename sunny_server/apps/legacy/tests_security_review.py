import copy,json
from django.test import TestCase,SimpleTestCase
from django.contrib.auth.models import Permission
from apps.accounts.models import User
from .models import Workspace
from .access import projected
from . import tests_counter_sales as sale_fixtures
from .booking_lines import totals
from .counter_safety import guard_counter_lines

class NestedBookingAccessTests(TestCase):
    setUp=sale_fixtures.CounterSaleTests.setUp
    post=sale_fixtures.CounterSaleTests.post
    def grant(self,*names):
        self.user.user_permissions.add(*Permission.objects.filter(content_type__app_label='legacy',codename__in=names))
        for name in ('_perm_cache','_user_perm_cache','_group_perm_cache'):
            if hasattr(self.user,name):delattr(self.user,name)
    def create(self):
        self.assertEqual(self.post(self.sale).status_code,201)
        self.user.role='operator';self.user.save(update_fields=['role'])
        self.grant('booking__view')
        obj=Workspace.objects.get(pk=1);obj.data['bookings'][0]['counterHistory']=[{'paymentsBefore':[{'amount':123}], 'before':{'buyPrice':456}}];obj.save()
        return obj
    def test_restricted_api_cannot_leak_nested_cost_profit_or_receipt_history(self):
        self.create()
        data=self.client.get('/api/operations/').json()['resources']['bookings']['rows'][0]
        text=json.dumps(data)
        for field in ('buyPrice','buyTotal','costPriceId','vatBase','vatAmount','profit','counterHistory','supplierPayments','payments'):
            self.assertNotIn('"'+field+'"',text)
        self.assertEqual(len(data['counterLines']),2);self.assertEqual(data['counterLines'][0]['sellPrice'],550000)
    def test_cost_and_profit_permissions_remain_independent(self):
        obj=self.create();raw=copy.deepcopy(obj.data['bookings'][0])
        self.grant('booking__view_buy_price')
        data=projected(self.user,'bookings',raw)
        self.assertIn('buyTotal',data);self.assertIn('buyPrice',data['counterLines'][0]);self.assertNotIn('profit',data['counterLines'][0])
        self.assertIn('profit',raw['counterLines'][0])
        self.grant('booking__view_profit')
        self.assertIn('profit',projected(self.user,'bookings',raw)['counterLines'][0])
    def test_bad_booking_and_line_shapes_return_400_without_save(self):
        obj=self.create();self.grant('workspace__full_access')
        for booking in (None,{},'bad',{'id':'new','counterLines':[None,None]}, {'id':'new','counterLines':['bad','bad']}, *({'id':'new','counterLines':value} for value in (None,False,0,''))):
            data=copy.deepcopy(obj.data);data['bookings']=[booking]
            # An empty plain booking is an existing compatibility format; test
            # malformed scalar rows and malformed nested line lists only.
            if booking=={}:continue
            response=self.client.put('/api/state/',json.dumps({'data':data,'revision':obj.revision}),content_type='application/json')
            self.assertEqual(response.status_code,400,response.content)
        obj.refresh_from_db();self.assertEqual(len(obj.data['bookings']),1)

class MixedLineShapeTests(SimpleTestCase):
    def test_malformed_lines_rejected(self):
        for lines in ([None,None],['x','y'],[[],[]]):
            with self.assertRaises(ValueError):totals({'counterLines':lines})
        before={'bookings':[{'id':'one','counterLines':[{'ticketId':'a'},{'ticketId':'b'}]}]}
        with self.assertRaises(ValueError):guard_counter_lines(before,{'bookings':[{'id':'one','counterLines':[None,None]}]})


class CostIndexTests(SimpleTestCase):
    def test_index_matches_selected_supplier_and_legacy_tiers(self):
        from .pricing import supplier_options,supplier_index
        from .counter import default_cost
        data={'ticketTypes':[{'id':'adult','name':'Adult'},{'id':'child','name':'Child'}],'suppliers':[{'id':'s','name':'Supplier'},{'id':'off','name':'Stopped','active':False}],'costPrices':[{'ticketId':'adult','supplierId':'s','price':100,'isDefault':True},{'ticketType':'Child','supplierId':'s','price':50,'isDefault':True},{'ticketId':'adult','supplierId':'off','price':1,'isDefault':True},{'ticketId':'child','supplierId':'s','price':20,'to':'2000-01-01','isDefault':True}]}
        index=supplier_index(data,'2026-12-26')
        for key in ('adult','child'):
            self.assertEqual(index[key],supplier_options(data,key,'2026-12-26'))
            self.assertEqual(default_cost(data,key,'2026-12-26'),default_cost(data,key,'2026-12-26',index=index))
        self.assertEqual(index['child'][0]['id'],'cost-row-1')
