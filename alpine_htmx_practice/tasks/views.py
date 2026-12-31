import inspect
import logging
from collections import defaultdict
from typing import TYPE_CHECKING

from django.http import HttpRequest
from django.http import HttpResponse
from django.http import HttpResponseBadRequest
from django.http import QueryDict
from django.shortcuts import get_object_or_404
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_http_methods
from django.views.generic import CreateView
from django.views.generic import DetailView
from django.views.generic import UpdateView
from django_filters.views import FilterView

from alpine_htmx_practice.core.views import HtmxModalFormMixin
from alpine_htmx_practice.core.views import ViewLoggerMixin
from alpine_htmx_practice.projects.models import Project
from alpine_htmx_practice.tasks.filtersets import TaskFilterSet
from alpine_htmx_practice.tasks.filtersets import TaskTermSearchFilterSet
from alpine_htmx_practice.tasks.forms import TaskForm
from alpine_htmx_practice.tasks.forms import TaskStatusForm
from alpine_htmx_practice.tasks.models import Task
from alpine_htmx_practice.tasks.models import TaskStatusEnum

if TYPE_CHECKING:
    from django.db.models import QuerySet
    from django.forms import ModelForm


def group_tasks_by_status(queryset: QuerySet[Task]) -> list[dict[str, object]]:
    """Split tasks into one group per kanban status column."""
    tasks_by_status: defaultdict[str, list[Task]] = defaultdict(list)
    for task in queryset:
        tasks_by_status[task.status].append(task)

    return [
        {"value": value, "label": label, "tasks": tasks_by_status[value]}
        for value, label in TaskStatusEnum.choices
    ]


def get_filtered_tasks(project_id: int, data: QueryDict) -> QuerySet[Task]:
    """Return the project's tasks narrowed by the submitted task filter values."""
    tasks = Task.objects.filter(project_id=project_id)
    return TaskFilterSet(data, queryset=tasks).qs


def render_kanban_board(request: HttpRequest, queryset: QuerySet[Task]) -> HttpResponse:
    """Render the kanban columns and tell htmx to swap them into the board."""
    response = render(
        request,
        "partials/tasks/task_kanban.html",
        {"kanban_columns": group_tasks_by_status(queryset)},
    )
    response["HX-Retarget"] = "#tasksList"
    response["HX-Reswap"] = "innerHTML"
    return response


class TasksListView(FilterView):
    model = Task
    filterset_class = TaskFilterSet

    def get_queryset(self):
        return super().get_queryset().filter(project_id=self.kwargs["project_id"])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["project"] = get_object_or_404(Project, pk=self.kwargs["project_id"])
        context["open_task"] = self.get_open_task()
        context["kanban_columns"] = group_tasks_by_status(self.object_list)

        return context

    def get_open_task(self) -> Task | None:
        """Return the task requested via ``?task=<pk>``, if any.

        Task search results link here with the task to display so its detail
        modal opens along with the page.
        """
        task_pk = self.request.GET.get("task")
        if not task_pk or not task_pk.isdigit():
            return None

        return Task.objects.filter(
            pk=int(task_pk),
            project_id=self.kwargs["project_id"],
        ).first()

    def get_template_names(self):
        if self.request.headers.get("hx-request") == "true":
            # Any htmx request (e.g. the task filter form) swaps the whole board
            # so every column is re-rendered with the filtered tasks.
            return ["partials/tasks/task_kanban.html"]

        return ["pages/tasks/list_tasks.html"]


class TasksCreateView(HtmxModalFormMixin, ViewLoggerMixin, CreateView):
    model = Task
    form_class = TaskForm
    template_name = "partials/tasks/task_form.html"
    htmx_form_target = "#taskFormContainer"

    def form_valid(self, form: ModelForm[Task]):
        form.instance.project = get_object_or_404(Project, pk=self.kwargs["project_id"])
        response = super().form_valid(form)

        self._logger.info("Task created", extra={"task_id": form.instance.pk})

        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "hx_post": reverse(
                    "tasks:create",
                    kwargs={"project_id": self.kwargs["project_id"]},
                ),
                "hx_target": "#tasksList",
                "hx_swap": "afterbegin",
                "action_to_call": "Create",
            },
        )

        return context

    def get_success_url(self):
        return reverse("tasks:list-item", kwargs={"pk": self.object.pk})


class TasksUpdateView(HtmxModalFormMixin, ViewLoggerMixin, UpdateView):
    model = Task
    form_class = TaskForm
    template_name = "partials/tasks/task_form.html"
    htmx_form_target = "#taskFormContainer"

    def form_valid(self, form: ModelForm[Task]):
        previous_status = self.get_object().status
        response = super().form_valid(form)
        if "status" not in form.changed_data:
            return response

        self._logger.info(
            "Task status updated",
            extra={
                "task_id": form.instance.pk,
                "previous_status": previous_status,
                "new_status": form.instance.status,
            },
        )
        # Changing the status moves the task to another kanban column, so the
        # whole board is re-rendered instead of swapping the task in place in
        # the column the modal was opened from. The modal form includes the task
        # filter form values, so the board keeps the filters the user applied.
        return render_kanban_board(
            self.request,
            get_filtered_tasks(self.object.project_id, self.request.POST),
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "hx_post": reverse("tasks:update", kwargs={"pk": self.object.pk}),
                "hx_target": f"#task{self.object.pk}",
                "hx_swap": "outerHTML",
                "action_to_call": "Update",
            },
        )

        return context

    def get_success_url(self):
        return reverse("tasks:list-item", kwargs={"pk": self.object.pk})


class TaskListItemView(DetailView):
    model = Task
    context_object_name = "task"
    template_name = "partials/tasks/task_list_item.html"


@require_http_methods(["DELETE"])
def delete_task(request: HttpRequest, **kwargs) -> HttpResponse:
    get_object_or_404(Task, pk=kwargs["pk"]).delete()

    logging.getLogger(inspect.currentframe().f_code.co_name).info(
        "Task deleted",
        extra={"task_id": kwargs["pk"]},
    )
    # htmx does not swap on 204 by default, so return an empty 200 to let
    # hx-swap="outerHTML" remove the element from the DOM.
    return HttpResponse(status=200)


@require_http_methods(["POST"])
def update_task_status(request: HttpRequest, **kwargs) -> HttpResponse:
    task = get_object_or_404(Task, pk=kwargs["pk"])
    previous_status = task.status

    form = TaskStatusForm(request.POST, instance=task)
    if not form.is_valid():
        return HttpResponseBadRequest("Invalid status")

    form.save()

    logging.getLogger(inspect.currentframe().f_code.co_name).info(
        "Task status updated",
        extra={
            "task_id": form.instance.pk,
            "previous_status": previous_status,
            "new_status": form.instance.status,
        },
    )

    # Dragging a task to another column swaps the whole board so the task
    # leaves its old column and appears in the new one.
    return render_kanban_board(
        request,
        get_filtered_tasks(task.project_id, request.POST),
    )


class TaskSearchView(FilterView):
    model = Task
    filterset_class = TaskTermSearchFilterSet
    context_object_name = "tasks"
    template_name = "partials/tasks/task_search_results.html"
