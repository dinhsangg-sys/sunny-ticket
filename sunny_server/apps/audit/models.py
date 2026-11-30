from django.conf import settings
from django.db import models
class AuditLog(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    details = models.TextField(blank=True)
    target = models.CharField(max_length=250,blank=True)
    action = models.CharField(max_length=100)
    revision = models.PositiveBigIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

class NotificationRead(models.Model):
    user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    activity=models.ForeignKey(AuditLog,on_delete=models.CASCADE,related_name='read_receipts')
    cleared=models.BooleanField(default=False)
    read_at=models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints=[models.UniqueConstraint(fields=['user','activity'],name='unique_activity_reader')]
