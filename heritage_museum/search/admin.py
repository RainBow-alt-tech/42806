from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import SearchHistory, HotSearch, SearchSuggestion


@admin.register(SearchHistory)
class SearchHistoryAdmin(admin.ModelAdmin):
    list_display = ('query', 'user', 'search_type', 'results_count', 'ip_address', 'created_at')
    list_filter = ('search_type', 'created_at')
    search_fields = ('query', 'user__username', 'ip_address')
    readonly_fields = ('created_at',)
    raw_id_fields = ('user',)
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)
    
    fieldsets = (
        (_('Search Info'), {
            'fields': ('query', 'search_type', 'filters', 'results_count')
        }),
        (_('User Info'), {
            'fields': ('user', 'ip_address', 'user_agent')
        }),
        (_('Timestamps'), {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(HotSearch)
class HotSearchAdmin(admin.ModelAdmin):
    list_display = ('query', 'search_count', 'is_active', 'sort_order', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('query',)
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('sort_order', '-search_count')
    list_editable = ('is_active', 'sort_order')
    
    fieldsets = (
        (_('Basic Info'), {
            'fields': ('query', 'search_count')
        }),
        (_('Display'), {
            'fields': ('is_active', 'sort_order')
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(SearchSuggestion)
class SearchSuggestionAdmin(admin.ModelAdmin):
    list_display = ('text', 'category', 'is_active', 'sort_order', 'created_at')
    list_filter = ('category', 'is_active', 'created_at')
    search_fields = ('text', 'category')
    readonly_fields = ('created_at',)
    ordering = ('sort_order', 'text')
    list_editable = ('is_active', 'sort_order')
