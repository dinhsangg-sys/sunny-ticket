"""Prevent changing a counter booking while its ticket email is being transmitted."""
from .models import CounterTicketBatch


def guard_sending_bookings(before,after):
    old={row.get('id'):row for row in before.get('bookings',[]) if row.get('source')=='counter'}
    new={row.get('id'):row for row in after.get('bookings',[])}
    changed=[key for key,row in old.items() if new.get(key)!=row]
    if changed and CounterTicketBatch.objects.filter(booking_id__in=changed,email_state='sending').exists():
        raise ValueError('Email vé đang được gửi. Chờ kết quả gửi trước khi sửa, hủy hoặc điều chỉnh thanh toán booking.')


def guard_counter_lines(before,after):
    old={r.get('id'):r for r in before.get('bookings',[]) if r.get('counterLines')}
    keys=('ticketId','ticketType','product','qty','sellPrice','buyPrice','costPriceId','supplierId','supplierName')
    def project(items):
        if not isinstance(items,list) or any(not isinstance(item,dict) for item in items):raise ValueError('Các dòng vé không hợp lệ.')
        return [{key:item.get(key) for key in keys} for item in items]
    for row in after.get('bookings',[]):
        if not isinstance(row,dict):raise ValueError('Booking không hợp lệ.')
        if row.get('id') not in old:continue
        if project(old[row['id']]['counterLines'])!=project(row.get('counterLines',[])):raise ValueError('Các dòng vé đã chốt của booking không được sửa bằng biểu mẫu một loại vé. Hủy và tạo lại nếu cần thay đổi.')
