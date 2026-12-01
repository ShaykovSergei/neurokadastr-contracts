# Отчёт TASK-001 — Foundation

Дата проверки: 1 декабря 2026. Ветка: `feat/foundation`. Деплой не выполнялся. Реальные персональные данные не использовались. Локальный `.env` не читался и не изменялся.

## Совместимость

| Компонент | Решение | Основание |
| --- | --- | --- |
| Python | 3.13, локально 3.13.3 | Django 5.2.19 поддерживает 3.10–3.14. Команда `python` на машине указывает на 3.15.0, эта версия Django 5.2 не поддерживается |
| Django | 5.2.19 LTS | Последний патч серии 5.2 на PyPI в день проверки. Поддержка до апреля 2028. Django 6.1.3 не используется |
| PostgreSQL | 18.7 | Django 5.2 поддерживает PostgreSQL 14 и новее. 19.0 от 19 ноября 2026 оставлен до корректирующего выпуска |
| psycopg | 3.3.9 | Рекомендация Django 5.2: psycopg 3.1.8+ |
| Прочее | WhiteNoise 6.12.0, Gunicorn 27.0.1, pytest 9.2.0, pytest-django 4.14.0, Ruff 0.17.6 | Зафиксировано в lock-файлах |

## Команды и фактические результаты

Окружение: Windows, Python 3.13.3, временный PostgreSQL 18.7 из официального архива EDB `postgresql-18.7-2-windows-x64-binaries.zip`. SHA-256 архива совпал с опубликованным: `74F3740A2E7844118857F297C2067D226F8F2B0652DE96022CE54BB27CD60A79`. Сервер слушал только `127.0.0.1:5432`. `SELECT version()` вернул `PostgreSQL 18.7 on x86_64-windows`.

```text
py -3.13 -m venv .venv
python -m pip install --require-hashes -r requirements-dev.lock
pip-compile --generate-hashes --extra prod -o requirements.lock pyproject.toml
pip-compile --generate-hashes --extra dev -o requirements-dev.lock pyproject.toml
ruff check .
ruff format --check .
pytest
python manage.py makemigrations --check --dry-run
python manage.py migrate --noinput
python manage.py check
```

- Ruff: `All checks passed`, формат без расхождений.
- Pytest: `22 passed`.
- `makemigrations --check --dry-run`: `No changes detected`.
- `migrate`: применены 18 миграций Django (`admin`, `auth`, `contenttypes`, `sessions`). Повторный запуск сообщил, что миграций к применению нет.
- `manage.py check`: `System check identified no issues`.
- Тесты с базой шли в `test_neurokadastr`, не в рабочую базу приложения.

Проверка HTTP на `http://127.0.0.1:8000` после `runserver`:

- `GET /health/` — 200, тело `{"status": "ok"}`, заголовок `Cache-Control: no-store`.
- `GET /api/v1/health/` — 200, то же тело.
- `HEAD /health/` — 200.
- `POST /health/` без CSRF-токена — 403, страница отказа Django, без значения секрета.
- `GET /admin/login/` — 200.
- Встроенный браузер открыл `/health/` и показал текст `{"status": "ok"}`.

`docker compose config --quiet` выполнен Compose 5.8.1 в отдельном каталоге с фиктивным `.env` и завершился с кодом 0. Образ не собирался: команды `docker` в системе нет, WSL не установлен.

## Критерии приёмки

| Критерий | Состояние |
| --- | --- |
| Lock-файл зависимостей Django 5.2 LTS и Python 3.13 | Выполнен |
| `config/settings/base.py`, `dev.py`, `prod.py`, плюс `staging.py` и `test.py` | Выполнен |
| PostgreSQL, health без параметров конфигурации, пользователь контейнера `app` | Код и локальная база проверены; сборка образа не запускалась |
| pytest, Ruff, CI | Локально зелёные. Workflow не запускался: изменения не отправлялись на сервер |
| Миграции тестовой базы | Выполнен |
| Health 200 и подключение к базе | Выполнен |
| Секреты не попадают в Git | `.env` игнорируется, в примере только `change-me` |
| README воспроизводим | Выполнен, с оговоркой про отсутствие Docker Engine |
| `docker compose config` | Выполнен, код 0 |
| Сборка и `docker compose up` | Не выполнены на этой машине |
| Ветка `feat/foundation` | Создана. Коммит не делался |
| Остановка после Foundation | Да |

## Проблемы

1. На машине нет Docker Engine и WSL, поэтому образ и `docker compose up --build` не проверены.
2. Интерпретатор по умолчанию — Python 3.15.0. Для проекта нужна команда `py -3.13`.
3. Локальный Python 3.13.3 старше актуального патча серии 3.13. Образ использует тег `python:3.13-slim`.
4. В каркасе остаётся стандартный `auth.User`. Свою модель пользователя нужно ввести до накопления данных.
5. `runserver` добавляет заголовок `Server: WSGIServer/0.2 CPython/3.13.3`. Тело health его не содержит.
6. Celery, Redis, DRF, HTMX, Alpine и Bootstrap не подключались. Это записано в ADR 0001 как отложенный объём, не как смена архитектуры.
