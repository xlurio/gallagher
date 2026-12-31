from typing import TYPE_CHECKING

from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.views.decorators.http import require_http_methods
from django.views.generic import CreateView
from django.views.generic import DetailView
from django.views.generic import ListView
from django.views.generic import UpdateView

from alpine_htmx_practice.core.views import HtmxModalFormMixin
from alpine_htmx_practice.core.views import ViewLoggerMixin
from alpine_htmx_practice.projects.models import Project

if TYPE_CHECKING:
    from django.http import HttpRequest


class ProjectsListView(ListView):
    model = Project
    template_name = "pages/projects/list_projects.html"

    def get_queryset(self):
        return super().get_queryset().order_by("-created_at")


class ProjectsCreateView(HtmxModalFormMixin, ViewLoggerMixin, CreateView):
    model = Project
    fields = ["name", "description"]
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
        response = super().form_valid(form)

        self._logger.info("Project created", extra={"project_id": form.instance.pk})

        return response

    def get_success_url(self):
        return reverse("projects:list-item", kwargs={"pk": self.object.pk})


class ProjectsUpdateView(HtmxModalFormMixin, UpdateView):
    model = Project
    fields = ["name", "description"]
    template_name = "partials/projects/project_form.html"
    htmx_form_target = "#projectFormContainer"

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


class ProjectListItemView(DetailView):
    model = Project
    context_object_name = "project"
    template_name = "partials/projects/project_list_item.html"


@require_http_methods(["DELETE"])
def delete_project(request: HttpRequest, **kwargs) -> HttpResponse:
    get_object_or_404(Project, pk=kwargs["pk"]).delete()
    # htmx does not swap on 204 by default, so return an empty 200 to let
    # hx-swap="outerHTML" remove the element from the DOM.
    return HttpResponse(status=200)
