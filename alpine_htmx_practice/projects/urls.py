from django.urls import path

from alpine_htmx_practice.projects.views import ProjectListItemView
from alpine_htmx_practice.projects.views import ProjectsCreateView
from alpine_htmx_practice.projects.views import ProjectsListView
from alpine_htmx_practice.projects.views import ProjectsUpdateView
from alpine_htmx_practice.projects.views import delete_project

app_name = "projects"

urlpatterns = [
    path("", ProjectsListView.as_view(), name="list"),
    path(
        "projects/list-item/<int:pk>",
        ProjectListItemView.as_view(),
        name="list-item",
    ),
    path("projects/create", ProjectsCreateView.as_view(), name="create"),
    path("projects/update/<int:pk>", ProjectsUpdateView.as_view(), name="update"),
    path("projects/<int:pk>/delete", delete_project, name="delete"),
]
