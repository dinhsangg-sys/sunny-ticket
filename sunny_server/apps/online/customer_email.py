from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils import timezone,translation
from .booking_email import booking_context
from .contacts import public_contacts
from .mail_identity import booking_sender


def email_contact_links():
    contacts=public_contacts()
    links={'WhatsApp':'https://wa.me/84932548145','Zalo':'https://zalo.me/0932548145','Facebook':'https://www.facebook.com/sunnytravelleisure','TikTok':'https://www.tiktok.com/@sunny.travel.leis'}
    for item in contacts['social_links']+contacts['contact_links']:
        if item['label'] in ('WhatsApp','Zalo','LINE','Facebook','TikTok'):links[item['label']]=item['url']
    return [{'label':label,'url':url} for label,url in links.items()]


def customer_context(order):
    context=booking_context(order)
    context['email_links']=email_contact_links()
    context['service_names']=', '.join(dict.fromkeys(line['title'] for line in context['lines'] if line['title']))
    context['lookup_url']=settings.PUBLIC_SITE_URL.rstrip('/')+'/orders/lookup/?lang=en'
    return context


def ticket_email(order,message_class=EmailMultiAlternatives):
    context=customer_context(order)
    with translation.override('en'),timezone.override('Asia/Ho_Chi_Minh'):
        plain=render_to_string('online/email/tickets.txt',context)
        html=render_to_string('online/email/tickets.html',context)
    message=message_class('Your E-Tickets | Booking '+order.code+' | Sunny Go',plain,from_email=booking_sender(),to=[order.email],reply_to=[settings.SUPPORT_EMAIL])
    message.attach_alternative(html,'text/html')
    return message
