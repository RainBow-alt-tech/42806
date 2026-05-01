from django.db import models
from django.utils.translation import gettext_lazy as _


class StatusChoices(models.TextChoices):
    DRAFT = 'draft', _('Draft')
    PUBLISHED = 'published', _('Published')
    ACTIVE = 'active', _('Active')
    ARCHIVED = 'archived', _('Archived')


class ReviewStatusChoices(models.TextChoices):
    PENDING = 'pending', _('Pending Review')
    APPROVED = 'approved', _('Approved')
    REJECTED = 'rejected', _('Rejected')


class GenderChoices(models.TextChoices):
    MALE = 'M', _('Male')
    FEMALE = 'F', _('Female')
    OTHER = 'O', _('Other')


class RatingChoices(models.IntegerChoices):
    ONE = 1, _('1 Star')
    TWO = 2, _('2 Stars')
    THREE = 3, _('3 Stars')
    FOUR = 4, _('4 Stars')
    FIVE = 5, _('5 Stars')


class PriorityChoices(models.TextChoices):
    LOW = 'low', _('Low')
    MEDIUM = 'medium', _('Medium')
    HIGH = 'high', _('High')


class TimeZoneChoices(models.TextChoices):
    ASIA_SHANGHAI = 'Asia/Shanghai', _('Asia/Shanghai')
    ASIA_BEIJING = 'Asia/Beijing', _('Asia/Beijing')
    UTC = 'UTC', _('UTC')
