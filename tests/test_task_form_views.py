from __future__ import annotations

from http import HTTPStatus

from django.urls import reverse

from alpine_htmx_practice.tasks.models import Task
from alpine_htmx_practice.tasks.models import TaskPriorityEnum
from alpine_htmx_practice.tasks.models import TaskStatusEnum


def test_create_task_form_returns_modal_partial(auth_client, project):
    response = auth_client.get(
        reverse("tasks:create", kwargs={"project_id": project.pk}),
    )

    assert response.status_code == HTTPStatus.OK
    assert "partials/tasks/task_form.html" in [t.name for t in response.templates]
    content = response.content.decode()
    assert "Create Task" in content
    assert (
        f'hx-post="{reverse("tasks:create", kwargs={"project_id": project.pk})}"'
        in content
    )
    assert 'hx-target="#tasksList"' in content
    assert 'hx-swap="innerHTML"' in content
    assert "<html" not in content


def test_create_task_valid_returns_task_list_item(auth_client, project):
    response = auth_client.post(
        reverse("tasks:create", kwargs={"project_id": project.pk}),
        {
            "title": "New Task",
            "description": "Task details",
            "status": TaskStatusEnum.TODO,
            "priority": TaskPriorityEnum.HIGH,
            "due_date": "",
        },
        follow=True,
    )

    assert response.status_code == HTTPStatus.OK
    assert "partials/tasks/task_list_item.html" in [t.name for t in response.templates]
    task = Task.objects.get(title="New Task")
    assert task.project == project
    assert task.priority == TaskPriorityEnum.HIGH
    assert task.title in response.content.decode()


def test_create_task_htmx_request_rebuilds_kanban_in_status_column(
    auth_client,
    project,
):
    response = auth_client.post(
        reverse("tasks:create", kwargs={"project_id": project.pk}),
        {
            "title": "Column Task",
            "description": "",
            "status": TaskStatusEnum.IN_PROGRESS,
            "priority": TaskPriorityEnum.HIGH,
            "due_date": "",
        },
        HTTP_HX_REQUEST="true",
    )

    task = Task.objects.get(title="Column Task")
    assert response.status_code == HTTPStatus.OK
    assert response["HX-Retarget"] == "#tasksList"
    assert response["HX-Reswap"] == "innerHTML"
    assert "partials/tasks/task_kanban.html" in [t.name for t in response.templates]
    columns = {
        column["value"]: column["tasks"]
        for column in response.context["kanban_columns"]
    }
    assert task in columns[TaskStatusEnum.IN_PROGRESS]
    assert task not in columns[TaskStatusEnum.TODO]
    content = response.content.decode()
    assert task.title in content
    assert 'id="taskColumnIN_PROGRESS"' in content


def test_create_task_htmx_request_preserves_active_filters(
    auth_client,
    project,
    make_task,
):
    visible = make_task(project, title="Visible todo", status=TaskStatusEnum.TODO)

    response = auth_client.post(
        reverse("tasks:create", kwargs={"project_id": project.pk}),
        {
            "title": "Filtered out task",
            "description": "",
            "status": TaskStatusEnum.DONE,
            "priority": TaskPriorityEnum.HIGH,
            "due_date": "",
            "status__in": [TaskStatusEnum.TODO],
        },
        HTTP_HX_REQUEST="true",
    )

    assert response.status_code == HTTPStatus.OK
    columns = {
        column["value"]: column["tasks"]
        for column in response.context["kanban_columns"]
    }
    assert columns[TaskStatusEnum.TODO] == [visible]
    assert columns[TaskStatusEnum.DONE] == []
    assert "Filtered out task" not in response.content.decode()


def test_create_task_invalid_returns_422_and_retargets_modal(auth_client, project):
    response = auth_client.post(
        reverse("tasks:create", kwargs={"project_id": project.pk}),
        {
            "title": "",
            "description": "Missing title",
            "status": TaskStatusEnum.TODO,
            "priority": TaskPriorityEnum.MEDIUM,
            "due_date": "",
        },
    )

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY
    assert response["HX-Retarget"] == "#taskFormContainer"
    assert response["HX-Reswap"] == "innerHTML"
    assert "This field is required" in response.content.decode()
    assert not Task.objects.filter(description="Missing title").exists()


def test_update_task_form_returns_modal_partial(auth_client, task):
    response = auth_client.get(
        reverse("tasks:update", kwargs={"pk": task.pk}),
    )

    assert response.status_code == HTTPStatus.OK
    assert "partials/tasks/task_form.html" in [t.name for t in response.templates]
    content = response.content.decode()
    assert "Update Task" in content
    assert f'hx-post="{reverse("tasks:update", kwargs={"pk": task.pk})}"' in content
    assert f'hx-target="#task{task.pk}"' in content


def test_update_task_status_change_rebuilds_kanban(auth_client, task):
    response = auth_client.post(
        reverse("tasks:update", kwargs={"pk": task.pk}),
        {
            "title": task.title,
            "description": task.description,
            "status": TaskStatusEnum.DONE,
            "priority": task.priority,
            "due_date": "",
        },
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
    assert task not in columns[TaskStatusEnum.TODO]


def test_update_task_without_status_change_redirects(auth_client, task):
    response = auth_client.post(
        reverse("tasks:update", kwargs={"pk": task.pk}),
        {
            "title": "Renamed Task",
            "description": task.description,
            "status": task.status,
            "priority": task.priority,
            "due_date": "",
        },
    )

    task.refresh_from_db()
    assert response.status_code == HTTPStatus.FOUND
    assert response["Location"] == reverse("tasks:list-item", kwargs={"pk": task.pk})
    assert task.title == "Renamed Task"


def test_update_task_invalid_returns_422(auth_client, task):
    response = auth_client.post(
        reverse("tasks:update", kwargs={"pk": task.pk}),
        {
            "title": "",
            "description": task.description,
            "status": task.status,
            "priority": task.priority,
            "due_date": "",
        },
    )

    task.refresh_from_db()
    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY
    assert response["HX-Retarget"] == "#taskFormContainer"
    assert response["HX-Reswap"] == "innerHTML"
    assert "This field is required" in response.content.decode()
    assert task.title == "Alice Task"


def test_delete_task_returns_empty_200_for_htmx(auth_client, task):
    response = auth_client.delete(
        reverse("tasks:delete", kwargs={"pk": task.pk}),
    )

    assert response.status_code == HTTPStatus.OK
    assert response.content == b""
    assert not Task.objects.filter(pk=task.pk).exists()


def test_delete_task_rejects_non_delete_methods(auth_client, task):
    response = auth_client.post(
        reverse("tasks:delete", kwargs={"pk": task.pk}),
    )

    assert response.status_code == HTTPStatus.METHOD_NOT_ALLOWED
    assert Task.objects.filter(pk=task.pk).exists()
