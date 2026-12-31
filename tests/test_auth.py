from __future__ import annotations

from http import HTTPStatus

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import reverse

User = get_user_model()


def test_login_page_renders(anonymous_client):
    response = anonymous_client.get(reverse("login"))

    assert response.status_code == HTTPStatus.OK
    content = response.content.decode()
    assert "Sign In" in content
    assert f'action="{reverse("login")}"' in content


def test_signup_page_renders(anonymous_client):
    response = anonymous_client.get(reverse("signup"))

    assert response.status_code == HTTPStatus.OK
    content = response.content.decode()
    assert "Sign Up" in content
    assert f'action="{reverse("signup")}"' in content


def test_signup_creates_user_and_logs_them_in(anonymous_client, password):
    response = anonymous_client.post(
        reverse("signup"),
        {
            "username": "charlie",
            "password1": password,
            "password2": password,
        },
    )

    assert response.status_code == HTTPStatus.FOUND
    assert response["Location"] == reverse("projects:list")
    user = User.objects.get(username="charlie")
    assert str(user.pk) == anonymous_client.session.get("_auth_user_id")
    assert anonymous_client.get(reverse("projects:list")).status_code == HTTPStatus.OK


def test_signup_rejects_mismatched_passwords(anonymous_client, password):
    response = anonymous_client.post(
        reverse("signup"),
        {
            "username": "charlie",
            "password1": password,
            "password2": f"{password}-different",
        },
    )

    assert response.status_code == HTTPStatus.OK
    assert not User.objects.filter(username="charlie").exists()
    assert "password" in response.content.decode().lower()


def test_login_success_redirects_and_authenticates(anonymous_client, user, password):
    response = anonymous_client.post(
        reverse("login"),
        {"username": user.username, "password": password},
    )

    assert response.status_code == HTTPStatus.FOUND
    assert response["Location"] == reverse("projects:list")
    assert anonymous_client.session.get("_auth_user_id") == str(user.pk)


def test_login_failure_shows_form_error(anonymous_client, user):
    response = anonymous_client.post(
        reverse("login"),
        {"username": user.username, "password": "wrong-password"},
    )

    assert response.status_code == HTTPStatus.OK
    assert "_auth_user_id" not in anonymous_client.session
    assert "correct" in response.content.decode().lower()


def test_login_honors_next_redirect(anonymous_client, user, password):
    target = reverse("projects:list")
    response = anonymous_client.post(
        reverse("login"),
        {"username": user.username, "password": password, "next": target},
    )

    assert response.status_code == HTTPStatus.FOUND
    assert response["Location"] == target


def test_login_required_redirect_includes_next(anonymous_client):
    response = anonymous_client.get(reverse("projects:list"))

    assert response.status_code == HTTPStatus.FOUND
    assert response["Location"] == f"{reverse('login')}?next={reverse('projects:list')}"


def test_logout_requires_post_and_clears_session(auth_client, user):
    get_response = auth_client.get(reverse("logout"))
    assert get_response.status_code == HTTPStatus.METHOD_NOT_ALLOWED

    response = auth_client.post(reverse("logout"))

    assert response.status_code == HTTPStatus.FOUND
    assert response["Location"] == reverse("login")
    assert "_auth_user_id" not in auth_client.session
    assert auth_client.get(reverse("projects:list")).status_code == HTTPStatus.FOUND


def test_navbar_reflects_authentication_state(anonymous_client, auth_client, user):
    anonymous_content = anonymous_client.get(reverse("login")).content.decode()
    assert f'href="{reverse("login")}"' in anonymous_content
    assert f'href="{reverse("signup")}"' in anonymous_content
    assert "Sign out" not in anonymous_content
    assert 'hx-get="/tasks/search"' not in anonymous_content

    authenticated_content = auth_client.get(reverse("projects:list")).content.decode()
    assert user.get_username() in authenticated_content
    assert f'action="{reverse("logout")}"' in authenticated_content
    assert "Sign out" in authenticated_content
    assert 'hx-get="/tasks/search"' in authenticated_content


@pytest.mark.parametrize("url_name", ["projects:list", "tasks:search"])
def test_anonymous_htmx_request_gets_hx_redirect(anonymous_client, url_name):
    response = anonymous_client.get(
        reverse(url_name),
        HTTP_HX_REQUEST="true",
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert response["HX-Redirect"].startswith(f"{reverse('login')}?next=")


def test_authenticated_user_is_not_redirected_from_login(auth_client):
    # Django's LoginView renders the page unless redirect_authenticated_user is set.
    response = auth_client.get(reverse("login"))
    assert response.status_code == HTTPStatus.OK


def test_password_reset_page_is_available(db):
    # Native Django auth URLs are wired in, so password reset works out of the box.
    client = Client()
    response = client.get(reverse("password_reset"))
    assert response.status_code == HTTPStatus.OK
