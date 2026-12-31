from __future__ import annotations

import pytest
from django.contrib.auth import get_user_model
from django.test import Client

from alpine_htmx_practice.projects.models import Project
from alpine_htmx_practice.tasks.models import Task
from alpine_htmx_practice.tasks.models import TaskPriorityEnum
from alpine_htmx_practice.tasks.models import TaskStatusEnum

User = get_user_model()

PASSWORD = "Very-Clever-Password-2026!"  # noqa: S105


@pytest.fixture
def password() -> str:
    return PASSWORD


@pytest.fixture
def user(db) -> User:
    return User.objects.create_user(
        username="alice",
        email="alice@example.com",
        password=PASSWORD,
    )


@pytest.fixture
def other_user(db) -> User:
    return User.objects.create_user(
        username="bob",
        email="bob@example.com",
        password=PASSWORD,
    )


@pytest.fixture
def make_project(db):
    def _make_project(owner, **overrides) -> Project:
        defaults = {
            "name": "Project",
            "description": "Project description",
        }
        defaults.update(overrides)
        return Project.objects.create(owner=owner, **defaults)

    return _make_project


@pytest.fixture
def project(user, make_project) -> Project:
    return make_project(user, name="Alice Project", description="Owned by Alice")


@pytest.fixture
def other_project(other_user, make_project) -> Project:
    return make_project(other_user, name="Bob Project", description="Owned by Bob")


@pytest.fixture
def make_task(db):
    def _make_task(project, **overrides) -> Task:
        defaults = {
            "title": "Task",
            "description": "Task description",
            "status": TaskStatusEnum.TODO,
            "priority": TaskPriorityEnum.MEDIUM,
            "due_date": None,
        }
        defaults.update(overrides)
        return Task.objects.create(project=project, **defaults)

    return _make_task


@pytest.fixture
def task(project, make_task) -> Task:
    return make_task(project, title="Alice Task")


@pytest.fixture
def other_task(other_project, make_task) -> Task:
    return make_task(other_project, title="Bob Task")


@pytest.fixture
def auth_client(user) -> Client:
    client = Client()
    client.force_login(user)
    return client


@pytest.fixture
def other_client(other_user) -> Client:
    client = Client()
    client.force_login(other_user)
    return client


@pytest.fixture
def anonymous_client(db) -> Client:
    return Client()
