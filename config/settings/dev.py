"""Локальная разработка. Заглушки из .env.example здесь допустимы."""

from config.settings.base import *
from config.settings.base import DATABASES, LOGGING

DEBUG = True
ENVIRONMENT = "development"
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
SECURE_SSL_REDIRECT = False
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
SECURE_CROSS_ORIGIN_OPENER_POLICY = None
DATABASES["default"]["CONN_MAX_AGE"] = 0
LOGGING["root"]["level"] = "INFO"
