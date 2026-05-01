from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.contrib.contenttypes.models import ContentType
from django.http import HttpResponseRedirect
from django.utils.html import format_html


class BaseTimestampAdmin(admin.ModelAdmin):
    readonly_fields = ('created_at', 'updated_at')
    date_hierarchy = 'created_at'
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if hasattr(self.model, 'is_active'):
            self.list_filter = list(self.list_filter) + ['is_active'] if hasattr(self, 'list_filter') else ['is_active']
        return qs
    
    def get_list_display(self, request):
        display = list(super().get_list_display(request))
        if 'created_at' not in display and hasattr(self.model, 'created_at'):
            display.append('created_at')
        return display


class BaseAuditAdmin(BaseTimestampAdmin):
    readonly_fields = BaseTimestampAdmin.readonly_fields + (
        'created_by', 'updated_by',
    )
    
    def save_model(self, request, obj, form, change):
        if not change:
            if hasattr(obj, 'created_by'):
                obj.created_by = request.user
        if hasattr(obj, 'updated_by'):
            obj.updated_by = request.user
        super().save_model(request, obj, form, change)


class BaseSoftDeleteAdmin(BaseTimestampAdmin):
    list_filter = ('is_active',) + BaseTimestampAdmin.list_filter if hasattr(BaseTimestampAdmin, 'list_filter') else ('is_active',)
    actions = ['soft_delete_selected', 'restore_selected']
    
    def soft_delete_selected(self, request, queryset):
        count = queryset.update(is_active=False)
        self.message_user(request, _('Successfully soft-deleted %(count)d item(s).') % {'count': count})
    soft_delete_selected.short_description = _('Soft delete selected items')
    
    def restore_selected(self, request, queryset):
        count = queryset.update(is_active=True)
        self.message_user(request, _('Successfully restored %(count)d item(s).') % {'count': count})
    restore_selected.short_description = _('Restore selected items')


class BaseReviewAdmin(BaseTimestampAdmin):
    list_filter = ('status', 'created_at')
    list_editable = ('status',)
    actions = ['approve_selected', 'reject_selected']
    
    def approve_selected(self, request, queryset):
        from heritage_museum.constants import ReviewStatusChoices
        count = queryset.update(status=ReviewStatusChoices.APPROVED)
        self.message_user(request, _('Successfully approved %(count)d item(s).') % {'count': count})
    approve_selected.short_description = _('Approve selected items')
    
    def reject_selected(self, request, queryset):
        from heritage_museum.constants import ReviewStatusChoices
        count = queryset.update(status=ReviewStatusChoices.REJECTED)
        self.message_user(request, _('Successfully rejected %(count)d item(s).') % {'count': count})
    reject_selected.short_description = _('Reject selected items')


class BaseOptimizedAdmin(admin.ModelAdmin):
    select_related_fields = []
    prefetch_related_fields = []
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if self.select_related_fields:
            qs = qs.select_related(*self.select_related_fields)
        if self.prefetch_related_fields:
            qs = qs.prefetch_related(*self.prefetch_related_fields)
        return qs


class DataMaskMixin:
    sensitive_fields = []
    
    def mask_email(self, value):
        if not value or '@' not in value:
            return value
        name, domain = value.split('@')
        if len(name) <= 2:
            masked_name = name[0] + '*' * (len(name) - 1)
        else:
            masked_name = name[0] + '***' + name[-1]
        return f"{masked_name}@{domain}"
    
    def mask_phone(self, value):
        if not value or len(value) < 4:
            return value
        return value[:3] + '****' + value[-4:]
    
    def mask_name(self, value):
        if not value:
            return value
        if len(value) <= 2:
            return value[0] + '*'
        return value[0] + '**' + value[-1]
    
    def get_sensitive_field_masker(self, field_name):
        maskers = {
            'email': self.mask_email,
            'phone': self.mask_phone,
            'phone_number': self.mask_phone,
            'name': self.mask_name,
            'first_name': self.mask_name,
            'last_name': self.mask_name,
            'address': lambda x: '***' if x else '',
        }
        for key, masker in maskers.items():
            if key in field_name.lower():
                return masker
        return None
    
    def get_list_display(self, request):
        display = list(super().get_list_display(request))
        if request.user.is_superuser:
            return display
        
        for i, field in enumerate(display):
            if field in self.sensitive_fields:
                masker = self.get_sensitive_field_masker(field)
                if masker:
                    method_name = f'masked_{field}'
                    setattr(
                        self.__class__,
                        method_name,
                        property(lambda self, obj, f=field, m=masker: m(getattr(obj, f, ''))),
                    )
                    display[i] = method_name
        
        return display


class ActionLogMixin:
    def log_action(self, request, obj, action, change_message=None):
        from django.contrib.admin.models import LogEntry, ADDITION, CHANGE, DELETION
        from django.contrib.contenttypes.models import ContentType
        
        action_flag = {
            'add': ADDITION,
            'change': CHANGE,
            'delete': DELETION,
        }.get(action, CHANGE)
        
        LogEntry.objects.log_action(
            user_id=request.user.pk,
            content_type_id=ContentType.objects.get_for_model(obj).pk,
            object_id=obj.pk,
            object_repr=str(obj),
            action_flag=action_flag,
            change_message=change_message or '',
        )
    
    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        action = 'change' if change else 'add'
        change_message = f"{'Updated' if change else 'Created'} {obj}"
        self.log_action(request, obj, action, change_message)
    
    def delete_model(self, request, obj):
        self.log_action(request, obj, 'delete', f"Deleted {obj}")
        super().delete_model(request, obj)


class BaseFullAdmin(BaseOptimizedAdmin, BaseAuditAdmin, DataMaskMixin, ActionLogMixin):
    pass


class InlineSoftDeleteMixin:
    readonly_fields = ('is_active',)
    
    def has_delete_permission(self, request, obj=None):
        return False


class TabularInlineWithSoftDelete(admin.TabularInline, InlineSoftDeleteMixin):
    pass


class StackedInlineWithSoftDelete(admin.StackedInline, InlineSoftDeleteMixin):
    pass


class ReadOnlyAdminMixin:
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False
