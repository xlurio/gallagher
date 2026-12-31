from __future__ import annotations

from http import HTTPStatus

from django.http import QueryDict
from django.urls import reverse

from alpine_htmx_practice.tasks.models import Task
from alpine_htmx_practice.tasks.models import TaskPriorityEnum
from alpine_htmx_practice.tasks.models import TaskStatusEnum
from alpine_htmx_practice.tasks.views import get_filtered_tasks
from alpine_htmx_practice.tasks.views import group_tasks_by_status


def test_tasks_list_page_renders_kanban(auth_client, project, task):
    response = auth_client.get(
        reverse("tasks:list", kwargs={"project_id": project.pk}),
    )

    assert response.status_code == HTTPStatus.OK
    assert "pages/tasks/list_tasks.html" in [t.name for t in response.templates]
    content = response.content.decode()
    assert project.name in content
    assert task.title in content


def test_tasks_list_htmx_request_returns_kanban_partial(auth_client, project, task):
    response = auth_client.get(
        reverse("tasks:list", kwargs={"project_id": project.pk}),
        HTTP_HX_REQUEST="true",
    )

    assert response.status_code == HTTPStatus.OK
    assert "partials/tasks/task_kanban.html" in [t.name for t in response.templates]
    content = response.content.decode()
    assert "<html" not in content
    assert 'id="taskColumnTODO"' in content
    assert 'id="taskColumnIN_PROGRESS"' in content
    assert 'id="taskColumnDONE"' in content
    assert task.title in content


def test_filter_tasks_by_status(auth_client, project, make_task):
    todo = make_task(project, title="Todo only", status=TaskStatusEnum.TODO)
    in_progress = make_task(
        project,
        title="In progress only",
        status=TaskStatusEnum.IN_PROGRESS,
    )
    done = make_task(project, title="Done only", status=TaskStatusEnum.DONE)

    response = auth_client.get(
        reverse("tasks:list", kwargs={"project_id": project.pk}),
        {"status__in": [TaskStatusEnum.TODO]},
        HTTP_HX_REQUEST="true",
    )

    assert response.status_code == HTTPStatus.OK
    assert {t.pk for t in response.context["object_list"]} == {todo.pk}
    content = response.content.decode()
    assert todo.title in content
    assert in_progress.title not in content
    assert done.title not in content


def test_filter_tasks_by_multiple_priorities(auth_client, project, make_task):
    low = make_task(project, title="Low priority", priority=TaskPriorityEnum.LOW)
    medium = make_task(
        project,
        title="Medium priority",
        priority=TaskPriorityEnum.MEDIUM,
    )
    high = make_task(project, title="High priority", priority=TaskPriorityEnum.HIGH)

    response = auth_client.get(
        reverse("tasks:list", kwargs={"project_id": project.pk}),
        {"priority__in": [TaskPriorityEnum.MEDIUM, TaskPriorityEnum.HIGH]},
        HTTP_HX_REQUEST="true",
    )

    assert response.status_code == HTTPStatus.OK
    assert {t.pk for t in response.context["object_list"]} == {medium.pk, high.pk}
    content = response.content.decode()
    assert medium.title in content
    assert high.title in content
    assert low.title not in content


def test_filter_tasks_by_status_and_priority(auth_client, project, make_task):
    matching = make_task(
        project,
        title="Matching",
        status=TaskStatusEnum.TODO,
        priority=TaskPriorityEnum.HIGH,
    )
    wrong_status = make_task(
        project,
        title="Wrong status",
        status=TaskStatusEnum.DONE,
        priority=TaskPriorityEnum.HIGH,
    )
    wrong_priority = make_task(
        project,
        title="Wrong priority",
        status=TaskStatusEnum.TODO,
        priority=TaskPriorityEnum.LOW,
    )

    response = auth_client.get(
        reverse("tasks:list", kwargs={"project_id": project.pk}),
        {
            "status__in": [TaskStatusEnum.TODO],
            "priority__in": [TaskPriorityEnum.HIGH],
        },
        HTTP_HX_REQUEST="true",
    )

    assert response.status_code == HTTPStatus.OK
    assert {t.pk for t in response.context["object_list"]} == {matching.pk}
    content = response.content.decode()
    assert matching.title in content
    assert wrong_status.title not in content
    assert wrong_priority.title not in content


def test_filter_tasks_does_not_include_other_projects(
    auth_client,
    project,
    other_project,
    make_task,
):
    own = make_task(project, title="Own task", status=TaskStatusEnum.TODO)
    foreign = make_task(other_project, title="Foreign task", status=TaskStatusEnum.TODO)

    response = auth_client.get(
        reverse("tasks:list", kwargs={"project_id": project.pk}),
        {"status__in": [TaskStatusEnum.TODO]},
        HTTP_HX_REQUEST="true",
    )

    assert {t.pk for t in response.context["object_list"]} == {own.pk}
    assert foreign.title not in response.content.decode()


def test_group_tasks_by_status_groups_and_orders_columns(project, make_task):
    todo = make_task(project, title="Todo task", status=TaskStatusEnum.TODO)
    done = make_task(project, title="Done task", status=TaskStatusEnum.DONE)

    columns = group_tasks_by_status(Task.objects.filter(project=project))

    assert [column["value"] for column in columns] == [
        TaskStatusEnum.TODO,
        TaskStatusEnum.IN_PROGRESS,
        TaskStatusEnum.DONE,
    ]
    assert columns[0]["tasks"] == [todo]
    assert columns[1]["tasks"] == []
    assert columns[2]["tasks"] == [done]


def test_get_filtered_tasks_scopes_queryset_to_user(
    project,
    other_project,
    user,
    make_task,
):
    own = make_task(project, title="Own", status=TaskStatusEnum.TODO)
    make_task(other_project, title="Foreign", status=TaskStatusEnum.TODO)

    data = QueryDict("", mutable=True)
    data.setlist("status__in", [TaskStatusEnum.TODO])

    own_tasks = get_filtered_tasks(project.pk, data, user)
    foreign_tasks = get_filtered_tasks(other_project.pk, data, user)

    assert list(own_tasks) == [own]
    assert list(foreign_tasks) == []
