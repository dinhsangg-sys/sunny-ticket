"""Service visit dates, separate from sale prices and existing payment records."""
from datetime import timedelta
from django.utils import timezone

UNAVAILABLE='Dịch vụ không hoạt động vào ngày đã chọn. Vui lòng chọn ngày khác hoặc liên hệ Sunny. / This service is unavailable on your selected date. Please choose another date or contact Sunny.'

OPTION_UNAVAILABLE='Vé không phục vụ vào ngày đã chọn. Vui lòng chọn vé hoặc ngày khác. / This ticket is unavailable on the selected date. Please choose another ticket or date.'

def ensure_available(service,day,option=None):
    if (service.available_from and day<service.available_from) or (service.available_until and day>service.available_until) or service.closures.filter(active=True,starts_on__lte=day,ends_on__gte=day).exists():raise ValueError(UNAVAILABLE)
    if option and (option.service_id!=service.pk or not option.active or day.weekday() not in option.operating_days or (option.available_from and day<option.available_from) or (option.available_until and day>option.available_until) or option.closures.filter(active=True,starts_on__lte=day,ends_on__gte=day).exists()):raise ValueError(OPTION_UNAVAILABLE)

def candidates(service,start,end,option=None):
    days={start}
    if service.available_from and start<=service.available_from<=end:days.add(service.available_from)
    for closed in service.closures.filter(active=True,starts_on__lte=end,ends_on__gte=start):
        if start<=closed.ends_on+timedelta(days=1)<=end:days.add(closed.ends_on+timedelta(days=1))
    if option:
        if option.available_from and start<=option.available_from<=end:days.add(option.available_from)
        for closed in option.closures.filter(active=True,starts_on__lte=end,ends_on__gte=start):
            if start<=closed.ends_on+timedelta(days=1)<=end:days.add(closed.ends_on+timedelta(days=1))
    return days

def public_calendar(service):
    today=timezone.localdate();first=max(today,service.available_from or today);last=min(today+timedelta(days=365),service.available_until or today+timedelta(days=365))
    closed=list(service.closures.filter(active=True,starts_on__lte=last,ends_on__gte=first))
    options=[]
    if service.ticket_id and not service.ticket_groups.exists():options.append({'min':None,'max':None,'closed':[]})
    for option in service.options.filter(active=True).prefetch_related('closures'):
        options.append({'weekdays':option.operating_days,'min':option.available_from.isoformat() if option.available_from else None,'max':option.available_until.isoformat() if option.available_until else None,'closed':[[c.starts_on.isoformat(),c.ends_on.isoformat()] for c in option.closures.all() if c.active]})
    def ticket_open(option,day):
        value=day.isoformat()
        return day.weekday() in option.get('weekdays',range(7)) and (not option['min'] or value>=option['min']) and (not option['max'] or value<=option['max']) and not any(a<=value<=b for a,b in option['closed'])
    day=first
    while day<=last:
        block=next((c for c in closed if c.starts_on<=day<=c.ends_on),None)
        if block:day=block.ends_on+timedelta(days=1)
        elif any(ticket_open(option,day) for option in options):break
        else:day+=timedelta(days=1)
    return {'min':first.isoformat(),'max':last.isoformat(),'selected':day.isoformat() if day<=last else '', 'closed':[[c.starts_on.isoformat(),c.ends_on.isoformat()] for c in closed],'options':options}

def order_issues(order):
    if order.status=='cancelled':return []
    issues=[]
    for line in order.lines.select_related('service','option'):
        try:ensure_available(line.service,line.visit_date,line.option)
        except ValueError:issues.append({'service':line.service.title,'ticket':line.option.display_title if line.option else 'Vé mặc định','date':line.visit_date})
    return issues

def ensure_order_available(order):
    if order_issues(order):raise ValueError('Dịch vụ hoặc loại vé trong đơn không phục vụ vào ngày đã chọn. Vui lòng liên hệ Sunny. / A service or ticket in this booking is unavailable on the selected date. Please contact Sunny.')

def blocked(service,day,option=None):
    try:ensure_available(service,day,option)
    except ValueError:return True
    return False
