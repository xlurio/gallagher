from django.urls import path

from gallagher.projects.views import ProjectListItemView
from gallagher.projects.views import ProjectsCreateView
from gallagher.projects.views import ProjectsListView
from gallagher.projects.views import ProjectsUpdateView
from gallagher.projects.views import delete_project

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
