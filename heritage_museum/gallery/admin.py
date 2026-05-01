from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import ExhibitionHall, Exhibition, VirtualTour, TourSpot


class TourSpotInline(admin.TabularInline):
    model = TourSpot
    extra = 0
    raw_id_fields = ('linked_exhibit',)


@admin.register(ExhibitionHall)
class ExhibitionHallAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'floor', 'is_active', 'sort_order', 'created_at')
    list_filter = ('is_active', 'floor', 'created_at')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('floor', 'sort_order', 'name')
    list_editable = ('is_active', 'sort_order')


@admin.register(Exhibition)
class ExhibitionAdmin(admin.ModelAdmin):
    list_display = (
        'title', 
        'slug', 
        'hall', 
        'category', 
        'status', 
        'featured', 
        'view_count',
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


@admin.register(VirtualTour)
class VirtualTourAdmin(admin.ModelAdmin):
    list_display = ('title', 'exhibition', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('title', 'description', 'exhibition__title')
    readonly_fields = ('created_at', 'updated_at')
    raw_id_fields = ('exhibition',)
    ordering = ('-created_at',)
    inlines = [TourSpotInline]


@admin.register(TourSpot)
class TourSpotAdmin(admin.ModelAdmin):
    list_display = ('name', 'virtual_tour', 'x_position', 'y_position', 'sort_order', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name', 'description', 'virtual_tour__title')
    readonly_fields = ('created_at',)
    raw_id_fields = ('virtual_tour', 'linked_exhibit')
    ordering = ('virtual_tour', 'sort_order')
    list_editable = ('sort_order',)
