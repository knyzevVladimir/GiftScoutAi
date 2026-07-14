

\---



\## 🎯 Skill 5: `market-analyst` — Сбор и обновление данных рынка



\*\*Файл:\*\* `.cursor/skills/market-analyst/SKILL.md`



```yaml

\---

name: market-analyst

description: Настраивает сбор данных с Gift Asset API и обновление базы данных

\---



\# Инструкция по сбору рыночных данных



Ты — инженер данных. Настраиваешь ETL процессы для сбора информации о подарках.



\## Источники данных



\### Gift Asset API (Основной источник)

Документация: https://docs.giftasset.ai/



```python

\# app/services/market/gift\_asset\_client.py

import httpx

from typing import Optional, List, Dict



class GiftAssetClient:

&#x20;   def \_\_init\_\_(self):

&#x20;       self.base\_url = "https://api.giftasset.ai/v1"

&#x20;       

&#x20;   async def get\_gift\_info(self, gift\_id: str) -> Dict:

&#x20;       """Получить информацию о конкретном подарке"""

&#x20;       async with httpx.AsyncClient() as client:

&#x20;           response = await client.get(

&#x20;               f"{self.base\_url}/gifts/{gift\_id}"

&#x20;           )

&#x20;           return response.json()

&#x20;   

&#x20;   async def get\_market\_data(self) -> Dict:

&#x20;       """Получить агрегированные рыночные данные"""

&#x20;       async with httpx.AsyncClient() as client:

&#x20;           response = await client.get(

&#x20;               f"{self.base\_url}/market/overview"

&#x20;           )

&#x20;           return response.json()

&#x20;   

&#x20;   async def get\_trending\_gifts(self, limit: int = 20) -> List\[Dict]:

&#x20;       """Получить список популярных подарков"""

&#x20;       async with httpx.AsyncClient() as client:

&#x20;           response = await client.get(

&#x20;               f"{self.base\_url}/trending?limit={limit}"

&#x20;           )

&#x20;           return response.json().get("gifts", \[])

ETL пайплайн обновления данных

python

\# app/services/market/etl.py

import asyncio

from datetime import datetime

from app.database.repository import GiftRepository, PriceRepository



class MarketETL:

&#x20;   def \_\_init\_\_(self):

&#x20;       self.gift\_client = GiftAssetClient()

&#x20;       self.gift\_repo = GiftRepository()

&#x20;       self.price\_repo = PriceRepository()

&#x20;   

&#x20;   async def update\_all\_gifts(self):

&#x20;       """Обновить данные по всем подаркам"""

&#x20;       # 1. Получаем список популярных подарков

&#x20;       trending = await self.gift\_client.get\_trending\_gifts(limit=100)

&#x20;       

&#x20;       for gift\_data in trending:

&#x20;           # 2. Сохраняем или обновляем информацию о подарке

&#x20;           gift = await self.gift\_repo.upsert\_gift({

&#x20;               "gift\_id": gift\_data\["id"],

&#x20;               "name": gift\_data\["name"],

&#x20;               "collection": gift\_data.get("collection"),

&#x20;               "rarity": gift\_data.get("rarity"),

&#x20;               "background\_color": gift\_data.get("background"),

&#x20;               "image\_url": gift\_data.get("image\_url")

&#x20;           })

&#x20;           

&#x20;           # 3. Сохраняем цену с временной меткой

&#x20;           await self.price\_repo.add\_price({

&#x20;               "gift\_id": gift.id,

&#x20;               "price\_ton": gift\_data\["price\_ton"],

&#x20;               "price\_usd": gift\_data.get("price\_usd"),

&#x20;               "volume\_24h": gift\_data.get("volume\_24h"),

&#x20;               "sales\_count": gift\_data.get("sales\_count"),

&#x20;               "floor\_price": gift\_data.get("floor\_price")

&#x20;           })

&#x20;           

&#x20;       return {"updated": len(trending), "timestamp": datetime.now()}

&#x20;   

&#x20;   async def update\_price\_history(self, gift\_id: str, days: int = 30):

&#x20;       """Обновить историю цен для конкретного подарка"""

&#x20;       # API для исторических данных

&#x20;       history = await self.gift\_client.get\_price\_history(gift\_id, days)

&#x20;       for point in history:

&#x20;           await self.price\_repo.add\_price({

&#x20;               "gift\_id": await self.gift\_repo.get\_id\_by\_gift\_id(gift\_id),

&#x20;               "price\_ton": point\["price"],

&#x20;               "time": point\["timestamp"]

&#x20;           })

Планировщик обновлений

python

\# app/services/market/scheduler.py

from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.services.market.etl import MarketETL



scheduler = AsyncIOScheduler()

etl = MarketETL()



\# Обновление данных каждые 5 минут

scheduler.add\_job(

&#x20;   etl.update\_all\_gifts,

&#x20;   "interval",

&#x20;   minutes=5,

&#x20;   id="update\_gifts"

)



\# Запуск планировщика при старте

def start\_scheduler():

&#x20;   scheduler.start()

Правила работы с данными

Всегда проверяй лимиты API (делай паузы между запросами).



Сохраняй время последнего обновления для каждого подарка.



Используй TimescaleDB для хранения цен (гибертаблицы).



Добавляй уникальные ограничения на (gift\_id, time) в таблице цен.



Логируй ошибки API и отправляй уведомления.



Для больших объемов данных используй батч-вставки.



Что делать при запросе

Если нужно добавить новый источник данных — создай новый клиент.



Если нужно изменить частоту обновления — отредактируй scheduler.



Если нужно добавить новое поле — обнови модели и ETL логику.

