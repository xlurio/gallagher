from __future__ import annotations

from http import HTTPStatus

from django.urls import reverse

from alpine_htmx_practice.tasks.models import Task


def test_task_list_requires_project_ownership(auth_client, project, other_project):
    own_response = auth_client.get(
        reverse("tasks:list", kwargs={"project_id": project.pk}),
    )
    other_response = auth_client.get(
        reverse("tasks:list", kwargs={"project_id": other_project.pk}),
    )

    assert own_response.status_code == HTTPStatus.OK
    assert other_response.status_code == HTTPStatus.NOT_FOUND


def test_task_list_item_is_owner_only(auth_client, task, other_task):
    own_response = auth_client.get(
        reverse("tasks:list-item", kwargs={"pk": task.pk}),
    )
    other_response = auth_client.get(
        reverse("tasks:list-item", kwargs={"pk": other_task.pk}),
    )

    assert own_response.status_code == HTTPStatus.OK
    assert other_response.status_code == HTTPStatus.NOT_FOUND


def test_task_create_requires_project_ownership(
    auth_client,
    project,
    other_project,
):
    other_get = auth_client.get(
        reverse("tasks:create", kwargs={"project_id": other_project.pk}),
    )
    assert other_get.status_code == HTTPStatus.NOT_FOUND

    other_post = auth_client.post(
        reverse("tasks:create", kwargs={"project_id": other_project.pk}),
        {"title": "Injected", "description": "", "status": "TODO", "priority": 0},
    )
    assert other_post.status_code == HTTPStatus.NOT_FOUND
    assert not Task.objects.filter(title="Injected").exists()

    own_post = auth_client.post(
        reverse("tasks:create", kwargs={"project_id": project.pk}),
        {"title": "Own task", "description": "", "status": "TODO", "priority": 1},
    )
    assert own_post.status_code == HTTPStatus.FOUND
    created = Task.objects.get(title="Own task")
    assert created.project == project


def test_task_update_is_owner_only(auth_client, task, other_task):
    own_response = auth_client.post(
        reverse("tasks:update", kwargs={"pk": task.pk}),
        {
            "title": "Renamed Task",
            "description": "Updated",
            "status": "TODO",
            "priority": 1,
        },
    )
    task.refresh_from_db()
    assert own_response.status_code == HTTPStatus.FOUND
    assert task.title == "Renamed Task"

    other_response = auth_client.post(
        reverse("tasks:update", kwargs={"pk": other_task.pk}),
        {
            "title": "Hijacked Task",
            "description": "Hijacked",
            "status": "DONE",
            "priority": 2,
        },
    )
    other_task.refresh_from_db()
    assert other_response.status_code == HTTPStatus.NOT_FOUND
    assert other_task.title == "Bob Task"


def test_task_delete_is_owner_only(auth_client, task, other_task):
    other_response = auth_client.delete(
        reverse("tasks:delete", kwargs={"pk": other_task.pk}),
    )
    assert other_response.status_code == HTTPStatus.NOT_FOUND
    assert Task.objects.filter(pk=other_task.pk).exists()

    own_response = auth_client.delete(
        reverse("tasks:delete", kwargs={"pk": task.pk}),
    )
    assert own_response.status_code == HTTPStatus.OK
    assert not Task.objects.filter(pk=task.pk).exists()


def test_task_status_update_is_owner_only(auth_client, task, other_task):
    other_response = auth_client.post(
        reverse("tasks:update-status", kwargs={"pk": other_task.pk}),
        {"status": "DONE"},
    )
    other_task.refresh_from_db()
    assert other_response.status_code == HTTPStatus.NOT_FOUND
    assert other_task.status == "TODO"

    own_response = auth_client.post(
        reverse("tasks:update-status", kwargs={"pk": task.pk}),
        {"status": "DONE"},
    )
    task.refresh_from_db()
    assert own_response.status_code == HTTPStatus.OK
    assert task.status == "DONE"


def test_task_search_only_returns_own_tasks(auth_client, task, other_task):
    task.title = "alpha uniqueterm"
    task.save(update_fields=["title"])
    other_task.title = "beta uniqueterm"
    other_task.save(update_fields=["title"])

    response = auth_client.get(reverse("tasks:search"), {"q": "uniqueterm"})

    assert response.status_code == HTTPStatus.OK
    content = response.content.decode()
    assert task.title in content
    assert other_task.title not in content
    assert [t.pk for t in response.context["tasks"]] == [task.pk]
