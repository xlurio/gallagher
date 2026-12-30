from typing import TYPE_CHECKING

import django_filters as filters
from django import forms
from django.db import models
from django.utils.translation import gettext_lazy as _
from paradedb.functions import Score
from paradedb.search import Fuzzy
from paradedb.search import MatchAny
from paradedb.search import ParadeDB

from alpine_htmx_practice.tasks.models import Task
from alpine_htmx_practice.tasks.models import TaskPriorityEnum
from alpine_htmx_practice.tasks.models import TaskStatusEnum

if TYPE_CHECKING:
    from django.db.models import QuerySet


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
        fields = {"status": ["in"], "priority": ["in"]}


class TaskTermSearchFilterSet(filters.FilterSet):
    q = filters.CharFilter(label=_("search"), method="filter_by_term")

    def filter_by_term(self, queryset: QuerySet[Task], name: str, value: str):
        # `Fuzzy` is only a modifier: it has to wrap a search term that emits an
        # operator (`MatchAny` -> `|||`, `MatchAll` -> `&&&`, `Term` -> `===`).
        # Passing `Fuzzy` straight to `ParadeDB` renders the predicate without
        # any operator, so Postgres parses `"table"."column" 'term'::pdb.fuzzy(1)`
        # as a type cast and fails with `schema "tasks_task" does not exist`.
        return (
            queryset.filter(
                models.Q(title=ParadeDB(MatchAny(Fuzzy(value, 1))))
                | models.Q(description=ParadeDB(MatchAny(Fuzzy(value, 1)))),
            )
            .annotate(score=Score())
            .order_by("-score")
        )

    class Meta:
        model = Task
        fields = ["q"]
