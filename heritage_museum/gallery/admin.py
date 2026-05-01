from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html
from heritage_museum.admin_base import (
    BaseFullAdmin, 
    BaseSoftDeleteAdmin,
    TabularInlineWithSoftDelete
)
from .models import ExhibitionHall, Exhibition, VirtualTour, TourSpot


class TourSpotInline(TabularInlineWithSoftDelete):
    model = TourSpot
    extra = 0
    raw_id_fields = ('linked_exhibit',)
    readonly_fields = ('created_at',)
    fields = ('name', 'description', 'x_position', 'y_position', 'linked_exhibit', 'linked_url', 'sort_order')


@admin.register(ExhibitionHall)
class ExhibitionHallAdmin(BaseSoftDeleteAdmin, BaseFullAdmin):
    list_display = (
        'name', 
        'slug', 
        'floor', 
        'is_active', 
        'sort_order', 
        'exhibition_count',
        'created_at'
    )
    list_filter = ('is_active', 'floor', 'created_at')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('floor', 'sort_order', 'name')
    list_editable = ('is_active', 'sort_order')
    
    prefetch_related_fields = ['exhibitions']
    
    def exhibition_count(self, obj):
        return obj.exhibitions.count()
    exhibition_count.short_description = _('Exhibitions')


@admin.register(Exhibition)
class ExhibitionAdmin(BaseSoftDeleteAdmin, BaseFullAdmin):
    list_display = (
        'title', 
        'slug', 
        'hall', 
        'category', 
        'status', 
        'featured', 
        'view_count',
        'exhibit_count',
        'created_at'
    )
    list_filter = (
        'status', 
        'featured', 
        'hall', 
        'category', 
        'created_at'
    )
    search_fields = ('title', 'description', 'content', 'curator')
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('view_count', 'created_at', 'updated_at')
    filter_horizontal = ('exhibits',)
    raw_id_fields = ('hall', 'category')
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)
    list_editable = ('status', 'featured')
    
    select_related_fields = ['hall', 'category']
    prefetch_related_fields = ['exhibits', 'virtual_tour']
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': (
                'title', 
                'slug', 
                'description', 
                'content', 
                'cover_image',
                'hall',
                'category',
                'exhibits'
            )
        }),
        (_('Schedule'), {
            'fields': ('start_date', 'end_date', 'curator'),
            'classes': ('collapse',)
        }),
        (_('Publishing'), {
            'fields': ('status', 'featured', 'sort_order')
        }),
        (_('Statistics'), {
            'fields': ('view_count', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def exhibit_count(self, obj):
        return obj.exhibits.count()
    exhibit_count.short_description = _('Exhibits')


@admin.register(VirtualTour)
class VirtualTourAdmin(BaseFullAdmin):
    list_display = (
        'title', 
        'exhibition', 
        'is_active', 
        'spot_count',
        'created_at'
    )
    list_filter = ('is_active', 'created_at')
    search_fields = ('title', 'description', 'exhibition__title')
    readonly_fields = ('created_at', 'updated_at')
    raw_id_fields = ('exhibition',)
    ordering = ('-created_at',)
    inlines = [TourSpotInline]
    
    select_related_fields = ['exhibition']
    prefetch_related_fields = ['spots']
    
    def spot_count(self, obj):
        return obj.spots.count()
    spot_count.short_description = _('Spots')


@admin.register(TourSpot)
class TourSpotAdmin(BaseFullAdmin):
    list_display = (
        'name', 
        'virtual_tour', 
        'position_preview', 
        'sort_order', 
        'created_at'
    )
    list_filter = ('created_at',)
    search_fields = ('name', 'description', 'virtual_tour__title')
    readonly_fields = ('created_at',)
    raw_id_fields = ('virtual_tour', 'linked_exhibit')
    ordering = ('virtual_tour', 'sort_order')
    list_editable = ('sort_order',)
    
    select_related_fields = ['virtual_tour', 'linked_exhibit']
    
    def position_preview(self, obj):
        return format_html(
            '<span style="font-family: monospace; background: #f0f0f0; padding: 2px 8px; border-radius: 4px;">X: {:.2f}, Y: {:.2f}</span>',
            obj.x_position, 
            obj.y_position
        )
    position_preview.short_description = _('Position')
