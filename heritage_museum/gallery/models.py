from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils.text import slugify
from exhibits.models import Exhibit, Category


class ExhibitionHall(models.Model):
    name = models.CharField(_('hall name'), max_length=200)
    slug = models.SlugField(_('slug'), max_length=200, unique=True, blank=True)
    description = models.TextField(_('description'), blank=True)
    cover_image = models.ImageField(_('cover image'), upload_to='gallery/halls/', null=True, blank=True)
    floor = models.IntegerField(_('floor'), default=1)
    sort_order = models.IntegerField(_('sort order'), default=0)
    is_active = models.BooleanField(_('is active'), default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('exhibition hall')
        verbose_name_plural = _('exhibition halls')
        ordering = ['floor', 'sort_order', 'name']
        db_table = 'exhibition_hall'
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.name


class Exhibition(models.Model):
    STATUS_CHOICES = [
        ('draft', _('Draft')),
        ('active', _('Active')),
        ('archived', _('Archived')),
    ]
    
    title = models.CharField(_('title'), max_length=200)
    slug = models.SlugField(_('slug'), max_length=200, unique=True, blank=True)
    description = models.TextField(_('description'), blank=True)
    content = models.TextField(_('content'), blank=True)
    cover_image = models.ImageField(_('cover image'), upload_to='gallery/exhibitions/', null=True, blank=True)
    hall = models.ForeignKey(ExhibitionHall, on_delete=models.SET_NULL, null=True, blank=True, related_name='exhibitions')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='exhibitions')
    exhibits = models.ManyToManyField(Exhibit, related_name='exhibitions', blank=True)
    start_date = models.DateField(_('start date'), null=True, blank=True)
    end_date = models.DateField(_('end date'), null=True, blank=True)
    curator = models.CharField(_('curator'), max_length=100, blank=True)
    view_count = models.IntegerField(_('view count'), default=0)
    status = models.CharField(_('status'), max_length=20, choices=STATUS_CHOICES, default='draft')
    featured = models.BooleanField(_('featured'), default=False)
    sort_order = models.IntegerField(_('sort order'), default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('exhibition')
        verbose_name_plural = _('exhibitions')
        ordering = ['-created_at', 'sort_order']
        db_table = 'exhibition'
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.title
    
    def increment_view_count(self):
        self.view_count += 1
        self.save(update_fields=['view_count'])


class VirtualTour(models.Model):
    exhibition = models.OneToOneField(Exhibition, on_delete=models.CASCADE, related_name='virtual_tour')
    title = models.CharField(_('title'), max_length=200)
    description = models.TextField(_('description'), blank=True)
    panorama_image = models.ImageField(_('panorama image'), upload_to='gallery/virtual_tours/', null=True, blank=True)
    video_url = models.URLField(_('video URL'), blank=True)
    embed_code = models.TextField(_('embed code'), blank=True)
    is_active = models.BooleanField(_('is active'), default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('virtual tour')
        verbose_name_plural = _('virtual tours')
        db_table = 'virtual_tour'
    
    def __str__(self):
        return self.title


class TourSpot(models.Model):
    virtual_tour = models.ForeignKey(VirtualTour, on_delete=models.CASCADE, related_name='spots')
    name = models.CharField(_('spot name'), max_length=100)
    description = models.TextField(_('description'), blank=True)
    x_position = models.FloatField(_('X position'), default=0.5)
    y_position = models.FloatField(_('Y position'), default=0.5)
    linked_exhibit = models.ForeignKey(Exhibit, on_delete=models.SET_NULL, null=True, blank=True, related_name='tour_spots')
    linked_url = models.URLField(_('linked URL'), blank=True)
    thumbnail = models.ImageField(upload_to='gallery/tour_spots/', null=True, blank=True)
    sort_order = models.IntegerField(_('sort order'), default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('tour spot')
        verbose_name_plural = _('tour spots')
        ordering = ['sort_order', 'created_at']
        db_table = 'tour_spot'
    
    def __str__(self):
        return self.name
