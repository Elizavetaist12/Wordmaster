# WordMaster — 0.0.1

Веб-приложение для ведения персонального словаря иностранных слов и интервального повторения. Первая версия содержит стартовую страницу.

Репозиторий: https://github.com/Elizavetaist12/Wordmaster

Pull Request: https://github.com/Elizavetaist12/Wordmaster/pull/1

Образ: https://hub.docker.com/r/elizavetamishutina/wordmaster

## Запуск опубликованного образа

После публикации образа выполните:

```bash
docker pull elizavetamishutina/wordmaster:0.0.1
docker run --rm -p 8080:8080 elizavetamishutina/wordmaster:0.0.1
```

Откройте http://localhost:8080.

## Локальная сборка для разработчика

```bash
docker build -t wordmaster:0.0.1 .
docker run --rm -p 8080:8080 wordmaster:0.0.1
```

## Публикация образа

GitHub Actions публикует образ при отправке изменений в ветку lab1. Для работы необходимо создать публичный репозиторий wordmaster в Docker Hub и добавить секрет DOCKERHUB_TOKEN с правом записи образов в настройки GitHub Actions.

Альтернативный способ публикации с компьютера разработчика:

```bash
docker login -u elizavetamishutina
docker buildx build --platform linux/amd64,linux/arm64 -t elizavetamishutina/wordmaster:0.0.1 --push .
```
