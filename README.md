# DIOS CI

Переиспользуемые workflows GitHub Actions для сервисов DIOS. Python CI запускает Ruff, Mypy, unit-, integration- и E2E smoke-тесты на зависимостях из `uv.lock`, проверяет зависимости и workflows и публикует отчёты. Сервис может подключить скрипты для инфраструктуры тестов и добавить собственные jobs в общий статус PR.

- [Подключение Python-сервиса](docs/ONBOARDING.md)
- [Контракты workflows](docs/WORKFLOW_CONTRACTS.md)
- [Шаблон workflow сервиса](templates/python-service/ci.yml)
- [Шаблон workflow библиотеки](templates/python-library/ci.yml)
- [Шаблон проверки Docker](templates/docker/ci.yml)
- [Шаблон frontend CI](templates/frontend/ci.yml)

Workflow `Validate DIOS CI` проверяет YAML и Bash через actionlint и ShellCheck. На проектах из `tests/fixtures` он проверяет Python CI, сборку и установку Python-пакета, frontend CI с npm и pnpm, сборку и сканирование Docker-образа.
