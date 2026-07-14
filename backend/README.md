# GiftScoutAI Backend

## Описание проекта

GiftScoutAI Backend - это серверная часть платформы для аналитики рынка NFT-подарков Telegram. Проект предоставляет REST API для веб-панели и интеграцию с Telegram ботом для отслеживания цен, анализа трендов и управления оповещениями.

**Текущий функционал:**
- REST API для работы с подарками, аналитикой, пользователями и оповещениями
- Telegram бот с базовыми командами
- Синхронизация данных с внешним Gift Asset API
- Слой бизнес-логики с репозиториями и сервисами
- Модели данных для PostgreSQL + TimescaleDB
- Базовые тесты

## Статус реализации

### Готово
- ✅ Базовая структура проекта с FastAPI
- ✅ Модели данных (Gift, GiftPrice, User, Alert, Collection, GiftAttribute, SalesHistory)
- ✅ Репозитории для доступа к данным (GiftRepository, PriceRepository, UserRepository, AlertRepository)
- ✅ Сервисы бизнес-логики (GiftService, AnalyticsService, AlertService, UserService)
- ✅ API routes для gifts, analytics, users, alerts
- ✅ Telegram бот с базовыми командами
- ✅ Клиент для внешнего Gift Asset API
- ✅ Сервис синхронизации данных
- ✅ Базовые тесты (репозитории, сервисы, API)
- ✅ Конфигурация через pydantic-settings
- ✅ Структурированное логирование

### Частично реализовано
- ⚠️ Pydantic schemas - импортируются в routes, но файлы не существуют (пустая директория)
- ⚠️ Модели данных - недавно рефакторированы для соответствия архитектуре, но миграция Alembic не создана
- ⚠️ Telegram bot - базовые команды реализованы, но нет inline keyboards и auth middleware
- ⚠️ Workers - только sync_worker, нет других фоновых задач

### Не реализовано
- ❌ AI интеграция (OpenRouter/DeepSeek)
- ❌ Redis кэширование
- ❌ Rate limiting
- ❌ APScheduler для управления фоновыми задачами
- ❌ Мониторинг workers
- ❌ Продвинутая аналитика (volatility, anomaly detection, health index)
- ❌ Frontend (React приложение)
- ❌ Docker Compose конфигурация
- ❌ TimescaleDB hypertables конфигурация в миграциях

## Структура проекта

```
backend/
├── alembic/                    # Миграции базы данных
│   ├── versions/              # Версии миграций
│   └── env.py                 # Окружение Alembic
├── app/
│   ├── api/                   # API слой
│   │   ├── deps.py           # Зависимости для FastAPI
│   │   ├── routes/           # API endpoints
│   │   │   ├── gifts.py      # /gifts/*
│   │   │   ├── analytics.py  # /analytics/*
│   │   │   ├── users.py      # /users/*
│   │   │   └── alerts.py     # /alerts/*
│   │   └── schemas/          # Pydantic schemas (пусто!)
│   ├── bot/                   # Telegram бот
│   │   ├── handlers.py        # Обработчики команд
│   │   ├── bot_service.py    # Сервис для уведомлений
│   │   ├── main.py           # Точка входа бота
│   │   ├── handlers/         # Пусто
│   │   ├── keyboards/        # Пусто
│   │   └── middlewares/       # Пусто
│   ├── core/                  # Ядро приложения
│   │   ├── settings.py       # Конфигурация
│   │   └── logging.py        # Логирование
│   ├── db/                    # База данных
│   │   └── session.py        # Сессия SQLAlchemy
│   ├── models/                # SQLAlchemy модели
│   │   ├── base.py           # Базовый класс
│   │   ├── gift.py           # Модель подарка
│   │   ├── gift_price.py     # Модель цен (TimescaleDB)
│   │   ├── user.py           # Модель пользователя
│   │   ├── alert.py          # Модель оповещений
│   │   ├── collection.py     # Модель коллекции
│   │   ├── gift_attribute.py # Модель атрибутов подарка
│   │   └── sales_history.py  # Модель истории продаж
│   ├── repositories/          # Репозитории данных
│   │   ├── base.py           # Базовый репозиторий
│   │   ├── gift_repository.py
│   │   ├── price_repository.py
│   │   ├── user_repository.py
│   │   └── alert_repository.py
│   ├── services/              # Бизнес-логика
│   │   ├── gift_service.py   # Сервис подарков
│   │   ├── analytics_service.py # Сервис аналитики
│   │   ├── alert_service.py  # Сервис оповещений
│   │   ├── user_service.py   # Сервис пользователей
│   │   ├── external_api.py   # Клиент внешнего API
│   │   └── gift_sync.py      # Сервис синхронизации
│   ├── utils/                 # Утилиты (пусто)
│   ├── workers/               # Фоновые задачи
│   │   └── sync_worker.py    # Worker синхронизации
│   └── main.py               # Точка входа FastAPI
├── tests/                     # Тесты
│   ├── conftest.py           # Конфигурация pytest
│   ├── api/                  # API тесты
│   ├── repositories/         # Тесты репозиториев
│   └── services/             # Тесты сервисов
├── pyproject.toml            # Зависимости и конфигурация
├── alembic.ini               # Конфигурация Alembic
└── Dockerfile                # Docker конфигурация
```

## Используемые технологии

**Основные зависимости (из pyproject.toml):**
- fastapi>=0.104.1 - Web framework
- uvicorn[standard]>=0.24.0 - ASGI server
- sqlalchemy[asyncio]>=2.0.23 - ORM
- alembic>=1.12.1 - Миграции БД
- asyncpg>=0.29.0 - Async PostgreSQL driver
- psycopg2-binary>=2.9.9 - PostgreSQL driver
- redis>=5.0.1 - Redis клиент (не используется)
- aiogram>=3.2.0 - Telegram bot framework
- httpx>=0.25.2 - Async HTTP client
- pydantic>=2.5.0 - Валидация данных
- pydantic-settings>=2.1.0 - Конфигурация
- python-jose[cryptography]>=3.3.0 - JWT (не используется)
- passlib[bcrypt]>=1.7.4 - Хеширование паролей (не используется)
- python-multipart>=0.0.6 - Форм-данные (не используется)
- arq>=0.25.0 - Task queue (не используется)
- structlog>=24.1.0 - Структурированное логирование

**Dev зависимости:**
- pytest>=8.0.0 - Тестирование
- pytest-asyncio>=0.23.0 - Async тесты
- pytest-cov>=4.0.0 - Покрытие кода
- aiosqlite>=0.19.0 - SQLite для тестов

## Архитектура

### Слои приложения

**1. Models Layer** (`app/models/`)
- SQLAlchemy 2.0 модели с использованием Mapped/mapped_column
- Base класс с TimestampMixin для created_at/updated_at
- Все модели используют async/await паттерн

**2. Repositories Layer** (`app/repositories/`)
- BaseRepository с общими CRUD операциями
- Специфические репозитории для каждой сущности
- Работают с AsyncSession SQLAlchemy
- Абстрагируют доступ к данным

**3. Services Layer** (`app/services/`)
- Бизнес-логика приложения
- Используют репозитории для доступа к данным
- GiftService - операции с подарками
- AnalyticsService - рыночная аналитика
- AlertService - управление оповещениями
- UserService - операции с пользователями
- External API client - интеграция с Gift Asset API
- GiftSyncService - синхронизация данных

**4. API Layer** (`app/api/`)
- FastAPI routes с dependency injection
- deps.py - зависимости для инъекции сервисов
- Роутеры используют сервисы через зависимости
- CORS middleware настроен

**5. Bot Layer** (`app/bot/`)
- aiogram 3.x для Telegram бота
- Handlers для команд (/start, /help, /trends, /stats, /watchlist, /alerts, /search)
- BotService для отправки уведомлений
- Отдельный main.py для запуска бота

**6. Workers Layer** (`app/workers/`)
- sync_worker.py - фоновая синхронизация данных
- Использует asyncio loop (не APScheduler)
- Интервалы: gifts (1 час), prices (5 минут)

### Взаимодействие слоев

```
API Routes → Services → Repositories → Database
Bot Handlers → Services → Repositories → Database
Workers → Services → Repositories → Database
External API Client → Gift Asset API
```

## Реализованные модели

### Collection
**Назначение:** Коллекции подарков Telegram
**Поля:**
- id (PK)
- name (unique) - название коллекции
- short_name - короткое название
- description - описание
- total_supply - общее количество
- unique_owners - количество уникальных владельцев
- floor_price - текущий floor price
- market_cap - рыночная капитализация
- volume_24h - объем за 24 часа
- health_index - индекс здоровья (0-100)
- is_premarket - флаг предмаркета
- created_at, updated_at - timestamps
**Relationships:** gifts (one-to-many), sales_history (one-to-many)

### Gift
**Назначение:** NFT подарки Telegram
**Поля:**
- id (PK)
- collection_id (FK) - ссылка на коллекцию
- telegram_gift_id (unique, BigInteger) - Telegram ID подарка
- telegram_gift_name (unique) - имя подарка в Telegram
- telegram_gift_number - серийный номер
- telegram_gift_title - отображаемое название
- telegram_nft_url - ссылка на NFT
- image_url - URL изображения
- lottie_url - URL анимации
- rarity_tier - уровень редкости
- rarity_score - оценка редкости
- rarity_index - рыночный индекс редкости
- current_floor_price - текущий floor price
- last_sale_price - цена последней продажи
- last_sale_time - время последней продажи
- total_amount - общее количество
- is_hidden, is_upgraded, is_deleted - флаги статуса
- created_at, updated_at - timestamps
**Relationships:** collection, attributes, sales_history

### GiftAttribute
**Назначение:** Атрибуты подарков (MODEL, BACKDROP, SYMBOL)
**Поля:**
- id (PK)
- gift_id (FK) - ссылка на подарок
- attribute_type - тип атрибута
- attribute_name - название атрибута
- rarity_percent - процент редкости
- media_url - URL медиа
**Relationships:** gift
**Constraints:** unique(gift_id, attribute_type, attribute_name)

### GiftPrice
**Назначение:** Временные ряды цен (TimescaleDB hypertable)
**Поля:**
- time (PK) - timestamp
- gift_id (PK, FK) - ссылка на подарок
- collection_id (FK) - ссылка на коллекцию
- price_getgems, price_mrkt, price_portals, price_tonnel - цены по провайдерам
- floor_price - минимальная цена
- avg_price - средняя цена
- sales_count_24h - количество продаж за 24 часа
- volume_24h - объем за 24 часа
- model_floor - floor для модели
- collection_floor - floor для коллекции
**Indexes:** (gift_id, time), (collection_id, time), (time)

### SalesHistory
**Назначение:** История отдельных транзакций
**Поля:**
- id (PK)
- gift_id (FK) - ссылка на подарок
- telegram_gift_id - Telegram ID подарка
- collection_id (FK) - ссылка на коллекцию
- price - цена продажи
- provider - маркетплейс (getgems, mrkt, portals, tonnel)
- sale_time - время продажи
- unix_timestamp - Unix timestamp
- is_best_deal - флаг выгодной сделки
- created_at - timestamp создания
**Relationships:** gift, collection
**Indexes:** (gift_id, sale_time), (collection_id, sale_time), (sale_time), (provider, sale_time)

### User
**Назначение:** Пользователи Telegram бота
**Поля:**
- id (PK)
- telegram_id (unique, BigInteger) - Telegram ID
- telegram_username - имя пользователя
- first_name, last_name - имя и фамилия
- language_code - язык (default: en)
- timezone - часовой пояс (default: UTC)
- is_premium - флаг премиум подписки
- subscription_expires_at - истечение подписки
- alerts_count - количество оповещений
- queries_count - количество запросов
- watchlist (ARRAY) - список ID подарков (временное решение)
- notification_threshold - порог для уведомлений
- created_at, updated_at - timestamps
**Indexes:** telegram_id, telegram_username

### Alert
**Назначение:** Оповещения о ценах
**Поля:**
- id (PK)
- user_id (FK) - ссылка на пользователя
- gift_id (FK) - ссылка на подарок
- alert_type - тип оповещения (price_above, price_below, volume_spike, trend_change)
- threshold_value - пороговое значение
- is_active - флаг активности
- is_triggered - флаг срабатывания
- triggered_at - время срабатывания
- triggered_price - цена срабатывания
- notification_sent - флаг отправки уведомления
- notification_sent_at - время отправки
- expires_at - истечение оповещения
- created_at, updated_at - timestamps
**Indexes:** user_id, gift_id, (is_active, is_triggered)

## Репозитории

### BaseRepository
**Назначение:** Базовый класс с общими CRUD операциями
**Методы:**
- get(id) - получить по ID
- get_all(offset, limit) - получить все с пагинацией
- create(entity) - создать
- update(entity) - обновить
- delete(id) - удалить
- count() - количество записей

### GiftRepository
**Назначение:** Операции с подарками
**Методы:**
- get_by_gift_id(gift_id) - получить по Telegram ID
- search(query, collection, rarity, offset, limit) - поиск
- get_by_collection(collection, offset, limit) - получить по коллекции
- get_by_rarity(rarity, offset, limit) - получить по редкости
- get_collections() - получить все коллекции
- get_rarities() - получить все уровни редкости

### PriceRepository
**Назначение:** Операции с ценами
**Методы:**
- create_price(gift_id, price_ton, price_usd, ...) - создать запись цены
- get_latest_price(gift_id) - последняя цена
- get_price_history(gift_id, hours) - история цен
- get_price_change(gift_id, hours) - изменение цены
- check_alert_for_price(gift_id, current_price) - проверка оповещения

### UserRepository
**Назначение:** Операции с пользователями
**Методы:**
- get_by_telegram_id(telegram_id) - получить по Telegram ID
- get_or_create_by_telegram_id(telegram_id, username) - получить или создать
- update_username(user_id, username) - обновить имя
- update_notification_threshold(user_id, threshold) - обновить порог
- add_to_watchlist(user_id, gift_id) - добавить в watchlist
- remove_from_watchlist(user_id, gift_id) - удалить из watchlist

### AlertRepository
**Назначение:** Операции с оповещениями
**Методы:**
- create_alert(user_id, gift_id, trigger_price) - создать оповещение
- get_user_alerts(user_id, sent, offset, limit) - оповещения пользователя
- get_gift_alerts(gift_id, sent, offset, limit) - оповещения подарка
- get_pending_alerts(offset, limit) - ожидающие оповещения
- delete_user_alert(user_id, alert_id) - удалить оповещение
- mark_as_sent(alert_id) - отметить как отправленное
- check_alert_for_price(gift_id, current_price) - проверка цены

## Сервисы

### GiftService
**Назначение:** Бизнес-логика для подарков
**Методы:**
- get_gift(gift_id) - получить подарок
- get_gift_by_external_id(gift_id) - получить по внешнему ID
- create_gift(gift_create) - создать подарок (с проверкой дубликатов)
- update_gift(gift_id, gift_update) - обновить подарок
- search_gifts(query, collection, rarity, offset, limit) - поиск
- get_collections() - получить коллекции
- get_rarities() - получить уровни редкости
**Зависимости:** GiftRepository, PriceRepository

### AnalyticsService
**Назначение:** Рыночная аналитика
**Методы:**
- get_trends(hours, limit) - трендовые подарки
- get_market_stats(hours) - статистика рынка
- get_collection_stats(collection, hours) - статистика коллекции
- calculate_rarity_score(collection, rarity) - оценка редкости
**Зависимости:** GiftRepository, PriceRepository

### AlertService
**Назначение:** Управление оповещениями
**Методы:**
- create_alert(alert_create) - создать оповещение
- get_user_alerts(user_id, sent, offset, limit) - оповещения пользователя
- get_pending_alerts(offset, limit) - ожидающие оповещения
- check_and_trigger_alerts() - проверить и сработать оповещения
- delete_alert(user_id, alert_id) - удалить оповещение
- get_alerts_for_gift(gift_id, current_price) - оповещения для подарка
**Зависимости:** AlertRepository, PriceRepository

### UserService
**Назначение:** Операции с пользователями
**Методы:**
- get_user(user_id) - получить пользователя
- get_user_by_telegram_id(telegram_id) - получить по Telegram ID
- get_or_create_user(telegram_id, username) - получить или создать
- update_user(user_id, user_update) - обновить пользователя
- add_to_watchlist(user_id, gift_id) - добавить в watchlist
- remove_from_watchlist(user_id, gift_id) - удалить из watchlist
- get_watchlist(user_id) - получить watchlist
**Зависимости:** UserRepository

### External API Client (GiftAssetAPIClient)
**Назначение:** Клиент для Gift Asset API
**Методы:**
- get_gifts(offset, limit) - получить подарки
- get_gift(gift_id) - получить подарок по ID
- get_gift_prices(gift_id, hours) - получить историю цен
- get_market_data() - получить рыночные данные
- get_collections() - получить коллекции
- get_collection_gifts(collection, offset, limit) - получить подарки коллекции
**Особенности:** Bearer token аутентификация, timeout 30s, обработка ошибок

### GiftSyncService
**Назначение:** Синхронизация данных с внешним API
**Методы:**
- sync_all_gifts(limit) - синхронизировать все подарки
- sync_gift_prices(gift_id, hours) - синхронизировать цены подарка
- sync_all_prices(hours) - синхронизировать все цены
**Зависимости:** GiftService, PriceRepository, GiftAssetAPIClient

## API

### Gifts API (`/gifts`)
- `GET /gifts` - список подарков с пагинацией
- `GET /gifts/{gift_id}` - получить подарок по ID
- `GET /gifts/search/query` - поиск подарков с фильтрами
- `GET /gifts/collection/{collection}` - подарки коллекции
- `GET /gifts/rarity/{rarity}` - подарки по редкости
- `GET /gifts/{gift_id}/prices` - история цен подарка
- `GET /gifts/metadata/collections` - все коллекции
- `GET /gifts/metadata/rarities` - все уровни редкости

### Analytics API (`/analytics`)
- `GET /analytics/trends` - трендовые подарки
- `GET /analytics/market-stats` - статистика рынка
- `GET /analytics/collections/{collection}/stats` - статистика коллекции

### Users API (`/users`)
- `GET /users/telegram/{telegram_id}` - пользователь по Telegram ID
- `GET /users/{user_id}` - пользователь по ID
- `PUT /users/{user_id}` - обновить пользователя
- `POST /users/{user_id}/watchlist` - управление watchlist

### Alerts API (`/alerts`)
- `POST /alerts` - создать оповещение
- `GET /alerts/user/{user_id}` - оповещения пользователя
- `GET /alerts/gift/{gift_id}` - оповещения подарка
- `GET /alerts/pending` - ожидающие оповещения
- `DELETE /alerts/{alert_id}` - удалить оповещение
- `PATCH /alerts/{alert_id}/mark-sent` - отметить как отправленное

### Health Check
- `GET /health` - проверка здоровья приложения

## Telegram Bot

### Реализованные команды
- `/start` - запуск бота, создание пользователя
- `/help` - справка
- `/trends` - трендовые подарки
- `/stats` - статистика рынка
- `/watchlist` - watchlist пользователя
- `/alerts` - оповещения пользователя
- `/search` - поиск подарков

### BotService
- send_alert_notification() - отправка уведомления о цене
- send_watchlist_update() - отправка обновления watchlist
- send_market_summary() - отправка ежедневной сводки
- broadcast_message() - рассылка сообщений

### Запуск бота
```bash
uv run python -m app.bot.main
```

## Workers

### Sync Worker
**Назначение:** Фоновая синхронизация данных с Gift Asset API
**Интервалы:**
- Синхронизация подарков: 1 час
- Синхронизация цен: 5 минут
**Запуск:**
```bash
uv run python -m app.workers.sync_worker
```

## Конфигурация

### Переменные окружения (из app/core/settings.py)

**Application:**
- `APP_NAME` - название приложения (default: GiftScoutAI)
- `APP_ENV` - окружение (development|staging|production)
- `DEBUG` - режим отладки
- `LOG_LEVEL` - уровень логирования
- `SECRET_KEY` - секретный ключ

**Database:**
- `DATABASE_URL` - строка подключения PostgreSQL (postgresql+asyncpg://...)
- `DB_POOL_SIZE` - размер пула (default: 20)
- `DB_MAX_OVERFLOW` - максимальное переполнение (default: 10)

**Redis:**
- `REDIS_URL` - URL Redis (default: redis://localhost:6379/0)
- `REDIS_CACHE_TTL` - TTL кэша в секундах (default: 900)

**External APIs:**
- `GIFTASSET_API_KEY` - API ключ Gift Asset
- `GIFTASSET_BASE_URL` - базовый URL (default: https://giftasset.gifts/api/v1)
- `OPENROUTER_API_KEY` - API ключ OpenRouter

**Telegram Bot:**
- `TELEGRAM_BOT_TOKEN` - токен бота
- `TELEGRAM_WEBHOOK_URL` - URL webhook (опционально)

**AI Configuration:**
- `AI_MODEL` - модель (default: deepseek/deepseek-chat)
- `AI_TEMPERATURE` - температура (default: 0.3)
- `AI_MAX_TOKENS` - максимальные токены (default: 500)
- `AI_CACHE_TTL` - TTL кэша AI (default: 900)

**CORS:**
- `CORS_ORIGINS` - разрешенные origins (default: http://localhost:3000,http://localhost:5173)

**Rate Limiting:**
- `RATE_LIMIT_ANONYMOUS` - запросов в минуту для анонимных (default: 10)
- `RATE_LIMIT_AUTHENTICATED` - для авторизованных (default: 100)
- `RATE_LIMIT_PREMIUM` - для премиум (default: 500)

## Как запустить проект

### Требования
- Python 3.11+
- PostgreSQL 15+ с TimescaleDB
- Redis 7+
- uv (dependency manager)

### Установка зависимостей
```bash
cd backend
uv sync
```

### Настройка переменных окружения
Создать файл `.env` в корне backend:
```env
DATABASE_URL=postgresql+asyncpg://giftscout:password@localhost:5432/giftscoutai
REDIS_URL=redis://localhost:6379/0
TELEGRAM_BOT_TOKEN=your_bot_token
GIFTASSET_API_KEY=your_api_key
OPENROUTER_API_KEY=your_openrouter_key
```

### Миграции базы данных
```bash
uv run alembic upgrade head
```

### Запуск FastAPI сервера
```bash
uv run uvicorn app.main:app --reload
```
Сервер будет доступен на http://127.0.0.1:8000
API документация: http://127.0.0.1:8000/api/docs

### Запуск Telegram бота
```bash
uv run python -m app.bot.main
```

### Запуск sync worker
```bash
uv run python -m app.workers.sync_worker
```

## Как запускать тесты

### Запуск всех тестов
```bash
uv run pytest
```

### Запуск с покрытием
```bash
uv run pytest --cov=app --cov-report=term-missing
```

### Запуск конкретных тестов
```bash
uv run pytest tests/repositories/
uv run pytest tests/services/
uv run pytest tests/api/
```

## Что НЕ реализовано

### Критические отсутствующие компоненты
- ❌ Pydantic schemas (файлы не существуют, но импортируются в routes)
- ❌ Alembic миграция для новых моделей (Collection, GiftAttribute, SalesHistory)
- ❌ AI интеграция (OpenRouter/DeepSeek клиент, анализаторы, промпты)
- ❌ Redis кэширование (клиент подключен, но не используется)
- ❌ Rate limiting (настроен в settings, но не реализован)
- ❌ TimescaleDB hypertables конфигурация (модель GiftPrice готова, но миграция отсутствует)

### Отсутствующие компоненты по архитектуре
- ❌ Watchlist отдельная таблица (сейчас ARRAY в User)
- ❌ AI Insights таблица
- ❌ User Sessions таблица
- ❌ APScheduler для управления workers
- ❌ Worker monitoring и health checks
- ❌ Inline keyboards для бота
- ❌ Auth middleware для бота
- ❌ Продвинутая аналитика (volatility, anomaly detection, health index)
- ❌ Frontend (React приложение)
- ❌ Docker Compose конфигурация

## Известные ограничения

1. **Pydantic schemas отсутствуют** - API routes импортируют схемы из `app.schemas.gift`, `app.schemas.price`, `app.schemas.user`, `app.schemas.alert`, `app.schemas.analytics`, но директория `app/api/schemas/` пуста. Это приведет к ошибкам при запуске API.

2. **Миграция базы данных не создана** - Модели были недавно рефакторированы (добавлены Collection, GiftAttribute, SalesHistory, изменены поля в Gift, GiftPrice, User, Alert), но новая миграция Alembic не создана. Старая миграция `20260715014800_initial_schema.py` соответствует старым моделям.

3. **Watchlist в User модели** - Watchlist реализован как ARRAY в User модели вместо отдельной таблицы Watchlist, что противоречит архитектуре.

4. **Нет TimescaleDB конфигурации** - Модель GiftPrice готова для TimescaleDB hypertable, но миграция не создает hypertable, continuous aggregates и retention policies.

5. **Прямой доступ к репозиториям** - В некоторых routes (alerts.py) есть прямой доступ к репозиториям через `alert_service.alert_repo`, что нарушает принцип инкапсуляции сервисного слоя.

6. **Отсутствует валидация** - Нет валидации входных данных в API routes (кроме Pydantic, который не работает из-за отсутствия schemas).

7. **Нет аутентификации** - API endpoints не требуют аутентификации.

8. **Worker без мониторинга** - Sync worker работает без health checks и мониторинга.

## Roadmap

### Текущее состояние
- Базовый backend с CRUD операциями
- API endpoints для всех основных сущностей
- Telegram бот с базовыми командами
- Синхронизация данных с внешним API
- Базовые тесты

### Ближайшие задачи (на основе текущего кода)
1. Создать Pydantic schemas для всех API endpoints
2. Создать Alembic миграцию для новых моделей
3. Настроить TimescaleDB hypertables в миграции
4. Реализовать Redis кэширование
5. Добавить rate limiting
6. Создать отдельную таблицу Watchlist
7. Реализовать APScheduler для workers
8. Добавить worker monitoring
9. Реализовать AI интеграцию
10. Создать Frontend приложение

---

# CONTEXT FOR AI

## Текущая архитектура

Проект использует классическую многослойную архитектуру:
- **Models Layer** (`app/models/`) - SQLAlchemy 2.0 модели с Mapped/mapped_column
- **Repositories Layer** (`app/repositories/`) - Data Access Layer с BaseRepository
- **Services Layer** (`app/services/`) - Business Logic Layer
- **API Layer** (`app/api/`) - FastAPI routes с dependency injection
- **Bot Layer** (`app/bot/`) - aiogram 3.x Telegram bot
- **Workers Layer** (`app/workers/`) - Background tasks

## Принятые решения

### SQLAlchemy 2.0 стиль
Все модели используют новый стиль SQLAlchemy 2.0:
```python
id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
```
Вместо старого:
```python
id = Column(Integer, primary_key=True)
```

### Async/await паттерн
Все операции с базой данных асинхронные:
```python
async def get_gift(gift_id: int) -> Gift | None:
    return await self.gift_repo.get(gift_id)
```

### Dependency Injection
FastAPI зависимости для инъекции сервисов:
```python
async def get_gift_service(
    gift_repo: GiftRepository = Depends(get_gift_repository),
    price_repo: PriceRepository = Depends(get_price_repository),
) -> AsyncGenerator[GiftService, None]:
    yield GiftService(gift_repo, price_repo)
```

### Repository Pattern
Базовый репозиторий с общими CRUD операциями, специфические репозитории наследуют и расширяют.

### TimescaleDB для временных рядов
GiftPrice модель предназначена для TimescaleDB hypertable с time как primary key.

### Структурированное логирование
Используется structlog для JSON логирования.

## Соглашения

### Именование файлов
- Модели: `snake_case.py` (gift.py, user.py)
- Репозитории: `{entity}_repository.py`
- Сервисы: `{entity}_service.py`
- Routes: `{entity}.py`

### Именование в коде
- Классы: PascalCase (GiftRepository, GiftService)
- Функции/методы: snake_case (get_gift, create_user)
- Переменные: snake_case

### Импорты
- Использовать абсолютные импорты: `from app.models import Gift`
- `__all__` для экспорта публичных API

### Type hints
- Все функции должны иметь type hints
- Использовать `| None` для Optional: `Gift | None`
- Использовать `list[T]` вместо `List[T]`

### Error handling
- Использовать HTTPException в API routes
- Логировать ошибки через structlog
- Возвращать None для "not found" в сервисах

## Что нельзя ломать

### Критические компоненты
- **Models** - SQLAlchemy модели, особенно недавно рефакторированные
- **Repositories** - Data Access Layer, используется всеми сервисами
- **Services** - Business Logic Layer, используется API и ботом
- **API deps** - Dependency injection, критично для работы API

### Интеграции
- **External API client** - GiftAssetAPIClient, используется для синхронизации
- **Telegram bot** - aiogram интеграция, работает независимо

### Конфигурация
- **Settings** - pydantic-settings, используется повсеместно
- **Logging** - structlog, критично для мониторинга

## Какие части готовы

### Полностью готово
- ✅ Models Layer (все модели соответствуют архитектуре)
- ✅ Repositories Layer (все CRUD операции)
- ✅ Services Layer (вся бизнес-логика)
- ✅ API Layer (все роутеры с dependency injection)
- ✅ Bot Layer (базовые команды и сервис уведомлений)
- ✅ External API integration (Gift Asset клиент)
- ✅ Sync worker (базовая синхронизация)
- ✅ Configuration (settings, logging)
- ✅ Tests (базовые тесты для репозиториев, сервисов, API)

### Требуют доработки
- ⚠️ Pydantic schemas - файлы не существуют, но импортируются
- ⚠️ Alembic миграции - нужна новая миграция для рефакторированных моделей
- ⚠️ TimescaleDB конфигурация - нужна в миграциях
- ⚠️ Redis кэширование - клиент подключен, но не используется
- ⚠️ Rate limiting - настроен, но не реализован
- ⚠️ Watchlist - нужно отдельную таблицу вместо ARRAY
- ⚠️ Worker monitoring - нет health checks
- ⚠️ Bot features - нет inline keyboards и auth middleware

## Какие части требуют доработки

### Приоритет 1 (Критично для работы)
1. **Создать Pydantic schemas** - API не будет работать без схем
2. **Создать Alembic миграцию** - база данных не соответствует моделям
3. **Настроить TimescaleDB** - GiftPrice не будет работать как hypertable

### Приоритет 2 (Важно для функциональности)
4. **Реализовать Redis кэширование** - производительность
5. **Добавить rate limiting** - защита API
6. **Создать таблицу Watchlist** - соответствие архитектуре
7. **Добавить worker monitoring** - операционная надежность

### Приоритет 3 (Улучшения)
8. **AI интеграция** - основная ценность проекта
9. **Продвинутая аналитика** - volatility, anomaly detection
10. **Frontend** - пользовательский интерфейс

## Специфические детали

### База данных
- **URL:** `postgresql+asyncpg://giftscout:password@localhost:5432/giftscoutai`
- **Pool size:** 20
- **Max overflow:** 10
- **Async driver:** asyncpg

### Redis
- **URL:** `redis://localhost:6379/0`
- **TTL:** 900 секунд (15 минут)
- **Статус:** подключен, но не используется

### External API
- **Base URL:** `https://giftasset.gifts/api/v1`
- **Authentication:** Bearer token
- **Timeout:** 30 секунд
- **Retry logic:** не реализована

### Telegram Bot
- **Framework:** aiogram 3.x
- **Storage:** MemoryStorage
- **Commands:** /start, /help, /trends, /stats, /watchlist, /alerts, /search
- **Status:** базовая функциональность готова

### Workers
- **Текущий:** sync_worker с asyncio loop
- **Интервалы:** gifts (1 час), prices (5 минут)
- **Отсутствует:** APScheduler, health checks

## Важные примечания

1. **Модели были рефакторированы** - Gift, GiftPrice, User, Alert были изменены для соответствия архитектуре. Старые поля (gift_id, name, collection, rarity в Gift) заменены на новые (telegram_gift_id, telegram_gift_name, collection_id, rarity_tier). Это требует миграции БД и обновления всех сервисов и API routes.

2. **API routes используют несуществующие schemas** - Это критическая проблема, которая предотвратит запуск API. Необходимо создать файлы в `app/api/schemas/` или обновить импорты.

3. **TimescaleDB не настроен** - Модель GiftPrice готова, но миграция не создает hypertable, continuous aggregates и retention policies.

4. **Watchlist как временное решение** - Watchlist реализован как ARRAY в User модели вместо отдельной таблицы. Это работает, но не соответствует архитектуре.

5. **Нет аутентификации** - API endpoints открыты, что нормально для разработки, но требует добавления для production.

6. **Tests используют aiosqlite** - Тесты используют in-memory SQLite вместо PostgreSQL для скорости, что нормально для unit тестов.

## Следующие шаги для продолжения разработки

1. Создать Pydantic schemas для всех API endpoints
2. Создать Alembic миграцию для новых моделей
3. Настроить TimescaleDB в миграции
4. Обновить сервисы для использования новых полей моделей
5. Обновить API routes для использования новых полей
6. Реализовать Redis кэширование
7. Добавить rate limiting
8. Создать таблицу Watchlist и перенести логику
9. Реализовать AI интеграцию
10. Создать Frontend
