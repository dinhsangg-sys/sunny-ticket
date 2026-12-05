"""One customer receipt per paid cart; never changes payment or ticket state."""
import logging
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils import timezone, translation
from .models import CartOrder
from .customer_email import customer_context
from .mail_identity import booking_sender


def send_confirmation(key):
    eligible=CartOrder.objects.filter(pk=key,status='paid',payment_confirmation_state='pending')
    if eligible.update(payment_confirmation_state='sending')!=1:return False
    try:
        order=CartOrder.objects.get(pk=key)
        context=customer_context(order)
        context['lookup_url']=settings.PUBLIC_SITE_URL.rstrip('/')+'/orders/lookup/?lang=en'
        with translation.override('en'),timezone.override('Asia/Ho_Chi_Minh'):
            plain=render_to_string('online/email/payment_confirmation.txt',context)
            html=render_to_string('online/email/payment_confirmation.html',context)
        message=EmailMultiAlternatives('Sunny | Payment successfully | '+order.code,plain,from_email=booking_sender(),to=[order.email],reply_to=[settings.SUPPORT_EMAIL])
        message.attach_alternative(html,'text/html')
        if message.send(fail_silently=False)!=1:raise RuntimeError('Mail not accepted')
        CartOrder.objects.filter(pk=key,payment_confirmation_state='sending').update(payment_confirmation_state='sent',payment_confirmation_sent_at=timezone.now())
        return True
    except Exception as exc:
        logging.getLogger(__name__).error('Customer payment confirmation failed for %s (%s, SMTP %s)',key,type(exc).__name__,getattr(exc,'smtp_code',None))
        CartOrder.objects.filter(pk=key,payment_confirmation_state='sending').update(payment_confirmation_state='uncertain')
        return False
