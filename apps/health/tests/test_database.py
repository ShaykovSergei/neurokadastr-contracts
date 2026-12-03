"""Проверка реального подключения и миграций PostgreSQL."""

from __future__ import annotations

import os

import pytest
from django.db import connection


@pytest.mark.django_db
def test_health_uses_database(client) -> None:
    response = client.get("/health/")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.django_db
def test_migrations_create_django_tables() -> None:
    assert connection.settings_dict["NAME"] == f"test_{os.environ['POSTGRES_DB']}"
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        assert cursor.fetchone() == (1,)
    tables = set(connection.introspection.table_names())
    assert "django_migrations" in tables
    assert "accounts_user" in tables
