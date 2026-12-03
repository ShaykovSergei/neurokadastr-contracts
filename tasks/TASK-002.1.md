# TASK-002.1 — Custom User Model

Ветка: `feat/core-accounts`. Основание: `main` после Foundation. Следующий этап TASK-002.2 не начинается до приёмки.

Владелец утвердил вариант Г, требования ACC-001—ACC-033 и вход по логину или электронной почте.

## Граница

Создать `accounts.User` на `AbstractUser` с UUID, логином, обязательной почтой, фамилией, именем, необязательными отчеством и телефоном. Вход по логину или почте. Пароли и валидаторы штатные Django. Бизнес-роли, организации, членство, лицензии и договоры не реализуются. Пользователь не получает `organization_id`.

## Модель

`id` UUID, `username` уникальный до 150 символов без `@`, `email` обязательный уникальный до 254, `first_name`, `last_name`, `middle_name`, `phone`, `password`, `is_active`, `is_staff`, `is_superuser`, `date_joined`, `last_login`, `updated_at`, `groups`, `user_permissions`. `USERNAME_FIELD = "username"`, `REQUIRED_FIELDS = ["email"]`, `AUTH_USER_MODEL = "accounts.User"`.

Нормализация: NFKC, обрезка пробелов, нижний регистр. Уникальность регистронезависимая в PostgreSQL. `save()` не считается автоматическим `full_clean()`.

## Миграция

Не применять миграции к рабочей базе и не удалять существующие тома. Проверить граф на чистом PostgreSQL с фиктивными реквизитами. Рабочее переключение только после отдельного согласования.

## Проверки

Модульные и интеграционные тесты AT-001—AT-035, регрессия Foundation, Ruff, Django system check, health в отдельном окружении. Отчёт: `tasks/TASK-002.1-REPORT.md`.
