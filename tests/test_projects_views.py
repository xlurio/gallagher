from __future__ import annotations

from http import HTTPStatus

from django.urls import reverse

from alpine_htmx_practice.projects.models import Project


def test_projects_list_page_renders_owned_projects(auth_client, project):
    response = auth_client.get(reverse("projects:list"))

    assert response.status_code == HTTPStatus.OK
    assert "pages/projects/list_projects.html" in [t.name for t in response.templates]
    assert project.name in response.content.decode()


def test_create_form_returns_modal_partial(auth_client):
    response = auth_client.get(reverse("projects:create"))

    assert response.status_code == HTTPStatus.OK
    assert "partials/projects/project_form.html" in [t.name for t in response.templates]
    content = response.content.decode()
    assert "Create Project" in content
    assert f'hx-post="{reverse("projects:create")}"' in content
    assert 'hx-target="#projectsList"' in content
    assert "<html" not in content


def test_create_project_htmx_flow_returns_list_item(auth_client, user):
    response = auth_client.post(
        reverse("projects:create"),
        {"name": "Dynamic Project", "description": "Created over htmx"},
        follow=True,
    )

    assert response.status_code == HTTPStatus.OK
    assert "partials/projects/project_list_item.html" in [
        t.name for t in response.templates
    ]
    content = response.content.decode()
    project = Project.objects.get(name="Dynamic Project")
    assert project.owner == user
    assert f'id="project{project.pk}"' in content
    assert "Dynamic Project" in content


def test_create_project_invalid_returns_422_and_retargets_modal(auth_client):
    response = auth_client.post(
        reverse("projects:create"),
        {"name": "", "description": "Missing name"},
    )

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY
    assert response["HX-Retarget"] == "#projectFormContainer"
    assert response["HX-Reswap"] == "innerHTML"
    assert "This field is required" in response.content.decode()
    assert not Project.objects.filter(description="Missing name").exists()


def test_update_form_returns_modal_partial(auth_client, project):
    response = auth_client.get(
        reverse("projects:update", kwargs={"pk": project.pk}),
    )

    assert response.status_code == HTTPStatus.OK
    assert "partials/projects/project_form.html" in [t.name for t in response.templates]
    content = response.content.decode()
    assert "Update Project" in content
    assert (
        f'hx-post="{reverse("projects:update", kwargs={"pk": project.pk})}"' in content
    )
    assert f'hx-target="#project{project.pk}"' in content


def test_update_project_htmx_flow_returns_updated_list_item(auth_client, project):
    response = auth_client.post(
        reverse("projects:update", kwargs={"pk": project.pk}),
        {"name": "Updated Project", "description": "Updated description"},
        follow=True,
    )

    project.refresh_from_db()
    assert response.status_code == HTTPStatus.OK
    assert project.name == "Updated Project"
    assert "Updated Project" in response.content.decode()


def test_update_project_invalid_returns_422(auth_client, project):
    response = auth_client.post(
        reverse("projects:update", kwargs={"pk": project.pk}),
        {"name": "", "description": ""},
    )

    project.refresh_from_db()
    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY
    assert response["HX-Retarget"] == "#projectFormContainer"
    assert response["HX-Reswap"] == "innerHTML"
    assert "This field is required" in response.content.decode()
    assert project.name == "Alice Project"


def test_delete_project_returns_empty_200_for_htmx(auth_client, project):
    response = auth_client.delete(
        reverse("projects:delete", kwargs={"pk": project.pk}),
    )

    assert response.status_code == HTTPStatus.OK
    assert response.content == b""
    assert not Project.objects.filter(pk=project.pk).exists()


def test_delete_project_rejects_non_delete_methods(auth_client, project):
    response = auth_client.post(
        reverse("projects:delete", kwargs={"pk": project.pk}),
    )

    assert response.status_code == HTTPStatus.METHOD_NOT_ALLOWED
    assert Project.objects.filter(pk=project.pk).exists()


def test_project_list_item_contains_actions(auth_client, project):
    response = auth_client.get(
        reverse("projects:list-item", kwargs={"pk": project.pk}),
    )

    content = response.content.decode()
    assert response.status_code == HTTPStatus.OK
    assert project.name in content
    assert (
        f'hx-delete="{reverse("projects:delete", kwargs={"pk": project.pk})}"'
        in content
    )
    assert (
        f'hx-get="{reverse("projects:update", kwargs={"pk": project.pk})}"' in content
    )
