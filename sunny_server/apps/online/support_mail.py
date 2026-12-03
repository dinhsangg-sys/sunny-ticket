"""SMTP replies and bounded IMAP ingestion; no subject-only thread matching."""
import hashlib,imaplib,re,ssl,uuid
from datetime import timedelta
from email import policy
from email.parser import BytesParser
from email.utils import getaddresses,make_msgid
from django.conf import settings
from django.core.mail import EmailMessage,get_connection
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from .models import SupportRequest,SupportMessage,SupportMailbox
from .mail_identity import support_sender

def mailbox():return getattr(settings,'SUPPORT_EMAIL','info@sunnygovn.com')

def send(message):
    ticket=message.request
    previous=ticket.messages.exclude(pk=message.pk).filter(direction__in=['staff','system'],delivery='sent').order_by('-pk').first()
    headers={'Message-ID':message.header_id,'Auto-Submitted':'auto-generated' if message.direction=='system' else 'no'}
    if previous:headers.update({'In-Reply-To':previous.header_id,'References':previous.header_id})
    text=(('Mã hỗ trợ: ' if ticket.language=='vi' else 'Support reference: ')+ticket.code+'\n\n'+message.body+'\n\nSunny Go Vietnam\n'+mailbox()+' · +84 932 548 145\n'+('Trả lời trực tiếp email này để tiếp tục trao đổi.' if ticket.language=='vi' else 'Reply to this email to continue this conversation.'))
    try:
        connection=get_connection(host=settings.SUPPORT_SMTP_HOST or settings.EMAIL_HOST,port=settings.SUPPORT_SMTP_PORT,username=settings.SUPPORT_SMTP_USER or settings.EMAIL_HOST_USER,password=settings.SUPPORT_SMTP_PASSWORD or settings.EMAIL_HOST_PASSWORD,use_tls=settings.SUPPORT_SMTP_USE_TLS,use_ssl=settings.SUPPORT_SMTP_USE_SSL,timeout=20)
        email=EmailMessage('Re: [Sunny '+ticket.code+'] '+ticket.subject,text,support_sender(),[ticket.email],reply_to=[mailbox()],headers=headers,connection=connection)
        if email.send(fail_silently=False)!=1:raise RuntimeError('SMTP did not accept message')
        delivery='sent'
    except Exception:
        # SMTP may have accepted a message before a timeout. Never auto-resend.
        delivery='uncertain'
    with transaction.atomic():
        SupportMessage.objects.filter(pk=message.pk).update(delivery=delivery)
        if message.direction=='staff':
            locked=SupportRequest.objects.select_for_update().get(pk=ticket.pk)
            if locked.status=='closed':pass
            elif delivery=='sent' and not locked.messages.filter(direction='customer',created_at__gt=message.created_at).exists():locked.status='waiting'
            else:locked.status='open'
            locked.save(update_fields=['status','updated_at'])
    message.delivery=delivery
    return message

def acknowledge(ticket):
    body=('Sunny đã nhận yêu cầu hỗ trợ của bạn. Đội ngũ sẽ kiểm tra và phản hồi qua email. Bạn có thể trả lời email này để bổ sung thông tin.' if ticket.language=='vi' else 'Sunny has received your support request. Our team will review it and reply by email. You can reply to this email to add more information.')
    message=SupportMessage.objects.create(request=ticket,direction='system',body=body,header_id=make_msgid(domain='sunnygovn.com'),delivery='sending')
    send(message)

def reply(ticket,user,body,reply_id):
    from .support import activity
    with transaction.atomic():
        ticket=SupportRequest.objects.select_for_update().get(pk=ticket.pk)
        existing=SupportMessage.objects.filter(reply_id=reply_id).first()
        if existing:
            if existing.request_id!=ticket.pk:raise ValueError('Biểu mẫu đã dùng. Vui lòng tải lại trang.')
            return existing
        if ticket.status=='closed':raise ValueError('Mở lại yêu cầu trước khi phản hồi.')
        message=SupportMessage.objects.create(request=ticket,author=user,direction='staff',body=body,header_id=make_msgid(domain='sunnygovn.com'),reply_id=reply_id,delivery='sending')
        activity(ticket,'support.reply','Quản lý phản hồi yêu cầu',user)
    return send(message)

def plain_body(mail):
    part=mail.get_body(preferencelist=('plain','html'))
    if not part:return ''
    try:value=part.get_content()
    except (LookupError,UnicodeError):value=(part.get_payload(decode=True) or b'').decode('utf-8',errors='replace')
    if not isinstance(value,str):return ''
    if part.get_content_type()=='text/html':
        from html.parser import HTMLParser
        class Text(HTMLParser):
            def __init__(self):super().__init__();self.parts=[];self.hidden=0
            def handle_starttag(self,tag,attrs):
                if tag in ('script','style'):self.hidden+=1
                if tag in ('br','p','div','li'):self.parts.append('\n')
            def handle_endtag(self,tag):
                if tag in ('script','style'):self.hidden=max(0,self.hidden-1)
            def handle_data(self,data):
                if not self.hidden:self.parts.append(data)
        parser=Text();parser.feed(value);value=''.join(parser.parts)
    # Keep new text, hide the quoted mail history already visible in this task.
    lines=[]
    for line in value.splitlines():
        if re.match(r'^\s*(On .{5,300}wrote:|Vào .{5,300}đã viết:|Le .{5,300}écrit\s*:|[-_]{3,}\s*(Original Message|Forwarded message)|From:\s)',line,re.I):break
        if not line.lstrip().startswith('>'):lines.append(line)
    return '\n'.join(lines).strip()[:10000]

def ingest(raw):
    """Returns added/duplicate/ignored. Unmatched mail never creates public tasks."""
    if not raw or len(raw)>25*1024*1024:return 'ignored'
    try:mail=BytesParser(policy=policy.default).parsebytes(raw)
    except (ValueError,RecursionError):return 'ignored'
    if str(mail.get('Auto-Submitted','no')).lower()!='no' or mail.get('X-Autoreply') or mail.get('X-Autorespond'):return 'ignored'
    senders=getaddresses(mail.get_all('From',[]))
    if len(senders)!=1:return 'ignored'
    address=senders[0][1].lower()
    try:validate_email(address)
    except ValidationError:return 'ignored'
    refs=re.findall(r'<[^<>\s]{1,240}>',' '.join(str(mail.get(h,'')) for h in ('In-Reply-To','References')))[-100:]
    if not refs:return 'ignored'
    anchor=SupportMessage.objects.filter(header_id__in=refs,direction__in=['staff','system'],request__email__iexact=address).order_by('-pk').first()
    if not anchor:return 'ignored'
    try:content=plain_body(mail)
    except (ValueError,RecursionError):return 'ignored'
    if not content:return 'ignored'
    original=str(mail.get('Message-ID','')).strip()
    identity='in-'+hashlib.sha256((original if re.fullmatch(r'<[^<>\s]{1,240}>',original) else hashlib.sha256(raw).hexdigest()).encode()).hexdigest()
    from .support import activity
    with transaction.atomic():
        ticket=SupportRequest.objects.select_for_update().get(pk=anchor.request_id)
        if SupportMessage.objects.filter(header_id=identity).exists():return 'duplicate'
        SupportMessage.objects.create(request=ticket,direction='customer',body=content,header_id=identity)
        ticket.status='open';ticket.save(update_fields=['status','updated_at'])
        activity(ticket,'support.customer_reply','Khách đã phản hồi qua email')
    return 'added'

def sync_mailbox(limit=50):
    """Read INBOX via TLS without marking messages as read or deleting mail."""
    host=getattr(settings,'SUPPORT_IMAP_HOST','');username=getattr(settings,'SUPPORT_IMAP_USER','');password=getattr(settings,'SUPPORT_IMAP_PASSWORD','')
    if not all((host,username,password)):raise ValueError('Chưa cấu hình SUPPORT_IMAP_HOST / USER / PASSWORD.')
    folder=getattr(settings,'SUPPORT_IMAP_FOLDER','INBOX');key=hashlib.sha256((host+'\0'+username+'\0'+folder).encode()).hexdigest();now=timezone.now()
    SupportMailbox.objects.get_or_create(key=key,defaults={'uidvalidity':''})
    acquired=SupportMailbox.objects.filter(key=key).filter(Q(locked_until__isnull=True)|Q(locked_until__lte=now)).update(locked_until=now+timedelta(minutes=30))
    if not acquired:raise ValueError('Một lượt nhận mail khác đang chạy. Thử lại sau.')
    client=None;counts={'added':0,'duplicate':0,'ignored':0}
    try:
        client=imaplib.IMAP4_SSL(host,getattr(settings,'SUPPORT_IMAP_PORT',993),ssl_context=ssl.create_default_context(),timeout=20);client.login(username,password)
        status,_=client.select(folder,readonly=True)
        if status!='OK':raise ValueError('Không mở được hộp thư hỗ trợ.')
        validity_data=client.response('UIDVALIDITY')[1];validity=(validity_data[0] or b'').decode('ascii')
        if not validity.isdigit():raise ValueError('Máy chủ email không cung cấp UIDVALIDITY hợp lệ.')
        state=SupportMailbox.objects.get(key=key);last=state.last_uid if state.uidvalidity==validity else 0
        status,data=client.uid('search',None,'UID',str(last+1)+':*')
        if status!='OK':raise ValueError('Không đọc được danh sách email.')
        ids=sorted(int(v) for v in (data[0] or b'').split() if int(v)>last)[:max(1,min(limit,100))]
        for uid in ids:
            status,size_data=client.uid('fetch',str(uid),'(RFC822.SIZE)')
            sizes=re.findall(rb'RFC822.SIZE (\d+)',b' '.join(v for v in size_data if isinstance(v,bytes)))
            if status!='OK' or not sizes:raise ValueError('Không kiểm tra được kích thước email; sẽ thử lại lượt sau.')
            if int(sizes[0])>25*1024*1024:outcome='ignored'
            else:
                status,parts=client.uid('fetch',str(uid),'(BODY.PEEK[])')
                if status!='OK':raise ValueError('Không tải được email; sẽ thử lại lượt sau.')
                raw=next((v[1] for v in parts if isinstance(v,tuple) and isinstance(v[1],bytes)),None)
                if raw is None:raise ValueError('Nội dung email chưa sẵn sàng; sẽ thử lại.')
                outcome=ingest(raw)
            counts[outcome]+=1
            SupportMailbox.objects.filter(key=key).update(uidvalidity=validity,last_uid=uid)
        return counts
    finally:
        if client:
            try:client.logout()
            except Exception:pass
        SupportMailbox.objects.filter(key=key).update(locked_until=None)
