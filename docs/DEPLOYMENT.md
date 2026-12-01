# DEPLOYMENT

Локальный контур рассчитан на Windows, WSL2 или Linux с Docker Compose v2. Команды запуска собраны в README.md. Секреты задаются только в локальном `.env`.

1 декабря 2026 на этой рабочей станции проверены Python 3.13.3, Django 5.2.19 и временный PostgreSQL 18.7: миграции, `manage.py check`, 22 теста pytest, Ruff, `GET /health/` и `GET /api/v1/health/` с ответом 200. `docker compose config --quiet` завершился с кодом 0 в Compose 5.8.1.

Сборка и `docker compose up --build` на этой машине не запускались: Docker Engine и WSL не установлены. Деплой не выполнялся.
