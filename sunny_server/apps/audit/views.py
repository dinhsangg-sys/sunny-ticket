from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from django.db import transaction
from django.db.models import Max
from django.views.decorators.cache import never_cache
from .models import AuditLog,NotificationRead

def permitted(user):
    from apps.legacy.access import full_access
    return user.is_authenticated and user.is_active and (user.is_superuser or (user.role=='admin' and full_access(user)))

def context(request):return {'show_admin_notifications':permitted(request.user)}

LABELS={'counter.sale_create':'Nhân viên bán nhiều loại vé cùng dịch vụ','online.gift_redeemed':'Nhân viên giao quà tặng','counter.booking_checkout':'Nhân viên tạo booking và ghi nhận thanh toán','support.new':'Yêu cầu hỗ trợ mới','support.customer_reply':'Khách phản hồi yêu cầu hỗ trợ','support.reply':'Quản lý trả lời hỗ trợ','support.status':'Cập nhật yêu cầu hỗ trợ','workspace.save':'Cập nhật dữ liệu quản trị','admin.change':'Thao tác quản trị','counter.booking_create':'Nhân viên tạo booking','counter.booking_change':'Nhân viên sửa booking','counter.payment_confirm':'Xác nhận thu tiền','counter.payment_reopen':'Sửa xác nhận thanh toán','booking.cancel_paid':'Hủy booking có thanh toán','online.new':'Đơn online mới','online.paid':'Đơn online đã thanh toán','online.cancelled':'Đơn online đã hủy','online.cash_request':'Yêu cầu giao vé và thu tiền mặt'}
def activity_title(action):
    prefix=action.split(':',1)[0]
    extra={'counter.tickets_issue':'Nhân viên xuất vé','counter.email_template_change':'Sửa mẫu email gửi vé','counter.sepay_intent_create':'Tạo QR thanh toán tại quầy','counter.sepay_intent_cancel':'Hủy QR thanh toán','counter.sepay_payment':'Thu tiền qua SePay','online.cart_paid':'Ghi nhận thanh toán đơn online','online.cash_collected':'Ghi nhận thu tiền mặt đơn online','online.cash.delivered_collected':'Đã giao vé và thu tiền mặt','online.cart.remove_ticket':'Bỏ tệp vé khỏi đơn','online.cart.send':'Gửi vé cho khách','operation.create':'Thêm dữ liệu hệ thống','operation.change':'Sửa dữ liệu hệ thống','operation.delete':'Xóa dữ liệu hệ thống'}
    return LABELS.get(prefix,extra.get(prefix,'Hoạt động: '+action))

@login_required
@never_cache
@require_http_methods(['GET','POST'])
def feed(request):
    if not permitted(request.user):return JsonResponse({'error':'Không được phép.'},status=403)
    if request.method=='POST':
        if request.POST.get('action')=='clear_all':
            try:through=int(request.POST.get('through',''))
            except (TypeError,ValueError):return JsonResponse({'error':'Mốc thông báo không hợp lệ.'},status=400)
            if through<0:return JsonResponse({'error':'Mốc thông báo không hợp lệ.'},status=400)
            with transaction.atomic():
                ids=AuditLog.objects.filter(pk__lte=through).values_list('pk',flat=True)
                NotificationRead.objects.bulk_create([NotificationRead(user=request.user,activity_id=key,cleared=True) for key in ids],ignore_conflicts=True,batch_size=500)
                NotificationRead.objects.filter(user=request.user,activity_id__lte=through).update(cleared=True)
            return JsonResponse({'ok':True})
        try:key=int(request.POST.get('id',''))
        except (TypeError,ValueError):return JsonResponse({'error':'Thông báo không hợp lệ.'},status=400)
        activity=AuditLog.objects.filter(pk=key).first()
        if not activity:return JsonResponse({'error':'Không tìm thấy.'},status=404)
        NotificationRead.objects.get_or_create(user=request.user,activity=activity)
        return JsonResponse({'ok':True})
    from apps.online.models import CartOrder
    active=CartOrder.objects.filter(status__in=['pending','paid']).exclude(email_state__in=['sent','external'])
    targets=['/online/staff/cart/'+str(key)+'/' for key in active.values_list('pk',flat=True)]
    # Keep one notification per outstanding order, chosen before dismissals so old
    # events cannot reappear when its latest notification is cleared.
    latest=AuditLog.objects.filter(target__in=targets).values('target').annotate(last=Max('pk')).values('last')
    hidden=NotificationRead.objects.filter(user=request.user,cleared=True).values('activity_id')
    read=NotificationRead.objects.filter(user=request.user).values('activity_id')
    base=AuditLog.objects.exclude(pk__in=hidden)
    groups={'online':base.filter(pk__in=latest),'other':base.exclude(target__in=targets)}
    counts={key:qs.exclude(pk__in=read).count() for key,qs in groups.items()}
    category=request.GET.get('category','online')
    if category not in groups:return JsonResponse({'error':'Nhóm thông báo không hợp lệ.'},status=400)
    try:before=int(request.GET.get('before','0'))
    except ValueError:before=0
    queryset=groups[category].select_related('user').order_by('-pk')
    if before:queryset=queryset.filter(pk__lt=before)
    rows=list(queryset[:30]);seen=set(NotificationRead.objects.filter(user=request.user,activity_id__in=[x.pk for x in rows]).values_list('activity_id',flat=True))
    return JsonResponse({'unread':sum(counts.values()),'counts':counts,'through':AuditLog.objects.aggregate(last=Max('pk'))['last'] or 0,'category':category,'next':rows[-1].pk if len(rows)==30 else None,'items':[{'id':x.pk,'title':activity_title(x.action),'details':x.details,'actor':x.user.username if x.user else 'Hệ thống','time':timezone.localtime(x.created_at).strftime('%d/%m/%Y %H:%M'),'url':x.target if x.target.startswith('/') and not x.target.startswith('//') else '/management/','read':x.pk in seen} for x in rows]})
