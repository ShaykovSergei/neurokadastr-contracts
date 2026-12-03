# Отчёт TASK-001.1 — Завершение Foundation

Дата: 1 декабря 2026. Ветка: `feat/foundation`. Деплой не выполнялся. Локальный `.env` не читался и не изменялся. Существующие базы и тома Docker не удалялись.

## Что сделано в коде и документах

- Запуск не на Python 3.13 останавливается до импорта сторонних пакетов. Проверено командой `python manage.py check` при интерпретаторе по умолчанию 3.15.0: процесс завершился с сообщением о серии 3.13.
- Добавлен тест `test_python_315_cannot_start_manage_py`.
- Добавлен ADR 0002. Собственная модель пользователя не создана, `AUTH_USER_MODEL` не менялся.
- README разделён на проверенный запуск без Docker и контейнерный запуск. CHANGELOG дополнен.
- Том PostgreSQL в `compose.yaml` перенесён на `/var/lib/postgresql`. Образ `postgres:18.7` отклоняет монтирование в `/var/lib/postgresql/data`.

## Готовность Windows к WSL2 и Docker Desktop

Утром 1 декабря 2026 WSL и Docker Desktop на машине отсутствовали, и установщик не запускался. К продолжению работы они уже стояли. Агент установщик не запускал и BIOS не менял.

| Проверка | Результат вечером 1 декабря 2026 |
| --- | --- |
| Редакция | Windows Home, сборка 26300, версия 26H2 |
| `wsl --version` | WSL 3.0.5.0, ядро 6.18.58.1-1, дистрибутив по умолчанию Ubuntu, версия 2 |
| Docker Desktop | 4.101.0, Engine 29.10.1, Linux-контейнеры, контекст `desktop-linux` |
| Docker Compose | v5.8.1 |

## Проверки Docker

Перед запуском остановлены прежний `runserver` на порту 8000 и временный PostgreSQL на порту 5432. Каталог `%TEMP%\neurokadastr-pg\data` не удалялся. `docker compose down -v` не использовался.

Первый `docker compose up -d --build` собрал образ, но контейнер базы остался unhealthy: образ `postgres:18.7-alpine` отвергает том на `/var/lib/postgresql/data`. Том был пуст. Путь в `compose.yaml` заменён на `/var/lib/postgresql`, тот же том поднят повторно.

| Команда | Результат |
| --- | --- |
| `docker version` | Client и Engine 29.10.1, OS/Arch сервера linux/amd64 |
| `docker compose version` | v5.8.1 |
| `docker compose config --quiet` | Код 0 |
| `docker compose build` | Образ `neurokadastr-contracts-web` собран, зависимости из `requirements.lock` |
| `docker compose up -d` | Контейнеры `db` и `web` в состоянии healthy |
| `docker compose ps` | `127.0.0.1:5432->5432`, `127.0.0.1:8000->8000` |
| Django и PostgreSQL внутри контейнеров | Python 3.13.18, Django 5.2.19, PostgreSQL 18.7 |
| Миграции внутри контейнера | 18 миграций admin, auth, contenttypes, sessions |
| Health Check | `GET /health/` и `GET /api/v1/health/` — 200, тело `{"status": "ok"}`, `Cache-Control: no-store` |
| Пользователь процесса | `uid=10001(app) gid=10001(app)` |
| Остановка и повторный запуск | `docker compose stop`, затем `start`. Миграций по-прежнему 18, том `neurokadastr-contracts_postgres_data` сохранён |

## Python и зависимости

- Локальная серия 3.13: интерпретатор 3.13.3 от 8 апреля 2025.
- Актуальный патч серии на день отчёта: 3.13.18 от 25 октября 2026. Установщик Windows для него не публиковался, последний установщик — 3.13.17. Образ `python:3.13-slim` уже содержит 3.13.18: именно он запущен в контейнере.
- Django 5.2.19 объявляет `Requires-Python: >=3.10` и поддерживает 3.10–3.14. Ограничение «только 3.13» обеспечивает код проекта, а не метаданные Django.
- Повторная установка в чистом виртуальном окружении командой `py -3.13 -m pip install --require-hashes -r requirements-dev.lock` завершилась успешно: Python 3.13.3, Django 5.2.19, psycopg 3.3.9.
- Системный Python не обновлялся.

## Повторные проверки приложения

Pytest, Ruff и `manage.py check` сначала выполнены до переноса порта 5432 в контейнер, на временном кластере PostgreSQL 18.7. Служебную базу `test_neurokadastr` pytest удаляет сам. Повторный прогон на отдельном кластере порта 5433 записан ниже, в разделе «Повторная проверка перед закрытием».

- Ruff: `All checks passed`, `ruff format --check` без расхождений.
- Pytest: `23 passed`.
- `makemigrations --check --dry-run`: `No changes detected`.
- `manage.py check` на Python 3.13: `System check identified no issues`.
- `migrate --noinput`: `No migrations to apply`. Новых миграций нет, данные рабочей базы не стирались.
- `python manage.py check` на Python 3.15.0: отказ до загрузки Django, код возврата ненулевой.

## Секреты и персональные данные

По отслеживаемым файлам `git grep` не нашёл ключей облачных провайдеров, приватных ключей и адресов почты. Встречаются только заглушки `change-me`, `test-only-not-a-secret` и тестовый пароль `local-db-password-not-for-production`. Они отклоняются настройками staging и production. Реальный `.env` в индекс не входит.

## CI

Файл `.github/workflows/ci.yml` по-прежнему описывает два задания: Ruff, миграции и pytest на Python 3.13 с PostgreSQL 18.7; `docker compose config --quiet` по `.env.example`. Ветка `feat/foundation` влита в `main` коммитом `2872f9e3ec8935ca58c29ccafea2ba3cb08744a6` и отправлена в https://github.com/ShaykovSergei/neurokadastr-contracts. Указатель `origin/main` совпадает с этим коммитом. Указатель `origin/feat/foundation` остаётся на `08e90e99b2af055ff67d03323fe49257d8f213aa`. Запуск GitHub Actions после отправки не проверялся.

## Критерии приёмки

| Критерий | Состояние |
| --- | --- |
| Docker-образ собирается | Выполнено |
| Контейнеры запускаются | Выполнено, оба healthy |
| PostgreSQL доступна приложению в контейнере | Выполнено: PostgreSQL 18.7, health 200 |
| Health Check контейнера возвращает HTTP 200 | Выполнено для `/health/` и `/api/v1/health/` |
| Миграции в контейнере | Выполнено: 18 миграций |
| Автоматические тесты | Выполнено: 23 passed на изолированном PostgreSQL, порт 5433 |
| Ruff | Выполнено |
| Процесс в контейнере от непривилегированного пользователя | Выполнено: `uid=10001(app)` |
| Секреты отсутствуют в Git | Выполнено для отслеживаемых файлов |
| README соответствует фактическому запуску | Выполнено после этой проверки |

## Повторная проверка перед закрытием

Поднят отдельный контейнер `neurokadastr-contracts-test-db-1` из `compose.test.yaml`. Порт `127.0.0.1:5433`, база и пользователь `neurokadastr_test`, пароль — фиктивный `test-only-not-a-secret`. Том `neurokadastr-contracts-test_test_postgres_data` новый и не совпадает с `neurokadastr-contracts_postgres_data`. Файл `.env` не читался.

Перед pytest настройки указывали на `neurokadastr_test` / `127.0.0.1` / `5433`. Pytest создал и удалил только служебную базу `test_neurokadastr_test`. После прогона в тестовом кластере остались `neurokadastr_test`, `postgres`, `template0` и `template1`. Рабочие контейнеры `db` и `web` остались healthy.

| Проверка | Результат |
| --- | --- |
| pytest | 23 passed, Python 3.13.3, Django 5.2.19, 5,18 с |
| `ruff check .` | All checks passed |
| `ruff format --check .` | 63 files already formatted |
| `manage.py check` | System check identified no issues (0 silenced) |
| `makemigrations --check --dry-run` | No changes detected |

Просмотрены 92 файла, которые войдут в коммит, включая новые. Приватного ключа, облачного токена, адреса почты и телефона нет. Строка `BEGIN PRIVATE KEY` есть только в проверке, которая запрещает такую строку в `.env.example`. Пароли в отслеживаемых файлах — заглушки `change-me`, `test-only-not-a-secret` и `local-db-password-not-for-production`. `.env` игнорируется Git и в индекс не входит.

Удалённый репозиторий: https://github.com/ShaykovSergei/neurokadastr-contracts. Ветка `feat/foundation` объединена с `main`: коммит объединения `2872f9e3ec8935ca58c29ccafea2ba3cb08744a6` находится на `origin/main`. Из `main` сохранена лицензия MIT, из `feat/foundation` — README проекта. Результат GitHub Actions после отправки не проверялся.

Коммит закрытия: `e1397ee5570442517fa904f5b6651410cb8b6db0`, сообщение `feat: initialize NeuroKadastr Contracts foundation`. Он входит в `main`. Коммит `08e90e99b2af055ff67d03323fe49257d8f213aa` записал этот идентификатор, коммит `5aa372bdc7280e0d930875cad921a256670047e3` обновил отчёт после первой отправки.

## Что остаётся владельцу

1. Обновление локального Python 3.13.3 до 3.13.17 или сборка 3.13.18. В контейнере уже 3.13.18, системный интерпретатор не менялся.
2. Проверка GitHub Actions для `main`. Объединение отправлено, результат workflow не снимался.
3. Начало TASK-002 и реализация модели пользователя. Модель не создана. TASK-002 не начат.

Контейнеры оставлены запущенными. Сейчас `http://127.0.0.1:8000/health/` обслуживает контейнер, а не прежний `runserver`. Чтобы снова поднять временный кластер, сначала выполните `docker compose stop` без ключа `-v`, затем `pg_ctl start` для каталога `%TEMP%\neurokadastr-pg\data`.
