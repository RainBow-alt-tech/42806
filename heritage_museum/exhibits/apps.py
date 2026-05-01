from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class ExhibitsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'exhibits'
    verbose_name = _('Exhibits')
