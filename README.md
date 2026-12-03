# Нейрокадастр.Договоры

Интеллект на службе кадастра.

Рабочая редакция 0.1.0 Developer. Реестр требований восстановлен по доступному контексту: формулировки вопросов 1–29 местами сгруппированы, дословная полнота не подтверждена, приоритеты отдельных требований подлежат сверке. Этот репозиторий содержит каркас запуска, а не бизнес-функции договоров.

Родительская платформа: neurokadastr. Репозиторий: neurokadastr-contracts.

## Стек Foundation

| Компонент | Версия | Зачем зафиксирована |
| --- | --- | --- |
| Python | 3.13 | Серия из TASK-001. Django 5.2.19 ставится на Python `>=3.10` и официально поддерживает 3.10–3.14. Команда `python` может указывать на 3.15: процесс завершается до загрузки приложения |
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
apps/accounts/          учётная запись UUID, вход по логину или почте
docker/entrypoint.sh    ожидание базы, необязательные миграции и статика
compose.yaml            локальные PostgreSQL и Django
```

Бизнес-модулей договоров, заказчиков, объектов и расчётов нет. Организации и бизнес-роли не реализованы. Модель пользователя описана в `docs/adr/0003-custom-user-model.md` и ADR 0004. Логин и почта приводятся к формуле PostgreSQL `lower(btrim(normalize(value, NFKC)))`. Рабочий контур подключён к тому `neurokadastr-contracts_accounts_postgres_data`. Прежний том `neurokadastr-contracts_postgres_data` сохранён и в Compose не смонтирован.

## Требования к машине

- Windows, WSL2 или Linux.
- Python 3.13 той же серии, что в `.python-version`. На 1 декабря 2026 актуальный патч серии — 3.13.18 (только исходники, выпуск безопасности от 25 октября 2026). Последний выпуск с установщиком Windows — 3.13.17. Локальный 3.13.3 совместим с Django 5.2.19, но не содержит последующие исправления безопасности.
- Docker Desktop с backend WSL 2 — для контейнерного запуска. Без Docker работает контур из виртуального окружения и отдельно установленного PostgreSQL 18.7.

Команды `python` и `py` без версии на этой рабочей станции запускают Python 3.15.0. Для проекта используйте только `py -3.13` или уже созданное `.venv`. `manage.py` проверяет серию интерпретатора до импорта сторонних пакетов и останавливается, если это не 3.13.

## Установка зависимостей

Команды для PowerShell из корня репозитория:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --require-hashes -r requirements-dev.lock
python -c "import sys; assert sys.version_info[:2] == (3, 13), sys.version"
```

Повторная установка из `requirements-dev.lock` должна давать Django 5.2.19 и psycopg 3.3.9. Образ собирается из `requirements.lock`: там же Gunicorn 27.0.1, которого нет в Windows-окружении разработчика.

Файл `.env` в Git не входит. Если его ещё нет, скопируйте пример и замените `change-me`:

```powershell
Copy-Item .env.example .env
py -3.13 -c "import secrets; print(secrets.token_urlsafe(64))"
```

Если `.env` уже есть, дополните его переменными из `.env.example`, не затирая свои значения. Для локального контура допустим пароль-заглушка. Для staging и production заглушка `change-me` и короткий `SECRET_KEY` отклоняются при старте.

Обязательные переменные: `SECRET_KEY`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`. Для контейнера хост базы переопределяется на `db`. Для команд на хосте оставьте `POSTGRES_HOST=127.0.0.1`.

## Проверенный запуск без Docker

Этот путь выполнен на рабочей станции 1 декабря 2026. Позже тем же вечером процессы были остановлены, чтобы Docker Compose занял порты 5432 и 8000. Каталог данных временного кластера сохранён: `%TEMP%\neurokadastr-pg\data`. База не удалялась.

```powershell
.\.venv\Scripts\Activate.ps1
python manage.py migrate --noinput
python manage.py runserver 127.0.0.1:8000
```

Ожидаемый ответ при доступной базе: `{"status":"ok"}` и код 200. Тот же ответ у `http://127.0.0.1:8000/api/v1/health/`. В теле нет хоста, пароля, режима и версии.

## Установка WSL2 и Docker Desktop

К вечеру 1 декабря 2026 на этой машине уже были WSL 3.0.5 и Docker Desktop 4.101.0 (Engine 29.10.1, контекст `desktop-linux`, Compose v5.8.1). Установщик в этой сессии не запускался. Редакция Windows — Home, сборка 26300.

Для другой машины порядок такой:

1. Установить WSL из PowerShell, запущенного от имени администратора: `wsl --install`. Перезагрузить компьютер, если система попросит.
2. Проверить `wsl --version`. Для Docker Desktop нужен WSL 2.1.5 или новее.
3. Скачать Docker Desktop для Windows x86_64 со страницы https://docs.docker.com/desktop/setup/install/windows-install/ и выбрать установку для текущего пользователя.
4. Сверить редакцию Windows с этой страницей до установки. Проекту нужен Linux-образ.
5. Запустить Docker Desktop и дождаться состояния Engine running.
6. В каталоге репозитория выполнить проверки из следующего раздела.

Не используйте `docker compose down -v`: ключ `-v` удаляет том PostgreSQL.

## Запуск в Docker

1 декабря 2026 на этой машине выполнены `docker compose config --quiet`, сборка образа и `docker compose up -d --build`. Оба контейнера стали healthy. `GET /health/` и `GET /api/v1/health/` вернули `{"status": "ok"}` и код 200. В контейнере `web` процесс идёт от `uid=10001(app)`. Внутри образа Python 3.13.18 и Django 5.2.19, PostgreSQL 18.7. Применились 18 миграций. После `docker compose stop` и `docker compose start` число миграций осталось 18, том `neurokadastr-contracts_postgres_data` на месте.

```powershell
docker version
docker compose version
docker compose config --quiet
docker compose build
docker compose up -d
docker compose ps
Invoke-WebRequest http://127.0.0.1:8000/health/
```

Образ production по умолчанию использует `config.settings.prod`, Gunicorn и пользователя `app` (uid 10001). Миграции в этом режиме сами не запускаются:

```powershell
docker compose run --rm web python manage.py migrate --noinput
```

Повторный запуск уже созданных контейнеров без удаления тома:

```powershell
docker compose stop
docker compose start
docker compose ps
```

Том базы монтируется в `/var/lib/postgresql`. Образ `postgres:18+` не принимает прежний путь `/var/lib/postgresql/data`.

2 декабря 2026 рабочий контур переключён на постоянный том `neurokadastr-contracts_accounts_postgres_data`. Это внешний том: перед первым запуском на новой машине его создают командой `docker volume create neurokadastr-contracts_accounts_postgres_data`. Прежний том `neurokadastr-contracts_postgres_data` не удалён. Порты остались `127.0.0.1:5432` и `127.0.0.1:8000`. Откат описан в `docs/adr/0004-accounts-database-cutover.md`.

Первого администратора владелец создаёт сам, без передачи пароля в чат:

```powershell
docker compose exec web python manage.py createsuperuser
```

Настройки: `config.settings.dev`, `config.settings.staging`, `config.settings.prod`. Выбор — переменная `DJANGO_SETTINGS_MODULE`. Локальный `compose.yaml` всегда поднимает dev-контур и привязывает порты к `127.0.0.1`.

## Проверки

```powershell
ruff check .
ruff format --check .
python manage.py makemigrations --check --dry-run
pytest
```

Pytest использует `config.settings.test` и PostgreSQL. Файл `.env` при тестах не читается. Локальный запуск с портом 5432 останавливается до подключения: этот порт занимает рабочая база. GitHub Actions поднимает собственный PostgreSQL и задаёт `GITHUB_ACTIONS=true`, поэтому в CI порт 5432 допустим.

Локальный порт 5432 занят рабочим контуром Compose. Для повторного прогона поднят отдельный кластер `compose.test.yaml`: база и пользователь `neurokadastr_test`, пароль `test-only-not-a-secret`, порт `127.0.0.1:5433`, свой том. Рабочий том и `.env` он не использует.

```powershell
docker compose -f compose.test.yaml up -d
$env:NEUROKADASTR_SKIP_DOTENV = "1"
$env:DJANGO_SETTINGS_MODULE = "config.settings.test"
$env:POSTGRES_DB = "neurokadastr_test"
$env:POSTGRES_USER = "neurokadastr_test"
$env:POSTGRES_PASSWORD = "test-only-not-a-secret"
$env:POSTGRES_HOST = "127.0.0.1"
$env:POSTGRES_PORT = "5433"
pytest
python manage.py check
```

Пересобрать lock-файлы на Python 3.13:

```powershell
python -m pip install pip-tools
pip-compile --generate-hashes --extra prod -o requirements.lock pyproject.toml
pip-compile --generate-hashes --extra dev -o requirements-dev.lock pyproject.toml
```

## Что не входит в TASK-001

Организации и RBAC, справочники, договоры, сметы, документы, импорт, API этих сущностей, очереди, реальные персональные данные и деплой в TASK-001 не входили. Собственная модель пользователя добавлена в TASK-002.1, рабочая база переключена в TASK-002.1.2. Организации не начаты.
