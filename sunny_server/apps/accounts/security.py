"""Shared database rate limits survive worker changes and cookie rotation."""
import hashlib,unicodedata
from datetime import timedelta
from django.conf import settings
from django.db import transaction,OperationalError
from django.http import HttpResponse
from django.utils import timezone
from .models import RequestThrottle

def reserve(scope,identity,limit,seconds):
    key=hashlib.sha256((scope+'\0'+identity).encode()).hexdigest();now=timezone.now()
    try:
        with transaction.atomic():
            bucket,_=RequestThrottle.objects.get_or_create(key=key,defaults={'started_at':now})
            bucket=RequestThrottle.objects.select_for_update().get(key=key)
            if bucket.started_at<=now-timedelta(seconds=seconds):bucket.started_at=now;bucket.count=0
            if bucket.count>=limit:return True
            bucket.count+=1;bucket.save(update_fields=['started_at','count'])
    except OperationalError:
        return True  # Fail closed rather than run an unbounded password hash queue.
    return False

def clear(scope,identity):RequestThrottle.objects.filter(key=hashlib.sha256((scope+'\0'+identity).encode()).hexdigest()).delete()

class LoginRateLimitMiddleware:
    def __init__(self,get_response):self.get_response=get_response
    def __call__(self,request):
        account=None
        if request.method=='POST' and request.path in ('/login/','/admin/login/'):
            account=unicodedata.normalize('NFKC',request.POST.get('username','')[:300]).strip().casefold()
            ip=request.META.get('REMOTE_ADDR','unknown')  # Never trust arbitrary X-Forwarded-For.
            if reserve('login-ip',ip,getattr(settings,'LOGIN_IP_LIMIT',200),900) or reserve('login-account',account,getattr(settings,'LOGIN_ACCOUNT_LIMIT',10),900):
                response=HttpResponse('Quá nhiều lần đăng nhập. Vui lòng thử lại sau 15 phút. / Too many login attempts. Please try again in 15 minutes.',status=429)
                response['Retry-After']='900';response['Cache-Control']='no-store';return response
        response=self.get_response(request)
        if account is not None and response.status_code==302 and getattr(request,'user',None) and request.user.is_authenticated:clear('login-account',account)
        return response

class PrivateResponseMiddleware:
    def __init__(self,get_response):self.get_response=get_response
    def __call__(self,request):
        response=self.get_response(request)
        # Apply to new logins (including admin) and upgrade existing login cookies.
        # Anonymous customer carts retain their existing lifetime.
        if getattr(getattr(request,'user',None),'is_authenticated',False) and not request.session.get_expire_at_browser_close():
            request.session.set_expiry(0)
        # Respect deliberate @xframe_options_sameorigin previews. CSP 'none'
        # would otherwise override SAMEORIGIN and block the ticket PDF viewer.
        ancestors="'self'" if response.get('X-Frame-Options','').upper()=='SAMEORIGIN' else "'none'"
        response.setdefault('Content-Security-Policy',f"base-uri 'self'; object-src 'none'; frame-ancestors {ancestors}; form-action 'self'")
        if request.path.startswith(('/api/counter/','/api/state/','/api/operations/','/api/reports/','/online/staff/','/online/support/','/management/','/counter/','/admin/','/souvenirs/manage/')) or getattr(getattr(request,'user',None),'is_authenticated',False):
            from django.utils.cache import patch_cache_control,patch_vary_headers
            patch_cache_control(response,private=True,no_store=True,no_cache=True,must_revalidate=True)
            patch_vary_headers(response,['Cookie'])
        return response
