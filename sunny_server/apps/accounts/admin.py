from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User
from django.contrib.auth.models import Group
from django.contrib.auth.admin import GroupAdmin
@admin.register(User)
class SunnyUserAdmin(UserAdmin):
    def protected(self,request,obj):
        return obj is not None and not request.user.is_superuser and (obj.is_superuser or obj.is_staff or obj.role in ('admin','operator') or obj.user_permissions.exists() or obj.groups.exists())
    def get_queryset(self,request):
        queryset=super().get_queryset(request)
        if not request.user.is_superuser:
            queryset=queryset.filter(is_superuser=False,is_staff=False,user_permissions__isnull=True,groups__isnull=True).exclude(role__in=['admin','operator']).distinct()
        return queryset
    def delete_queryset(self,request,queryset):
        from django.core.exceptions import PermissionDenied
        if any(self.protected(request,obj) for obj in queryset):raise PermissionDenied
        return super().delete_queryset(request,queryset)
    def has_change_permission(self,request,obj=None):
        return not self.protected(request,obj) and super().has_change_permission(request,obj)
    def has_delete_permission(self,request,obj=None):
        return not self.protected(request,obj) and super().has_delete_permission(request,obj)
    def has_view_permission(self,request,obj=None):
        return not self.protected(request,obj) and super().has_view_permission(request,obj)
    fieldsets = UserAdmin.fieldsets + (('Sunny',{'fields':('role','agency')}),)
    add_fieldsets = UserAdmin.add_fieldsets + (('Sunny',{'fields':('role','agency')}),)
    list_display = ('username','role','agency','is_active','is_staff')
    def get_readonly_fields(self,request,obj=None):
        # Prevent delegated user editing from silently granting superuser/full workspace.
        if request.user.is_superuser: return ()
        return ('is_superuser','is_staff','groups','user_permissions','role','agency')

admin.site.unregister(Group)
@admin.register(Group)
class SunnyGroupAdmin(GroupAdmin):
    def assignable(self,request):
        from django.contrib.auth.models import Permission
        if not hasattr(request,'_sunny_assignable_permissions'):
            request._sunny_assignable_permissions=[p.pk for p in Permission.objects.select_related('content_type') if request.user.has_perm(p.content_type.app_label+'.'+p.codename)]
        return request._sunny_assignable_permissions
    def get_queryset(self,request):
        queryset=super().get_queryset(request)
        if not request.user.is_superuser:
            from django.db.models import Q
            from django.contrib.auth.models import Permission
            queryset=queryset.exclude(Q(user__is_superuser=True)|Q(user__is_staff=True)|Q(user__role__in=['admin','operator']))
            queryset=queryset.exclude(permissions__in=Permission.objects.exclude(pk__in=self.assignable(request))).distinct()
        return queryset
    def formfield_for_manytomany(self,db_field,request,**kwargs):
        if db_field.name=='permissions' and not request.user.is_superuser:
            from django.contrib.auth.models import Permission
            # Delegated group managers may only assign permissions they themselves hold.
            kwargs['queryset']=Permission.objects.filter(pk__in=self.assignable(request))
        return super().formfield_for_manytomany(db_field,request,**kwargs)
