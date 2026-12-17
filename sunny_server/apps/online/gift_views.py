import re,uuid
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden,FileResponse,Http404
from django.shortcuts import render,get_object_or_404
from django.views.decorators.http import require_http_methods,require_GET
from django.views.decorators.cache import never_cache
from django.db import OperationalError
from apps.accounts.security import reserve
from .models import CartOrder,GiftChoice,OrderGift
from .gifts import can_redeem,redeem


@require_GET
def image(request,key):
    choice=get_object_or_404(GiftChoice,pk=key)
    if not choice.image:raise Http404()
    response=FileResponse(choice.image.open('rb'));response['X-Content-Type-Options']='nosniff';return response


@login_required
@never_cache
@require_http_methods(['GET','POST'])
def counter(request):
    if not can_redeem(request.user):return HttpResponseForbidden('Cần quyền online.redeem_gifts để tra cứu và giao quà.')
    code=(request.POST.get('code','') if request.method=='POST' else request.GET.get('code','')).strip().upper()[:32]
    order=None;error='';success='';rows=[]
    if code:
        if reserve('gift-lookup',str(request.user.pk),120,60):error='Bạn tra cứu quá nhanh. Vui lòng thử lại sau.'
        elif not re.fullmatch(r'SC-[0-9A-F]{12}',code):error='Nhập mã booking SC- gồm 12 ký tự sau dấu gạch ngang.'
        else:
            prefix=code[3:].lower()
            matches=list(CartOrder.objects.filter(pk__gte=uuid.UUID(hex=prefix+'0'*20),pk__lte=uuid.UUID(hex=prefix+'f'*20))[:2])
            if len(matches)!=1:error='Không tìm thấy booking duy nhất với mã này.'
            else:
                order=matches[0]
                if request.method=='POST':
                    try:
                        if request.POST.get('confirmed')!='on':raise ValueError('Xác nhận đã kiểm tra mã booking và đã giao đúng quà.')
                        gift_id=int(request.POST.get('gift',''))
                        if not OrderGift.objects.filter(pk=gift_id,order=order).exists():raise ValueError('Quà không thuộc booking này.')
                        gift,changed=redeem(order.pk,gift_id,request.user)
                        success='Đã ghi nhận giao quà.' if changed else 'Quà này đã được giao trước đó; không giao lại.'
                    except (ValueError,OrderGift.DoesNotExist) as exc:error=str(exc)
                    except OperationalError:error='Có nhân viên khác đang xử lý. Tải lại để kiểm tra trước khi giao.'
                rows=list(order.gifts.select_related('redeemed_by').all())
    from .cart import state
    allowed=bool(order and order.status=='paid' and state(order) in ('paid','sent','delivered'))
    return render(request,'online/gifts/counter.html',{'code':code,'order':order,'gifts':rows,'error':error,'success':success,'gift_allowed':allowed})
