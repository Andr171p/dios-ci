# Публикация Docker-образов в GHCR

[Шаблон Docker CI](../templates/docker/ci.yml) проверяет сборку на PR и при push в `main`. Чтобы включить публикацию, добавьте отдельную job в вызывающий workflow и подставьте проверенный SHA `dios-ci`. В `needs` укажите проверки приложения, которые должны пройти перед публикацией. Используйте имя фактической основной ветки репозитория.

```yaml
jobs:
  publish-image:
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    needs: [python]
    permissions:
      contents: read
      packages: write
    uses: Andr171p/dios-ci/.github/workflows/docker-ci.yml@0000000000000000000000000000000000000000
    with:
      component: api
      publish: true
      image-name: media
```

GitHub-токен вызывающего репозитория должен иметь доступ на запись в пакет GHCR. Тег `candidate-<commit>-<run-id>-<attempt>` идентифицирует попытку сборки. Для передачи в CD используйте выход `needs.publish-image.outputs.image` с digest. Workflow собирает образ для `linux/amd64`, сканирует его и публикует тот же образ из артефакта сборки.
