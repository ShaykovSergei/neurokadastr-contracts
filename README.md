# Нейрокадастр.Договоры

Интеллект на службе кадастра.

Рабочая редакция 0.1.0 Developer. Реестр требований восстановлен по доступному контексту: формулировки вопросов 1–29 местами сгруппированы, дословная полнота не подтверждена, приоритеты отдельных требований подлежат сверке. Этот репозиторий содержит каркас запуска, а не бизнес-функции договоров.

Родительская платформа: neurokadastr. Репозиторий: neurokadastr-contracts.

## Стек Foundation

| Компонент | Версия | Зачем зафиксирована |
| --- | --- | --- |
| Python | 3.13 | Серия из TASK-001. Django 5.2.19 поддерживает 3.10–3.14; интерпретатор 3.15 этой серией Django не поддерживается |
| Django | 5.2.19 LTS | Последний патч 5.2 на 1 декабря 2026. Поддержка безопасности до апреля 2028. Серия 6 в проект не берётся |
| PostgreSQL | 18.7 | Django 5.2 поддерживает PostgreSQL 14 и новее. 19.0 оставлен до корректирующего выпуска |
| psycopg | 3.3.9 | Драйвер, рекомендованный Django 5.2 |
| WhiteNoise | 6.12.0 | Раздача статики процесса без отдельного веб-сервера |
| Gunicorn | 27.0.1 | Только Linux-образ. В Windows-окружение разработчика не ставится |
| pytest / pytest-django | 9.2.0 / 4.14.0 | Проверки, включая PostgreSQL |
| Ruff | 0.17.6 | Линтер и формат |

Точные версии и хеши: `requirements.lock` и `requirements-dev.lock`. Решение по версиям записано в `docs/adr/0001-foundation.md`.

Celery, Redis, DRF, HTMX, Alpine и Bootstrap остаются целевой архитектурой и в этот спринт не подключались: для каркаса у них нет нагрузки.

## Структура

```
config/                 настройки, точки входа, ожидание базы
apps/health/            проверка работоспособности
docker/entrypoint.sh    ожидание базы, необязательные миграции и статика
compose.yaml            локальные PostgreSQL и Django
```

Бизнес-модулей договоров, заказчиков, объектов и расчётов нет.

## Требования к машине

- Windows, WSL2 или Linux.
- Python 3.13. На этой рабочей станции команда `python` может указывать на 3.15; для проекта используйте `py -3.13`.
- Docker Desktop с Compose v2 — для `docker compose up`. Без Docker доступны проверки, которым не нужна живая база; миграции и health с реальной базой требуют PostgreSQL 18.7.

## Установка

Команды для PowerShell из корня репозитория:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --require-hashes -r requirements-dev.lock
```

Файл `.env` в Git не входит. Если его ещё нет, скопируйте пример и замените `change-me`:

```powershell
Copy-Item .env.example .env
py -3.13 -c "import secrets; print(secrets.token_urlsafe(64))"
```

Если `.env` уже есть, дополните его переменными из `.env.example`, не затирая свои значения. Для локального контура допустим пароль-заглушка. Для staging и production заглушка `change-me` и короткий `SECRET_KEY` отклоняются при старте.

Обязательные переменные: `SECRET_KEY`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`. Для контейнера хост базы переопределяется на `db`. Для команд на хосте оставьте `POSTGRES_HOST=127.0.0.1`.

## Запуск

Локальный контур с миграцией пустой базы:

```powershell
docker compose up --build
```

Проверка:

```powershell
docker compose config --quiet
Invoke-WebRequest http://127.0.0.1:8000/health/
```

Ожидаемый ответ при доступной базе: `{"status":"ok"}` и код 200. Тот же ответ у `http://127.0.0.1:8000/api/v1/health/`. В теле нет хоста, пароля, режима и версии.

Образ production по умолчанию использует `config.settings.prod`, Gunicorn и пользователя `app` (uid 10001). Миграции в этом режиме сами не запускаются:

```powershell
docker compose run --rm web python manage.py migrate --noinput
```

Для команды на хосте против опубликованного порта:

```powershell
python manage.py migrate --noinput
python manage.py runserver 127.0.0.1:8000
```

Настройки: `config.settings.dev`, `config.settings.staging`, `config.settings.prod`. Выбор — переменная `DJANGO_SETTINGS_MODULE`. Локальный `compose.yaml` всегда поднимает dev-контур и привязывает порты к `127.0.0.1`.

## Проверки

```powershell
ruff check .
ruff format --check .
python manage.py makemigrations --check --dry-run
pytest
```

Pytest использует `config.settings.test` и PostgreSQL. Файл `.env` при тестах не читается. По умолчанию тесты ждут базу `neurokadastr` на `127.0.0.1:5432`, пользователя `neurokadastr` и пароль `change-me`. CI задаёт те же фиктивные значения. Это не пароль эксплуатации: staging и production его отклоняют.

Пересобрать lock-файлы на Python 3.13:

```powershell
python -m pip install pip-tools
pip-compile --generate-hashes --extra prod -o requirements.lock pyproject.toml
pip-compile --generate-hashes --extra dev -o requirements-dev.lock pyproject.toml
```

## Что не входит в TASK-001

Организации, пользователи и RBAC, справочники, договоры, сметы, документы, импорт, API этих сущностей, очереди, реальные персональные данные и деплой. Следующий спринт не начинается этим каркасом.
