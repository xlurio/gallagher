from django.views.generic import ListView

from alpine_htmx_practice.tasks.models import Task


class TasksListView(ListView):
    model = Task
    template_name = "pages/projects/list_tasks.html"

    def get_queryset(self):
        return super().get_queryset().filter(project_id=self.kwargs["project_id"])
