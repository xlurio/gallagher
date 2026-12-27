import django_filters as filters
from django import forms
from django.db import models

from alpine_htmx_practice.core.forms.widgets import HTML5DateInput
from alpine_htmx_practice.tasks.models import Task
from alpine_htmx_practice.tasks.models import TaskPriorityEnum
from alpine_htmx_practice.tasks.models import TaskStatusEnum


class TaskFilterSet(filters.FilterSet):
    # `MultipleChoiceFilter` already ORs the selected choices together, so it
    # generates `status IN (...)`. Declaring `lookup_expr="in"` on top of it
    # makes django-filter build `Q(status__in="TODO")`, which Django expands
    # into one lookup per character (`IN ('T', 'O', 'D', 'O')`) and therefore
    # matches nothing.
    status__in = filters.MultipleChoiceFilter(
        field_name="status",
        choices=TaskStatusEnum.choices,
        widget=forms.SelectMultiple(choices=TaskStatusEnum.choices),
    )
    priority__in = filters.MultipleChoiceFilter(
        field_name="priority",
        choices=TaskPriorityEnum.choices,
        widget=forms.SelectMultiple(choices=TaskPriorityEnum.choices),
    )

    class Meta:
        model = Task
        fields = {"status": ["in"], "priority": ["in"], "due_date": ["gte", "lte"]}
        filter_overrides = {
            models.DateField: {
                "filter_class": filters.DateFilter,
                "extra": lambda f: {"widget": HTML5DateInput},
            },
        }
