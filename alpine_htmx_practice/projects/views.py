from django.urls import reverse
from django.views.generic import CreateView
from django.views.generic import DetailView
from django.views.generic import ListView
from django.views.generic import UpdateView

from alpine_htmx_practice.projects.models import Project


class ProjectsListView(ListView):
    model = Project
    template_name = "pages/projects/list_projects.html"

    def get_queryset(self):
        return super().get_queryset().order_by("-created_at")


class ProjectsCreateView(CreateView):
    model = Project
    fields = ["name", "description"]
    template_name = "partials/projects/project_form.html"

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

    def get_success_url(self):
        return reverse("projects:list-item", kwargs={"pk": self.object.pk})


class ProjectsUpdateView(UpdateView):
    model = Project
    fields = ["name", "description"]
    template_name = "partials/projects/project_form.html"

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
