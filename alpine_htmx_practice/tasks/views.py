from collections import defaultdict
from typing import TYPE_CHECKING

from django.http import HttpRequest
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.views.decorators.http import require_http_methods
from django.views.generic import CreateView
from django.views.generic import DetailView
from django.views.generic import UpdateView
from django_filters.views import FilterView

from alpine_htmx_practice.core.views import HtmxModalFormMixin
from alpine_htmx_practice.projects.models import Project
from alpine_htmx_practice.tasks.filtersets import TaskFilterSet
from alpine_htmx_practice.tasks.filtersets import TaskTermSearchFilterSet
from alpine_htmx_practice.tasks.forms import TaskForm
from alpine_htmx_practice.tasks.models import Task
from alpine_htmx_practice.tasks.models import TaskStatusEnum

if TYPE_CHECKING:
    from django.forms import ModelForm


class TasksListView(FilterView):
    model = Task
    filterset_class = TaskFilterSet

    def get_queryset(self):
        status_filter = self.request.GET.get("status")

        return (
            super()
            .get_queryset()
            .filter(
                project_id=self.kwargs["project_id"],
                **({"status": status_filter} if status_filter else {}),
            )
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["project"] = get_object_or_404(Project, pk=self.kwargs["project_id"])
        context["open_task"] = self.get_open_task()
        context["status_list"] = TaskStatusEnum.choices
        context["kanban_columns"] = self.get_kanban_columns()

        return context

    def get_kanban_columns(self) -> list[dict[str, object]]:
        """Split the filtered tasks into one group per kanban status column."""
        tasks_by_status: defaultdict[str, list[Task]] = defaultdict(list)
        for task in self.object_list:
            tasks_by_status[task.status].append(task)

        return [
            {"value": value, "label": label, "tasks": tasks_by_status[value]}
            for value, label in TaskStatusEnum.choices
        ]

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
            # A request with a `status` parameter fills a single kanban column;
            # any other htmx request (e.g. the task filter form) swaps the whole
            # board so every column is re-rendered with the filtered tasks.
            if self.request.GET.get("status"):
                return ["partials/tasks/task_partial_list.html"]
            return ["partials/tasks/task_kanban.html"]

        return ["pages/tasks/list_tasks.html"]


class TasksCreateView(HtmxModalFormMixin, CreateView):
    model = Task
    form_class = TaskForm
    template_name = "partials/tasks/task_form.html"
    htmx_form_target = "#taskFormContainer"

    def form_valid(self, form: ModelForm[Task]):
        form.instance.project = get_object_or_404(Project, pk=self.kwargs["project_id"])
        return super().form_valid(form)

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


class TasksUpdateView(HtmxModalFormMixin, UpdateView):
    model = Task
    form_class = TaskForm
    template_name = "partials/tasks/task_form.html"
    htmx_form_target = "#taskFormContainer"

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
    # htmx does not swap on 204 by default, so return an empty 200 to let
    # hx-swap="outerHTML" remove the element from the DOM.
    return HttpResponse(status=200)


class TaskSearchView(FilterView):
    model = Task
    filterset_class = TaskTermSearchFilterSet
    context_object_name = "tasks"
    template_name = "partials/tasks/task_search_results.html"
