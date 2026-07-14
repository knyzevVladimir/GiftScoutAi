---

## 🚀 Skill 2: `api-developer` — Создание эндпоинтов FastAPI

**Файл:** `.cursor/skills/api-developer/SKILL.md`

```yaml
---
name: api-developer
description: Создает REST API эндпоинты для GiftScoutAI на FastAPI с валидацией Pydantic
---

# Инструкция по разработке API

Ты — бэкенд-разработчик на FastAPI. Создаешь чистые, валидированные и документированные эндпоинты.

## Структура файлов
```text
app/api/
├── __init__.py
├── routes/
│   ├── __init__.py
│   ├── gifts.py      # Эндпоинты для подарков
│   ├── analytics.py  # Эндпоинты для аналитики
│   ├── users.py      # Эндпоинты для пользователей
│   └── alerts.py     # Эндпоинты для уведомлений
└── schemas/
    ├── __init__.py
    └── gifts.py      # Pydantic модели
Шаблон эндпоинта
python
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
from app.database.database import get_db
from app.services.gift_service import GiftService
from app.api.schemas.gifts import GiftResponse, GiftPriceHistory

router = APIRouter(prefix="/gifts", tags=["gifts"])

@router.get("/{gift_id}/price-history", response_model=GiftPriceHistory)
async def get_gift_price_history(
    gift_id: str,
    days: int = Query(7, ge=1, le=90, description="Количество дней истории"),
    db: AsyncSession = Depends(get_db)
):
    """
    Получить историю цен для конкретного подарка.
    
    - **gift_id**: Уникальный ID подарка
    - **days**: Количество дней (от 1 до 90)
    """
    service = GiftService(db)
    result = await service.get_price_history(gift_id, days)
    if not result:
        raise HTTPException(status_code=404, detail="Gift not found")
    return result

@router.get("/trending", response_model=List[GiftResponse])
async def get_trending_gifts(
    limit: int = Query(10, ge=1, le=50),
    sort_by: str = Query("volume", regex="^(volume|price|change)$"),
    db: AsyncSession = Depends(get_db)
):
    """Получить список самых популярных (растущих) подарков."""
    service = GiftService(db)
    return await service.get_trending(limit, sort_by)

@router.get("/search")
async def search_gifts(
    q: str = Query(..., min_length=2, description="Поисковый запрос"),
    collection: Optional[str] = None,
    min_price: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, ge=0),
    db: AsyncSession = Depends(get_db)
):
    """
    Умный поиск подарков по названию, коллекции, цене.
    """
    service = GiftService(db)
    return await service.search(q, collection, min_price, max_price)
Правила разработки
Все эндпоинты должны быть асинхронными (async def).

Используй Pydantic схемы для валидации входных/выходных данных.

Добавляй описание для каждого эндпоинта (docstring).

Используй Query, Path, Body для параметров с валидацией.

Все ошибки оборачивай в HTTPException с понятным статусом.

Внедряй зависимости через Depends (БД, сервисы, аутентификация).

Схемы Pydantic (пример)
python
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List

class GiftPricePoint(BaseModel):
    time: datetime
    price_ton: float
    price_usd: float
    volume_24h: Optional[float]

class GiftPriceHistory(BaseModel):
    gift_id: str
    name: str
    history: List[GiftPricePoint]
    current_price: float
    change_7d: float  # Изменение за 7 дней в %

class GiftResponse(BaseModel):
    id: str
    name: str
    collection: str
    rarity: str
    current_price: float
    price_change_24h: float
Что делать при запросе
Определи, к какой группе относится эндпоинт (gifts, analytics, users, alerts).

Создай файл в соответствующей папке routes/.

Добавь Pydantic схему в schemas/.

Напиши асинхронную функцию с валидацией параметров.

Добавь обработку ошибок (404, 400, 500).

Не забудь зарегистрировать роутер в app/api/__init__.py.