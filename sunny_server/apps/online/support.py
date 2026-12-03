"""Public contact/order lookup and permission-protected support conversations."""
import hashlib,re,uuid
from datetime import timedelta
from django import forms
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.db import transaction,IntegrityError
from django.http import HttpResponseForbidden,JsonResponse
from django.shortcuts import get_object_or_404,render,redirect
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods,require_GET
from apps.audit.models import AuditLog
from .models import SupportRequest,SupportMessage,CartOrder,OnlineOrder
from .language import public_render,language

class ContactForm(forms.Form):
    submission_id=forms.UUIDField(widget=forms.HiddenInput)
    name=forms.CharField(max_length=120)
    email=forms.EmailField(max_length=254)
    phone=forms.CharField(max_length=40,widget=forms.TextInput(attrs={'type':'tel','autocomplete':'tel'}))
    subject=forms.CharField(max_length=200)
    body=forms.CharField(max_length=10000,widget=forms.Textarea(attrs={'rows':6}))
    website=forms.CharField(required=False,widget=forms.HiddenInput)
    def __init__(self,*args,lang='en',**kwargs):
        super().__init__(*args,**kwargs)
        vi={'name':'Họ tên','email':'Email','phone':'Số điện thoại (kèm mã quốc gia)','subject':'Cần hỗ trợ về vấn đề gì?','body':'Nội dung yêu cầu'}
        en={'name':'Your name','email':'Email','phone':'Phone number (with country code)','subject':'What can we help you with?','body':'Your message'}
        for name,label in (vi if lang=='vi' else en).items():self.fields[name].label=label+' *'
        if lang=='en':
            for field in self.fields.values():field.error_messages.update(required='This field is required.',invalid='Please enter a valid value.')
    def clean_phone(self):
        value=self.cleaned_data['phone'].strip()
        if not re.fullmatch(r'\+?[0-9 ()-]{7,40}',value) or not 7<=len(re.sub(r'\D','',value))<=15:raise forms.ValidationError('Nhập số điện thoại hợp lệ / Enter a valid phone number.')
        return value
    def clean_subject(self):return ' '.join(self.cleaned_data['subject'].splitlines())
    def clean_website(self):
        if self.cleaned_data['website']:raise forms.ValidationError('Unable to submit this request.')
        return ''

class LookupForm(forms.Form):
    code=forms.RegexField(re.compile(r'^(SC|ON)-[a-f0-9]{12}$',re.I),max_length=15,label='Mã đơn hàng / Order code')
    email=forms.EmailField(max_length=254,label='Email đặt vé / Booking email')
    def clean_code(self):return self.cleaned_data['code'].upper()

class ReplyForm(forms.Form):
    reply_id=forms.UUIDField(widget=forms.HiddenInput)
    body=forms.CharField(label='Nội dung phản hồi qua email',max_length=10000,widget=forms.Textarea(attrs={'rows':5}))

def permitted(user):
    from apps.audit.views import permitted as admin
    return admin(user) or (user.is_authenticated and user.is_active and user.has_perm('online.manage_support'))

def activity(ticket,action,body,user=None):
    AuditLog.objects.create(user=user,action=action,details=ticket.code+' · '+body[:300],target=reverse('support-process',args=[ticket.pk]))

def throttled(request,kind,limit):
    # REMOTE_ADDR comes from the trusted proxy connection, never a client-supplied forwarding header.
    if not request.session.session_key:request.session.create()
    key='support:'+kind+':'+hashlib.sha256((request.META.get('REMOTE_ADDR','')+'|'+request.session.session_key).encode()).hexdigest()
    if cache.add(key,1,3600):return False
    try:return cache.incr(key)>limit
    except ValueError:cache.set(key,1,3600);return False

@never_cache
@require_http_methods(['GET','POST'])
def contact(request):
    lang=language(request);success=None
    form=ContactForm(request.POST if request.method=='POST' else None,lang=lang,initial={'submission_id':uuid.uuid4()})
    if request.method=='POST' and form.is_valid():
        data=form.cleaned_data
        existing=SupportRequest.objects.filter(submission_id=data['submission_id']).first()
        if existing and existing.email.lower()==data['email'].lower():success=existing.code
        elif existing:form.add_error(None,'Vui lòng tải lại biểu mẫu. / Please reload the form.')
        elif throttled(request,'contact',10) or SupportRequest.objects.filter(email__iexact=data['email'],created_at__gte=timezone.now()-timedelta(hours=1)).count()>=5:
            form.add_error(None,'Bạn đã gửi nhiều yêu cầu. Vui lòng thử lại sau. / Too many requests. Please try again later.')
        else:
            try:
                with transaction.atomic():
                    ticket=SupportRequest.objects.create(submission_id=data['submission_id'],name=data['name'],email=data['email'],phone=data['phone'],subject=data['subject'],language=lang)
                    SupportMessage.objects.create(request=ticket,direction='customer',body=data['body'],header_id='web-'+uuid.uuid4().hex)
                    activity(ticket,'support.new','Yêu cầu hỗ trợ mới: '+ticket.subject)
                from .support_mail import acknowledge
                acknowledge(ticket)
                success=ticket.code
            except IntegrityError:
                ticket=SupportRequest.objects.filter(submission_id=data['submission_id'],email__iexact=data['email']).first()
                if ticket:success=ticket.code
                else:form.add_error(None,'Yêu cầu đang xử lý, vui lòng thử lại. / Please try again.')
    response=public_render(request,'online/support/contact.html',{'form':form,'success':success});response['Referrer-Policy']='same-origin';return response

@never_cache
@require_http_methods(['GET','POST'])
def lookup(request):
    form=LookupForm(request.POST if request.method=='POST' else None);result=None;searched=False;limited=False
    if request.method=='POST':
        limited=throttled(request,'lookup',30)
        if not limited and form.is_valid():
            searched=True;code=form.cleaned_data['code'];prefix=code[3:].lower();model=CartOrder if code.startswith('SC-') else OnlineOrder
            rows=list(model.objects.filter(pk__gte=uuid.UUID(hex=prefix+'0'*20),pk__lte=uuid.UUID(hex=prefix+'f'*20),email__iexact=form.cleaned_data['email'])[:2])
            if len(rows)==1:
                order=rows[0]
                if model is CartOrder:
                    from .cart import state
                    status=state(order)
                else:
                    from .views import order_state
                    status=order_state(order)[0]
                result={'code':order.code,'created_at':order.created_at,'status':status,'confirmed':order.status in ('pending','paid'),'paid':order.status=='paid','sent':status in ('sent','delivered')}
    response=public_render(request,'online/support/lookup.html',{'form':form,'result':result,'searched':searched,'limited':limited});response['Referrer-Policy']='no-referrer';return response

@require_GET
def complaints(request):return public_render(request,'online/support/complaints.html',{})

@login_required
@never_cache
@require_GET
def queue(request):
    if not permitted(request.user):return HttpResponseForbidden('Cần quyền quản lý hỗ trợ khách hàng.')
    status=request.GET.get('status','open');tickets=SupportRequest.objects.all()
    if status in ('open','waiting','closed'):tickets=tickets.filter(status=status)
    else:status='all'
    from django.core.paginator import Paginator
    page=Paginator(tickets,30).get_page(request.GET.get('page'))
    return render(request,'online/support/queue.html',{'tickets':page,'filter_status':status,'inbox_configured':all((settings.SUPPORT_IMAP_HOST,settings.SUPPORT_IMAP_USER,settings.SUPPORT_IMAP_PASSWORD))})

@login_required
@never_cache
@require_http_methods(['GET','POST'])
def process(request,key):
    if not permitted(request.user):return HttpResponseForbidden('Cần quyền quản lý hỗ trợ khách hàng.')
    ticket=get_object_or_404(SupportRequest,pk=key);error=''
    form=ReplyForm(request.POST if request.method=='POST' and request.POST.get('action')=='reply' else None,initial={'reply_id':uuid.uuid4()})
    if request.method=='POST':
        action=request.POST.get('action')
        if action=='reply' and form.is_valid():
            from .support_mail import reply
            try:
                message=reply(ticket,request.user,form.cleaned_data['body'],form.cleaned_data['reply_id'])
                if message.delivery=='sent':messages.success(request,'Đã gửi phản hồi đến máy chủ email. Khách có thể trả lời email này.')
                else:messages.warning(request,'Chưa xác định được kết quả gửi. Kiểm tra kết quả gửi với nhà cung cấp email/khách trước khi gửi lại để tránh trùng thư.')
                return redirect('support-process',key=ticket.pk)
            except ValueError as exc:error=str(exc)
        elif action in ('close','reopen'):
            with transaction.atomic():
                ticket=SupportRequest.objects.select_for_update().get(pk=key);ticket.status='closed' if action=='close' else 'open';ticket.save(update_fields=['status','updated_at']);activity(ticket,'support.status','Đóng yêu cầu' if action=='close' else 'Mở lại yêu cầu',request.user)
            return redirect('support-process',key=ticket.pk)
    ticket.refresh_from_db()
    return render(request,'online/support/process.html',{'ticket':ticket,'conversation':ticket.messages.select_related('author'),'form':form,'error':error})

@login_required
@never_cache
@require_GET
def conversation(request,key):
    if not permitted(request.user):return HttpResponseForbidden('Cần quyền quản lý hỗ trợ khách hàng.')
    ticket=get_object_or_404(SupportRequest,pk=key)
    try:after=max(0,int(request.GET.get('after','0')))
    except ValueError:after=0
    rows=list(ticket.messages.filter(pk__gt=after).select_related('author').order_by('pk')[:50])
    return JsonResponse({'status':ticket.get_status_display(),'items':[{'id':row.pk,'direction':row.direction,'body':row.body,'actor':ticket.name if row.direction=='customer' else 'Sunny · '+(row.author.username if row.author else 'Hệ thống'),'time':timezone.localtime(row.created_at).strftime('%d/%m/%Y %H:%M'),'delivery':row.get_delivery_display() if row.direction!='customer' else ''} for row in rows]})
