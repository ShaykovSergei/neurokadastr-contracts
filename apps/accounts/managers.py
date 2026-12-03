"""Создание пользователей. Пароль хеширует Django, сложность здесь не проверяется."""

from __future__ import annotations

from django.contrib.auth.models import UserManager as DjangoUserManager

from apps.accounts.identity import normalize_identifier


class UserManager(DjangoUserManager):
    @classmethod
    def normalize_email(cls, email: str | None) -> str:
        return normalize_identifier(email)

    def _create_user_object(self, username, email, password, **extra_fields):
        if not username or not str(username).strip():
            raise ValueError("Логин обязателен")
        if email is None or not str(email).strip():
            raise ValueError("Электронная почта обязательна")
        return super()._create_user_object(username, email, password, **extra_fields)

    def create_user(self, username, email=None, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(username, email, password, **extra_fields)

    def create_superuser(self, username, email=None, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        if extra_fields.get("is_staff") is not True:
            raise ValueError("Суперпользователь должен иметь is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Суперпользователь должен иметь is_superuser=True.")
        return self._create_user(username, email, password, **extra_fields)
