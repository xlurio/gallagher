from typing import TYPE_CHECKING
from typing import Literal

from django.db import models
from django.db.models import enums
from django.utils.translation import gettext_lazy as _
from paradedb.indexes import ParadeDBIndex
from paradedb.queryset import ParadeDBManager

from alpine_htmx_practice.core.models import BaseModel

if TYPE_CHECKING:
    from datetime import date

    from alpine_htmx_practice.projects.models import Project

    TaskStatus = Literal["TODO", "IN_PROGRESS", "DONE"]
    TaskPriority = Literal[0, 1, 2]


class TaskStatusEnum(enums.TextChoices):
    TODO = "TODO", _("to do")
    IN_PROGRESS = "IN_PROGRESS", _("in progress")
    DONE = "DONE", _("done")


class TaskPriorityEnum(enums.IntegerChoices):
    LOW = 0, _("low")
    MEDIUM = 1, _("medium")
    HIGH = 2, _("high")


class Task(BaseModel):
    project: models.ForeignKey[Project, Project] = models.ForeignKey(
        "projects.Project",
        on_delete=models.CASCADE,
        verbose_name=_("project"),
    )
    title: models.CharField[str, str] = models.CharField(_("title"))
    description: models.TextField[str, str] = models.TextField(
        _("description"),
        blank=True,
    )
    status: models.TextField[TaskStatus, TaskStatus] = models.CharField(
        _("status"),
        choices=TaskStatusEnum,
        default=TaskStatusEnum.TODO,
    )
    priority: models.IntegerField[TaskPriority, TaskPriority] = models.IntegerField(
        _("priority"),
        choices=TaskPriorityEnum,
    )
    due_date: models.DateField[date | None, date | None] = models.DateField(
        _("due date"),
        null=True,
        blank=True,
        default=None,
    )

    objects = ParadeDBManager()

    class Meta:
        indexes = [
            ParadeDBIndex(
                fields={"id": {}, "title": {}, "description": {}},
                name="task_search_idx",
            ),
        ]
