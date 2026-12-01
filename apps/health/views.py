"""HTTP-проверка. Ответ не содержит параметров окружения."""

from __future__ import annotations

from django.http import HttpRequest, JsonResponse
from django.views.decorators.http import require_safe

from apps.health.services import database_is_available


@require_safe
def health(request: HttpRequest) -> JsonResponse:
    available = database_is_available()
    response = JsonResponse(
        {"status": "ok" if available else "unavailable"},
        status=200 if available else 503,
    )
    response["Cache-Control"] = "no-store"
    return response
