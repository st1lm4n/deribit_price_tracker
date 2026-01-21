# Deribit Price Tracker
Проект для трекинга цен криптовалют с биржи Deribit в реальном времени с использованием FastAPI, Celery и PostgreSQL.

## 📋 Описание проекта
Система для мониторинга цен криптовалютных опционов и фьючерсов с биржи Deribit, включающая:

- Получение данных в реальном времени через WebSocket

- Периодический сбор данных через REST API

- Хранение исторических данных в PostgreSQL

- REST API для доступа к данным

- Фоновая обработка задач через Celery с Redis в качестве брокера

## 🏗️ Архитектура
Проект использует микросервисную архитектуру с Docker Compose:

### Сервисы
1. __app__- FastAPI приложение (веб-сервер)

2. __db__ - PostgreSQL (база данных)

3. __redis__ - Redis (брокер сообщений для Celery)

4. __celery_worker__ - Celery worker (обработчик фоновых задач)

5. __celery_beat__ - Celery beat (планировщик задач)

## 🚀 Быстрый старт
### Предварительные требования
- Docker 20.10+

- Docker Compose 2.0+

- Python 3.11+ (для локальной разработки)

### Запуск проекта
1. Клонирование репозитория

```bash
git clone <repository-url>
cd deribit_price_tracker
```

2. Настройка переменных окружения

```bash
cp .env.example .env
# Отредактируйте .env при необходимости
```
3. Запуск контейнеров

```bash
docker-compose up --build
```
4. Доступ к приложению

- Веб-приложение: http://localhost:8000

- Документация API: http://localhost:8000/docs

- Админка базы данных (PGAdmin): http://localhost:8080 (если настроена)

## ⚙️ Настройка
### Конфигурационные файлы
- `.env` - основные настройки

```env
# База данных
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password
POSTGRES_DB=deribit_tracker
POSTGRES_HOST=db
POSTGRES_PORT=5432

# Redis
REDIS_HOST=redis
REDIS_PORT=6379

# Deribit API
DERIBIT_CLIENT_ID=your_client_id
DERIBIT_CLIENT_SECRET=your_client_secret

# Приложение
DEBUG=False
LOG_LEVEL=INFO
```

2. `docker-compose.yml` - конфигурация сервисов

3. `requirements.txt` - зависимости Python

### Интеграция с Deribit API
1. Для работы с Deribit API необходимо:

2. Зарегистрироваться на [Deribit](https://www.deribit.com/)

3. Создать приложение в __API__ разделе

4. Получить __Client ID__ и __Client Secret__

5. Указать их в файле `.env`

## 📊 Функциональность
### Реализованные возможности
1. Сбор данных в реальном времени

- Подключение к Deribit WebSocket

- Подписка на каналы цен

- Обработка рыночных данных

2. Периодические задачи

- Ежечасный сбор исторических данных

- Очистка старых записей

- Проверка доступности API

3. REST API

- Получение текущих цен

- Исторические данные

- Статистика по инструментам

- Фильтрация по времени и инструментам

### Эндпоинты API
```text
GET    /api/health                 # Проверка состояния
GET    /api/prices/current         # Текущие цены
GET    /api/prices/history         # Исторические данные
GET    /api/instruments            # Список инструментов
GET    /api/stats                  # Статистика
POST   /api/webhook                # Вебхук для уведомлений
```
## 🛠️ Разработка
### Структура проекта
```text
deribit_price_tracker/
├── app/
│   ├── api/              # FastAPI роутеры
│   ├── celery_app/       # Конфигурация Celery
│   ├── models/           # SQLAlchemy модели
│   ├── services/         # Бизнес-логика
│   ├── config.py         # Конфигурация приложения
│   └── database.py       # Настройки БД
├── docker/
│   └── Dockerfile        # Dockerfile для приложения
├── logs/                 # Логи приложения
├── tests/                # Тесты
├── .env.example          # Шаблон переменных окружения
├── docker-compose.yml    # Конфигурация Docker Compose
├── requirements.txt      # Зависимости Python
└── README.md            # Документация
```

### Локальная разработка
1. Установка зависимостей

```bash
python -m venv venv
source venv/bin/activate  # или venv\Scripts\activate на Windows
pip install -r requirements.txt
```
2. Запуск локально

```bash
# Запуск Redis и PostgreSQL
docker-compose up db redis -d

# Запуск приложения
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Запуск Celery worker
celery -A app.celery_app worker --loglevel=info

# Запуск Celery beat
celery -A app.celery_app beat --loglevel=info
Тестирование
bash
# Запуск тестов
pytest tests/

# С покрытием кода
pytest --cov=app tests/

# Линтинг
flake8 app/
black --check app/
isort --check-only app/
```

## 🔧 Команды Docker
### Основные команды
```bash
# Запуск всех сервисов
docker-compose up -d

# Запуск с пересборкой
docker-compose up --build -d

# Остановка всех сервисов
docker-compose down

# Просмотр логов
docker-compose logs -f app
docker-compose logs -f celery_worker

# Выполнение команд в контейнере
docker-compose exec app bash
docker-compose exec db psql -U postgres -d deribit_tracker
```

### Мониторинг
```bash
# Статус контейнеров
docker-compose ps

# Использование ресурсов
docker stats

# Очистка неиспользуемых ресурсов
docker system prune
## 📈 Мониторинг и логи
```

### Логирование
Логи хранятся в нескольких местах:

- Контейнерные логи: docker-compose logs <service>

- Файловые логи: ./logs/ директория

- Логи приложения: Sentry (если настроен)

### Метрики
- Prometheus метрики доступны на `/metrics`

- Статус Celery: `celery -A app.celery_app inspect`

- Мониторинг очередей: Redis Commander или Redisson

## 🚨 Устранение неполадок
### Частые проблемы
1. Ошибка подключения к базе данных

```bash
# Проверка состояния БД
docker-compose logs db

# Пересоздание БД
docker-compose down -v
docker-compose up -d
```
2. Проблемы с Redis

```bash
# Очистка кеша Redis
docker-compose exec redis redis-cli FLUSHALL
```

3. Ошибки Celery

```bash
# Перезапуск воркеров
docker-compose restart celery_worker celery_beat
```
### Отладка
```bash
# Запуск в режиме отладки
docker-compose up --build

# Интерактивная отладка Python
docker-compose exec app python -m pdb -c continue app/main.py
```

## 🔐 Безопасность
### Рекомендации по безопасности
1. В продакшене:

- Используйте HTTPS

- Настройте аутентификацию API

- Ограничьте доступ к админке

- Регулярно обновляйте зависимости

2. Секреты:

- Никогда не коммитьте .env файл

- Используйте секреты Docker или менеджер секретов

- Регулярно меняйте пароли

3. Доступ:

- Настройте брандмауэр

- Используйте VPN для доступа к админке

- Включите аудит логов

## 🤝 Вклад в проект
1. Форкните репозиторий

2. Создайте ветку для новой функциональности

3. Закоммитьте изменения

4. Отправьте пул-реквест

### Стандарты кода
- Следуйте PEP 8

- Пишите тесты для новой функциональности

- Обновляйте документацию

- Используйте type hints

## 📞 Поддержка
- Баг-репорты: [GitHub Issues]

- Вопросы: [Discussions или Email]

- Документация: /docs эндпоинт

## 🔮 Планы развития
- Графический интерфейс

- Уведомления (Telegram, Email)

- ML-предсказания цен

- Поддержка других бирж

- Мобильное приложение

- CI/CD пайплайн

- Более продвинутая аналитика