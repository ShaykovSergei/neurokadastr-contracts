"""Проверка PostgreSQL без возврата параметров подключения."""

from __future__ import annotations

import logging

from django.db import InterfaceError, OperationalError, connection

logger = logging.getLogger(__name__)


def database_is_available() -> bool:
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            row = cursor.fetchone()
    except (OperationalError, InterfaceError) as exc:
        logger.warning("База данных недоступна (%s)", type(exc).__name__)
        return False
    return row == (1,)
