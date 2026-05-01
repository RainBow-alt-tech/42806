from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import (
    Exhibit, 
    Category, 
    Tag, 
    HeritageArea, 
    Inheritor, 
    ExhibitImage, 
    ProcessStep
)


class ExhibitImageInline(admin.TabularInline):
    model = ExhibitImage
    extra = 0
    readonly_fields = ('created_at',)


class ProcessStepInline(admin.TabularInline):
    model = ProcessStep
    extra = 0


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'parent', 'is_active', 'sort_order', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('sort_order', 'name')
    list_editable = ('is_active', 'sort_order')


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'color', 'created_at')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('created_at',)
    ordering = ('name',)


@admin.register(HeritageArea)
class HeritageAreaAdmin(admin.ModelAdmin):
    list_display = ('name', 'province', 'city', 'created_at')
    list_filter = ('province', 'city')
    search_fields = ('name', 'province', 'city', 'description')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('province', 'city', 'name')


@admin.register(Inheritor)
class InheritorAdmin(admin.ModelAdmin):
    list_display = ('name', 'gender', 'title', 'area', 'is_active', 'created_at')
    list_filter = ('gender', 'is_active', 'created_at')
    search_fields = ('name', 'title', 'biography', 'achievements')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('name',)
    raw_id_fields = ('area',)
    list_editable = ('is_active',)


@admin.register(Exhibit)
class ExhibitAdmin(admin.ModelAdmin):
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
        'updated_at'
    )
    filter_horizontal = ('tags', 'inheritors')
    raw_id_fields = ('category', 'area', 'created_by')
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)
    list_editable = ('status', 'featured')
    inlines = [ExhibitImageInline, ProcessStepInline]
    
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
class ExhibitImageAdmin(admin.ModelAdmin):
    list_display = ('exhibit', 'caption', 'is_cover', 'is_360', 'sort_order', 'created_at')
    list_filter = ('is_cover', 'is_360', 'created_at')
    search_fields = ('exhibit__title', 'caption')
    readonly_fields = ('created_at',)
    raw_id_fields = ('exhibit',)
    ordering = ('exhibit', 'sort_order')
    list_editable = ('is_cover', 'is_360', 'sort_order')


@admin.register(ProcessStep)
class ProcessStepAdmin(admin.ModelAdmin):
    list_display = ('exhibit', 'step_number', 'title', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('exhibit__title', 'title', 'description')
    readonly_fields = ('created_at',)
    raw_id_fields = ('exhibit',)
    ordering = ('exhibit', 'step_number')
