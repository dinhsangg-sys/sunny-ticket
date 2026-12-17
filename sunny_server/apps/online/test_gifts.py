from datetime import timedelta
from django.test import TestCase,Client,override_settings
from django.contrib.auth.models import Permission
from django.utils import timezone
from django.core.exceptions import ValidationError
from apps.accounts.models import User
from apps.audit.models import AuditLog
from . import tests as fixtures
from . import test_cart as cart_fixtures
from .models import GiftPromotion,GiftChoice,OrderGift,CartOrder,Service,ServiceOption,OnlinePrice
from . import gifts

@override_settings(**{**fixtures.OnlineTests._overridden_settings,'ONLINE_ADMIN_EMAIL':'admin@example.test'})
class GiftTests(TestCase):
    setUp=fixtures.OnlineTests.setUp
    add=cart_fixtures.CartTests.add
    hook=fixtures.OnlineTests.hook
    def promotion(self,service=None,minimum=3):
        promo=GiftPromotion.objects.create(service=service or self.service,title='Quà Sunny',enabled=True,minimum_tickets=minimum,pickup='Quầy Sunny Go, Hội An',pickup_en='Sunny Go counter, Hoi An')
        choice=GiftChoice.objects.create(promotion=promo,name='Lồng đèn',name_en='Hoi An lantern',reference_value=100000)
        GiftChoice.objects.create(promotion=promo,name='Nón Sunny',name_en='Sunny Go hat',reference_value=80000)
        return promo,choice
    def checkout_data(self,direct=False):
        response=self.client.get('/checkout/now/' if direct else '/cart/checkout/');self.assertEqual(response.status_code,200)
        form=response.context['form']
        return {'request_id':str(form.initial['request_id']),'quote_token':form.initial['quote_token'],'customer_name':'Gift guest','email':'gift@example.test','phone_country':'+84','phone':'0932548145','agreed':'on'},form
    def place(self,qty=7,minimum=3,direct=False):
        promo,choice=self.promotion(minimum=minimum)
        self.assertEqual(self.add(qty_default=str(qty),gift_choice=str(choice.pk),purchase_mode='now' if direct else 'cart').status_code,302)
        body,form=self.checkout_data(direct);field='gift_'+str(self.service.pk);self.assertEqual(str(form[field].value()),str(choice.pk));body[field]=str(choice.pk)
        response=self.client.post('/checkout/now/' if direct else '/cart/checkout/',body);self.assertEqual(response.status_code,302,response.content)
        return CartOrder.objects.get(request_id=body['request_id']),body,promo,choice
    def paid(self):
        order,body,promo,choice=self.place();self.client.post('/cart/orders/'+str(order.pk)+'/');order.refresh_from_db()
        with self.captureOnCommitCallbacks(execute=True):self.assertEqual(self.hook(order.intent,transferAmount=order.total).json()['state'],'applied')
        order.refresh_from_db();return order
    def gift_clerk(self):
        user=User.objects.create_user('gift-clerk',role='counter')
        user.user_permissions.add(Permission.objects.get(codename='redeem_gifts',content_type__app_label='online'))
        self.client.force_login(user);return user
    def test_configured_threshold_required_and_date_validation(self):
        self.assertFalse(GiftPromotion._meta.get_field('minimum_tickets').has_default())
        promo,_=self.promotion(minimum=5)
        for value in (0,101,None):
            promo.minimum_tickets=value
            with self.assertRaises(ValidationError):promo.full_clean()
        promo.minimum_tickets=5;promo.starts_on=timezone.localdate();promo.ends_on=promo.starts_on-timedelta(days=1)
        with self.assertRaises(ValidationError):promo.full_clean()
    def test_admin_rule_has_no_default_and_enabled_campaign_requires_gift(self):
        self.client.force_login(self.admin)
        response=self.client.get('/admin/online/giftpromotion/add/',{'service':self.service.pk})
        self.assertEqual(response.status_code,200)
        field=response.context['adminform'].form.fields['minimum_tickets']
        self.assertTrue(field.required);self.assertIsNone(field.initial)
        from django.forms import inlineformset_factory
        from .admin import GiftChoiceFormSet
        factory=inlineformset_factory(GiftPromotion,GiftChoice,formset=GiftChoiceFormSet,fields=['name','reference_value','active'],extra=0)
        promo=GiftPromotion(service=self.service,enabled=True,minimum_tickets=3,pickup='Sunny counter')
        formset=factory({'choices-TOTAL_FORMS':'0','choices-INITIAL_FORMS':'0','choices-MIN_NUM_FORMS':'0','choices-MAX_NUM_FORMS':'1000'},instance=promo,prefix='choices')
        self.assertFalse(formset.is_valid());self.assertTrue(formset.non_form_errors())

    def test_multiples_round_down_and_do_not_increase_payment_total(self):
        order,body,_,_=self.place(qty=7,minimum=3)
        gift=order.gifts.get();self.assertEqual(gift.quantity,2);self.assertEqual(gift.snapshot['quantity'],2);self.assertEqual(gift.snapshot['price'],0);self.assertEqual(order.total,7*600000)
        self.assertEqual(self.client.post('/cart/checkout/',body).status_code,302);self.assertEqual(OrderGift.objects.count(),1)
        page=self.client.get('/cart/orders/'+str(order.pk)+'/');self.assertContains(page,'Lồng đèn');self.assertContains(page,'100.000');self.assertContains(page,'0 đ')
    def test_same_service_options_aggregate_and_multiple_services_do_not_mix(self):
        promo,choice=self.promotion(minimum=3)
        option=ServiceOption.objects.create(service=self.service,title='Child',ticket_id='eco',online_price=300000,active=True)
        self.assertEqual(self.add(qty_default='1',**{'qty_'+str(option.pk):'2'},gift_choice=str(choice.pk)).status_code,302)
        self.assertEqual(gifts.offers(__import__('apps.online.cart',fromlist=['resolved']).resolved(self.client.get('/cart/').wsgi_request))[0]['gift_quantity'],1)
        body,_=self.checkout_data();body['gift_'+str(self.service.pk)]=str(choice.pk);self.assertEqual(self.client.post('/cart/checkout/',body).status_code,302)
        self.assertEqual(OrderGift.objects.get().quantity,1)
    def test_services_have_independent_thresholds_and_gift_choices(self):
        self.promotion(minimum=3)
        other=Service.objects.create(title='Other service',slug='other-gift-service',ticket_id='eco',summary='Other',body='Other',published=True)
        OnlinePrice.objects.create(service=other,price=400000,starts_on=timezone.localdate())
        _,choice=self.promotion(other,minimum=2)
        self.add(qty_default='2')
        self.add(other,qty_default='2',gift_choice=str(choice.pk))
        body,form=self.checkout_data();self.assertNotIn('gift_'+str(self.service.pk),form.fields)
        body['gift_'+str(other.pk)]=str(choice.pk)
        self.assertEqual(self.client.post('/cart/checkout/',body).status_code,302)
        gift=OrderGift.objects.get();self.assertEqual(gift.service,other);self.assertEqual(gift.quantity,1)

    def test_choice_required_but_customer_can_decline_and_unknown_foreign_gift_rejected(self):
        _,choice=self.promotion();self.add(qty_default='3')
        body,_=self.checkout_data()
        self.assertEqual(self.client.post('/cart/checkout/',body).status_code,200);self.assertFalse(CartOrder.objects.exists())
        body['gift_'+str(self.service.pk)]='none'
        self.assertEqual(self.client.post('/cart/checkout/',body).status_code,302);self.assertFalse(OrderGift.objects.exists())

    def test_below_threshold_injection_and_cart_reduction_clear_gift(self):
        _,choice=self.promotion(minimum=3)
        self.add(qty_default='3',gift_choice=str(choice.pk));key=next(iter(self.client.session['sunny_cart_v1']))
        self.client.post('/cart/',{'qty_'+key:'2','selected':[key],'gift_'+str(self.service.pk):str(choice.pk)})
        self.assertNotIn(str(self.service.pk),self.client.session.get(gifts.KEY,{}))
        body,form=self.checkout_data();self.assertNotIn('gift_'+str(self.service.pk),form.fields)
        body['gift_'+str(self.service.pk)]=str(choice.pk);self.assertEqual(self.client.post('/cart/checkout/',body).status_code,302);self.assertFalse(OrderGift.objects.exists())
    def test_changed_campaign_invalidates_quote_and_foreign_gift_rejected(self):
        promo,choice=self.promotion();self.add(qty_default='3');body,_=self.checkout_data();body['gift_'+str(self.service.pk)]=str(choice.pk)
        choice.reference_value=120000;choice.save();self.assertEqual(self.client.post('/cart/checkout/',body).status_code,200);self.assertFalse(CartOrder.objects.exists())
        body,_=self.checkout_data();body['gift_'+str(self.service.pk)]='999999';self.assertEqual(self.client.post('/cart/checkout/',body).status_code,200);self.assertFalse(CartOrder.objects.exists())
    def test_expired_and_disabled_program_not_displayed(self):
        promo,_=self.promotion();promo.ends_on=timezone.localdate()-timedelta(days=1);promo.save()
        self.assertNotContains(self.client.get('/services/'+self.service.slug+'/'),'gift-promotion-data')
        promo.ends_on=None;promo.enabled=False;promo.save();self.assertNotContains(self.client.get('/services/'+self.service.slug+'/'),'gift-promotion-data')
    def test_direct_purchase_snapshots_and_email_include_gift_pickup(self):
        order,_,promo,choice=self.place(qty=10,minimum=3,direct=True);self.assertEqual(order.gifts.get().quantity,3)
        choice.name_en='Changed';choice.reference_value=5;choice.save();promo.pickup_en='Changed counter';promo.save()
        from .customer_email import ticket_email
        message=ticket_email(order);self.assertIn('Hoi An lantern',message.body);self.assertIn('Sunny Go counter, Hoi An',message.body);self.assertIn(order.code,message.body);self.assertIn('Quantity: 3',message.body);self.assertNotIn('Changed counter',message.body)
    def test_staff_permissions_csrf_paid_gate_and_double_redemption(self):
        order,_,_,_=self.place();gift=order.gifts.get();self.client.post('/cart/orders/'+str(order.pk)+'/');order.refresh_from_db();clerk=self.gift_clerk()
        response=self.client.post('/online/gifts/',{'code':order.code,'gift':gift.pk,'confirmed':'on'});self.assertContains(response,'Chưa thể giao quà');gift.refresh_from_db();self.assertIsNone(gift.redeemed_at)
        self.assertEqual(self.hook(order.intent,transferAmount=order.total).json()['state'],'applied')
        self.client.force_login(clerk)
        csrf=Client(enforce_csrf_checks=True);csrf.force_login(clerk);self.assertEqual(csrf.post('/online/gifts/',{'code':order.code,'gift':gift.pk,'confirmed':'on'}).status_code,403)
        for _ in range(2):self.assertEqual(self.client.post('/online/gifts/',{'code':order.code,'gift':gift.pk,'confirmed':'on'}).status_code,200)
        gift.refresh_from_db();self.assertEqual(gift.redeemed_by,clerk);self.assertIsNotNone(gift.redeemed_at);self.assertEqual(AuditLog.objects.filter(action='online.gift_redeemed:'+order.code).count(),1)
        denied=User.objects.create_user('no-gift-right',role='counter');self.client.force_login(denied);self.assertEqual(self.client.get('/online/gifts/',{'code':order.code}).status_code,403)
    def test_cancelled_order_cannot_redeem_and_unknown_gift_not_in_booking(self):
        order=self.paid();gift=order.gifts.get();self.gift_clerk();order.status='cancelled';order.save()
        self.client.post('/online/gifts/',{'code':order.code,'gift':gift.pk,'confirmed':'on'});gift.refresh_from_db();self.assertIsNone(gift.redeemed_at)
        self.client.post('/online/gifts/',{'code':order.code,'gift':gift.pk+9999,'confirmed':'on'});self.assertFalse(OrderGift.objects.filter(redeemed_at__isnull=False).exists())
