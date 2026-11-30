def workspace_details(before,after):
    old={str(x.get('id')):x for x in before.get('bookings',[])}
    new={str(x.get('id')):x for x in after.get('bookings',[])}
    parts=[]
    for key in old.keys()|new.keys():
        a,b=old.get(key),new.get(key)
        if a==b:continue
        row=b or a
        verb='Tạo booking' if a is None else 'Xóa booking' if b is None else 'Cập nhật booking'
        parts.append(verb+' '+str(row.get('bookingCode') or key)[:80])
    if parts:return '; '.join(sorted(parts)[:12])+(' …' if len(parts)>12 else '')
    labels={'ticketTypes':'Loại vé','agents':'Đối tác','agentPrices':'Giá đối tác','costPrices':'Giá vốn','expenses':'Chi phí','suppliers':'Nhà cung cấp','priceLists':'Bảng giá chung','partnerTypes':'Loại đối tác','cashTransactions':'Sổ quỹ'}
    return 'Cập nhật: '+', '.join(label for key,label in labels.items() if before.get(key)!=after.get(key))
