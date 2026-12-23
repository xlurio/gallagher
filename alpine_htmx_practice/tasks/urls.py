from django.urls import path

from alpine_htmx_practice.tasks.views import TasksListView

app_name = "tasks"

urlpatterns = [
    path("project/<int:project_id>/tasks", TasksListView.as_view(), name="list"),
]
