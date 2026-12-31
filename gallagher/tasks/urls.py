from django.urls import path

from gallagher.tasks.views import TaskListItemView
from gallagher.tasks.views import TasksCreateView
from gallagher.tasks.views import TaskSearchView
from gallagher.tasks.views import TasksListView
from gallagher.tasks.views import TasksUpdateView
from gallagher.tasks.views import delete_task
from gallagher.tasks.views import update_task_status

app_name = "tasks"

urlpatterns = [
    path("project/<int:project_id>/tasks", TasksListView.as_view(), name="list"),
    path(
        "tasks/list-item/<int:pk>",
        TaskListItemView.as_view(),
        name="list-item",
    ),
    path(
        "project/<int:project_id>/tasks/create",
        TasksCreateView.as_view(),
        name="create",
    ),
    path("tasks/update/<int:pk>", TasksUpdateView.as_view(), name="update"),
    path("tasks/<int:pk>/status", update_task_status, name="update-status"),
    path("tasks/<int:pk>/delete", delete_task, name="delete"),
    path("tasks/search", TaskSearchView.as_view(), name="search"),
]
