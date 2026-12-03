"""Display names never change the mailbox used for delivery or authentication."""
from email.utils import formataddr,parseaddr
from django.conf import settings

def booking_sender():
    existing,address=parseaddr(settings.DEFAULT_FROM_EMAIL)
    if not address:return settings.DEFAULT_FROM_EMAIL
    return formataddr((existing or getattr(settings,'BOOKING_SENDER_NAME','Booking Sunny Go'),address))

def support_sender():
    return formataddr((getattr(settings,'SUPPORT_SENDER_NAME','Info Sunnygo'),settings.SUPPORT_EMAIL))
