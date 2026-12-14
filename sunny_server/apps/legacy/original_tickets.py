"""Private supplier files/pages, restricted to the already-confirmed ticket selection."""
import hashlib,json,re
from io import BytesIO
import pymupdf
from PIL import Image

LIMIT=20*1024*1024

def source_manifest(sources):
    return [{'index':i,'name':name,'sha256':hashlib.sha256(blob).hexdigest()} for i,(name,blob) in enumerate(sources,1)]

def verified_sources(batch,folder):
    manifest=batch.source_manifest
    legacy=not manifest
    if legacy:
        indices=sorted({row.get('source_index',1) for row in batch.rows})
        if indices!=list(range(1,len(indices)+1)):raise ValueError('Không xác minh được file gốc cũ. Nhập lại bộ vé gốc để kiểm tra.')
        manifest=[{'index':index,'name':next((r.get('source_name') for r in batch.rows if r.get('source_index',1)==index and r.get('source_name')),batch.source_name)} for index in indices]
    if not 1<=len(manifest)<=20:raise ValueError('Thông tin file gốc không hợp lệ.')
    sources={};total=0
    for entry in manifest:
        index=entry['index']
        if type(index) is not int or not 1<=index<=20 or index in sources:raise ValueError('Chỉ mục file gốc không hợp lệ.')
        path=folder/('original-'+str(index))
        if not path.is_file() and len(manifest)==1:path=folder/'source'
        if not path.is_file():raise ValueError('Không tìm thấy file vé gốc. Nhập lại file từ nhà cung cấp.')
        total+=path.stat().st_size
        if total>LIMIT:raise ValueError('Tổng file gốc vượt quá 20 MB.')
        blob=path.read_bytes();digest=hashlib.sha256(blob).hexdigest()
        if not legacy and digest!=entry['sha256']:raise ValueError('File vé gốc đã thay đổi. Chưa được gửi; cần nhập lại để kiểm tra.')
        sources[index]=(entry['name'],blob)
    if legacy:
        pairs=[(sources[i][0],hashlib.sha256(sources[i][1]).hexdigest()) for i in sorted(sources)]
        composite=hashlib.sha256(json.dumps(pairs).encode()).hexdigest()
        raw_hash=hashlib.sha256(next(iter(sources.values()))[1]).hexdigest() if len(sources)==1 else None
        if batch.source_hash not in (composite,raw_hash):raise ValueError('Không xác minh được toàn vẹn nguồn của bộ vé cũ. Nhập lại file gốc; hoặc chọn vé Sunny Go.')
    return sources

def original_attachments(batch,booking,folder):
    sources=verified_sources(batch,folder)
    by_page={r['page']:r for r in batch.rows};selected={r['page'] for r in batch.selected}
    if not selected or len(selected)!=int(booking['qty']) or len(selected)!=len(batch.selected):raise ValueError('Chưa xác nhận đủ và đúng vé của booking.')
    for row in batch.selected:
        if row['page'] not in by_page or row['qr_hash']!=by_page[row['page']]['qr_hash']:raise ValueError('Lựa chọn vé không khớp nguồn gốc.')
    chosen={}
    for number in selected:
        row=by_page[number];chosen.setdefault(row.get('source_index',1),set()).add(row.get('source_page',number))
    attachments=[];manifest=[];total=0
    def safe_name(value):
        return re.sub(r'[<>:"/\\|?*\x00-\x1f]', '-', str(value)).strip(' .')[:100]
    service=safe_name(booking.get('product') or 'Hoi An Memories Show')
    booking_code=safe_name(booking.get('bookingCode') or 'ticket')
    for index,pages in sorted(chosen.items()):
        rows=[r for r in batch.rows if r.get('source_index',1)==index]
        if any(r.get('source_page',r['page']) in pages and r['page'] not in selected for r in rows):raise ValueError('Một trang/ảnh gốc có vé không thuộc lựa chọn của khách. Hãy tách file đúng vé rồi nhập lại; hoặc dùng vé Sunny Go.')
        if index not in sources:raise ValueError('Thiếu nguồn vé đã chọn.')
        _,blob=sources[index]
        if blob.startswith(b'%PDF-'):
            with pymupdf.open(stream=blob,filetype='pdf') as document:
                if document.needs_pass or any(type(p) is not int or not 1<=p<=len(document) for p in pages):raise ValueError('Trang/file PDF gốc không hợp lệ.')
                if pages!=set(range(1,len(document)+1)):
                    if document.get_sigflags()>0:raise ValueError('PDF gốc có chữ ký số và chứa trang ngoài lựa chọn. Xin nhà cung cấp tách vé riêng trước khi gửi.')
                    with pymupdf.open() as subset:
                        for page in sorted(pages):subset.insert_pdf(document,from_page=page-1,to_page=page-1,links=False)
                        blob=subset.tobytes(garbage=3,deflate=True)
            extension='pdf';mime='application/pdf'
        else:
            with Image.open(BytesIO(blob),formats=('JPEG','PNG')) as image:
                image.verify();kind=image.format
            if kind not in ('JPEG','PNG') or pages!={1}:raise ValueError('Ảnh vé gốc không hợp lệ.')
            extension='jpg' if kind=='JPEG' else 'png';mime='image/jpeg' if kind=='JPEG' else 'image/png'
        total+=len(blob)
        if total>LIMIT:raise ValueError('Tổng tệp đính kèm vượt quá 20 MB.')
        ticket_codes=list(dict.fromkeys(safe_name(r.get('ticket_code') or '') for r in batch.selected if r['page'] in {v['page'] for v in rows} and r.get('ticket_code')))
        code=' + '.join(ticket_codes)[:120] or booking_code
        suffix=f' - {index}' if len(chosen)>1 else ''
        name=f'{service} - {code}{suffix}.{extension}'
        attachments.append((name,blob,mime));manifest.append({'name':name,'size':len(blob),'sha256':hashlib.sha256(blob).hexdigest(),'sourceIndex':index,'pages':sorted(pages)})
    return attachments,manifest
