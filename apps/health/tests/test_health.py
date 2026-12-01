"""Проверки ответа health без живой базы."""

from __future__ import annotations

import logging

import pytest
from django.db import OperationalError
from django.test import Client
from django.urls import reverse

from apps.health.services import database_is_available


def test_health_routes() -> None:
    assert reverse("health") == "/health/"
    assert reverse("api-health") == "/api/v1/health/"


@pytest.mark.parametrize("path", ["/health/", "/api/v1/health/"])
def test_health_ok_hides_configuration(client, monkeypatch, path: str) -> None:
    monkeypatch.setattr("apps.health.views.database_is_available", lambda: True)
    response = client.get(path, {"password": "should-not-appear"}, HTTP_X_SECRET="nope")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert response["Cache-Control"] == "no-store"
    body = response.content.decode()
    assert "should-not-appear" not in body
    assert "nope" not in body
    for token in ("secret", "password", "debug", "postgres", "engine"):
        assert token not in body.lower()


def test_health_unavailable_when_database_is_down(client, monkeypatch) -> None:
    monkeypatch.setattr("apps.health.views.database_is_available", lambda: False)
    response = client.get("/health/")
    assert response.status_code == 503
    assert response.json() == {"status": "unavailable"}
    assert "Cache-Control" in response


def test_health_rejects_post_without_csrf_token() -> None:
    response = Client(enforce_csrf_checks=True).post("/health/")
    assert response.status_code == 403


def test_health_rejects_post_even_with_csrf_token() -> None:
    client = Client(enforce_csrf_checks=True)
    client.get("/admin/login/")
    token = client.cookies["csrftoken"].value
    response = client.post("/health/", HTTP_X_CSRFTOKEN=token)
    assert response.status_code == 405


def test_database_failure_log_has_no_details(monkeypatch, caplog: pytest.LogCaptureFixture) -> None:
    password = "super-secret-db-password"

    class Broken:
        def __enter__(self) -> None:
            raise OperationalError(f"password={password} host=db.internal")

        def __exit__(self, *args: object) -> bool:
            return False

    monkeypatch.setattr("apps.health.services.connection.cursor", lambda: Broken())
    with caplog.at_level(logging.WARNING):
        assert database_is_available() is False
    assert password not in caplog.text
    assert "db.internal" not in caplog.text
    assert "OperationalError" in caplog.text
