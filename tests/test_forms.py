from __future__ import annotations

import pytest

from alpine_htmx_practice.projects.forms import ProjectForm
from alpine_htmx_practice.tasks.forms import TaskForm
from alpine_htmx_practice.tasks.forms import TaskStatusForm
from alpine_htmx_practice.tasks.models import Task
from alpine_htmx_practice.tasks.models import TaskPriorityEnum
from alpine_htmx_practice.tasks.models import TaskStatusEnum


def test_project_form_valid():
    form = ProjectForm(data={"name": "New Project", "description": "Details"})

    assert form.is_valid()


@pytest.mark.parametrize(
    ("data", "invalid_field"),
    [
        ({"name": "", "description": "Details"}, "name"),
        ({"name": "Name", "description": ""}, "description"),
    ],
)
def test_project_form_requires_name_and_description(data, invalid_field):
    form = ProjectForm(data=data)

    assert not form.is_valid()
    assert invalid_field in form.errors


def test_task_form_valid_with_optional_fields_blank():
    form = TaskForm(
        data={
            "title": "Task title",
            "description": "",
            "status": TaskStatusEnum.TODO,
            "priority": TaskPriorityEnum.LOW,
            "due_date": "",
        },
    )

    assert form.is_valid()
    task = form.save(commit=False)
    assert task.title == "Task title"
    assert task.description == ""
    assert task.due_date is None


def test_task_form_valid_with_all_fields(project):
    form = TaskForm(
        data={
            "title": "Full task",
            "description": "Long description",
            "status": TaskStatusEnum.IN_PROGRESS,
            "priority": TaskPriorityEnum.HIGH,
            "due_date": "2026-12-31",
        },
    )

    assert form.is_valid()
    task = form.save(commit=False)
    task.project = project
    task.save()

    saved = Task.objects.get(pk=task.pk)
    assert saved.status == TaskStatusEnum.IN_PROGRESS
    assert saved.priority == TaskPriorityEnum.HIGH
    assert str(saved.due_date) == "2026-12-31"


@pytest.mark.parametrize(
    ("overrides", "invalid_field"),
    [
        ({"title": ""}, "title"),
        ({"status": "UNKNOWN"}, "status"),
        ({"priority": 99}, "priority"),
        ({"due_date": "not-a-date"}, "due_date"),
    ],
)
def test_task_form_invalid_values(overrides, invalid_field):
    data = {
        "title": "Task title",
        "description": "",
        "status": TaskStatusEnum.TODO,
        "priority": TaskPriorityEnum.MEDIUM,
        "due_date": "",
    }
    data.update(overrides)

    form = TaskForm(data=data)

    assert not form.is_valid()
    assert invalid_field in form.errors


def test_task_status_form_accepts_valid_status(task):
    form = TaskStatusForm(
        data={"status": TaskStatusEnum.DONE},
        instance=task,
    )

    assert form.is_valid()
    form.save()
    task.refresh_from_db()
    assert task.status == TaskStatusEnum.DONE


def test_task_status_form_rejects_invalid_status(task):
    form = TaskStatusForm(data={"status": "INVALID"}, instance=task)

    assert not form.is_valid()
    assert "status" in form.errors
