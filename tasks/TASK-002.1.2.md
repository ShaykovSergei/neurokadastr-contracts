# TASK-002.1.2. Переключение рабочей базы

Ветка: `feat/core-accounts`.

Владелец утвердил нормализацию PostgreSQL, сохранение старого тома и переключение рабочей базы на `accounts.User`.

Новый том: `neurokadastr-contracts_accounts_postgres_data`. Старый том `neurokadastr-contracts_postgres_data` не удаляется. Резервные копии хранятся вне репозитория. Первый администратор создаётся владельцем интерактивно, пароль в чат и Git не передаётся.

Отчёт: `tasks/TASK-002.1.2-REPORT.md`. ADR: `docs/adr/0004-accounts-database-cutover.md`.
