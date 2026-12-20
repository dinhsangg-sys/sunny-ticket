"""Bounded, inert map data embedded in a service's sanitized article HTML."""
import json
import math
import re

IMAGE=re.compile(r'/online/inline-images/[0-9a-f]{32}/')
MEDIA=re.compile(r'/online/inline-media/[0-9a-f]{32}/(mp4|mp3|m4a|wav)/')

def clean_points(raw):
    if not isinstance(raw,str) or len(raw)>600000:return []
    try:items=json.loads(raw)
    except (ValueError,TypeError,RecursionError):return []
    if not isinstance(items,list):return []
    points=[];numbers=set();identifiers=set()
    for item in items[:100]:
        if not isinstance(item,dict):continue
        try:
            if isinstance(item['x'],bool) or isinstance(item['y'],bool):continue
            x=float(item['x']);y=float(item['y']);number=int(item['number'])
            if isinstance(item['number'],bool) or number!=float(item['number']):continue
            if not math.isfinite(x) or not math.isfinite(y) or not 0<=x<=100 or not 0<=y<=100 or not 1<=number<=999:continue
        except (ValueError,TypeError,KeyError,OverflowError):continue
        identity=item.get('id','')
        if not isinstance(identity,str):continue
        if not re.fullmatch('[a-zA-Z0-9_-]{1,64}',identity) or identity in identifiers or number in numbers:continue
        title=item.get('title','')
        if not isinstance(title,str):continue
        title=title[:200].strip()
        if not title:continue
        point={'id':identity,'number':number,'x':round(x,4),'y':round(y,4),'title':title,'description':str(item.get('description',''))[:10000],'titleEn':str(item.get('titleEn',''))[:200],'descriptionEn':str(item.get('descriptionEn',''))[:10000]}
        image=item.get('imageSrc','')
        if isinstance(image,str) and IMAGE.fullmatch(image):point['imageSrc']=image
        images=item.get('images')
        if isinstance(images,list):
            images=list(dict.fromkeys(src for src in images[:10] if isinstance(src,str) and IMAGE.fullmatch(src)))
            point['images']=images
            point.pop('imageSrc',None)
            if images:point['imageSrc']=images[0]
        source=item.get('mediaSrc','');kind=item.get('mediaKind','')
        if isinstance(source,str) and MEDIA.fullmatch(source) and ((kind=='video' and source.endswith('/mp4/')) or (kind=='audio' and not source.endswith('/mp4/'))):
            point.update(mediaSrc=source,mediaKind=kind)
        points.append(point);identifiers.add(identity);numbers.add(number)
    return points

def points_attribute(raw):return json.dumps(clean_points(raw),ensure_ascii=False,separators=(',',':'))
