"""Service visit dates, separate from sale prices and existing payment records."""
from datetime import timedelta
from django.utils import timezone

UNAVAILABLE='Dịch vụ không hoạt động vào ngày đã chọn. Vui lòng chọn ngày khác hoặc liên hệ Sunny. / This service is unavailable on your selected date. Please choose another date or contact Sunny.'

def ensure_available(service,day):
    if (service.available_from and day<service.available_from) or (service.available_until and day>service.available_until) or service.closures.filter(active=True,starts_on__lte=day,ends_on__gte=day).exists():raise ValueError(UNAVAILABLE)

def candidates(service,start,end):
    days={start}
    if service.available_from and start<=service.available_from<=end:days.add(service.available_from)
    for closed in service.closures.filter(active=True,starts_on__lte=end,ends_on__gte=start):
        if start<=closed.ends_on+timedelta(days=1)<=end:days.add(closed.ends_on+timedelta(days=1))
    return days

def public_calendar(service):
    today=timezone.localdate();first=max(today,service.available_from or today);last=min(today+timedelta(days=365),service.available_until or today+timedelta(days=365))
    closed=list(service.closures.filter(active=True,starts_on__lte=last,ends_on__gte=first))
    day=first
    while day<=last:
        block=next((c for c in closed if c.starts_on<=day<=c.ends_on),None)
        if not block:break
        day=block.ends_on+timedelta(days=1)
    return {'min':first.isoformat(),'max':last.isoformat(),'selected':day.isoformat() if day<=last else '', 'closed':[[c.starts_on.isoformat(),c.ends_on.isoformat()] for c in closed]}

def order_issues(order):
    if order.status=='cancelled':return []
    issues=[]
    for line in order.lines.select_related('service'):
        try:ensure_available(line.service,line.visit_date)
        except ValueError:issues.append({'service':line.service.title,'date':line.visit_date})
    return issues

def ensure_order_available(order):
    if order_issues(order):raise ValueError(UNAVAILABLE)

def blocked(service,day):
    try:ensure_available(service,day)
    except ValueError:return True
    return False
