from django.db import models
from django.utils.translation import gettext_lazy as _
from users.models import CustomUser
from exhibits.models import Exhibit
from gallery.models import Exhibition


class Comment(models.Model):
    STATUS_CHOICES = [
        ('pending', _('Pending Review')),
        ('approved', _('Approved')),
        ('rejected', _('Rejected')),
    ]
    
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='comments', null=True, blank=True)
    guest_name = models.CharField(_('guest name'), max_length=100, blank=True)
    guest_email = models.EmailField(_('guest email'), blank=True)
    content = models.TextField(_('content'))
    rating = models.IntegerField(_('rating'), null=True, blank=True, choices=[(i, i) for i in range(1, 6)])
    
    exhibit = models.ForeignKey(Exhibit, on_delete=models.CASCADE, related_name='comments', null=True, blank=True)
    exhibition = models.ForeignKey(Exhibition, on_delete=models.CASCADE, related_name='comments', null=True, blank=True)
    
    parent = models.ForeignKey('self', on_delete=models.CASCADE, related_name='replies', null=True, blank=True)
    
    status = models.CharField(_('status'), max_length=20, choices=STATUS_CHOICES, default='pending')
    ip_address = models.GenericIPAddressField(_('IP address'), null=True, blank=True)
    user_agent = models.TextField(_('user agent'), blank=True)
    
    like_count = models.IntegerField(_('like count'), default=0)
    is_anonymous = models.BooleanField(_('is anonymous'), default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('comment')
        verbose_name_plural = _('comments')
        ordering = ['-created_at']
        db_table = 'comment'
    
    def __str__(self):
        if self.user:
            return f"Comment by {self.user.username} on {self.created_at}"
        return f"Comment by {self.guest_name or 'Anonymous'} on {self.created_at}"
    
    def get_author_name(self):
        if self.is_anonymous:
            return _('Anonymous')
        if self.user:
            return self.user.get_full_name() or self.user.username
        return self.guest_name or _('Guest')


class CommentLike(models.Model):
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, related_name='likes')
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='comment_likes', null=True, blank=True)
    ip_address = models.GenericIPAddressField(_('IP address'), null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('comment like')
        verbose_name_plural = _('comment likes')
        unique_together = ['comment', 'user']
        db_table = 'comment_like'
    
    def __str__(self):
        if self.user:
            return f"{self.user.username} liked comment {self.comment.id}"
        return f"IP {self.ip_address} liked comment {self.comment.id}"


class Review(models.Model):
    STATUS_CHOICES = [
        ('pending', _('Pending Review')),
        ('approved', _('Approved')),
        ('rejected', _('Rejected')),
    ]
    
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='reviews')
    exhibit = models.ForeignKey(Exhibit, on_delete=models.CASCADE, related_name='reviews')
    title = models.CharField(_('title'), max_length=200)
    content = models.TextField(_('content'))
    rating = models.IntegerField(_('rating'), choices=[(i, i) for i in range(1, 6)])
    status = models.CharField(_('status'), max_length=20, choices=STATUS_CHOICES, default='pending')
    helpful_count = models.IntegerField(_('helpful count'), default=0)
    is_verified = models.BooleanField(_('is verified'), default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('review')
        verbose_name_plural = _('reviews')
        unique_together = ['user', 'exhibit']
        ordering = ['-created_at']
        db_table = 'review'
    
    def __str__(self):
        return f"Review by {self.user.username} for {self.exhibit.title}"


class ReviewHelpful(models.Model):
    review = models.ForeignKey(Review, on_delete=models.CASCADE, related_name='helpful_votes')
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='helpful_votes')
    is_helpful = models.BooleanField(_('is helpful'), default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('review helpful vote')
        verbose_name_plural = _('review helpful votes')
        unique_together = ['review', 'user']
        db_table = 'review_helpful'
    
    def __str__(self):
        return f"{self.user.username} found review {self.review.id} {'helpful' if self.is_helpful else 'not helpful'}"
