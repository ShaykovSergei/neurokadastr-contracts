"""Ограничения, общие для staging и production."""

from __future__ import annotations

from django.core.exceptions import ImproperlyConfigured

REJECTED_SECRET_KEYS = frozenset({"change-me", "changeme", "test-only-not-a-secret"})
REJECTED_PASSWORDS = frozenset({"change-me", "changeme", "test-only-not-a-secret"})
MIN_SECRET_LENGTH = 50


def assert_hardened(
    *,
    secret_key: str,
    allowed_hosts: list[str],
    database_password: str,
) -> None:
    normalized_secret = secret_key.strip()
    if (
        normalized_secret.lower() in REJECTED_SECRET_KEYS
        or len(normalized_secret) < MIN_SECRET_LENGTH
    ):
        raise ImproperlyConfigured("SECRET_KEY не подходит для этого окружения")
    if not allowed_hosts or "*" in allowed_hosts:
        raise ImproperlyConfigured("ALLOWED_HOSTS должен содержать явные имена хостов")
    if database_password in REJECTED_PASSWORDS:
        raise ImproperlyConfigured("POSTGRES_PASSWORD не подходит для этого окружения")
