from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import AuditLog

@receiver(post_save,sender='admin.LogEntry')
def admin_activity(sender,instance,created,raw=False,**kwargs):
    if created and not raw:
        verb={1:'Thêm',2:'Sửa',3:'Xóa'}.get(instance.action_flag,'Cập nhật')
        AuditLog.objects.create(user_id=instance.user_id,action='admin.change',details=verb+' · '+instance.object_repr[:200],target='/admin/')

@receiver(post_save,sender='online.CartOrder')
def online_activity(sender,instance,created,raw=False,update_fields=None,**kwargs):
    if raw:return
    if created:action='online.new';label='Đơn online mới — chưa thanh toán'
    elif update_fields and 'status' in update_fields:action='online.'+instance.status;label='Đơn online: '+{'paid':'Đã thanh toán','cancelled':'Đã hủy','pending':'Chờ thanh toán'}.get(instance.status,instance.status)
    elif update_fields and 'cash_requested_at' in update_fields:action='online.cash_request';label='Khách yêu cầu giao vé / thu tiền mặt'
    else:return
    AuditLog.objects.create(action=action,details=label+' · '+instance.code,target='/online/staff/cart/'+str(instance.pk)+'/')
