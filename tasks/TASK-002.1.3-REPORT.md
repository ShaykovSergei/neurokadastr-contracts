# TASK-002.1.3. Отчёт

Дата: 3 декабря 2026.  
Репозиторий: https://github.com/ShaykovSergei/neurokadastr-contracts  
TASK-002.2 не начат.

Ссылка на запуск GitHub Actions для коммита этого отчёта в ответе владельцу, вне этого файла, чтобы не создавать следующую отчётную цепочку.

## 1. Дата выполнения

3 декабря 2026.

## 2. Исходное состояние репозитория

Ветка `feat/core-accounts`, рабочее дерево чистое. Фактический `HEAD` до подготовки CI был `2fa562cabbc6110c1e36b1938db2b176f9013bb7`, а не только ранее известный `6b4895f`: после него есть документационный коммит об администраторе. Локальный `main` был `82968bd`, на один коммит впереди `origin/main` `2872f9e`. Чужих коммитов и конфликтов не было.

## 3. Фактическое состояние GitHub

`origin` указывает на https://github.com/ShaykovSergei/neurokadastr-contracts.git, без учётных данных в URL. `git fetch origin` выполнен. `origin/main` не содержал коммитов, отсутствующих в локальной ветке. До публикации ветки `origin/feat/core-accounts` не было.

## 4. Результаты авторизации GitHub CLI без секретов

`gh` версии 2.106.0 установлен. `gh auth status` сообщил, что вход в CLI не выполнен. Токен из хранилища Git подходит для `git push` и API репозитория, но `gh auth login --with-token` отклонил его из-за отсутствия scope `read:org` и сессию CLI не сохранил. Пароль и токен не запрашивались и не выводились.

Публикация выполнена от имени `ShaykovSergei`. У репозитория есть права push и admin.

## 5. Исходный HEAD

`2fa562cabbc6110c1e36b1938db2b176f9013bb7` на `feat/core-accounts`.

## 6. Контрольная ветка

Локальная ветка `backup/pre-ci-closure-20261203-1723` указывает на исходный `HEAD`. На GitHub она не публиковалась.

## 7. Сведения о Git bundle и его SHA-256

Файл: `%LOCALAPPDATA%\NeuroKadastr\Backups\Contracts\neurokadastr-contracts-20261203-1723.bundle`.  
Размер 545948 байт.  
SHA-256: `F7F1162D0047578FE2725AF40E7E4C8D4858C76EA0F81FD3984CD766A38B3E79`.  
`git bundle verify` сообщил, что bundle целостен и содержит полную историю локальных веток `main`, `feat/core-accounts`, `feat/foundation` и контрольной ветки. В Git он не добавлен.

## 8. Состояние резервных копий

Обе прежние копии на месте, размеры и SHA-256 совпали с TASK-002.1.2:

- `foundation-2026-12-02.sql`, 21473 байта, `14F030E8F4C617EDDAEA4CED4B69C7D526B152ED624F5959442453B6132D0E31`;
- `accounts-2026-12-02.sql`, 23263 байта, `C1E676BDB63AA074E6535D4B18927B2FC44A0AAD190A02B7D0A624FBC63D40B7`.

Файлы не перезаписывались и не добавлялись в Git.

## 9. Состояние Docker и volumes

Рабочие контейнеры healthy. База смонтирована на `neurokadastr-contracts_accounts_postgres_data`. Сохранены тома Foundation, Accounts, восстановления, тестового кластера, Accounts Check и CI. Образ отката `neurokadastr-contracts-web:foundation-rollback` на месте. Тома не удалялись.

## 10. Анализ оригинальной ошибки Pytest

Оригинальный лог относится к Linux, Python 3.13.18, Django 5.2.19, Pytest 9.2.0: `1 failed, 22 passed`. Падал `apps/health/tests/test_settings.py::test_python_315_cannot_start_manage_py`, потому что команды `py` в Linux нет и `subprocess.run` поднимал `FileNotFoundError`. Это не связано с предупреждением Node.js 20.

## 11. Проверка существующего исправления

Исправление из TASK-002.1.1 сохранено. `FileNotFoundError` переводит в пропуск только при отсутствии команды `py`. Если команда есть, но Python 3.15 не установлен, тест тоже пропускается. Если Python 3.15 есть, тест требует ненулевой код `manage.py check` и упоминание Python 3.13. Отдельный `test_python_version_is_3_13` проверяет текущий интерпретатор и не зависит от `py`. Тест не отключён. Нового исправления не потребовалось.

## 12. Перечень изменённых файлов

Подготовительный коммит `82919edb4facbb673f19a2084bc5651b199ba669` изменил `CHANGELOG.md`, `docs/BACKLOG.md`, `docs/DEVELOPMENT_ROADMAP.md`, `docs/TEST_PLAN.md` и добавил `tasks/TASK-002.1.3.md`. Workflow не менялся. Этот отчёт и актуализация статуса CI после зелёного `main` входят в следующий коммит документации.

## 13. Результаты Windows-тестов

Python 3.13.3, Django 5.2.19, Pytest 9.2.0, изолированный PostgreSQL на порту 5433: 54 passed, 0 skipped, 0 failed.

## 14. Результаты Linux-тестов

Python 3.13.18, Pytest 9.2.0, PostgreSQL 18.7, зависимости из lock-файла с хешами, отдельный порт 5436: 53 passed, 1 skipped, 0 failed.

## 15. Результаты Ruff

Ruff 0.17.6. `ruff check .` и `ruff format --check .` завершились без ошибок.

## 16. Результаты Django system check

`python manage.py check` при тестовых настройках и порте 5433: замечаний нет.

## 17. Результаты проверки миграций

`makemigrations --check --dry-run`: `No changes detected`. Новые миграции к рабочей базе не применялись. В рабочей базе по-прежнему 20 миграций.

## 18. Результаты Docker Compose config

`docker compose config --quiet` завершился с кодом 0.

## 19. Результаты проверки безопасности публикации

В файлах публикуемого диапазона нет приватного ключа, облачного токена, дампа SQL и файла `.env`. Строка `BEGIN PRIVATE KEY` встречается только в уже опубликованном описании проверки, которая такую строку запрещает. Адреса в файлах относятся к `example.com`. Почта автора коммитов совпадает с уже опубликованной на `origin/main` и в файлы не копировалась. Контактные данные администратора не добавлялись. Внутренний UUID администратора остаётся в ранее принятом отчёте TASK-002.1.2; пароль и хеш там отсутствуют. Контрольная ветка и bundle не публиковались. `git push --all` и `git push --mirror` не использовались.

## 20. Список новых коммитов

От `origin/main` до опубликованной ветки:

- `82968bd` docs: record the foundation merge into main
- `d5051d1` feat(accounts): introduce custom UUID user model
- `bb5eb82` fix(accounts): finalize authentication and migration readiness
- `fc47d7b` docs: record the accounts finalization commit identifier
- `6b4895f` feat(accounts): switch working database to custom user model
- `db52d61` docs: record the accounts cutover commit identifier
- `2fa562c` docs: record the administrator and the new database backup
- `82919ed` chore(ci): prepare final accounts CI acceptance

Слияние создало `214fef5952364e64595ec06a8c3d6590ff9b7e8d`.

## 21. URL Pull Request

https://github.com/ShaykovSergei/neurokadastr-contracts/pull/1

## 22. URL GitHub Actions для Pull Request

Push ветки: https://github.com/ShaykovSergei/neurokadastr-contracts/actions/runs/47126496967  
Pull request: https://github.com/ShaykovSergei/neurokadastr-contracts/actions/runs/47126672926

Оба запуска относятся к SHA `82919edb4facbb673f19a2084bc5651b199ba669`.

## 23. Результаты проверок Pull Request

Обе обязательные проверки успешны: `Ruff, миграции и pytest` и `docker compose config`. Шаг Pytest успешный. Пропущенных и отменённых обязательных проверок нет.

Предупреждение: actions `actions/checkout@v4` и `actions/setup-python@v5` рассчитаны на Node.js 20, а runner запускает их на Node.js 24. Это предупреждение, не причина прежнего падения pytest и не ошибка текущих проверок. Workflow из-за него не менялся.

## 24. Способ слияния

Merge commit. Защиты ветки `main` нет: запрос правил вернул 404. Обязательных review нет. Конфликтов нет. Ветка `feat/core-accounts` не удалена.

## 25. SHA итогового коммита main

`214fef5952364e64595ec06a8c3d6590ff9b7e8d`  
Сообщение: `Merge pull request #1 from ShaykovSergei/feat/core-accounts`.

Это проверенный коммит слияния Accounts. Коммит данного отчёта идёт после него.

## 26. URL GitHub Actions для main

https://github.com/ShaykovSergei/neurokadastr-contracts/actions/runs/47126987445

Событие `push`, SHA `214fef5952364e64595ec06a8c3d6590ff9b7e8d`.

## 27. Результаты проверок main

`Ruff, миграции и pytest` — success. `docker compose config` — success. Других обязательных проверок нет.

## 28. Итоговое состояние локальных и удалённых веток

На момент фиксации этого отчёта локальный `main` и `origin/main` равны `214fef5952364e64595ec06a8c3d6590ff9b7e8d`. `feat/core-accounts` и `origin/feat/core-accounts` равны `82919ed`. Локальная `feat/foundation` по-прежнему на один коммит указывает дальше `origin/feat/foundation`; этот коммит уже входит в историю `main`, и ветка в этой задаче не публиковалась. После публикации отчёта локальный `main` будет снова синхронизирован fast-forward без reset.

## 29. Состояние рабочей системы

После операций Git рабочий том прежний. В `accounts_user` одна запись, признаки active, staff и superuser сохранены. Миграций 20. `GET /health/` и `GET /api/v1/health/` вернули HTTP 200 и `{"status":"ok"}`. Страница входа администратора вернула HTTP 200. Пароль не менялся, база не пересоздавалась. Контактные данные не выводились. Тесты после прогона оставили ту же одну запись и те же 20 миграций: они шли в отдельные базы на портах 5433 и 5436.

## 30. Таблица всех 40 критериев приёмки

| Критерий | Статус | Подтверждение |
| --- | --- | --- |
| AT-CI-001 | PASS | Remote совпадает с ShaykovSergei/neurokadastr-contracts |
| AT-CI-002 | FAIL | `gh auth status`: CLI не авторизован; публикация прошла через существующий доступ Git |
| AT-CI-003 | PASS | Учётная запись ShaykovSergei, права push и admin |
| AT-CI-004 | PASS | `git fetch`, сравнение `origin/main...HEAD`: удалённая main не впереди |
| AT-CI-005 | PASS | Исходный HEAD `2fa562cabbc6110c1e36b1938db2b176f9013bb7` |
| AT-CI-006 | PASS | Локальная ветка `backup/pre-ci-closure-20261203-1723` |
| AT-CI-007 | PASS | Bundle проверен, SHA-256 записан |
| AT-CI-008 | PASS | Обе SQL-копии найдены, контрольные суммы прежние |
| AT-CI-009 | PASS | Том `neurokadastr-contracts_postgres_data` на месте |
| AT-CI-010 | PASS | Рабочий том Accounts смонтирован, 20 миграций, одна учётная запись |
| AT-CI-011 | PASS | Образ `foundation-rollback` и прежняя копия Compose сохранены |
| AT-CI-012 | PASS | Команды удаления томов не выполнялись, список томов полон |
| AT-CI-013 | PASS | Причина: `FileNotFoundError` для команды `py` |
| AT-CI-014 | PASS | Обработка `FileNotFoundError` есть в текущем тесте |
| AT-CI-015 | PASS | `test_python_version_is_3_13` и отказ Python 3.15 при наличии интерпретатора |
| AT-CI-016 | PASS | Windows: 54 passed |
| AT-CI-017 | PASS | Linux: 53 passed, 1 skipped |
| AT-CI-018 | PASS | Пропуск только из-за отсутствия команды `py` |
| AT-CI-019 | PASS | `ruff check .` без ошибок |
| AT-CI-020 | PASS | `ruff format --check .` без ошибок |
| AT-CI-021 | PASS | Django system check без замечаний |
| AT-CI-022 | PASS | Незаписанных миграций нет |
| AT-CI-023 | PASS | `docker compose config --quiet`, код 0 |
| AT-CI-024 | PASS | После тестов в рабочей базе по-прежнему 1 запись и 20 миграций |
| AT-CI-025 | PASS | Секреты, дампы и контактные данные администратора в публикуемых файлах не найдены |
| AT-CI-026 | PASS | `origin/feat/core-accounts` равен `82919ed` |
| AT-CI-027 | PASS | Pull request #1 создан |
| AT-CI-028 | PASS | Обе проверки pull request успешны, включая Pytest |
| AT-CI-029 | PASS | Merge commit, защита не обходилась: правил защиты нет |
| AT-CI-030 | PASS | История коммитов сохранена merge-коммитом, ветка не удалена |
| AT-CI-031 | PASS | Обе проверки main для `214fef5` успешны |
| AT-CI-032 | PASS | Локальный `main` и `origin/main` равны `214fef5` до коммита этого отчёта |
| AT-CI-033 | PASS | Health, API health и страница входа отвечают HTTP 200 |
| AT-CI-034 | PASS | Одна учётная запись, признаки администратора сохранены |
| AT-CI-035 | PASS | Ручной вход по логину и почте записан в задании и changelog |
| AT-CI-036 | PASS | CHANGELOG, backlog, roadmap, план тестирования и этот отчёт обновлены |
| AT-CI-037 | PASS | Этот файл |
| AT-CI-038 | PASS | Ссылки на pull request и три запуска Actions приведены выше |
| AT-CI-039 | PASS | Reset, clean, force push, удаление томов и копий не выполнялись |
| AT-CI-040 | PASS | Organizations не начаты |

## 31. Обнаруженные проблемы и ограничения

GitHub CLI не сохранил отдельную сессию. Для следующих команд `gh` владельцу достаточно выполнить `gh auth login --hostname github.com --git-protocol https --web` и не присылать токен в чат.

Actions показывают предупреждение о Node.js 20. Проверки при этом успешны. Обновление версий actions не входило в закрытие текущей ошибки pytest.

Локальная метка `feat/foundation` не отправлялась повторно.

## 32. Итоговое заключение

Accounts опубликованы в `main` merge-коммитом `214fef5952364e64595ec06a8c3d6590ff9b7e8d`. Обязательные проверки pull request и этого коммита `main` успешны. Рабочая база, резервные копии, контрольная ветка и история сохранены. Единственный непройденный формальный пункт — отдельная авторизация команды `gh`; на публикацию и проверки он не повлиял.

## 33. Рекомендация о готовности к TASK-002.2

К разработке Organizations можно переходить после утверждения этого отчёта владельцем. В этом задании она не начиналась.
