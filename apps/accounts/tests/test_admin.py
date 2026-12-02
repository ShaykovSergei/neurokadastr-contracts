"""Django Admin остаётся служебным и не показывает открытый пароль."""

from __future__ import annotations

import pytest

from apps.accounts.models import User

pytestmark = pytest.mark.django_db

RAW_PASSWORD = "Correct-horse-staple-9"


def test_staff_admin_can_open_user_forms_without_raw_password(client) -> None:
    admin = User.objects.create_superuser("admin", "admin@example.com", RAW_PASSWORD)
    client.force_login(admin)
    added = client.get("/admin/accounts/user/add/")
    changed = client.get(f"/admin/accounts/user/{admin.pk}/change/")
    assert added.status_code == 200
    assert changed.status_code == 200
    assert RAW_PASSWORD not in added.content.decode()
    assert RAW_PASSWORD not in changed.content.decode()
    assert "ReadOnlyPasswordHashWidget" not in changed.content.decode()
    assert admin.password not in changed.content.decode()


def test_staff_without_change_permission_cannot_raise_privileges(client) -> None:
    target = User.objects.create_user("target", "target@example.com", "secret-pass")
    clerk = User.objects.create_user("clerk", "clerk@example.com", "secret-pass", is_staff=True)
    client.force_login(clerk)
    response = client.post(
        f"/admin/accounts/user/{target.pk}/change/",
        {"username": "target", "email": "target@example.com", "is_superuser": "on"},
    )
    assert response.status_code == 403
    target.refresh_from_db()
    assert target.is_superuser is False
    assert target.is_staff is False


def test_non_staff_cannot_open_admin(client) -> None:
    person = User.objects.create_user("person", "person@example.com", "secret-pass")
    client.force_login(person)
    response = client.get("/admin/")
    assert response.status_code == 302
    assert person.is_staff is False
