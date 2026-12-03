from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.accounts.models import RequestThrottle

class Command(BaseCommand):
    help='Remove expired rate-limit counters older than two days (not audit logs).'
    def handle(self,*args,**options):
        count,_=RequestThrottle.objects.filter(started_at__lt=timezone.now()-timedelta(days=2)).delete()
        self.stdout.write('Expired counters removed: '+str(count))
