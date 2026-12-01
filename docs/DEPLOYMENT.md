# DEPLOYMENT

Локальный контур рассчитан на Windows, WSL2 или Linux с Docker Compose v2. Команды запуска собраны в README.md. Секреты задаются только в локальном `.env`.

1 декабря 2026 на этой рабочей станции проверены Python 3.13.3, Django 5.2.19 и временный PostgreSQL 18.7: миграции, `manage.py check`, 22 теста pytest, Ruff, `GET /health/` и `GET /api/v1/health/` с ответом 200. `docker compose config --quiet` завершился с кодом 0 в Compose 5.8.1.

Вечером 1 декабря 2026 на этой машине проверены WSL 3.0.5, Docker Desktop 4.101.0 и Compose v5.8.1. `docker compose up -d --build` поднял PostgreSQL 18.7 и Django 5.2.19. `GET /health/` вернул 200. Том смонтирован в `/var/lib/postgresql`. Деплой на стенд не выполнялся.
