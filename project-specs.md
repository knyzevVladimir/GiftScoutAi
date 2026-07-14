\# Project Specs for GiftScoutAI



\## Project Description

AI-аналитик для рынка NFT-подарков в Telegram. Бот и веб-панель для анализа цен, отслеживания трендов и выдачи торговых сигналов.



\## Features \& Technologies

\- \*\*Backend\*\*: Python 3.11+, FastAPI, aiogram 3.x

\- \*\*AI\*\*: OpenRouter / DeepSeek для интеллектуального анализа

\- \*\*База данных\*\*: PostgreSQL + TimescaleDB

\- \*\*Кэширование\*\*: Redis

\- \*\*Frontend\*\*: React 18, TypeScript, Vite, TailwindCSS

\- \*\*Инфраструктура\*\*: Docker, Docker Compose



\## Folder Structure

\- `app/api/` – FastAPI эндпоинты.

\- `app/bot/` – Обработчики Telegram бота.

\- `app/services/` – Бизнес-логика и AI-интеграция.

\- `app/database/` – Модели и репозитории данных.

\- `frontend/` – React-приложение.



\## Conventions

\- Следовать PEP 8 для Python.

\- Использовать type hints для всех функций.

\- Все AI-промпты хранить в `app/services/prompts/`.

\- Новые сервисы добавлять в `app/services/`.

