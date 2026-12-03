"""Собственная модель пользователя. Связи с организацией здесь нет."""

from __future__ import annotations

import uuid
from typing import ClassVar

from django.contrib.auth.models import AbstractUser
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F
from django.utils.translation import gettext_lazy as _

from apps.accounts.identity import normalize_identifier, validate_email_address, validate_username
from apps.accounts.managers import UserManager


class CanonicalIdentifier(models.Func):
    """lower(btrim(normalize(value, NFKC))) — та же формула, что при записи пользователя."""

    output_field = models.TextField()
    arity = 1
    template = "lower(btrim(normalize(%(expressions)s, NFKC)))"


class UsernameValidator(UnicodeUsernameValidator):
    """Тот же алфавит, что у Django, кроме @. Так вход по почте не путается с логином."""

    regex = r"^[\w.+-]+\Z"
    message = _("Логин: буквы, цифры и символы . + - _. Символ @ запрещён.")


class User(AbstractUser):
    """Пользователь платформы. Бизнес-роль и организация появятся в членстве, не здесь."""

    username_validator = UsernameValidator()

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    username = models.CharField(
        _("username"),
        max_length=150,
        unique=True,
        help_text=_("Обязательный логин до 150 символов. Символ @ запрещён."),
        validators=[username_validator],
        error_messages={"unique": _("Пользователь с таким логином уже есть.")},
    )
    email = models.EmailField(_("email address"), max_length=254, unique=True)
    middle_name = models.CharField("отчество", max_length=150, blank=True)
    phone = models.CharField("телефон", max_length=32, blank=True)
    updated_at = models.DateTimeField("изменено", auto_now=True)

    objects = UserManager()

    EMAIL_FIELD = "email"
    USERNAME_FIELD = "username"
    REQUIRED_FIELDS: ClassVar[list[str]] = ["email"]

    class Meta:
        verbose_name = "пользователь"
        verbose_name_plural = "пользователи"
        constraints: ClassVar[list[models.Constraint]] = [
            models.UniqueConstraint(
                CanonicalIdentifier("username"),
                name="accounts_user_username_ci_uniq",
            ),
            models.UniqueConstraint(
                CanonicalIdentifier("email"),
                name="accounts_user_email_ci_uniq",
            ),
            models.CheckConstraint(
                condition=models.Q(username=CanonicalIdentifier(F("username"))),
                name="accounts_user_username_canonical",
            ),
            models.CheckConstraint(
                condition=models.Q(email=CanonicalIdentifier(F("email"))),
                name="accounts_user_email_canonical",
            ),
            models.CheckConstraint(
                condition=~models.Q(username__contains="@"),
                name="accounts_user_username_no_at",
            ),
            models.CheckConstraint(
                condition=~models.Q(username=""),
                name="accounts_user_username_not_blank",
            ),
            models.CheckConstraint(
                condition=~models.Q(email=""),
                name="accounts_user_email_not_blank",
            ),
        ]

    def clean_fields(self, exclude=None) -> None:
        self._prepare_identity()
        super().clean_fields(exclude=exclude)

    def clean(self) -> None:
        super().clean()
        self._prepare_identity()
        self._validate_identity()

    def save(self, *args, **kwargs):
        self._prepare_identity()
        self._validate_identity()
        update_fields = kwargs.get("update_fields")
        if update_fields is not None:
            kwargs["update_fields"] = set(update_fields) | {"username", "email", "updated_at"}
        super().save(*args, **kwargs)

    def get_full_name(self) -> str:
        parts = [self.last_name, self.first_name, self.middle_name]
        return " ".join(part for part in parts if part).strip()

    def _prepare_identity(self) -> None:
        self.username = type(self).normalize_username(self.username)
        self.email = type(self).objects.normalize_email(self.email)
        self.middle_name = (self.middle_name or "").strip()
        self.phone = (self.phone or "").strip()

    def _validate_identity(self) -> None:
        errors: dict[str, ValidationError] = {}
        try:
            validate_username(self.username)
        except ValidationError as exc:
            errors["username"] = exc
        else:
            try:
                self.username_validator(self.username)
            except ValidationError as exc:
                errors["username"] = exc
        try:
            validate_email_address(self.email)
        except ValidationError as exc:
            errors["email"] = exc
        if errors:
            raise ValidationError(errors)

    @classmethod
    def normalize_username(cls, username: str | None) -> str:
        return normalize_identifier(username)
