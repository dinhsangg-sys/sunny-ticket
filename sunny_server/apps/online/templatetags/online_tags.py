from django import template
register=template.Library()
@register.simple_tag(takes_context=True)
def ot(context,vi,en):return en if context.get('lang')=='en' else vi

@register.simple_tag(takes_context=True)
def money(context,value):
    try:result=format(int(value),',')
    except (TypeError,ValueError):return '—'
    return result.replace(',','.')

from ..richtext import render_body
register.filter("service_body",render_body)

from ..presentation import english_ticket_label
register.filter("english_ticket_label",english_ticket_label)


@register.filter
def gift_instruction_rows(value):
    import re
    text = re.sub(r"\s*([📍🗺☎📞])", r"\n\1", str(value or ""))
    rows = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        lower = line.lower()
        icon = '📍' if 'address' in lower or 'địa chỉ' in lower or '📍' in line else '🗺' if 'maps' in lower or 'bản đồ' in lower or '🗺' in line else '☎' if any(word in lower for word in ('hotline', 'whatsapp', 'zalo', '☎', '📞')) else '✦'
        rows.append({'icon': icon, 'text': re.sub(r'^[📍🗺☎📞]\uFE0F?\s*', '', line)})
    return rows
