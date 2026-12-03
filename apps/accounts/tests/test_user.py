"""Модель, менеджер и ограничения идентификаторов."""

from __future__ import annotations

import threading
import uuid

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import identify_hasher
from django.contrib.auth.models import Permission
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.db import IntegrityError, connection, transaction

from apps.accounts.forms import AccountUserCreationForm
from apps.accounts.models import User
from apps.accounts.services import assign_password

pytestmark = pytest.mark.django_db


def test_user_receives_uuid() -> None:
    user = User.objects.create_user("uuid-user", "uuid@example.com", "secret-pass")
    assert isinstance(user.id, uuid.UUID)


def test_create_user_hashes_password_and_normalizes() -> None:
    user = User.objects.create_user("  MiXeD  ", "  Person@Example.com ", "secret-pass")
    assert user.username == "mixed"
    assert user.email == "person@example.com"
    assert user.password != "secret-pass"
    assert identify_hasher(user.password).algorithm
    assert user.check_password("secret-pass")
    assert user.is_staff is False
    assert user.is_superuser is False
    assert user.is_active is True


def test_create_superuser_sets_system_flags() -> None:
    user = User.objects.create_superuser("root", "root@example.com", "secret-pass")
    assert user.is_staff is True
    assert user.is_superuser is True
    assert user.is_active is True


def test_create_superuser_rejects_disabled_staff_flag() -> None:
    with pytest.raises(ValueError, match="is_staff"):
        User.objects.create_superuser(
            "root",
            "root@example.com",
            "secret-pass",
            is_staff=False,
        )


def test_optional_middle_name_and_phone_can_be_empty() -> None:
    user = User.objects.create_user("plain", "plain@example.com", "secret-pass")
    assert user.middle_name == ""
    assert user.phone == ""
    assert user.updated_at is not None


def test_unusable_password_cannot_authenticate() -> None:
    user = User.objects.create_user("locked", "locked@example.com", None)
    assert user.has_usable_password() is False


def test_missing_email_is_rejected() -> None:
    with pytest.raises(ValueError, match="почта"):
        User.objects.create_user("login", "", "secret-pass")


def test_invalid_email_is_rejected() -> None:
    with pytest.raises(ValidationError):
        User.objects.create_user("login", "not-an-email", "secret-pass")


def test_at_sign_is_forbidden_in_username() -> None:
    with pytest.raises(ValidationError):
        User.objects.create_user("user@name", "user@example.com", "secret-pass")


def test_duplicate_username_is_rejected() -> None:
    User.objects.create_user("dup", "dup@example.com", "secret-pass")
    with pytest.raises(IntegrityError), transaction.atomic():
        User.objects.create_user("dup", "other@example.com", "secret-pass")


def test_duplicate_email_is_rejected() -> None:
    User.objects.create_user("one", "same@example.com", "secret-pass")
    with pytest.raises(IntegrityError), transaction.atomic():
        User.objects.create_user("two", "same@example.com", "secret-pass")


def test_case_insensitive_duplicates_are_rejected() -> None:
    User.objects.create_user("Case", "Case@Example.com", "secret-pass")
    with pytest.raises(IntegrityError), transaction.atomic():
        User.objects.create_user("case", "another@example.com", "secret-pass")
    with pytest.raises(IntegrityError), transaction.atomic():
        User.objects.create_user("other", "case@example.com", "secret-pass")


def test_bulk_create_cannot_bypass_database_uniqueness() -> None:
    with pytest.raises(IntegrityError):
        User.objects.bulk_create(
            [
                User(username="Bulk", email="bulk-a@example.com", password="!"),
                User(username="bulk", email="bulk-b@example.com", password="!"),
            ]
        )


@pytest.mark.django_db(transaction=True)
def test_concurrent_username_insert_hits_database_constraint() -> None:
    barrier = threading.Barrier(2)
    outcomes: list[str] = []

    def attempt(email: str) -> None:
        try:
            barrier.wait(timeout=5)
            User.objects.create_user("shared", email, "secret-pass")
            outcomes.append("ok")
        except IntegrityError:
            outcomes.append("conflict")
        finally:
            connection.close()

    threads = [
        threading.Thread(target=attempt, args=("shared-a@example.com",)),
        threading.Thread(target=attempt, args=("shared-b@example.com",)),
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert sorted(outcomes) == ["conflict", "ok"]


def test_password_validators_apply_to_forms_and_service() -> None:
    form = AccountUserCreationForm(
        data={
            "username": "formed",
            "email": "formed@example.com",
            "password1": "12345678",
            "password2": "12345678",
            "usable_password": "true",
        }
    )
    assert form.is_valid() is False
    user = User.objects.create_user("formed", "formed@example.com", None)
    with pytest.raises(ValidationError):
        assign_password(user, "12345678")
    assign_password(user, "Correct-horse-staple-9")
    assert user.check_password("Correct-horse-staple-9")
    validate_password("Correct-horse-staple-9", user)


def test_get_user_model_and_system_permissions() -> None:
    assert get_user_model() is User
    user = User.objects.create_user("perm", "perm@example.com", "secret-pass")
    superuser = User.objects.create_superuser("boss", "boss@example.com", "secret-pass")
    permission = Permission.objects.get(content_type__app_label="accounts", codename="view_user")
    assert user.has_perm("accounts.view_user") is False
    user.user_permissions.add(permission)
    user = User.objects.get(pk=user.pk)
    assert user.has_perm("accounts.view_user") is True
    assert superuser.has_perm("accounts.view_user") is True


def test_createsuperuser_command(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DJANGO_SUPERUSER_PASSWORD", "Correct-horse-staple-9")
    call_command(
        "createsuperuser",
        interactive=False,
        username="cli-root",
        email="cli-root@example.com",
    )
    user = User.objects.get(username="cli-root")
    assert user.is_superuser is True
    assert user.check_password("Correct-horse-staple-9")


def test_migrations_are_recorded_and_repeatable() -> None:
    call_command("makemigrations", "--check", "--dry-run")
    call_command("migrate", "--noinput")
    call_command("migrate", "--noinput")
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT conname
            FROM pg_constraint
            WHERE conname LIKE 'accounts_user_%'
            ORDER BY conname
            """
        )
        names = {row[0] for row in cursor.fetchall()}
        cursor.execute(
            """
            SELECT indexname
            FROM pg_indexes
            WHERE indexname LIKE 'accounts_user_%'
            """
        )
        names.update(row[0] for row in cursor.fetchall())
        cursor.execute(
            """
            SELECT indexdef
            FROM pg_indexes
            WHERE indexname = 'accounts_user_username_ci_uniq'
            """
        )
        indexdef = cursor.fetchone()[0]
    assert "accounts_user_username_ci_uniq" in names
    assert "accounts_user_email_ci_uniq" in names
    assert "accounts_user_username_no_at" in names
    assert "normalize" in indexdef.lower()
