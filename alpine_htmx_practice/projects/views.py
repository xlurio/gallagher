from typing import TYPE_CHECKING

from django.db.models import Count
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.views.decorators.http import require_http_methods
from django.views.generic import CreateView
from django.views.generic import DetailView
from django.views.generic import ListView
from django.views.generic import UpdateView

from alpine_htmx_practice.core.views import HtmxLoginRequiredMixin
from alpine_htmx_practice.core.views import HtmxModalFormMixin
from alpine_htmx_practice.core.views import ViewLoggerMixin
from alpine_htmx_practice.core.views import htmx_login_required
from alpine_htmx_practice.projects.forms import ProjectForm
from alpine_htmx_practice.projects.models import Project

if TYPE_CHECKING:
    from django.http import HttpRequest


class ProjectsListView(HtmxLoginRequiredMixin, ListView):
    model = Project
    template_name = "pages/projects/list_projects.html"

    def get_queryset(self):
        return (
            Project.objects.filter(owner=self.request.user)
            .select_related("owner")
            .annotate(task_count=Count("task"))
            .order_by("-created_at")
        )


class ProjectsCreateView(
    HtmxLoginRequiredMixin,
    HtmxModalFormMixin,
    ViewLoggerMixin,
    CreateView,
):
    model = Project
    form_class = ProjectForm
    template_name = "partials/projects/project_form.html"
    htmx_form_target = "#projectFormContainer"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "hx_post": reverse("projects:create"),
                "hx_target": "#projectsList",
                "hx_swap": "afterbegin",
                "action_to_call": "Create",
            },
        )

        return context

    def form_valid(self, form):
        form.instance.owner = self.request.user
        response = super().form_valid(form)

        self._logger.info("Project created", extra={"project_id": form.instance.pk})

        return response

    def get_success_url(self):
        return reverse("projects:list-item", kwargs={"pk": self.object.pk})


class ProjectsUpdateView(HtmxLoginRequiredMixin, HtmxModalFormMixin, UpdateView):
    model = Project
    form_class = ProjectForm
    template_name = "partials/projects/project_form.html"
    htmx_form_target = "#projectFormContainer"

    def get_queryset(self):
        return Project.objects.filter(owner=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "hx_post": reverse("projects:update", kwargs={"pk": self.object.pk}),
                "hx_target": f"#project{self.object.pk}",
                "hx_swap": "outerHTML",
                "action_to_call": "Update",
            },
        )

        return context

    def get_success_url(self):
        return reverse("projects:list-item", kwargs={"pk": self.object.pk})


class ProjectListItemView(HtmxLoginRequiredMixin, DetailView):
    model = Project
    context_object_name = "project"
    template_name = "partials/projects/project_list_item.html"

    def get_queryset(self):
        return Project.objects.filter(owner=self.request.user).annotate(
            task_count=Count("task"),
        )


@htmx_login_required
@require_http_methods(["DELETE"])
def delete_project(request: HttpRequest, **kwargs) -> HttpResponse:
    project = get_object_or_404(Project, pk=kwargs["pk"], owner=request.user)
    project.delete()
    # htmx does not swap on 204 by default, so return an empty 200 to let
    # hx-swap="outerHTML" remove the element from the DOM.
    return HttpResponse(status=200)
