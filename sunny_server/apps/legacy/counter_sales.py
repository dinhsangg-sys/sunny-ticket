"""Atomic multi-ticket counter sales; separate accounting rows, one bank payment."""
import copy
import hashlib
import json
import uuid
from decimal import ROUND_DOWN
from django.http import JsonResponse
from .models import Workspace
from .pricing import amount
from .operations import save_workspace


def sale_rows(data,row):
    ids=[line['id'] for line in row.get('counterSaleLines',[])]
    if not row.get('counterSaleId'):return [row]
    if not 2<=len(ids)<=20 or len(set(ids))!=len(ids):raise ValueError('Giao dịch nhiều loại vé không hợp lệ.')
    index={item['id']:item for item in data.get('bookings',[]) if item.get('id') in ids}
    if len(index)!=len(ids):raise ValueError('Một booking của giao dịch đã hủy hoặc không còn tồn tại. Cần đối soát.')
    rows=[index[key] for key in ids]
    if any(item.get('counterSaleId')!=row['counterSaleId'] or item.get('counterSellerId')!=row.get('counterSellerId') or item.get('source')!='counter' for item in rows):raise ValueError('Giao dịch không đồng nhất.')
    return rows


def sale_fingerprint(data,row):
    from .sepay import booking_fingerprint
    rows=sale_rows(data,row) if row.get('counterSaleBank') else [row]
    if len(rows)==1:return booking_fingerprint(row)
    return hashlib.sha256(json.dumps([(item['id'],item.get('counterVersion',1),booking_fingerprint(item)) for item in rows],sort_keys=True).encode()).hexdigest()


def create_sale(request,body):
    from .counter import _counter_api,public_booking
    allowed={'requestId','lines','hasVat','note','customerEmail','paymentMethod','checkout','cardScheme','cardOrigin'}
    if set(body)-allowed or body.get('checkout') is not True:raise ValueError('Giao dịch nhiều loại vé cần dùng quy trình tạo và in vé.')
    request_id=str(uuid.UUID(body['requestId']))
    lines=body['lines']
    if not isinstance(lines,list) or not 2<=len(lines)<=20:raise ValueError('Chọn từ 2 đến 20 loại vé trong một giao dịch.')
    if any(not isinstance(line,dict) or set(line)!={'ticketId','qty','sellPrice'} for line in lines):raise ValueError('Mỗi dòng chỉ gồm loại vé, số lượng và giá bán.')
    if any(not isinstance(line['ticketId'],str) for line in lines) or len({line['ticketId'] for line in lines})!=len(lines):raise ValueError('Mỗi loại vé chỉ được chọn một lần.')
    for line in lines:
        qty=amount(line['qty']);price=amount(line['sellPrice'])
        if qty<=0 or qty>10000 or qty!=int(qty) or price!=int(price):raise ValueError('Số lượng/giá bán không hợp lệ.')
    amount(sum(amount(line['qty'])*amount(line['sellPrice']) for line in lines))
    fingerprint=hashlib.sha256(json.dumps({k:v for k,v in body.items() if k!='requestId'},sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    obj=Workspace.objects.get(pk=1)
    existing=[r for r in obj.data.get('bookings',[]) if r.get('counterSaleId')==request_id and r.get('counterSellerId')==request.user.pk]
    if existing:
        if len(existing)!=len(lines) or any(r.get('counterSaleHash')!=fingerprint for r in existing):raise ValueError('Lần lưu đã dùng hoặc một phần giao dịch đã hủy. Kiểm tra danh sách booking.')
        rows=sale_rows(obj.data,existing[0])
        return JsonResponse({'booking':public_booking(rows[0]),'bookings':[public_booking(r) for r in rows],'duplicate':True})
    tickets={t['id']:t for t in obj.data.get('ticketTypes',[]) if t.get('active',True)}
    products={str(tickets.get(line['ticketId'],{}).get('product','')).strip().casefold() for line in lines}
    if len(products)!=1 or not next(iter(products)):raise ValueError('Chỉ chọn nhiều loại vé thuộc cùng một dịch vụ.')
    method=body.get('paymentMethod','cash');common={k:v for k,v in body.items() if k not in ('requestId','lines')}
    fees=[]
    if method=='card':
        from .card_fees import quote_fee
        gross_total=sum(amount(line['qty'])*amount(line['sellPrice']) for line in lines)
        fee=quote_fee(body.get('cardScheme'),body.get('cardOrigin'),gross_total);cumulative=amount(0);allocated=amount(0)
        for line in lines:
            gross=amount(line['qty'])*amount(line['sellPrice']);cumulative+=gross
            target=(amount(fee['feeAmount'])*cumulative/gross_total).to_integral_value(rounding=ROUND_DOWN) if gross_total else amount(0)
            part=target-allocated;allocated=target
            fees.append({**fee,'amount':float(gross),'feeAmount':float(part),'netAmount':float(gross-part),'saleFeeTotal':fee['feeAmount'],'saleAllocated':True})
    created=[]
    for i,line in enumerate(lines):
        payload={**common,**line,'requestId':str(uuid.uuid5(uuid.UUID(request_id),str(i)))}
        if method=='bank_transfer':payload['checkout']=False
        response=_counter_api(request,payload,card_fee_override=fees[i] if fees else None)
        if response.status_code not in (200,201):return response
        result=json.loads(response.content)
        if result.get('duplicate'):raise ValueError('Mã lần lưu của một dòng đã được sử dụng. Kiểm tra danh sách booking.')
        created.append(result['booking']['id'])
    obj=Workspace.objects.get(pk=1);data=copy.deepcopy(obj.data);rows=[next(r for r in data['bookings'] if r['id']==key) for key in created]
    total=sum(amount(row['revenue']) for row in rows)
    public_lines=[{k:row.get(k) for k in ('id','bookingCode','ticketId','ticketType','product','qty','sellPrice','revenue')} for row in rows]
    for row in rows:row.update(counterSaleId=request_id,counterSaleHash=fingerprint,counterSaleLines=public_lines,counterSaleTotal=float(total),counterCheckout='quick_multi_v1',counterSaleBank=method=='bank_transfer')
    if method=='bank_transfer':
        from .sepay import new_counter_intent
        intent=new_counter_intent(rows[0],request.user,total,data=data)
        for row in rows:row['sepayIntentId']=str(intent.pk)
    save_workspace(obj,data,request.user,obj.revision,'counter.sale_create')
    return JsonResponse({'booking':public_booking(rows[0]),'bookings':[public_booking(r) for r in rows],'duplicate':False},status=201)
