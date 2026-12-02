"""Ограничения окружений и состав модулей."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import psycopg
import pytest
from django.apps import apps

from config.db import wait_for_database

ROOT = Path(__file__).resolve().parents[3]


def test_python_version_is_3_13() -> None:
    assert sys.version_info[:2] == (3, 13)


def test_python_315_cannot_start_manage_py() -> None:
    try:
        probe = subprocess.run(
            [
                "py",
                "-3.15",
                "-c",
                "import sys; raise SystemExit(0 if sys.version_info[:2] == (3, 15) else 1)",
            ],
            check=False,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError:
        pytest.skip("Команда py на этой машине не установлена")
    if probe.returncode != 0:
        pytest.skip("Интерпретатор Python 3.15 на этой машине не установлен")
    completed = subprocess.run(
        ["py", "-3.15", "manage.py", "check"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    assert completed.returncode != 0
    assert "Python 3.13" in completed.stderr
    assert "3.15" in completed.stderr


def test_only_foundation_and_accounts_apps_are_installed() -> None:
    """accounts добавлен в TASK-002.1. Договорных приложений по-прежнему нет."""
    labels = {model._meta.app_label for model in apps.get_models()}
    assert labels <= {"admin", "auth", "contenttypes", "sessions", "accounts"}
    assert "accounts" in labels


def test_wait_for_database_exits_without_secrets(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail(*args: object, **kwargs: object) -> None:
        raise psycopg.OperationalError("connection refused")

    monkeypatch.setattr(psycopg, "connect", fail)
    with pytest.raises(SystemExit, match="База данных не ответила вовремя"):
        wait_for_database(timeout_seconds=0)


def _settings_env(module: str, **overrides: str) -> dict[str, str]:
    env = os.environ.copy()
    env["NEUROKADASTR_SKIP_DOTENV"] = "1"
    env["DJANGO_SETTINGS_MODULE"] = module
    env["PYTHONPATH"] = str(ROOT)
    env.update(overrides)
    return env


def _import_settings(module: str, **overrides: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-c", f"import {module}"],
        cwd=ROOT,
        env=_settings_env(module, **overrides),
        capture_output=True,
        text=True,
        check=False,
    )


def test_local_pytest_refuses_working_database_port() -> None:
    env = os.environ.copy()
    env["DJANGO_SETTINGS_MODULE"] = "config.settings.test"
    env["NEUROKADASTR_SKIP_DOTENV"] = "1"
    env["POSTGRES_PORT"] = "5432"
    env.pop("GITHUB_ACTIONS", None)
    completed = subprocess.run(
        [sys.executable, "-c", "import config.settings.test"],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode != 0
    assert "5432" in completed.stderr


def test_dev_accepts_local_placeholders() -> None:
    completed = _import_settings(
        "config.settings.dev",
        SECRET_KEY="change-me",
        POSTGRES_DB="neurokadastr",
        POSTGRES_USER="neurokadastr",
        POSTGRES_PASSWORD="change-me",
        ALLOWED_HOSTS="localhost,127.0.0.1",
    )
    assert completed.returncode == 0, completed.stderr


@pytest.mark.parametrize("module", ["config.settings.prod", "config.settings.staging"])
def test_hardened_settings_reject_placeholder_secret(module: str) -> None:
    completed = _import_settings(
        module,
        SECRET_KEY="change-me",
        POSTGRES_DB="neurokadastr",
        POSTGRES_USER="neurokadastr",
        POSTGRES_PASSWORD="local-db-password-not-for-production",
        ALLOWED_HOSTS="contracts.example",
    )
    assert completed.returncode != 0
    assert "SECRET_KEY" in completed.stderr


@pytest.mark.parametrize("module", ["config.settings.prod", "config.settings.staging"])
def test_hardened_settings_reject_placeholder_password(module: str) -> None:
    completed = _import_settings(
        module,
        SECRET_KEY="k" * 50,
        POSTGRES_DB="neurokadastr",
        POSTGRES_USER="neurokadastr",
        POSTGRES_PASSWORD="change-me",
        ALLOWED_HOSTS="contracts.example",
    )
    assert completed.returncode != 0
    assert "POSTGRES_PASSWORD" in completed.stderr


@pytest.mark.parametrize("module", ["config.settings.prod", "config.settings.staging"])
def test_hardened_settings_accept_explicit_values(module: str) -> None:
    completed = _import_settings(
        module,
        SECRET_KEY="k" * 50,
        POSTGRES_DB="neurokadastr",
        POSTGRES_USER="neurokadastr",
        POSTGRES_PASSWORD="local-db-password-not-for-production",
        ALLOWED_HOSTS="contracts.example",
    )
    assert completed.returncode == 0, completed.stderr
