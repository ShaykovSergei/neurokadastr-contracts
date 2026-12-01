"""Production. Слабые ключи и пустой список хостов отклоняются при старте."""

from config.env import env_csv, env_flag, optional_env
from config.settings.base import *
from config.settings.base import DATABASES, LOGGING, SECRET_KEY, STORAGES
from config.settings.hardening import assert_hardened

_allowed_hosts = env_csv("ALLOWED_HOSTS")
assert_hardened(
    secret_key=SECRET_KEY,
    allowed_hosts=_allowed_hosts,
    database_password=str(DATABASES["default"]["PASSWORD"]),
)

DEBUG = False
ENVIRONMENT = "production"
ALLOWED_HOSTS = _allowed_hosts
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_SSL_REDIRECT = env_flag("SECURE_SSL_REDIRECT", default=True)
SECURE_HSTS_SECONDS = int(optional_env("SECURE_HSTS_SECONDS", "0"))
SECURE_HSTS_INCLUDE_SUBDOMAINS = env_flag("SECURE_HSTS_INCLUDE_SUBDOMAINS", default=False)
SECURE_HSTS_PRELOAD = False
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
STORAGES["staticfiles"]["BACKEND"] = "whitenoise.storage.CompressedManifestStaticFilesStorage"
LOGGING["root"]["level"] = "WARNING"
