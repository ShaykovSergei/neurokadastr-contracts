"""Вход по логину или почте. Причина отказа наружу не различается."""

from __future__ import annotations

from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend

from apps.accounts.identity import normalize_identifier


class LoginOrEmailBackend(ModelBackend):
    """Ищет почту, если в идентификаторе есть @, иначе логин. Разрешения штатные."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        if username is None:
            username = kwargs.get("username")
        if username is None or password is None:
            return None
        user = self._find_user(normalize_identifier(username))
        if user is None:
            get_user_model()().set_password(password)
            return None
        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None

    def _find_user(self, identifier: str):
        from django.contrib.auth import get_user_model

        user_model = get_user_model()
        lookup = "email" if "@" in identifier else "username"
        try:
            return user_model._default_manager.get(**{lookup: identifier})
        except user_model.DoesNotExist:
            return None
