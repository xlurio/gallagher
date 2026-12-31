from __future__ import annotations

from http import HTTPStatus

from django.urls import reverse

from alpine_htmx_practice.tasks.models import TaskStatusEnum


def test_update_task_status_view_returns_kanban_and_moves_task(auth_client, task):
    response = auth_client.post(
        reverse("tasks:update-status", kwargs={"pk": task.pk}),
        {"status": TaskStatusEnum.DONE},
    )

    task.refresh_from_db()
    assert response.status_code == HTTPStatus.OK
    assert response["HX-Retarget"] == "#tasksList"
    assert response["HX-Reswap"] == "innerHTML"
    assert task.status == TaskStatusEnum.DONE
    columns = {
        column["value"]: column["tasks"]
        for column in response.context["kanban_columns"]
    }
    assert task in columns[TaskStatusEnum.DONE]


def test_update_task_status_preserves_active_filters(auth_client, project, make_task):
    moved = make_task(project, title="Move me", status=TaskStatusEnum.TODO)
    remaining = make_task(project, title="Stay in todo", status=TaskStatusEnum.TODO)

    response = auth_client.post(
        reverse("tasks:update-status", kwargs={"pk": moved.pk}),
        {
            "status": TaskStatusEnum.DONE,
            "status__in": [TaskStatusEnum.TODO],
        },
    )

    moved.refresh_from_db()
    assert response.status_code == HTTPStatus.OK
    assert moved.status == TaskStatusEnum.DONE
    columns = {
        column["value"]: column["tasks"]
        for column in response.context["kanban_columns"]
    }
    assert moved not in columns[TaskStatusEnum.TODO]
    assert columns[TaskStatusEnum.TODO] == [remaining]


def test_update_task_status_invalid_status_returns_400(auth_client, task):
    response = auth_client.post(
        reverse("tasks:update-status", kwargs={"pk": task.pk}),
        {"status": "INVALID"},
    )

    task.refresh_from_db()
    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert task.status == TaskStatusEnum.TODO


def test_update_task_status_requires_post(auth_client, task):
    response = auth_client.get(
        reverse("tasks:update-status", kwargs={"pk": task.pk}),
    )

    assert response.status_code == HTTPStatus.METHOD_NOT_ALLOWED


def test_task_search_returns_matching_results_with_links(
    auth_client,
    project,
    make_task,
):
    matching = make_task(project, title="Needle in a haystack")
    make_task(project, title="Completely unrelated")

    response = auth_client.get(reverse("tasks:search"), {"q": "needle"})

    assert response.status_code == HTTPStatus.OK
    assert "partials/tasks/task_search_results.html" in [
        t.name for t in response.templates
    ]
    content = response.content.decode()
    assert matching.title in content
    assert f"?task={matching.pk}" in content
    assert [t.pk for t in response.context["tasks"]] == [matching.pk]


def test_task_search_without_matches_returns_empty_results(auth_client):
    response = auth_client.get(reverse("tasks:search"), {"q": "nothingmatches"})

    assert response.status_code == HTTPStatus.OK
    assert list(response.context["tasks"]) == []
