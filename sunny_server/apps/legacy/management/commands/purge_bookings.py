"""Explicit maintenance-only purge of ticket bookings, preserving customer contacts."""
import copy
from contextlib import closing
import json
import os
from pathlib import Path
import re
import sqlite3
import uuid
from django.conf import settings
from django.contrib.sessions.models import Session
from django.core.management.base import BaseCommand,CommandError
from django.db import connection,transaction
from django.db.models import F,Q
from django.utils import timezone
from apps.audit.models import AuditLog
from apps.legacy.models import Workspace,CounterTicketBatch,CounterIssuedQR,CounterTicketChannelSend,BookingCancellation,SePayIntent
from apps.online.models import CartOrder,OnlineOrder,OrderTicket,OrderGift

CONFIRM='DELETE-ALL-BOOKINGS'


def contacts(workspaces):
    found={}
    def add(name='',email='',phone=''):
        row={k:str(v or '').strip()[:400] for k,v in [('name',name),('email',email),('phone',phone)]}
        if not any(row.values()):return
        key=tuple(row[k].casefold() for k in ('name','email','phone'))
        found.setdefault(key,row)
    for workspace in workspaces:
        for row in workspace.data.get('bookingCustomerContacts',[]):
            if isinstance(row,dict):add(row.get('name'),row.get('email'),row.get('phone'))
        for row in workspace.data.get('bookings',[]):
            name=row.get('customerName','')
            if row.get('source')=='counter' and name==row.get('agent'):name=''
            add(name,row.get('customerEmail') or row.get('email'),row.get('customerPhone') or row.get('phone'))
    for row in BookingCancellation.objects.values_list('snapshot',flat=True):
        name=row.get('customerName','')
        if row.get('source')=='counter' and name==row.get('agent'):name=''
        add(name,row.get('customerEmail') or row.get('email'),row.get('customerPhone') or row.get('phone'))
    for model in (CartOrder,OnlineOrder):
        for row in model.objects.values('customer_name','email','phone').iterator():add(row['customer_name'],row['email'],row['phone'])
    return list(found.values())


class Command(BaseCommand):
    help='Xóa booking vé tại quầy/online, giữ khách hàng và cấu hình. Mặc định chỉ xem trước; bắt buộc sao lưu khi thực hiện.'
    def add_arguments(self,parser):
        parser.add_argument('--execute',action='store_true')
        parser.add_argument('--confirm',default='')
        parser.add_argument('--maintenance',action='store_true',help='Xác nhận đã dừng sunny-web và các tiến trình ghi/gửi email booking.')
        parser.add_argument('--backup-dir',default='',help='Thư mục riêng tư lưu bản sao database và danh sách liên hệ; không được nằm trong media/static.')
    def handle(self,*args,**options):
        workspaces=list(Workspace.objects.all())
        counts={'legacy_bookings':sum(len(w.data.get('bookings',[])) for w in workspaces),'online_orders':OnlineOrder.objects.count(),'cart_orders':CartOrder.objects.count(),'cancelled':BookingCancellation.objects.count(),'counter_batches':CounterTicketBatch.objects.count(),'online_tickets':OrderTicket.objects.count(),'gift_awards':OrderGift.objects.count()}
        self.stdout.write('Database: '+str(connection.settings_dict['NAME']))
        self.stdout.write('Booking sẽ xóa: '+json.dumps(counts,ensure_ascii=False))
        self.stdout.write('Giữ khách hàng/đối tác, tài khoản/quyền, cấu hình, bảng giá, dịch vụ, bài viết, hỗ trợ và đơn lưu niệm. Giữ log kiểm toán/SePay; vô hiệu QR booking cũ.')
        if not options['execute']:
            self.stdout.write('CHỈ XEM TRƯỚC. Không thay đổi dữ liệu. Thực hiện cần --execute --maintenance --confirm '+CONFIRM)
            return
        if options['confirm']!=CONFIRM or not options['maintenance']:raise CommandError('Cần dừng dịch vụ và cung cấp --maintenance --confirm '+CONFIRM)
        if connection.vendor!='sqlite':raise CommandError('Lệnh sao lưu này chỉ hỗ trợ SQLite của máy chủ hiện tại. Không thực hiện xóa.')
        if connection.in_atomic_block:raise CommandError('Chạy lệnh độc lập ngoài transaction để sao lưu SQLite an toàn.')
        if CounterTicketBatch.objects.filter(email_state='sending').exists() or CartOrder.objects.filter(Q(email_state='sending')|Q(payment_confirmation_state='sending')|Q(cash_confirmation_state='sending')).exists():raise CommandError('Có email booking đang gửi. Đối soát xong trước khi xóa.')
        root=Path(options['backup_dir'] or Path(settings.BASE_DIR)/'private_backups').resolve()
        for value in (getattr(settings,'MEDIA_ROOT',''),getattr(settings,'STATIC_ROOT',''),Path(settings.BASE_DIR)/'static'):
            if value:
                public=Path(value).resolve()
                if root==public or public in root.parents:raise CommandError('Thư mục sao lưu không được nằm trong media/static công khai.')
        root.mkdir(parents=True,exist_ok=True,mode=0o700)
        folder=root/('purge-bookings-'+timezone.now().strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:8]);folder.mkdir(mode=0o700)
        try:
            backup=folder/'database.sqlite3'
            connection.ensure_connection()
            with closing(sqlite3.connect(str(backup))) as destination:connection.connection.backup(destination)
            os.chmod(backup,0o600)
            customers=contacts(workspaces)
            customer_file=folder/'customers.json';customer_file.write_text(json.dumps(customers,ensure_ascii=False,indent=2),encoding='utf-8');os.chmod(customer_file,0o600)
        except Exception as error:raise CommandError('Sao lưu không thành công; CHƯA XÓA database. '+type(error).__name__) from error
        self.stdout.write('Đã sao lưu: '+str(folder))
        with transaction.atomic():
            Workspace.objects.all().update(updated_at=timezone.now())
            workspaces=list(Workspace.objects.select_for_update())
            ids={str(row.get('id','')) for w in workspaces for row in w.data.get('bookings',[])}
            ids.update(str(row.booking_id) for row in BookingCancellation.objects.all())
            ids.update(str(key) for key in CounterTicketBatch.objects.values_list('booking_id',flat=True))
            intents=SePayIntent.objects.filter(Q(booking_id__in=ids)|Q(booking_id__startswith='COUNTER-')|Q(booking_id__startswith='ONLINE-')|Q(booking_id__startswith='CART-')).exclude(booking_id__startswith='SOUVENIR-')
            # Keep provider transaction identities to prevent delayed/repeated webhooks becoming new receipts.
            intents.update(state='cancelled',booking_id='PURGED-BOOKING',booking_code='',booking_fingerprint='')
            CounterIssuedQR.objects.all().delete();CounterTicketChannelSend.objects.all().delete();CounterTicketBatch.objects.all().delete()
            OrderTicket.objects.all().delete();OrderGift.objects.all().delete();OnlineOrder.objects.all().delete();CartOrder.objects.all().delete();BookingCancellation.objects.all().delete()
            if not workspaces:workspaces=[Workspace.objects.create(pk=1)]
            for index,workspace in enumerate(workspaces):
                data=copy.deepcopy(workspace.data);highwater=dict(data.get('bookingNumberHighWater',{}))
                for row in data.get('bookings',[])+data.get('cancelledBookingCodes',[]):
                    match=re.fullmatch(r'ST-(\d{8})-(\d+)',str(row.get('bookingCode','')))
                    if match:highwater[match[1]]=max(int(highwater.get(match[1],0)),int(match[2]))
                data['bookingNumberHighWater']=highwater
                data['bookings']=[];data['cancelledBookingCodes']=[]
                for key in ('receiptBatches','supplierPaymentBatches'):
                    if key in data:data[key]=[]
                data['cashTransactions']=[r for r in data.get('cashTransactions',[]) if not str(r.get('id','')).startswith('CANCEL-FEE-') and str(r.get('bookingId','')) not in ids]
                if index==0:data['bookingCustomerContacts']=customers
                Workspace.objects.filter(pk=workspace.pk).update(data=data,revision=F('revision')+1,updated_at=timezone.now())
            Session.objects.all().delete()
            AuditLog.objects.create(action='maintenance.purge_bookings',details=json.dumps({'counts':counts,'preservedContacts':len(customers),'backup':str(folder)},ensure_ascii=False))
        self.stdout.write(self.style.SUCCESS('Đã xóa booking; giữ '+str(len(customers))+' liên hệ. Đăng nhập lại sau khi mở sunny-web.'))
        self.stdout.write('Tệp vé riêng tư và log lịch sử được giữ để phục hồi/đối soát; không có thao tác hủy vé hoặc hoàn tiền tại nhà cung cấp.')
