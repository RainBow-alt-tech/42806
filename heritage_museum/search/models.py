from django.db import models
from django.utils.translation import gettext_lazy as _
from users.models import CustomUser


class SearchHistory(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='search_history', null=True, blank=True)
    query = models.CharField(_('search query'), max_length=500)
    search_type = models.CharField(_('search type'), max_length=50, default='all')
    filters = models.JSONField(_('filters'), default=dict, blank=True)
    results_count = models.IntegerField(_('results count'), default=0)
    ip_address = models.GenericIPAddressField(_('IP address'), null=True, blank=True)
    user_agent = models.TextField(_('user agent'), blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('search history')
        verbose_name_plural = _('search history')
        ordering = ['-created_at']
        db_table = 'search_history'
    
    def __str__(self):
        return f"Search: {self.query} at {self.created_at}"


class HotSearch(models.Model):
    query = models.CharField(_('search query'), max_length=500, unique=True)
    search_count = models.IntegerField(_('search count'), default=0)
    is_active = models.BooleanField(_('is active'), default=True)
    sort_order = models.IntegerField(_('sort order'), default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('hot search')
        verbose_name_plural = _('hot searches')
        ordering = ['sort_order', '-search_count']
        db_table = 'hot_search'
    
    def __str__(self):
        return f"{self.query} ({self.search_count} searches)"
    
    def increment_count(self):
        self.search_count += 1
        self.save(update_fields=['search_count'])


class SearchSuggestion(models.Model):
    text = models.CharField(_('suggestion text'), max_length=200)
    category = models.CharField(_('category'), max_length=50, blank=True)
    is_active = models.BooleanField(_('is active'), default=True)
    sort_order = models.IntegerField(_('sort order'), default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('search suggestion')
        verbose_name_plural = _('search suggestions')
        ordering = ['sort_order', 'text']
        db_table = 'search_suggestion'
    
    def __str__(self):
        return self.text
