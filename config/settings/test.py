"""Настройки pytest. База — PostgreSQL, файл .env не читается."""

import os

from config.settings.base import *
from config.settings.base import ALLOWED_HOSTS, DATABASES

# Порт 5432 на этой машине принадлежит рабочей базе. GitHub Actions поднимает
# собственный PostgreSQL и задаёт GITHUB_ACTIONS=true, поэтому там порт допустим.
if os.environ.get("GITHUB_ACTIONS") != "true" and os.environ.get("POSTGRES_PORT") == "5432":
    raise RuntimeError(
        "Локальный pytest не подключается к порту 5432: его занимает рабочая база. "
        "Запустите compose.test.yaml и задайте POSTGRES_PORT=5433."
    )

DEBUG = False
ENVIRONMENT = "test"
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
SECURE_SSL_REDIRECT = False
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
SECURE_CROSS_ORIGIN_OPENER_POLICY = None
DATABASES["default"]["CONN_MAX_AGE"] = 0
if "testserver" not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append("testserver")
