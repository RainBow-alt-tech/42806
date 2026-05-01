from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html
from heritage_museum.admin_base import (
    BaseFullAdmin, 
    DataMaskMixin,
    ActionLogMixin,
    TabularInlineWithSoftDelete
)
from .models import CustomUser, Favorite
from .forms import CustomUserCreationForm, CustomUserChangeForm


class FavoriteInline(TabularInlineWithSoftDelete):
    model = Favorite
    extra = 0
    raw_id_fields = ('exhibit',)
    readonly_fields = ('created_at',)


@admin.register(CustomUser)
class CustomUserAdmin(BaseUserAdmin, DataMaskMixin, ActionLogMixin):
    form = CustomUserChangeForm
    add_form = CustomUserCreationForm
    model = CustomUser
    
    list_display = (
        'avatar_preview',
        'username', 
        'email_masked', 
        'first_name_masked', 
        'last_name_masked', 
        'is_staff', 
        'is_active',
        'favorite_count',
        'date_joined'
    )
    list_filter = ('is_staff', 'is_active', 'is_superuser', 'date_joined')
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        (_('Personal Info'), {
            'fields': (
                'first_name', 
                'last_name', 
                'email', 
                'avatar', 
                'bio', 
                'phone', 
                'address'
            )
        }),
        (_('Permissions'), {
            'fields': (
                'is_active', 
                'is_staff', 
                'is_superuser', 
                'groups', 
                'user_permissions'
            ),
        }),
        (_('Important Dates'), {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2'),
        }),
    )
    
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('-date_joined',)
    filter_horizontal = ('groups', 'user_permissions')
    readonly_fields = ('last_login', 'date_joined')
    
    prefetch_related_fields = ['favorites', 'comments', 'reviews']
    
    sensitive_fields = ['email', 'phone', 'first_name', 'last_name', 'address']
    
    inlines = [FavoriteInline]
    
    def avatar_preview(self, obj):
        if obj.avatar:
            return format_html(
                '<img src="{}" style="width: 40px; height: 40px; object-fit: cover; border-radius: 50%;" />',
                obj.avatar.url
            )
        return format_html(
            '<div style="width: 40px; height: 40px; background: #ddd; border-radius: 50%; display: flex; align-items: center; justify-content: center;">'
            '<i class="fas fa-user text-gray-500"></i>'
            '</div>'
        )
    avatar_preview.short_description = _('Avatar')
    
    def email_masked(self, obj):
        return self.mask_email(obj.email)
    email_masked.short_description = _('Email')
    email_masked.admin_order_field = 'email'
    
    def first_name_masked(self, obj):
        if not obj.first_name:
            return '-'
        if self.request.user.is_superuser:
            return obj.first_name
        return self.mask_name(obj.first_name)
    first_name_masked.short_description = _('First Name')
    
    def last_name_masked(self, obj):
        if not obj.last_name:
            return '-'
        if self.request.user.is_superuser:
            return obj.last_name
        return self.mask_name(obj.last_name)
    last_name_masked.short_description = _('Last Name')
    
    def favorite_count(self, obj):
        return obj.favorites.count()
    favorite_count.short_description = _('Favorites')
    
    def get_queryset(self, request):
        self.request = request
        qs = super().get_queryset(request)
        if self.prefetch_related_fields:
            qs = qs.prefetch_related(*self.prefetch_related_fields)
        return qs


@admin.register(Favorite)
class FavoriteAdmin(BaseFullAdmin):
    list_display = (
        'user', 
        'exhibit', 
        'created_at'
    )
    list_filter = ('created_at',)
    search_fields = ('user__username', 'exhibit__title')
    readonly_fields = ('created_at',)
    raw_id_fields = ('user', 'exhibit')
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)
    
    select_related_fields = ['user', 'exhibit']
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
