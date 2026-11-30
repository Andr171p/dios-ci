# DIOS CI

Переиспользуемые workflows GitHub Actions для сервисов DIOS. Python CI запускает Ruff, Mypy, unit-, integration- и E2E smoke-тесты на зависимостях из `uv.lock`, проверяет зависимости и workflows и публикует отчёты. Сервис может подключить скрипты для инфраструктуры тестов и добавить собственные jobs в общий статус PR.

- [Подключение Python-сервиса](docs/ONBOARDING.md)
- [Контракт Python CI](docs/WORKFLOW_CONTRACTS.md)
- [Шаблон workflow сервиса](templates/python-service/ci.yml)

Workflow `Validate DIOS CI` проверяет YAML и Bash через actionlint и ShellCheck и вызывает Python CI на тестовом проекте в `tests/fixtures/python-service`.
