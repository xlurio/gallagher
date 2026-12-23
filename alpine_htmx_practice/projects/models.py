from django.db import models
from django.utils.translation import gettext_lazy as _

from alpine_htmx_practice.core.models import BaseModel


class Project(BaseModel):
    name: models.CharField[str, str] = models.CharField(_("name"))
    description: models.TextField[str, str] = models.TextField(_("description"))
