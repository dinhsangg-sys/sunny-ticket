"""Public article media, uploaded only by service editors; supports Safari byte ranges."""
import re
import uuid
from pathlib import Path
from django.core.files.storage import default_storage
from django.http import JsonResponse,Http404,HttpResponse,FileResponse,StreamingHttpResponse
from django.views.decorators.http import require_POST,require_http_methods

FORMATS={'mp4':('video','video/mp4'),'mp3':('audio','audio/mpeg'),'m4a':('audio','audio/mp4'),'wav':('audio','audio/wav')}
LIMITS={'video':50*1024*1024,'audio':20*1024*1024}

@require_POST
def upload(request):
    if not any(request.user.has_perm('online.'+permission) for permission in ('add_service','change_service','add_article','change_article')):
        return JsonResponse({'error':'Không có quyền soạn nội dung.'},status=403)
    media=request.FILES.get('media');kind=request.POST.get('kind','')
    if kind not in LIMITS or not media or not 0<media.size<=LIMITS[kind]:
        return JsonResponse({'error':'Video MP4 tối đa 50 MB; âm thanh MP3/M4A/WAV tối đa 20 MB.'},status=400)
    extension=Path(media.name).suffix.lower().lstrip('.')
    if extension not in FORMATS or FORMATS[extension][0]!=kind:
        return JsonResponse({'error':'Chọn MP4 cho video, hoặc MP3/M4A/WAV cho âm thanh.'},status=400)
    header=media.read(64);media.seek(0)
    valid=False
    if extension in ('mp4','m4a'):
        valid=len(header)>=16 and header[4:8]==b'ftyp' and header[8:12] not in (b'avif',b'avis',b'heic',b'heix',b'mif1')
    elif extension=='mp3':
        valid=header.startswith(b'ID3') or (len(header)>2 and header[0]==255 and header[1]&224==224)
    elif extension=='wav':valid=header[:4]==b'RIFF' and header[8:12]==b'WAVE'
    if not valid:return JsonResponse({'error':'Định dạng tệp không hợp lệ hoặc không khớp phần mở rộng.'},status=400)
    key=uuid.uuid4().hex
    default_storage.save('online/inline-media/'+key+'.'+extension,media)
    return JsonResponse({'url':'/online/inline-media/'+key+'/'+extension+'/','kind':kind})

@require_http_methods(['GET','HEAD'])
def serve(request,key,extension):
    if not re.fullmatch('[0-9a-f]{32}',key) or extension not in FORMATS:raise Http404()
    name='online/inline-media/'+key+'.'+extension
    try:size=default_storage.size(name)
    except (FileNotFoundError,OSError):raise Http404()
    headers={'Accept-Ranges':'bytes','X-Content-Type-Options':'nosniff','Content-Disposition':'inline','Cache-Control':'public, max-age=86400'}
    content_type=FORMATS[extension][1]
    if request.method=='HEAD':return HttpResponse(headers={**headers,'Content-Length':str(size)},content_type=content_type)
    raw=request.headers.get('Range')
    if not raw:
        try:response=FileResponse(default_storage.open(name,'rb'),content_type=content_type)
        except FileNotFoundError:raise Http404()
        for key,value in headers.items():response[key]=value
        response['Content-Length']=str(size);return response
    match=re.fullmatch(r'bytes=(\d*)-(\d*)',raw) if len(raw)<100 else None
    start=end=None
    if match:
        first,last=match.groups()
        if first:
            start=int(first);end=min(int(last),size-1) if last else size-1
        elif last and int(last)>0:start=max(0,size-int(last));end=size-1
    if start is None or end is None or start>=size or end<start:
        return HttpResponse(status=416,headers={**headers,'Content-Range':'bytes */'+str(size)},content_type=content_type)
    def chunks():
        with default_storage.open(name,'rb') as stream:
            stream.seek(start);remaining=end-start+1
            while remaining:
                block=stream.read(min(65536,remaining))
                if not block:break
                remaining-=len(block);yield block
    return StreamingHttpResponse(chunks(),status=206,content_type=content_type,headers={**headers,'Content-Length':str(end-start+1),'Content-Range':f'bytes {start}-{end}/{size}'})
