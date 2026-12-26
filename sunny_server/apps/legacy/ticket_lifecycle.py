"""Keep identifiers and historical ticket references intact across both APIs."""
REFERENCES = ('bookings','agentPrices','costPrices','priceListItems')

def reference_rows(data,collection):
    for parent in data.get(collection,[]):
        yield parent
        yield from parent.get('counterLines',[])


def ticket_used(data,ticket):
    if ticket.get('hasActivity'): return True
    for collection in REFERENCES:
        for row in reference_rows(data,collection):
            explicit=[row.get(k) for k in ('ticketId','ticketCode') if row.get(k)]
            if explicit:
                if ticket['id'] in explicit: return True
            elif row.get('ticketType') and row['ticketType'] in (ticket['id'],ticket.get('name')):
                return True
    return False

def activity_index(data):
    explicit=set();legacy=set()
    for collection in REFERENCES:
        for row in reference_rows(data,collection):
            values=[row.get(k) for k in ('ticketId','ticketCode') if row.get(k)]
            if values:
                explicit.update(value for value in values if isinstance(value,(str,int,float)))
            elif isinstance(row.get('ticketType'),(str,int,float)):
                legacy.add(row['ticketType'])
    return explicit,legacy


def indexed_used(ticket,index):
    explicit,legacy=index
    return bool(ticket.get('hasActivity') or ticket['id'] in explicit or ticket['id'] in legacy or ticket.get('name') in legacy)


def enforce_ticket_lifecycle(before,after):
    old={t['id']:t for t in before.get('ticketTypes',[])}
    new={t['id']:t for t in after.get('ticketTypes',[])}
    before_index=activity_index(before);after_index=activity_index(after)
    for key,ticket in old.items():
        if key not in new and (indexed_used(ticket,before_index) or indexed_used(ticket,after_index)):
            raise ValueError('Loại vé '+str(ticket.get('name',key))+' đã phát sinh dữ liệu; chỉ được dừng sử dụng, không được xóa.')
    for key,ticket in new.items():
        ticket['hasActivity']=bool(indexed_used(ticket,after_index) or key in old and indexed_used(old[key],before_index))
