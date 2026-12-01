"""Чтение окружения. Значения переменных не печатаются."""

from __future__ import annotations

import os
import sys
from pathlib import Path


def assert_python_version() -> None:
    """Останавливает процесс до сторонних пакетов, если серия Python не 3.13."""
    if sys.version_info[:2] != (3, 13):
        current = ".".join(str(part) for part in sys.version_info[:3])
        raise RuntimeError(
            "Нейрокадастр.Договоры работает только на Python 3.13. "
            f"Текущий интерпретатор: {current}. "
            "Запускайте команды через py -3.13 или активацию .venv."
        )


def load_local_env(base_dir: Path) -> None:
    """Подхватывает локальный .env, не перезаписывая уже заданные переменные.

    Тестовое окружение и явный запрет не читают файл: так проверки не попадают
    в базу из локального .env.
    """
    if os.environ.get("NEUROKADASTR_SKIP_DOTENV") == "1":
        return
    if os.environ.get("DJANGO_SETTINGS_MODULE", "").endswith(".test"):
        return
    from dotenv import load_dotenv

    load_dotenv(base_dir / ".env")


def apply_test_defaults() -> None:
    """Подставляет только фиктивные значения для config.settings.test."""
    if not os.environ.get("DJANGO_SETTINGS_MODULE", "").endswith(".test"):
        return
    defaults = {
        "SECRET_KEY": "test-only-not-a-secret",
        "POSTGRES_DB": "neurokadastr",
        "POSTGRES_USER": "neurokadastr",
        "POSTGRES_PASSWORD": "change-me",
        "POSTGRES_HOST": "127.0.0.1",
        "POSTGRES_PORT": "5432",
        "ALLOWED_HOSTS": "localhost,127.0.0.1,testserver",
    }
    for name, value in defaults.items():
        os.environ.setdefault(name, value)


def required_env(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(f"Переменная окружения {name} обязательна")
    return value


def optional_env(name: str, default: str) -> str:
    value = os.environ.get(name)
    if value is None or value.strip() == "":
        return default
    return value.strip()


def env_flag(name: str, *, default: bool = False) -> bool:
    value = os.environ.get(name)
    if value is None or value.strip() == "":
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def env_csv(name: str, default: str = "") -> list[str]:
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        raw = default
    return [item.strip() for item in raw.split(",") if item.strip()]
