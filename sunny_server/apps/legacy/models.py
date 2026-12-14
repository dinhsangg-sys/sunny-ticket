import uuid
from django.db import models
from .permission_names import PERMISSIONS
class Workspace(models.Model):
    data = models.JSONField(default=dict)
    revision = models.PositiveBigIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        permissions = PERMISSIONS
class Attachment(models.Model):
    key = models.CharField(max_length=200, unique=True)
    file = models.FileField(upload_to='campaigns/%Y/%m/')
    name = models.CharField(max_length=255)
    content_type = models.CharField(max_length=100)

class CounterTicketBatch(models.Model):
    id = models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    owner = models.ForeignKey('accounts.User',on_delete=models.PROTECT)
    booking_id = models.CharField(max_length=120)
    source_name = models.CharField(max_length=255)
    source_hash = models.CharField(max_length=64)
    source_manifest = models.JSONField(default=list,blank=True)
    rows = models.JSONField(default=list)
    selected = models.JSONField(default=list)
    output_hash = models.CharField(max_length=64,blank=True)
    customer_email = models.EmailField(blank=True)
    email_subject = models.CharField(max_length=200,blank=True)
    email_body = models.TextField(blank=True)
    email_attachment_kind = models.CharField(max_length=12,default='sunny',choices=[('sunny','Vé Sunny Go'),('original','Vé gốc nhà cung cấp')])
    email_attachment_manifest = models.JSONField(default=list,blank=True)
    email_state = models.CharField(max_length=16,default='idle')
    emailed_at = models.DateTimeField(null=True,blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    booking_version = models.PositiveIntegerField(default=1)
    superseded_at = models.DateTimeField(null=True,blank=True)
    class Meta:
        constraints=[models.UniqueConstraint(fields=['owner','booking_id','source_hash'],name='unique_counter_source')]

class CounterIssuedQR(models.Model):
    qr_hash = models.CharField(max_length=64,primary_key=True)
    booking_id = models.CharField(max_length=120)
    batch = models.ForeignKey(CounterTicketBatch,on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)

class CounterTicketChannelSend(models.Model):
    request_id=models.UUIDField(unique=True)
    batch=models.ForeignKey(CounterTicketBatch,on_delete=models.PROTECT,related_name='channel_sends')
    channel=models.CharField(max_length=12,choices=[('whatsapp','WhatsApp'),('zalo','Zalo'),('line','LINE')])
    recipient=models.CharField(max_length=200)
    message=models.TextField()
    output_hash=models.CharField(max_length=64)
    confirmed_by=models.ForeignKey('accounts.User',on_delete=models.PROTECT)
    confirmed_at=models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering=['-confirmed_at','-pk']

class SePayIntent(models.Model):
    id = models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    owner = models.ForeignKey('accounts.User',on_delete=models.PROTECT)
    booking_id = models.CharField(max_length=120)
    booking_code = models.CharField(max_length=120)
    booking_version = models.PositiveIntegerField()
    booking_fingerprint = models.CharField(max_length=64)
    code = models.CharField(max_length=40,unique=True)
    amount = models.DecimalField(max_digits=18,decimal_places=2)
    bank_code = models.CharField(max_length=64)
    gateway = models.CharField(max_length=64)
    account_number = models.CharField(max_length=64)
    account_name = models.CharField(max_length=160)
    mode = models.CharField(max_length=8,default='test')
    state = models.CharField(max_length=20,default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    paid_at = models.DateTimeField(null=True,blank=True)
    class Meta:
        constraints=[models.UniqueConstraint(fields=['booking_id'],condition=models.Q(state='pending'),name='one_pending_sepay_intent')]

class SePayTransaction(models.Model):
    transaction_id = models.CharField(max_length=64,primary_key=True)
    intent = models.ForeignKey(SePayIntent,null=True,blank=True,on_delete=models.PROTECT)
    amount = models.DecimalField(max_digits=18,decimal_places=2)
    gateway = models.CharField(max_length=64)
    account_number = models.CharField(max_length=64)
    content = models.TextField(blank=True)
    reference_code = models.CharField(max_length=160,blank=True)
    transaction_at = models.DateTimeField(null=True,blank=True)
    received_at = models.DateTimeField(auto_now_add=True)
    state = models.CharField(max_length=20,default='review')
    reason = models.CharField(max_length=240,blank=True)
    class Meta:
        constraints=[models.UniqueConstraint(fields=['intent'],condition=models.Q(state='applied'),name='one_applied_sepay_transaction')]

class CardFeeRate(models.Model):
    id = models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    scheme = models.CharField(max_length=16)
    origin = models.CharField(max_length=16)
    rate = models.DecimalField(max_digits=6,decimal_places=3)
    starts_on = models.DateField()
    ends_on = models.DateField(null=True,blank=True)
    active = models.BooleanField(default=True)
    note = models.CharField(max_length=500,blank=True)
    revision = models.PositiveIntegerField(default=1)
    updated_at = models.DateTimeField(auto_now=True)

class BookingCancellation(models.Model):
    booking_id=models.CharField(max_length=120,unique=True)
    booking_code=models.CharField(max_length=120)
    snapshot=models.JSONField()
    reason=models.CharField(max_length=500)
    resolution=models.CharField(max_length=16)
    reference=models.CharField(max_length=200,blank=True)
    retained_fee=models.DecimalField(max_digits=18,decimal_places=0,default=0)
    cancelled_by=models.ForeignKey('accounts.User',null=True,on_delete=models.SET_NULL)
    cancelled_at=models.DateTimeField(auto_now_add=True)
