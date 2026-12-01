"""Маршруты проверки работоспособности."""

from django.urls import path

from apps.health.views import health

urlpatterns = [
    path("health/", health, name="health"),
    path("api/v1/health/", health, name="api-health"),
]
