"""Pending work counts are independent of notification read/clear state."""
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import JsonResponse,HttpResponseForbidden
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET
from .models import SupportRequest,CartOrder,OnlineOrder

def online_pending():
    count=CartOrder.objects.filter(Q(status='paid')|Q(status='pending',payment_method='cash',cash_requested_at__isnull=False)).exclude(email_state__in=['sent','external']).count()
    # Old single-service orders have ticket delivery state in CounterTicketBatch.
    legacy=list(OnlineOrder.objects.filter(status='paid',cart__isnull=True).values('booking_id','email'))
    if not legacy:return count
    from apps.legacy.models import Workspace,CounterTicketBatch,BookingCancellation
    data=Workspace.objects.filter(pk=1).values_list('data',flat=True).first() or {}
    bookings={row.get('id'):row for row in data.get('bookings',[])}
    ids=[row['booking_id'] for row in legacy]
    cancelled=set(BookingCancellation.objects.filter(booking_id__in=ids).values_list('booking_id',flat=True))
    sent={(key,email.lower(),version) for key,email,version in CounterTicketBatch.objects.filter(booking_id__in=ids,email_state='sent',superseded_at__isnull=True).values_list('booking_id','customer_email','booking_version')}
    for row in legacy:
        booking=bookings.get(row['booking_id'])
        if not booking or row['booking_id'] in cancelled or (row['booking_id'],row['email'].lower(),booking.get('counterVersion',1)) not in sent:count+=1
    return count

def counts(user):
    if not user.is_authenticated or not user.is_active:return {}
    from .support import permitted
    from .views import can_process
    result={}
    if permitted(user):result['support']=SupportRequest.objects.filter(status='open').count()
    if can_process(user):result['online']=online_pending()
    return result

def context(request):return {'sunny_work_counts':counts(request.user)}

@login_required
@never_cache
@require_GET
def api(request):
    result=counts(request.user)
    if not result:return HttpResponseForbidden('Không có quyền xem số yêu cầu chờ xử lý.')
    return JsonResponse(result)
