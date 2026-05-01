from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import Comment, CommentLike, Review, ReviewHelpful


class CommentLikeInline(admin.TabularInline):
    model = CommentLike
    extra = 0
    readonly_fields = ('created_at',)
    raw_id_fields = ('user',)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = (
        'get_author_name', 
        'content', 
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
    
    def get_author_name(self, obj):
        return obj.get_author_name()
    get_author_name.short_description = _('Author')
    get_author_name.admin_order_field = 'user__username'
    
    def approve_comments(self, request, queryset):
        updated = queryset.update(status='approved')
        self.message_user(request, _('Successfully approved %(count)d comment(s).') % {'count': updated})
    approve_comments.short_description = _('Approve selected comments')
    
    def reject_comments(self, request, queryset):
        updated = queryset.update(status='rejected')
        self.message_user(request, _('Successfully rejected %(count)d comment(s).') % {'count': updated})
    reject_comments.short_description = _('Reject selected comments')


@admin.register(CommentLike)
class CommentLikeAdmin(admin.ModelAdmin):
    list_display = ('comment', 'user', 'ip_address', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('comment__content', 'user__username')
    readonly_fields = ('created_at',)
    raw_id_fields = ('comment', 'user')
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)


class ReviewHelpfulInline(admin.TabularInline):
    model = ReviewHelpful
    extra = 0
    readonly_fields = ('created_at',)
    raw_id_fields = ('user',)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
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
        updated = queryset.update(status='approved')
        self.message_user(request, _('Successfully approved %(count)d review(s).') % {'count': updated})
    approve_reviews.short_description = _('Approve selected reviews')
    
    def reject_reviews(self, request, queryset):
        updated = queryset.update(status='rejected')
        self.message_user(request, _('Successfully rejected %(count)d review(s).') % {'count': updated})
    reject_reviews.short_description = _('Reject selected reviews')


@admin.register(ReviewHelpful)
class ReviewHelpfulAdmin(admin.ModelAdmin):
    list_display = ('review', 'user', 'is_helpful', 'created_at')
    list_filter = ('is_helpful', 'created_at')
    search_fields = ('review__title', 'user__username')
    readonly_fields = ('created_at',)
    raw_id_fields = ('review', 'user')
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)
