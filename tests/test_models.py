from __future__ import annotations

import pytest
from django.utils import timezone

from alpine_htmx_practice.projects.models import Project
from alpine_htmx_practice.tasks.models import Task
from alpine_htmx_practice.tasks.models import TaskPriorityEnum
from alpine_htmx_practice.tasks.models import TaskStatusEnum


def test_project_owner_relationship(project, user, other_user):
    assert project.owner == user
    assert project in user.projects.all()
    assert project not in other_user.projects.all()


def test_project_created_at_is_set(project):
    assert project.created_at is not None


def test_deleting_user_cascades_to_projects_and_tasks(user, project, task):
    user.delete()

    assert not Project.objects.filter(pk=project.pk).exists()
    assert not Task.objects.filter(pk=task.pk).exists()


def test_task_belongs_to_project(task, project):
    assert task.project == project
    assert task in project.task_set.all()


def test_task_defaults(make_task, project):
    task = make_task(project, description="", due_date=None)

    assert task.status == TaskStatusEnum.TODO
    assert task.description == ""
    assert task.due_date is None


def test_task_choices_and_values():
    assert TaskStatusEnum.values == ["TODO", "IN_PROGRESS", "DONE"]
    assert TaskPriorityEnum.values == [0, 1, 2]
    assert TaskPriorityEnum.LOW.label == "low"
    assert TaskPriorityEnum.MEDIUM.label == "medium"
    assert TaskPriorityEnum.HIGH.label == "high"


def test_task_priority_and_due_date_persist(make_task, project):
    due_date = timezone.now().date()
    task = make_task(
        project,
        title="Important task",
        description="With details",
        status=TaskStatusEnum.IN_PROGRESS,
        priority=TaskPriorityEnum.HIGH,
        due_date=due_date,
    )

    task.refresh_from_db()

    assert task.title == "Important task"
    assert task.description == "With details"
    assert task.status == TaskStatusEnum.IN_PROGRESS
    assert task.priority == TaskPriorityEnum.HIGH
    assert task.due_date == due_date


def test_deleting_project_cascades_to_tasks(project, task):
    project.delete()

    assert not Task.objects.filter(pk=task.pk).exists()


@pytest.mark.parametrize(
    ("status", "expected"),
    [
        (TaskStatusEnum.TODO, "to do"),
        (TaskStatusEnum.IN_PROGRESS, "in progress"),
        (TaskStatusEnum.DONE, "done"),
    ],
)
def test_task_status_display(make_task, project, status, expected):
    task = make_task(project, status=status)

    assert task.get_status_display() == expected
