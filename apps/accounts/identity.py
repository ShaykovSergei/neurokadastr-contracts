"""Нормализация логина и почты. Одна функция для записи, поиска и проверок."""

from __future__ import annotations

import unicodedata

from django.core.exceptions import ValidationError
from django.core.validators import EmailValidator


def normalize_identifier(value: str | None) -> str:
    """NFKC, обрезка пробелов и нижний регистр. Пустое значение остаётся пустым."""
    if value is None:
        return ""
    return unicodedata.normalize("NFKC", str(value)).strip().lower()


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
