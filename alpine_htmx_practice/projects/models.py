from typing import TYPE_CHECKING

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from alpine_htmx_practice.core.models import BaseModel

if TYPE_CHECKING:
    from django.contrib.auth.models import User


class Project(BaseModel):
    owner: models.ForeignKey[User, User] = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="projects",
        verbose_name=_("owner"),
    )
    name: models.CharField[str, str] = models.CharField(_("name"))
    description: models.TextField[str, str] = models.TextField(_("description"))
