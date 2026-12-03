"""Нормализация логина и почты. Одна функция для записи, поиска и проверок."""

from __future__ import annotations

from django.core.exceptions import ValidationError
from django.core.validators import EmailValidator
from django.db import connection

# Та же формула, что в ограничении PostgreSQL. Python lower() для части символов расходится.
CANONICAL_IDENTIFIER_SQL = "lower(btrim(normalize(%s, NFKC)))"


def normalize_identifier(value: str | None) -> str:
    """Каноническая форма PostgreSQL: NFKC, обрезка пробелов и lower() базы."""
    if value is None:
        return ""
    text = str(value)
    if text == "":
        return ""
    with connection.cursor() as cursor:
        cursor.execute("SELECT " + CANONICAL_IDENTIFIER_SQL, [text])
        normalized = cursor.fetchone()[0]
    return normalized or ""


def validate_username(value: str) -> None:
    if not value:
        raise ValidationError("Логин обязателен.", code="required")
    if "@" in value:
        raise ValidationError(
            "Логин не может содержать @. Почта указывается в отдельном поле.",
            code="username_at",
        )


def validate_email_address(value: str) -> None:
    if not value:
        raise ValidationError("Электронная почта обязательна.", code="required")
    EmailValidator()(value)
