# Отчёт TASK-002.1 — Custom User Model

Дата: 2 декабря 2026. Ветка: `feat/core-accounts`. База ветки: `82968bd820a8b445906de3ba5dedeecb3bec5f73` на локальном `main`. Деплой не выполнялся. Рабочий `.env` не читался и не изменялся. Существующие базы и тома не удалялись. `docker compose down -v` не использовался. TASK-002.2 не начат. В `main` ветка не вливалась и на GitHub не отправлялась.

## Файлы

Созданы: `apps/accounts/` (модель, менеджер, backend, формы, admin, сервис пароля, миграция `0001_user`, тесты), `compose.accounts-check.yaml`, `docs/adr/0003-custom-user-model.md`, `tasks/TASK-002.1.md`, этот отчёт.

Изменены: `config/settings/base.py`, `pyproject.toml`, тесты health, README, CHANGELOG, ER-диаграмма, словарь данных, архитектура, план тестирования, backlog, дорожная карта, реестр `fixtures/requirements.json` (только `CORE-04-011`), ADR 0002.

## Структура accounts

`apps.accounts`: `models.User`, `managers.UserManager`, `backends.LoginOrEmailBackend`, `forms`, `admin.AccountUserAdmin`, `services.assign_password`, `identity`. Отдельного экрана входа, регистрации, восстановления пароля и MFA нет.

## Модель User

Наследник `AbstractUser`. Поля: `id` UUID, `username` до 150, `email` обязательный до 254, `first_name`, `last_name`, `middle_name` до 150, `phone` до 32, штатные `password`, `is_active`, `is_staff`, `is_superuser`, `date_joined`, `last_login`, `groups`, `user_permissions`, плюс `updated_at`. `USERNAME_FIELD = "username"`, `REQUIRED_FIELDS = ["email"]`. `organization_id`, должность, бизнес-роль, лицензия, паспорт, ИНН и СНИЛС не добавлялись.

## Менеджер

`create_user` и `create_superuser` нормализуют логин и почту, требуют оба идентификатора и ставят пароль через штатный `make_password` / `set_password`. `password=None` даёт непригодный для входа пароль. Суперпользователь обязан иметь `is_staff=True` и `is_superuser=True`. `createsuperuser` проверен командой с фиктивным паролем.

## Аутентификация

Единственный backend: `apps.accounts.backends.LoginOrEmailBackend`. Идентификатор нормализуется. Наличие `@` выбирает поиск по почте, иначе по логину. Дальше штатные `check_password` и `user_can_authenticate`. Для неизвестного идентификатора выполняется такое же хеширование пароля, ответ по-прежнему пустой. Пароли и персональные данные в журнал не пишутся.

## Ограничения PostgreSQL

На чистой базе есть уникальные индексы `accounts_user_username_ci_uniq` и `accounts_user_email_ci_uniq` по `LOWER(...)`, а также проверки непустых логина и почты и отсутствия `@` в логине. Поля `username` и `email` дополнительно уникальны как столбцы, потому что приложение хранит уже нормализованные значения.

`str.lower()` в Python и `lower()` в PostgreSQL совпадают не для всех символов Unicode. Это записано в ADR 0003 и ограничение не снималось.

## Существующая база

Рабочий контейнер `neurokadastr-contracts-db-1` не мигрировался. Подсчёт без вывода строк: `auth_user=0`, `auth_group=0`, `auth_permission=24`, `django_admin_log=0`, `django_session=0`, `django_migrations=18`. После проверок `auth_user` по-прежнему 0 и миграций по-прежнему 18. Значимых пользовательских данных нет.

## Стратегия миграции

Новая модель не накладывается на уже применённый граф `auth.User`. `--fake` не использовался. Проверка выполнена на новом томе `neurokadastr-accounts-check_accounts_postgres_data`, порт `127.0.0.1:5434`, база и пользователь `neurokadastr_accounts`, пароль-заглушка `test-only-not-a-secret`. `accounts.0001_user` и миграции Django применены. Повторный `migrate` сообщил: `No migrations to apply`. В `accounts_user` 0 строк. Прежние тома `neurokadastr-contracts_postgres_data` и `neurokadastr-contracts-test_test_postgres_data` на месте. Рабочий `web` не перезапускался.

## Проверки

Команды и результаты:

| Команда | Результат |
| --- | --- |
| `pytest` на `127.0.0.1:5433`, база `neurokadastr_test` | 47 passed, 4,78 с |
| `ruff check .` | All checks passed |
| `ruff format --check .` | 80 files already formatted |
| `python manage.py check` на изолированной базе порта 5434 | System check identified no issues (0 silenced) |
| `python manage.py makemigrations --check --dry-run` | No changes detected |
| `python manage.py migrate --noinput` в контейнере проверки, повторно | No migrations to apply |
| `python manage.py showmigrations` | все миграции accounts, admin, auth, contenttypes, sessions отмечены |
| `docker compose config --quiet` для `compose.yaml`, `compose.test.yaml`, `compose.accounts-check.yaml` | код 0 |
| `git diff --check` | код 0 |
| `GET http://127.0.0.1:8001/health/` и `/api/v1/health/` | 200, `{"status": "ok"}` |

Тестовые настройки по-прежнему используют быстрый хешер MD5. Это настройка `config.settings.test`, не отдельный алгоритм. В dev-контейнере проверки хеш остаётся штатным Django.

## ACC-001 — ACC-033

| ID | Статус |
| --- | --- |
| ACC-001 — ACC-014 | выполнено |
| ACC-015 | выполнено: бизнес-роли не помещены в User и оставлены будущему членству |
| ACC-016 | выполнено: связи с организацией нет |
| ACC-017 | выполнено: запрет зафиксирован в ADR 0003 и архитектуре, договорного модуля нет |
| ACC-018 — ACC-020 | выполнено |
| ACC-021 | выполнено: подсчитаны строки, содержимое не выводилось |
| ACC-022 | выполнено как стратегия; файл резервной копии не снимался, потому что рабочая база не менялась |
| ACC-023 — ACC-032 | выполнено |
| ACC-033 | выполнено: TASK-002.2 не начат |

## AT-001 — AT-035

| ID | Статус |
| --- | --- |
| AT-001 — AT-025 | выполнено тестами |
| AT-026 | выполнено: прежние тома и рабочая база сохранены, добавлен только новый том проверки |
| AT-027 — AT-030 | выполнено |
| AT-031 | выполнено: в изменённых файлах нет ключей и почты вне `example.com` |
| AT-032 — AT-035 | выполнено |

Проверки будущих бизнес-модулей не считаются реализованными.

## Проблемы и долг

- Расхождение `str.lower()` и PostgreSQL `lower()` для редких символов Unicode остаётся открытым ограничением.
- GitHub Actions для `main` на `2872f9e` завершился со статусом failure: шаг Pytest красный, шаг Compose зелёный. Журнал шага вернул 403, поэтому причина не подтверждена. Этот результат нельзя считать успешным CI.
- Локальный `main` на один коммит впереди `origin/main`: `82968bd`. Ветка задания создана от него.

## Git и CI

Ветка `feat/core-accounts`. Коммит этого задания создаётся после отчёта, его хеш в файл не записывается, чтобы не ссылаться на самого себя. Push и merge в `main` не выполнялись.

## План переключения рабочей базы

1. Получить отдельное согласие владельца.
2. Снять резервную копию текущего тома `neurokadastr-contracts_postgres_data`, не удаляя его.
3. Поднять новый том и применить миграции к пустой базе.
4. Перевести рабочий Compose на новый том отдельным изменением.
5. Старый контейнер с прежней моделью до этого шага не перезапускать новым образом.

Пользовательских строк для переноса нет. Связанные группы, журнал администратора и сессии также пусты. Разрешения Django создадутся миграцией заново.

## Согласование

Нужно согласие на резервное копирование и переключение рабочего тома, на отправку ветки и на разбор упавшего GitHub Actions. Приёмка TASK-002.1 и старт TASK-002.2 отдельно.

## Заключение

Модель пользователя, вход, ограничения и тесты готовы к приёмке на ветке `feat/core-accounts`. Рабочее окружение Foundation остаётся на стандартном `auth.User`.
