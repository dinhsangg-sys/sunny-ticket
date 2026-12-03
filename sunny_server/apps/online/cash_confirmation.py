"""Customer acknowledgement only; never issues tickets or records cash received."""
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils import timezone,translation
from .models import CartOrder
from .booking_email import booking_context
from .mail_identity import booking_sender

def send_confirmation(key):
    # A conditional update reserves one send, including concurrent/manual attempts.
    eligible=CartOrder.objects.filter(pk=key,status='pending',payment_method='cash',cash_requested_at__isnull=False,cash_confirmation_state='pending')
    if eligible.update(cash_confirmation_state='sending')!=1:return False
    order=CartOrder.objects.get(pk=key)
    try:
        context=booking_context(order)
        context['lookup_url']=settings.PUBLIC_SITE_URL.rstrip('/')+'/orders/lookup/?lang=en'
        with translation.override('en'),timezone.override('Asia/Ho_Chi_Minh'):
            body=render_to_string('online/email/cash_confirmation.txt',context)
            html=render_to_string('online/email/cash_confirmation.html',context)
        message=EmailMultiAlternatives('Sunny | Delivery request received | '+order.code,body,from_email=booking_sender(),to=[order.email],reply_to=[settings.SUPPORT_EMAIL])
        message.attach_alternative(html,'text/html')
        if message.send(fail_silently=False)!=1:raise RuntimeError('SMTP did not accept the confirmation')
        CartOrder.objects.filter(pk=key).update(cash_confirmation_state='sent',cash_confirmation_sent_at=timezone.now())
        return True
    except Exception as exc:
        import logging
        logging.getLogger(__name__).error('Cash confirmation failed for %s (%s)',key,type(exc).__name__)
        CartOrder.objects.filter(pk=key).update(cash_confirmation_state='uncertain')
        return False
