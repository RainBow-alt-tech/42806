from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html
from heritage_museum.admin_base import (
    BaseFullAdmin, 
    BaseSoftDeleteAdmin,
    BaseReviewAdmin,
    TabularInlineWithSoftDelete
)
from .models import (
    Exhibit, 
    Category, 
    Tag, 
    HeritageArea, 
    Inheritor, 
    ExhibitImage, 
    ProcessStep
)


class ExhibitImageInline(TabularInlineWithSoftDelete):
    model = ExhibitImage
    extra = 0
    readonly_fields = ('created_at',)
    fields = ('image', 'caption', 'is_cover', 'is_360', 'sort_order')


class ProcessStepInline(TabularInlineWithSoftDelete):
    model = ProcessStep
    extra = 0
    fields = ('step_number', 'title', 'description', 'image', 'video_url')


@admin.register(Category)
class CategoryAdmin(BaseSoftDeleteAdmin, BaseFullAdmin):
    list_display = (
        'name', 
        'slug', 
        'parent', 
        'is_active', 
        'sort_order', 
        'exhibit_count',
        'created_at'
    )
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    ordering = ('sort_order', 'name')
    list_editable = ('is_active', 'sort_order')
    readonly_fields = ('created_at', 'updated_at')
    
    select_related_fields = ['parent']
    prefetch_related_fields = ['children']
    
    def exhibit_count(self, obj):
        return obj.exhibits.count()
    exhibit_count.short_description = _('Exhibits')


@admin.register(Tag)
class TagAdmin(BaseFullAdmin):
    list_display = ('name', 'slug', 'color', 'tag_color_preview', 'exhibit_count', 'created_at')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('created_at',)
    ordering = ('name',)
    
    prefetch_related_fields = ['exhibits']
    
    def tag_color_preview(self, obj):
        return format_html(
            '<div style="width: 24px; height: 24px; background-color: {}; border-radius: 4px;"></div>',
            obj.color
        )
    tag_color_preview.short_description = _('Color Preview')
    
    def exhibit_count(self, obj):
        return obj.exhibits.count()
    exhibit_count.short_description = _('Exhibits')


@admin.register(HeritageArea)
class HeritageAreaAdmin(BaseSoftDeleteAdmin, BaseFullAdmin):
    list_display = (
        'name', 
        'province', 
        'city', 
        'inheritor_count',
        'exhibit_count',
        'created_at'
    )
    list_filter = ('province', 'city', 'created_at')
    search_fields = ('name', 'province', 'city', 'description')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('province', 'city', 'name')
    
    prefetch_related_fields = ['inheritors', 'exhibits']
    
    def inheritor_count(self, obj):
        return obj.inheritors.count()
    inheritor_count.short_description = _('Inheritors')
    
    def exhibit_count(self, obj):
        return obj.exhibits.count()
    exhibit_count.short_description = _('Exhibits')


@admin.register(Inheritor)
class InheritorAdmin(BaseSoftDeleteAdmin, BaseFullAdmin):
    list_display = (
        'name', 
        'gender', 
        'title', 
        'area', 
        'is_active', 
        'exhibit_count',
        'created_at'
    )
    list_filter = ('gender', 'is_active', 'created_at')
    search_fields = ('name', 'title', 'biography', 'achievements')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('name',)
    list_editable = ('is_active',)
    raw_id_fields = ('area',)
    
    select_related_fields = ['area']
    prefetch_related_fields = ['exhibits']
    
    sensitive_fields = ['contact_info']
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('name', 'gender', 'birth_date', 'avatar', 'title')
        }),
        (_('Biography'), {
            'fields': ('biography', 'achievements'),
            'classes': ('collapse',)
        }),
        (_('Location'), {
            'fields': ('area', 'contact_info')
        }),
        (_('Status'), {
            'fields': ('is_active',)
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def exhibit_count(self, obj):
        return obj.exhibits.count()
    exhibit_count.short_description = _('Exhibits')


@admin.register(Exhibit)
class ExhibitAdmin(BaseSoftDeleteAdmin, BaseFullAdmin):
    list_display = (
        'title', 
        'slug', 
        'category', 
        'status', 
        'featured', 
        'view_count', 
        'like_count',
        'created_at'
    )
    list_filter = (
        'status', 
        'featured', 
        'is_360_view', 
        'category', 
        'created_at'
    )
    search_fields = (
        'title', 
        'description', 
        'content', 
        'materials', 
        'techniques'
    )
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = (
        'view_count', 
        'like_count', 
        'created_at', 
        'updated_at',
        'created_by',
    )
    filter_horizontal = ('tags', 'inheritors')
    raw_id_fields = ('category', 'area', 'created_by')
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)
    list_editable = ('status', 'featured')
    inlines = [ExhibitImageInline, ProcessStepInline]
    
    select_related_fields = ['category', 'area', 'created_by']
    prefetch_related_fields = ['tags', 'inheritors', 'images', 'process_steps']
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': (
                'title', 
                'slug', 
                'description', 
                'content', 
                'cover_image',
                'category',
                'tags',
                'inheritors',
                'area'
            )
        }),
        (_('Technical Details'), {
            'fields': (
                'materials', 
                'techniques', 
                'dimensions', 
                'year_created',
                'historical_context',
                'cultural_significance'
            ),
            'classes': ('collapse',)
        }),
        (_('Publishing'), {
            'fields': (
                'status', 
                'featured', 
                'is_360_view', 
                'sort_order',
                'created_by'
            )
        }),
        (_('Statistics'), {
            'fields': (
                'view_count', 
                'like_count', 
                'created_at', 
                'updated_at'
            ),
            'classes': ('collapse',)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(ExhibitImage)
class ExhibitImageAdmin(BaseFullAdmin):
    list_display = (
        'exhibit', 
        'image_preview', 
        'caption', 
        'is_cover', 
        'is_360', 
        'sort_order', 
        'created_at'
    )
    list_filter = ('is_cover', 'is_360', 'created_at')
    search_fields = ('exhibit__title', 'caption')
    readonly_fields = ('created_at',)
    raw_id_fields = ('exhibit',)
    ordering = ('exhibit', 'sort_order')
    list_editable = ('is_cover', 'is_360', 'sort_order')
    
    select_related_fields = ['exhibit']
    
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="width: 60px; height: 40px; object-fit: cover; border-radius: 4px;" />',
                obj.image.url
            )
        return '-'
    image_preview.short_description = _('Preview')


@admin.register(ProcessStep)
class ProcessStepAdmin(BaseFullAdmin):
    list_display = ('exhibit', 'step_number', 'title', 'has_image', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('exhibit__title', 'title', 'description')
    readonly_fields = ('created_at',)
    raw_id_fields = ('exhibit',)
    ordering = ('exhibit', 'step_number')
    
    select_related_fields = ['exhibit']
    
    def has_image(self, obj):
        return bool(obj.image)
    has_image.boolean = True
    has_image.short_description = _('Has Image')
