"""Exact totals for a single counter booking containing multiple ticket categories."""
from decimal import Decimal,ROUND_DOWN
from .pricing import amount


def totals(row):
    lines=row.get('counterLines')
    if not isinstance(lines,list) or not 2<=len(lines)<=20:raise ValueError('Booking cần từ 2 đến 20 dòng vé.')
    seen=set();qty=0;gross=Decimal(0);buy=Decimal(0);base=Decimal(0)
    for line in lines:
        if not isinstance(line,dict):raise ValueError('Mỗi dòng vé phải là một đối tượng hợp lệ.')
        key=line.get('ticketId')
        if not isinstance(key,str) or key in seen:raise ValueError('Loại vé bị trùng hoặc không hợp lệ.')
        seen.add(key);q=amount(line['qty']);sell=amount(line['sellPrice']);cost=amount(line['buyPrice'])
        if q<=0 or q!=int(q) or q>10000 or sell!=int(sell) or cost!=int(cost):raise ValueError('Dòng vé không hợp lệ.')
        qty+=int(q);gross+=q*sell;buy+=q*cost;base+=max(Decimal(0),q*(sell-cost))
    if qty>10000:raise ValueError('Tổng booking tối đa 10000 vé.')
    amount(gross);amount(buy)
    return qty,gross,buy,base


def allocate(total,weights):
    denominator=sum(weights);used=Decimal(0);cumulative=Decimal(0);result=[]
    for weight in weights:
        cumulative+=weight;target=(total*cumulative/denominator).to_integral_value(rounding=ROUND_DOWN) if denominator else Decimal(0)
        result.append(target-used);used=target
    return result


def public_lines(row):
    return [{key:line.get(key) for key in ('ticketId','ticketType','product','qty','sellPrice','revenue')} for line in row.get('counterLines',[])]
