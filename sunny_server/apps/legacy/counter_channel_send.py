"""Staff attestations of manual app delivery, never platform delivery receipts."""
import json
import uuid
from django.contrib.auth.decorators import login_required
from django.db import transaction,IntegrityError,OperationalError
from django.http import JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods
from apps.audit.models import AuditLog
from .models import CounterTicketChannelSend
from .counter import payment_pending
from .counter_tickets import allowed_batch,output_bytes
from .counter_email_template import render_email,checked_message

CHANNELS={'whatsapp':'WhatsApp','zalo':'Zalo','line':'LINE'}

def history(batch):
    return [{'channel':row.channel,'label':CHANNELS[row.channel],'recipient':row.recipient,'by':row.confirmed_by.get_username(),'at':row.confirmed_at.isoformat()} for row in batch.channel_sends.select_related('confirmed_by').all()[:50]]

@login_required
@never_cache
@require_http_methods(['GET','POST'])
def channel_send(request,batch_id):
    batch,booking=allowed_batch(request,batch_id,request.method=='POST')
    if payment_pending(booking) or batch.superseded_at or batch.booking_version!=booking.get('counterVersion',1):return JsonResponse({'error':'Chỉ gửi bộ vé hiện hành của booking đã xác nhận thanh toán.'},status=409)
    output_bytes(batch)  # Verify the same private PDF used by the download endpoint.
    if request.method=='GET':
        return JsonResponse({'message':render_email(booking,data={})['body'],'outputHash':batch.output_hash,'pdfUrl':f'/api/counter/ticket-batches/{batch.pk}/pdf/?download=1','history':history(batch)})
    try:
        body=json.loads(request.body)
        if not isinstance(body,dict) or set(body)!={'requestId','channel','recipient','message','outputHash','confirmed'}:raise ValueError('Dữ liệu xác nhận không hợp lệ.')
        request_id=uuid.UUID(str(body['requestId']));channel=body['channel'];recipient=body['recipient']
        if channel not in CHANNELS or body['confirmed'] is not True:raise ValueError('Chọn kênh và xác nhận đã gửi vé thực tế.')
        if not isinstance(recipient,str) or not 2<=len(recipient.strip())<=200 or any(ord(c)<32 for c in recipient):raise ValueError('Nhập tên/tài khoản hoặc số điện thoại khách đã nhận vé (2–200 ký tự).')
        message=checked_message('Ticket delivery',body['message'])['body'];recipient=recipient.strip()
        if body['outputHash']!=batch.output_hash:raise ValueError('Bộ vé đã thay đổi. Tải lại trước khi xác nhận.')
        with transaction.atomic():
            record,created=CounterTicketChannelSend.objects.get_or_create(request_id=request_id,defaults={'batch':batch,'channel':channel,'recipient':recipient,'message':message,'output_hash':batch.output_hash,'confirmed_by':request.user})
            if record.batch_id!=batch.pk or record.confirmed_by_id!=request.user.pk or record.channel!=channel or record.recipient!=recipient or record.message!=message:raise ValueError('Mã thao tác đã dùng cho nội dung khác. Tải lại để kiểm tra.')
            if created:AuditLog.objects.create(user=request.user,action='counter.tickets.manual_'+channel+':'+str(batch.pk))
        return JsonResponse({'status':'staff_confirmed','alreadyConfirmed':not created,'history':history(batch)})
    except (ValueError,TypeError,KeyError) as exc:return JsonResponse({'error':str(exc) or 'Dữ liệu chưa hợp lệ.'},status=400)
    except (IntegrityError,OperationalError):return JsonResponse({'error':'Có thao tác đồng thời. Giữ nguyên yêu cầu và thử lại để kiểm tra.'},status=409)
