"""Service-specific complimentary gifts; order snapshots survive later campaign edits."""
from collections import defaultdict
import json
from django import forms
from django.db import transaction
from django.db.models import Q,F
from django.utils import timezone
from .models import GiftPromotion,OrderGift

KEY='sunny_cart_gifts_v1'
DIRECT_KEY='sunny_direct_gifts_v1'


def offers(rows,lock=False):
    quantities=defaultdict(int)
    for row in rows:
        if row.get('service') and not row.get('error') and row.get('selected',True):quantities[row['service'].pk]+=row['qty']
    today=timezone.localdate()
    query=GiftPromotion.objects.filter(service_id__in=quantities,enabled=True,minimum_tickets__gte=1,minimum_tickets__lte=100).filter(Q(starts_on__isnull=True)|Q(starts_on__lte=today)).filter(Q(ends_on__isnull=True)|Q(ends_on__gte=today)).select_related('service').prefetch_related('choices')
    if lock:query=query.select_for_update()
    result=[]
    for promo in query.order_by('service_id'):
        choices=[c for c in promo.choices.all() if c.active and c.reference_value>0]
        if not choices:continue
        result.append({'promotion':promo,'service':promo.service,'qty':quantities[promo.service_id],'eligible':quantities[promo.service_id]>=promo.minimum_tickets,'gift_quantity':quantities[promo.service_id]//promo.minimum_tickets,'choices':choices,'field':'gift_'+str(promo.service_id)})
    return result


def signature(rows):
    return [{'id':o['promotion'].pk,'service':o['service'].pk,'minimum':o['promotion'].minimum_tickets,'pickup':o['promotion'].pickup,'pickup_en':o['promotion'].pickup_en,'choices':[(c.pk,c.name,c.name_en,c.reference_value) for c in o['choices']]} for o in offers(rows)]


def remember(request,offer_rows,posted,direct=False):
    selected=dict(request.session.get(DIRECT_KEY if direct else KEY,{}));valid=set()
    for offer in offer_rows:
        key=str(offer['service'].pk);valid.add(key)
        if not offer['eligible']:selected.pop(key,None);continue
        value=posted.get(offer['field'],selected.get(key,''))
        if value and value!='none' and value not in {str(c.pk) for c in offer['choices']}:raise ValueError('Quà tặng đã thay đổi. Vui lòng chọn lại. / Gift options have changed. Please choose again.')
        if value:selected[key]=value
        else:selected.pop(key,None)
    selected={k:v for k,v in selected.items() if k in valid}
    request.session[DIRECT_KEY if direct else KEY]=selected


def checkout_fields(form,offer_rows,request,direct=False):
    english=form.lang=='en';selected=request.session.get(DIRECT_KEY if direct else KEY,{})
    for offer in offer_rows:
        if not offer['eligible']:continue
        service=offer['service'];title=(service.title_en or service.title) if english else service.title
        choices=[('', 'Choose your complimentary gift' if english else 'Chọn quà tặng'),('none','No gift, thank you' if english else 'Không nhận quà')]+[(str(c.pk),(c.name_en or c.name) if english else c.name) for c in offer['choices']]
        form.fields[offer['field']]=forms.ChoiceField(label=('🎁 Gift for ' if english else '🎁 Quà tặng cho ')+title,choices=choices,initial=selected.get(str(service.pk),''),help_text='Collect at the Sunny Go counter with your booking reference after payment.' if english else 'Nhận tại quầy Sunny Go bằng mã booking sau khi thanh toán.')


def award(order,offer_rows,values):
    valid={o['field'] for o in offer_rows if o['eligible']}
    if any(k.startswith('gift_') and v and v!='none' and k not in valid for k,v in values.items()):raise ValueError('Chương trình quà tặng vừa thay đổi. Mở lại trang để chọn quà. / Gift promotion changed. Please reload.')
    for offer in offer_rows:
        if not offer['eligible']:continue
        value=values.get(offer['field'])
        if not value or value=='none':continue
        choice=next((c for c in offer['choices'] if str(c.pk)==value),None)
        if choice is None:raise ValueError('Quà tặng đã thay đổi. Chọn lại trước khi đặt. / Gift selection has changed.')
        promo=offer['promotion'];service=offer['service']
        OrderGift.objects.create(order=order,service=service,choice=choice,quantity=offer['gift_quantity'],snapshot={'name':choice.name,'name_en':choice.name_en,'value':choice.reference_value,'service':service.title,'service_en':service.title_en,'pickup':promo.pickup,'pickup_en':promo.pickup_en,'quantity':offer['gift_quantity'],'minimum_tickets':promo.minimum_tickets,'price':0})


def public_offer(service):
    rows=offers([{'service':service,'qty':0}])
    if not rows:return None
    offer=rows[0];promo=offer['promotion']
    return {'minimum':promo.minimum_tickets,'pickup':promo.pickup,'pickup_en':promo.pickup_en,'field':offer['field'],'choices':[{'id':str(c.pk),'name':c.name,'name_en':c.name_en,'value':c.reference_value,'image':('/online/gift-images/'+str(c.pk)+'/') if c.image else ''} for c in offer['choices']]}


def order_gifts(order):return list(order.gifts.select_related('redeemed_by').all())


def can_redeem(user):return user.is_authenticated and user.is_active and (user.is_superuser or user.has_perm('online.redeem_gifts'))


def redeem(order_id,gift_id,user):
    if not can_redeem(user):raise PermissionError('Không có quyền giao quà.')
    from .models import CartOrder
    from .cart import state
    from apps.audit.models import AuditLog
    with transaction.atomic():
        # A write lock also serializes redemption on SQLite.
        CartOrder.objects.filter(pk=order_id).update(total=F('total'))
        order=CartOrder.objects.select_for_update().get(pk=order_id)
        gift=OrderGift.objects.select_for_update().get(pk=gift_id,order=order)
        if gift.redeemed_at:return gift,False
        if order.status!='paid' or state(order) not in ('paid','sent','delivered'):raise ValueError('Booking chưa thanh toán, đã hủy hoặc đang cần đối soát. Chưa thể giao quà.')
        gift.redeemed_at=timezone.now();gift.redeemed_by=user;gift.save(update_fields=['redeemed_at','redeemed_by'])
        AuditLog.objects.create(user=user,action='online.gift_redeemed:'+order.code,details=json.dumps({'gift':gift.pk,'service':gift.service_id,'quantity':gift.quantity}),target='/online/gifts/?code='+order.code)
        return gift,True
