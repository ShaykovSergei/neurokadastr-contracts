"""Подключение к PostgreSQL. Пароль не попадает в сообщения об ошибках."""

from __future__ import annotations

import time

import psycopg

from config.env import optional_env, required_env


def database_settings() -> dict[str, dict[str, object]]:
    return {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": required_env("POSTGRES_DB"),
            "USER": required_env("POSTGRES_USER"),
            "PASSWORD": required_env("POSTGRES_PASSWORD"),
            "HOST": optional_env("POSTGRES_HOST", "127.0.0.1"),
            "PORT": optional_env("POSTGRES_PORT", "5432"),
            "CONN_MAX_AGE": int(optional_env("POSTGRES_CONN_MAX_AGE", "60")),
            "OPTIONS": {
                "connect_timeout": int(optional_env("POSTGRES_CONNECT_TIMEOUT", "5")),
                "application_name": "neurokadastr-contracts",
            },
        }
    }


def wait_for_database(*, timeout_seconds: float | None = None) -> None:
    """Ждёт SELECT 1. При неудаче завершает процесс без параметров подключения."""
    timeout = (
        float(optional_env("DB_WAIT_SECONDS", "60")) if timeout_seconds is None else timeout_seconds
    )
    params = {
        "host": optional_env("POSTGRES_HOST", "127.0.0.1"),
        "port": optional_env("POSTGRES_PORT", "5432"),
        "dbname": required_env("POSTGRES_DB"),
        "user": required_env("POSTGRES_USER"),
        "password": required_env("POSTGRES_PASSWORD"),
        "connect_timeout": 3,
        "application_name": "neurokadastr-contracts",
    }
    deadline = time.monotonic() + timeout
    while True:
        try:
            with psycopg.connect(**params) as connection:
                connection.execute("SELECT 1")
            return
        except psycopg.OperationalError:
            if time.monotonic() >= deadline:
                raise SystemExit("База данных не ответила вовремя") from None
            time.sleep(1)
