from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils.text import slugify
from users.models import CustomUser


class Category(models.Model):
    name = models.CharField(_('category name'), max_length=100, unique=True)
    slug = models.SlugField(_('slug'), max_length=100, unique=True, blank=True)
    description = models.TextField(_('description'), blank=True)
    parent = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='children')
    icon = models.ImageField(upload_to='category_icons/', null=True, blank=True)
    sort_order = models.IntegerField(_('sort order'), default=0)
    is_active = models.BooleanField(_('is active'), default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('category')
        verbose_name_plural = _('categories')
        ordering = ['sort_order', 'name']
        db_table = 'category'
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.name


class Tag(models.Model):
    name = models.CharField(_('tag name'), max_length=50, unique=True)
    slug = models.SlugField(_('slug'), max_length=50, unique=True, blank=True)
    color = models.CharField(_('color'), max_length=7, default='#007bff')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('tag')
        verbose_name_plural = _('tags')
        ordering = ['name']
        db_table = 'tag'
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.name


class HeritageArea(models.Model):
    name = models.CharField(_('area name'), max_length=100)
    province = models.CharField(_('province'), max_length=50)
    city = models.CharField(_('city'), max_length=50)
    description = models.TextField(_('description'), blank=True)
    latitude = models.FloatField(_('latitude'), null=True, blank=True)
    longitude = models.FloatField(_('longitude'), null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('heritage area')
        verbose_name_plural = _('heritage areas')
        unique_together = ['province', 'city', 'name']
        db_table = 'heritage_area'
    
    def __str__(self):
        return f"{self.province} - {self.city} - {self.name}"


class Inheritor(models.Model):
    GENDER_CHOICES = [
        ('M', _('Male')),
        ('F', _('Female')),
    ]
    
    name = models.CharField(_('name'), max_length=100)
    gender = models.CharField(_('gender'), max_length=1, choices=GENDER_CHOICES, blank=True)
    birth_date = models.DateField(_('birth date'), null=True, blank=True)
    avatar = models.ImageField(upload_to='inheritors/', null=True, blank=True)
    title = models.CharField(_('title'), max_length=200, blank=True)
    biography = models.TextField(_('biography'), blank=True)
    achievements = models.TextField(_('achievements'), blank=True)
    contact_info = models.TextField(_('contact info'), blank=True)
    area = models.ForeignKey(HeritageArea, on_delete=models.SET_NULL, null=True, blank=True, related_name='inheritors')
    is_active = models.BooleanField(_('is active'), default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('inheritor')
        verbose_name_plural = _('inheritors')
        ordering = ['name']
        db_table = 'inheritor'
    
    def __str__(self):
        return self.name


class Exhibit(models.Model):
    STATUS_CHOICES = [
        ('draft', _('Draft')),
        ('published', _('Published')),
        ('archived', _('Archived')),
    ]
    
    title = models.CharField(_('title'), max_length=200)
    slug = models.SlugField(_('slug'), max_length=200, unique=True, blank=True)
    description = models.TextField(_('description'), blank=True)
    content = models.TextField(_('content'), blank=True)
    cover_image = models.ImageField(_('cover image'), upload_to='exhibits/covers/', null=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='exhibits')
    tags = models.ManyToManyField(Tag, related_name='exhibits', blank=True)
    inheritors = models.ManyToManyField(Inheritor, related_name='exhibits', blank=True)
    area = models.ForeignKey(HeritageArea, on_delete=models.SET_NULL, null=True, blank=True, related_name='exhibits')
    materials = models.CharField(_('materials'), max_length=500, blank=True)
    techniques = models.CharField(_('techniques'), max_length=500, blank=True)
    dimensions = models.CharField(_('dimensions'), max_length=100, blank=True)
    year_created = models.IntegerField(_('year created'), null=True, blank=True)
    historical_context = models.TextField(_('historical context'), blank=True)
    cultural_significance = models.TextField(_('cultural significance'), blank=True)
    view_count = models.IntegerField(_('view count'), default=0)
    like_count = models.IntegerField(_('like count'), default=0)
    status = models.CharField(_('status'), max_length=20, choices=STATUS_CHOICES, default='draft')
    featured = models.BooleanField(_('featured'), default=False)
    is_360_view = models.BooleanField(_('360° view'), default=False)
    sort_order = models.IntegerField(_('sort order'), default=0)
    created_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_exhibits')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('exhibit')
        verbose_name_plural = _('exhibits')
        ordering = ['-created_at', 'sort_order']
        db_table = 'exhibit'
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.title
    
    def increment_view_count(self):
        self.view_count += 1
        self.save(update_fields=['view_count'])


class ExhibitImage(models.Model):
    exhibit = models.ForeignKey(Exhibit, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='exhibits/images/')
    caption = models.CharField(_('caption'), max_length=200, blank=True)
    is_cover = models.BooleanField(_('is cover'), default=False)
    is_360 = models.BooleanField(_('360° image'), default=False)
    sort_order = models.IntegerField(_('sort order'), default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('exhibit image')
        verbose_name_plural = _('exhibit images')
        ordering = ['sort_order', 'created_at']
        db_table = 'exhibit_image'
    
    def __str__(self):
        return f"{self.exhibit.title} - Image {self.id}"


class ProcessStep(models.Model):
    exhibit = models.ForeignKey(Exhibit, on_delete=models.CASCADE, related_name='process_steps')
    title = models.CharField(_('step title'), max_length=200)
    description = models.TextField(_('description'), blank=True)
    image = models.ImageField(upload_to='exhibits/process/', null=True, blank=True)
    video_url = models.URLField(_('video URL'), blank=True)
    step_number = models.IntegerField(_('step number'), default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('process step')
        verbose_name_plural = _('process steps')
        ordering = ['step_number']
        db_table = 'process_step'
    
    def __str__(self):
        return f"{self.exhibit.title} - Step {self.step_number}: {self.title}"
