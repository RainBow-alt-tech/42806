from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from heritage_museum.admin_base import (
    BaseFullAdmin, 
    BaseReviewAdmin,
    TabularInlineWithSoftDelete
)
from .models import Comment, CommentLike, Review, ReviewHelpful


class CommentLikeInline(TabularInlineWithSoftDelete):
    model = CommentLike
    extra = 0
    readonly_fields = ('created_at', 'ip_address')
    raw_id_fields = ('user',)


@admin.register(Comment)
class CommentAdmin(BaseReviewAdmin, BaseFullAdmin):
    list_display = (
        'get_author_name_masked', 
        'content_preview', 
        'exhibit', 
        'exhibition', 
        'parent',
        'status', 
        'like_count', 
        'created_at'
    )
    list_filter = (
        'status', 
        'is_anonymous', 
        'created_at'
    )
    search_fields = (
        'content', 
        'guest_name', 
        'guest_email', 
        'user__username',
        'exhibit__title'
    )
    readonly_fields = (
        'like_count', 
        'ip_address', 
        'user_agent', 
        'created_at', 
        'updated_at'
    )
    raw_id_fields = ('user', 'exhibit', 'exhibition', 'parent')
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)
    list_editable = ('status',)
    inlines = [CommentLikeInline]
    
    select_related_fields = ['user', 'exhibit', 'exhibition', 'parent']
    prefetch_related_fields = ['likes', 'replies']
    
    sensitive_fields = ['guest_email', 'user_agent', 'ip_address']
    
    actions = ['approve_comments', 'reject_comments']
    
    fieldsets = (
        (_('Content'), {
            'fields': ('content', 'rating')
        }),
        (_('Author'), {
            'fields': ('user', 'guest_name', 'guest_email', 'is_anonymous')
        }),
        (_('Context'), {
            'fields': ('exhibit', 'exhibition', 'parent')
        }),
        (_('Status'), {
            'fields': ('status', 'like_count')
        }),
        (_('Technical'), {
            'fields': ('ip_address', 'user_agent', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_author_name_masked(self, obj):
        name = obj.get_author_name()
        if obj.guest_email:
            return self.mask_email(obj.guest_email)
        return name
    get_author_name_masked.short_description = _('Author')
    get_author_name_masked.admin_order_field = 'user__username'
    
    def content_preview(self, obj):
        return obj.content[:100] + '...' if len(obj.content) > 100 else obj.content
    content_preview.short_description = _('Content')
    
    def approve_comments(self, request, queryset):
        from heritage_museum.constants import ReviewStatusChoices
        updated = queryset.update(status=ReviewStatusChoices.APPROVED)
        self.message_user(request, _('Successfully approved %(count)d comment(s).') % {'count': updated})
    approve_comments.short_description = _('Approve selected comments')
    
    def reject_comments(self, request, queryset):
        from heritage_museum.constants import ReviewStatusChoices
        updated = queryset.update(status=ReviewStatusChoices.REJECTED)
        self.message_user(request, _('Successfully rejected %(count)d comment(s).') % {'count': updated})
    reject_comments.short_description = _('Reject selected comments')


@admin.register(CommentLike)
class CommentLikeAdmin(BaseFullAdmin):
    list_display = ('comment', 'user', 'ip_address_masked', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('comment__content', 'user__username')
    readonly_fields = ('created_at', 'ip_address')
    raw_id_fields = ('comment', 'user')
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)
    
    select_related_fields = ['comment', 'user']
    
    sensitive_fields = ['ip_address']
    
    def ip_address_masked(self, obj):
        if obj.ip_address:
            parts = obj.ip_address.split('.')
            if len(parts) == 4:
                return f"{parts[0]}.{parts[1]}.***.***"
            return obj.ip_address
        return '-'
    ip_address_masked.short_description = _('IP Address')


class ReviewHelpfulInline(TabularInlineWithSoftDelete):
    model = ReviewHelpful
    extra = 0
    readonly_fields = ('created_at',)
    raw_id_fields = ('user',)


@admin.register(Review)
class ReviewAdmin(BaseReviewAdmin, BaseFullAdmin):
    list_display = (
        'title', 
        'user', 
        'exhibit', 
        'rating', 
        'status', 
        'helpful_count',
        'created_at'
    )
    list_filter = (
        'status', 
        'rating', 
        'is_verified', 
        'created_at'
    )
    search_fields = (
        'title', 
        'content', 
        'user__username',
        'exhibit__title'
    )
    readonly_fields = (
        'helpful_count', 
        'created_at', 
        'updated_at'
    )
    raw_id_fields = ('user', 'exhibit')
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)
    list_editable = ('status',)
    inlines = [ReviewHelpfulInline]
    
    select_related_fields = ['user', 'exhibit']
    prefetch_related_fields = ['helpful_votes']
    
    actions = ['approve_reviews', 'reject_reviews']
    
    fieldsets = (
        (_('Content'), {
            'fields': ('title', 'content', 'rating')
        }),
        (_('Relationships'), {
            'fields': ('user', 'exhibit')
        }),
        (_('Status'), {
            'fields': ('status', 'is_verified', 'helpful_count')
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def approve_reviews(self, request, queryset):
        from heritage_museum.constants import ReviewStatusChoices
        updated = queryset.update(status=ReviewStatusChoices.APPROVED)
        self.message_user(request, _('Successfully approved %(count)d review(s).') % {'count': updated})
    approve_reviews.short_description = _('Approve selected reviews')
    
    def reject_reviews(self, request, queryset):
        from heritage_museum.constants import ReviewStatusChoices
        updated = queryset.update(status=ReviewStatusChoices.REJECTED)
        self.message_user(request, _('Successfully rejected %(count)d review(s).') % {'count': updated})
    reject_reviews.short_description = _('Reject selected reviews')


@admin.register(ReviewHelpful)
class ReviewHelpfulAdmin(BaseFullAdmin):
    list_display = ('review', 'user', 'is_helpful', 'created_at')
    list_filter = ('is_helpful', 'created_at')
    search_fields = ('review__title', 'user__username')
    readonly_fields = ('created_at',)
    raw_id_fields = ('review', 'user')
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)
    
    select_related_fields = ['review', 'user']
