from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class CustomUser(AbstractUser):
    email = models.EmailField(_('email address'), unique=True)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    bio = models.TextField(_('bio'), max_length=500, blank=True)
    phone = models.CharField(_('phone number'), max_length=20, blank=True)
    address = models.CharField(_('address'), max_length=200, blank=True)
    
    class Meta:
        verbose_name = _('user')
        verbose_name_plural = _('users')
        db_table = 'custom_user'
    
    def __str__(self):
        return self.username


class Favorite(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='favorites')
    exhibit = models.ForeignKey('exhibits.Exhibit', on_delete=models.CASCADE, related_name='favorited_by')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'exhibit']
        verbose_name = _('favorite')
        verbose_name_plural = _('favorites')
        db_table = 'favorite'
    
    def __str__(self):
        return f"{self.user.username} - {self.exhibit.title}"
