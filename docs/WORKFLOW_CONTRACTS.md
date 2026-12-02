# Контракты workflows

## Python CI

`.github/workflows/python-ci.yml` вызывается на уровне job через `workflow_call`. Он использует checkout репозитория-потребителя, `ubuntu-24.04`, Python заданной версии и закреплённую версию `uv`. Достаточно `contents: read`.

| Вход | Тип | По умолчанию | Назначение |
| --- | --- | --- | --- |
| `working-directory` | string | `.` | Каталог проекта относительно корня репозитория с `pyproject.toml` и `uv.lock`. Допустимы буквы ASCII, цифры, `_`, `-`, `.` и разделитель `/`. |
| `python-version` | string | `3.14` | Версия Python для установки зависимостей и всех проверок. |
| `dependency-groups` | string | `dev` | Группы из `[dependency-groups]` через пробел. Пустая строка устанавливает только основные зависимости и явно выбранные extras. |
| `extras` | string | пустая строка | Extras из `[project.optional-dependencies]` через пробел. |
| `check-dependencies` | string | `{}` | JSON-объект с переопределениями `groups` и `extras` для `quality` или выбранного набора тестов. Пропущенное поле наследует общее значение. |
| `test-suites` | string | `["unit", "integration"]` | JSON-массив без повторов. Поддерживаются `unit`, `integration`, `e2e` и именованные подкаталоги вроде `integration/realtime` и `e2e/smoke`. Каждый набор запускается из `tests/<suite>`. |
| `test-hooks-directory` | string | пустая строка | Каталог Bash-скриптов относительно `working-directory`. |
| `dependency-audit` | boolean | `false` | Проверка групп и extras из актуального `uv.lock` по базе OSV. |
| `workflow-audit` | boolean | `false` | Проверка `.github` вызывающего репозитория через zizmor в offline-режиме. Блокирует замечания уровня medium и выше. |
| `coverage-minimum` | number | `0` | Минимальное покрытие unit-тестов от 0 до 100. Положительный порог требует `unit`. |
| `component` | string | `python` | Имя компонента для отображения и артефактов. Используйте отдельное имя для каждого вызова в одном workflow. |

Workflow устанавливает выбранные группы и extras через `uv sync --locked --no-default-groups`. Они должны предоставлять Ruff, Mypy, pytest и, для `unit`, pytest-cov. Mypy берёт цели из конфигурации проекта, например `[tool.mypy] files = ["src"]`. Coverage берёт область измерения из конфигурации pytest-cov/coverage проекта.

Quality, наборы тестов и включённый аудит выполняются параллельно. `CI Gate` требует успеха всех запланированных проверок. Тестовые jobs загружают доступные JUnit XML, unit coverage XML и файлы `ci-reports/*.log` даже при падении тестов. Срок хранения — 14 дней. Формат имени артефакта — `<component>-<suite-label>-attempt-<run_attempt>`, где `/` в имени набора заменяется на `-`.

### Инфраструктура тестов

Скрипты `<suite-label>-setup.sh` и `<suite-label>-teardown.sh` выполняются из каталога проекта в той же job, что и pytest. Setup выполняется после `uv sync`. Teardown запускается после начатого setup, в том числе при ошибке setup или тестов. Оба файла опциональны для каждого набора. Скрипт может запустить Docker Compose с ожиданием готовности, выполнить `uv run --no-sync alembic upgrade head` и сохранить переменные для следующего шага через `$GITHUB_ENV`. Teardown может записать диагностику в `ci-reports/*.log` и удалить ресурсы. Эти скрипты выполняются и на PR с исходным кодом PR. Для них используйте тестовые данные и локальное окружение runner.

При выборе `integration/realtime` pytest собирает тесты из `tests/integration/realtime`. Родительский набор `integration` включает этот подкаталог при обычной рекурсивной сборке pytest. При раздельных профилях выбирайте непересекающиеся подкаталоги.

## Python Package

`.github/workflows/python-package.yml` проверяет актуальность `uv.lock` и запускает `uv build`. `uv` собирает sdist, затем строит из него wheel. Метаданные обоих файлов проверяются через `twine check --strict`. Workflow устанавливает wheel в новое окружение, проверяет зависимости и импортирует указанный модуль в изолированном режиме Python. Успешная job сохраняет оба файла на 14 дней в артефакте `python-package-<component>-attempt-<run_attempt>`.

| Вход | По умолчанию | Назначение |
| --- | --- | --- |
| `working-directory` | `.` | Каталог проекта относительно корня checkout с `pyproject.toml` и `uv.lock`. |
| `python-version` | `3.14` | Версия Python для сборки и установки wheel. |
| `import-module` | обязательный | Публичный Python-модуль для smoke-проверки, например `my_library.api`. |
| `component` | `library` | Имя проверки и артефакта. Укажите отдельное имя для каждого вызова в одном запуске. |

Workflow собирает пакет на `ubuntu-24.04` с правами `contents: read`. Шаблон библиотеки отдельно проверяет исходный код на каждой версии Python из матрицы и собирает пакет один раз на версии job `package`.

## Artifact promotion

`.github/workflows/promote-artifact.yml` отправляет `repository_dispatch` с типом `artifact-published` в `dios-deployments`. Вызывайте его только после успешного publish на `main`.

| Вход | Назначение |
| --- | --- |
| `service` | Имя директории сервиса в `dios-deployments` |
| `digest` | Digest опубликованного образа |
| `source-commit` | SHA исходного коммита |
| `ci-run-id` / `ci-run-attempt` | Идентификатор CI run |
| `version` | Опциональная версия релиза |
| `deployments-repository` | Целевой GitOps-репозиторий |

Секрет `deployment-token` должен уметь создавать `repository_dispatch` в `dios-deployments`. Автоматический promotion всегда направлен только в Stage.

Как и остальные workflows `dios-ci`, вызывайте `promote-artifact.yml` только с **закреплённым commit SHA**, не через `@main` / `@v1`.

## Docker CI

`.github/workflows/docker-ci.yml` собирает образ для `linux/amd64` и проверяет его через Trivy. Найденные уязвимости `HIGH` или `CRITICAL` блокируют job. BuildKit добавляет OCI-метки исходного репозитория и commit SHA.

| Вход | По умолчанию | Назначение |
| --- | --- | --- |
| `context` | `.` | Каталог контекста относительно корня checkout. |
| `dockerfile` | `Dockerfile` | Путь к Dockerfile относительно корня checkout. |
| `target` | пусто | Стадия Dockerfile. Пустое значение использует последнюю стадию. |
| `component` | `docker` | Имя проверки и артефакта. Для каждого вызова в одном запуске укажите отдельное имя. |
| `publish` | `false` | Включает публикацию образа на `push` в основную ветку. |
| `image-name` | название репозитория | Имя пакета внутри GHCR namespace владельца репозитория. |

При публикации отдельная job загружает проверенный образ из текущего запуска. Выходы `digest` и `image` доступны после успешной публикации. `image` содержит `ghcr.io/<owner>/<name>@sha256:…`. Права и пример вызова описаны в [настройке GHCR](REGISTRY.md).

## Frontend CI

`.github/workflows/frontend-ci.yml` запускает установку зависимостей по lock-файлу и скрипты `lint` и `build` из `package.json`. Включённый дополнительный скрипт также должен быть объявлен в `package.json`.

| Вход | По умолчанию | Назначение |
| --- | --- | --- |
| `working-directory` | `.` | Каталог с `package.json` и lock-файлом. Для pnpm workspace это корень workspace. |
| `node-version` | `24` | Версия Node.js для установки и проверок. |
| `package-manager` | `npm` | `npm` с `package-lock.json` или `pnpm` с `pnpm-lock.yaml`. |
| `pnpm-version` | пусто | Версия pnpm. При пустом значении `package.json` должен содержать `packageManager`, например `pnpm@10.11.0`. |
| `run-typecheck` | `false` | Запускает `typecheck`. |
| `run-tests` | `false` | Запускает `test`. |
| `component` | `frontend` | Имя компонента для отображения в GitHub Actions. |
