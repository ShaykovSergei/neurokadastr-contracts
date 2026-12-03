"""Каноническая форма идентификатора совпадает с PostgreSQL."""

from __future__ import annotations

import pytest
from django.contrib.auth import authenticate
from django.db import IntegrityError, transaction

from apps.accounts.models import User

pytestmark = pytest.mark.django_db


def test_cyrillic_case_spaces_and_login_use_one_form() -> None:
    user = User.objects.create_user("  Иван  ", "ivan@example.com", "secret-pass")
    assert user.username == "иван"
    assert authenticate(username="ИВАН", password="secret-pass") == user
    with pytest.raises(IntegrityError), transaction.atomic():
        User.objects.create_user("иван", "ivan-2@example.com", "secret-pass")


def test_compatibility_form_matches_plain_latin() -> None:
    user = User.objects.create_user("ﬁle", "file@example.com", "secret-pass")
    assert user.username == "file"
    assert authenticate(username="FILE", password="secret-pass") == user
    with pytest.raises(IntegrityError), transaction.atomic():
        User.objects.create_user("file", "file-2@example.com", "secret-pass")


def test_dotted_capital_i_matches_postgresql_lowercase() -> None:
    user = User.objects.create_user("İ", "dotted@example.com", "secret-pass")
    assert user.username == "i"
    with pytest.raises(IntegrityError), transaction.atomic():
        User.objects.create_user("I", "dotted-2@example.com", "secret-pass")


def test_greek_final_sigma_follows_postgresql() -> None:
    user = User.objects.create_user("ΟΣ", "sigma@example.com", "secret-pass")
    assert user.username == "οσ"
    assert authenticate(username="οσ", password="secret-pass") == user


def test_direct_noncanonical_insert_is_rejected() -> None:
    with pytest.raises(IntegrityError), transaction.atomic():
        User.objects.bulk_create([User(username="ИВАН", email="raw@example.com", password="!")])
