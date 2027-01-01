# WordMaster 0.0.3

Веб-приложение для изучения английских слов. Сохраняет английские слова и переводы в PostgreSQL. Главная страница, добавление слова, просмотр словаря и отказ при некорректном вводе сохранены из ЛР2.

## Запуск

```text
Репозиторий: https://github.com/Elizavetaist12/Wordmaster
Ветка: lab3
Pull Request: https://github.com/Elizavetaist12/Wordmaster/pull/3
Образ: elizavetamishutina/wordmaster:0.0.3
Страница образа: https://hub.docker.com/r/elizavetamishutina/wordmaster

git clone -b lab3 https://github.com/Elizavetaist12/Wordmaster
cd Wordmaster
docker compose up -d
```

Сайт: http://localhost:8080.

## Хранение

Flask и PostgreSQL 16 работают в двух отдельных сервисах Docker Compose. Драйвер psycopg 3.2.10 выполняет параметризованные запросы. Приложение автоматически создаёт пустую таблицу `words` с полями `id`, `english`, `translation`. Данные сохраняются в именованном томе `dbdata`; демо-записи отсутствуют. Учётные записи и отдельная таблица переводов из модели третьего курса пока не нужны: форма принимает одно слово и один перевод, авторизация не реализована.

## Проверка сохранности

Добавьте слово через форму, затем выполните в каталоге проекта:

```bash
docker compose down
docker compose up -d
```

Откройте http://localhost:8080/words: запись должна сохраниться. Не используйте флаг `-v`, поскольку он удаляет том базы данных.

## Страницы

- `/` — главная страница;
- `/words` — просмотр словаря;
- `/words/new` — добавление слова;
- `/access-denied` — сценарий отказа.
