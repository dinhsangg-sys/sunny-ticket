"""Prevent changing a counter booking while its ticket email is being transmitted."""
from .models import CounterTicketBatch


def guard_sending_bookings(before,after):
    old={row.get('id'):row for row in before.get('bookings',[]) if row.get('source')=='counter'}
    new={row.get('id'):row for row in after.get('bookings',[])}
    changed=[key for key,row in old.items() if new.get(key)!=row]
    if changed and CounterTicketBatch.objects.filter(booking_id__in=changed,email_state='sending').exists():
        raise ValueError('Email vé đang được gửi. Chờ kết quả gửi trước khi sửa, hủy hoặc điều chỉnh thanh toán booking.')
