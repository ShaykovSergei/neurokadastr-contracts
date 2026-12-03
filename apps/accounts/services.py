"""Публичная установка пароля. set_password сам сложность не проверяет."""

from __future__ import annotations

from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.password_validation import validate_password


def assign_password(user: AbstractBaseUser, raw_password: str) -> None:
    """Проверяет штатные валидаторы и только потом записывает хеш."""
    validate_password(raw_password, user)
    user.set_password(raw_password)
