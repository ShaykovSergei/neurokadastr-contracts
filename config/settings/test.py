"""Настройки pytest. База — PostgreSQL, файл .env не читается."""

from config.settings.base import *
from config.settings.base import ALLOWED_HOSTS, DATABASES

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
