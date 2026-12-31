from __future__ import annotations

from http import HTTPStatus
from urllib.parse import parse_qs
from urllib.parse import urlparse

import pytest
from django.test import Client
from django.urls import reverse

from alpine_htmx_practice.projects.models import Project

ENDPOINTS = [
    ("get", "projects:list", None, None),
    ("get", "projects:list-item", "project", None),
    ("get", "projects:create", None, None),
    ("post", "projects:create", None, {"name": "New", "description": "New desc"}),
    ("get", "projects:update", "project", None),
    ("post", "projects:update", "project", {"name": "Changed", "description": "desc"}),
    ("delete", "projects:delete", "project", None),
    ("get", "tasks:list", "project_id", None),
    ("get", "tasks:create", "project_id", None),
    (
        "post",
        "tasks:create",
        "project_id",
        {"title": "New task", "description": "", "status": "TODO", "priority": 0},
    ),
    ("get", "tasks:update", "task", None),
    (
        "post",
        "tasks:update",
        "task",
        {"title": "Changed", "description": "", "status": "DONE", "priority": 0},
    ),
    ("get", "tasks:list-item", "task", None),
    ("post", "tasks:update-status", "task", {"status": "DONE"}),
    ("delete", "tasks:delete", "task", None),
    ("get", "tasks:search", None, None),
]


def resolve_url(url_name, project, task):
    if url_name in {"projects:update", "projects:list-item", "projects:delete"}:
        return reverse(url_name, kwargs={"pk": project.pk})
    if url_name in {"tasks:list", "tasks:create"}:
        return reverse(url_name, kwargs={"project_id": project.pk})
    if url_name in {
        "tasks:update",
        "tasks:list-item",
        "tasks:update-status",
        "tasks:delete",
    }:
        return reverse(url_name, kwargs={"pk": task.pk})
    return reverse(url_name)


@pytest.mark.parametrize("endpoint", ENDPOINTS)
def test_anonymous_user_is_redirected_to_login(
    anonymous_client,
    project,
    task,
    endpoint,
):
    method, url_name, _target, data = endpoint
    url = resolve_url(url_name, project, task)

    response = getattr(anonymous_client, method)(url, data or {})

    assert response.status_code == HTTPStatus.FOUND
    parsed = urlparse(response["Location"])
    assert parsed.path == reverse("login")
    assert parse_qs(parsed.query)["next"] == [url]


@pytest.mark.parametrize("endpoint", ENDPOINTS)
def test_anonymous_htmx_request_gets_hx_redirect(
    anonymous_client,
    project,
    task,
    endpoint,
):
    method, url_name, _target, data = endpoint
    url = resolve_url(url_name, project, task)

    response = getattr(anonymous_client, method)(
        url,
        data or {},
        HTTP_HX_REQUEST="true",
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED
    parsed = urlparse(response["HX-Redirect"])
    assert parsed.path == reverse("login")
    assert parse_qs(parsed.query)["next"] == [url]


def test_project_list_only_contains_own_projects(auth_client, project, other_project):
    response = auth_client.get(reverse("projects:list"))

    assert response.status_code == HTTPStatus.OK
    content = response.content.decode()
    assert project.name in content
    assert other_project.name not in content


def test_project_detail_is_owner_only(auth_client, project, other_project):
    own_response = auth_client.get(
        reverse("projects:list-item", kwargs={"pk": project.pk}),
    )
    other_response = auth_client.get(
        reverse("projects:list-item", kwargs={"pk": other_project.pk}),
    )

    assert own_response.status_code == HTTPStatus.OK
    assert other_response.status_code == HTTPStatus.NOT_FOUND


def test_project_create_assigns_authenticated_user_as_owner(auth_client, user):
    response = auth_client.post(
        reverse("projects:create"),
        {"name": "Created Project", "description": "Created desc"},
    )

    assert response.status_code == HTTPStatus.FOUND
    project = Project.objects.get(name="Created Project")
    assert project.owner == user


def test_project_update_is_owner_only(auth_client, project, other_project):
    own_response = auth_client.post(
        reverse("projects:update", kwargs={"pk": project.pk}),
        {"name": "Renamed", "description": "Updated"},
    )
    project.refresh_from_db()
    assert own_response.status_code == HTTPStatus.FOUND
    assert project.name == "Renamed"

    other_response = auth_client.post(
        reverse("projects:update", kwargs={"pk": other_project.pk}),
        {"name": "Hijacked", "description": "Hijacked"},
    )
    other_project.refresh_from_db()
    assert other_response.status_code == HTTPStatus.NOT_FOUND
    assert other_project.name == "Bob Project"


def test_project_delete_is_owner_only(auth_client, project, other_project):
    other_response = auth_client.delete(
        reverse("projects:delete", kwargs={"pk": other_project.pk}),
    )
    assert other_response.status_code == HTTPStatus.NOT_FOUND
    assert Project.objects.filter(pk=other_project.pk).exists()

    own_response = auth_client.delete(
        reverse("projects:delete", kwargs={"pk": project.pk}),
    )
    assert own_response.status_code == HTTPStatus.OK
    assert not Project.objects.filter(pk=project.pk).exists()


def test_csrf_protection_rejects_post_without_token(user):
    client = Client(enforce_csrf_checks=True)
    client.force_login(user)

    response = client.post(
        reverse("projects:create"),
        {"name": "No CSRF", "description": "Should be rejected"},
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert not Project.objects.filter(name="No CSRF").exists()
