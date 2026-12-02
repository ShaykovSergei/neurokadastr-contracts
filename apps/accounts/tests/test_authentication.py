"""Вход по логину или почте без раскрытия причины отказа."""

from __future__ import annotations

import pytest
from django.conf import settings
from django.contrib.auth import authenticate, get_user_model

from apps.accounts.models import User

pytestmark = pytest.mark.django_db


def test_only_login_or_email_backend_is_enabled() -> None:
    assert settings.AUTHENTICATION_BACKENDS == ["apps.accounts.backends.LoginOrEmailBackend"]
    assert settings.AUTH_USER_MODEL == "accounts.User"


def test_login_by_username_and_email_is_case_insensitive() -> None:
    user = User.objects.create_user("login", "person@example.com", "secret-pass")
    assert authenticate(username="Login", password="secret-pass") == user
    assert authenticate(username="  Person@Example.com ", password="secret-pass") == user


def test_wrong_password_unknown_user_and_inactive_user_are_rejected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    user = User.objects.create_user("login", "person@example.com", "secret-pass")
    assert authenticate(username="login", password="wrong-pass") is None
    user.is_active = False
    user.save(update_fields=["is_active"])
    assert authenticate(username="login", password="secret-pass") is None
    calls: list[str] = []
    original = get_user_model().set_password

    def spy(self, raw_password: str) -> None:
        calls.append("hashed")
        original(self, raw_password)

    monkeypatch.setattr(get_user_model(), "set_password", spy)
    assert authenticate(username="missing", password="secret-pass") is None
    assert calls == ["hashed"]


def test_unusable_password_is_rejected() -> None:
    User.objects.create_user("locked", "locked@example.com", None)
    assert authenticate(username="locked", password="secret-pass") is None
