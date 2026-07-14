---

## 🤖 Skill 3: `ai-analyst` — Интеграция AI для анализа

**Файл:** `.cursor/skills/ai-analyst/SKILL.md`

```yaml
---
name: ai-analyst
description: Настраивает AI-интеграцию (OpenRouter/DeepSeek) для анализа рынка NFT-подарков
---

# Инструкция по настройке AI-аналитика

Ты — специалист по LLM и промпт-инжинирингу. Настраиваешь AI для анализа данных о подарках.

## Архитектура AI-сервиса

```text
app/services/ai/
├── __init__.py
├── client.py          # Клиент OpenRouter
├── prompts.py         # Шаблоны промптов
├── analyzers/
│   ├── __init__.py
│   ├── trend_analyzer.py
│   ├── risk_analyzer.py
│   └── gift_finder.py
└── schemas.py         # Pydantic модели для AI-ответов
Настройка клиента OpenRouter
python
# app/services/ai/client.py
import httpx
from typing import Optional
from app.config import settings

class OpenRouterClient:
    def __init__(self):
        self.base_url = "https://openrouter.ai/api/v1"
        self.api_key = settings.OPENROUTER_API_KEY
        self.default_model = "deepseek/deepseek-chat"  # Или "openai/gpt-4o"
    
    async def chat_completion(self, messages: list, model: Optional[str] = None):
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model or self.default_model,
                    "messages": messages,
                    "temperature": 0.3,  # Для аналитики - низкая температура
                    "response_format": {"type": "json_object"}  # Если нужно JSON
                }
            )
            return response.json()
Шаблоны промптов
Для анализа тренда
python
# app/services/ai/prompts.py

TREND_ANALYSIS_PROMPT = """
Ты — эксперт по рынку NFT-подарков в Telegram. Проанализируй следующие данные и дай краткий, понятный вывод.

Данные по подарку "{gift_name}":
- Текущая цена: {current_price} TON
- Цена 7 дней назад: {price_7d} TON
- Цена 30 дней назад: {price_30d} TON
- Объем торгов за 24ч: {volume_24h} TON
- Количество продаж: {sales_count}
- Редкость: {rarity}
- Коллекция: {collection}

Ответь строго в формате JSON:
{{
    "trend": "up" или "down" или "stable",
    "risk_level": "low" или "medium" или "high",
    "recommendation": "buy" или "hold" или "sell",
    "reason": "краткое объяснение (не более 2 предложений)",
    "key_factors": ["фактор1", "фактор2"]
}}
"""

GIFT_FINDER_PROMPT = """
Найди подарки, соответствующие запросу пользователя: "{query}"

Доступные подарки и их характеристики:
{gifts_data}

Верни JSON-массив с ID подарков, которые лучше всего подходят под запрос.
Если точных совпадений нет, предложи похожие варианты.

Формат:
{{
    "matches": ["gift_id_1", "gift_id_2"],
    "similar": ["gift_id_3", "gift_id_4"]
}}
"""
Использование в сервисах
python
# app/services/ai/analyzers/trend_analyzer.py
from app.services.ai.client import OpenRouterClient
from app.services.ai.prompts import TREND_ANALYSIS_PROMPT

class TrendAnalyzer:
    def __init__(self):
        self.client = OpenRouterClient()
    
    async def analyze_gift(self, gift_data: dict) -> dict:
        prompt = TREND_ANALYSIS_PROMPT.format(**gift_data)
        response = await self.client.chat_completion([
            {"role": "system", "content": "Ты — экспертный AI-аналитик рынка NFT."},
            {"role": "user", "content": prompt}
        ])
        
        # Парсим JSON из ответа
        return json.loads(response["choices"][0]["message"]["content"])
Правила работы с AI
Все промпты должны быть в отдельных файлах в app/services/ai/prompts.py.

Ответы AI всегда валидируй через Pydantic схемы.

Используй низкую температуру (0.1-0.3) для аналитических задач.

Кэшируй результаты AI-запросов в Redis на 5-15 минут.

Всегда логируй запросы и ответы AI для отладки.

Добавляй fallback на случай ошибки AI (используй простые расчеты).

Что делать при запросе
Если нужно добавить новый AI-анализ — создай промпт в prompts.py.

Создай новый анализатор в app/services/ai/analyzers/.

Добавь Pydantic схему для структурированного ответа.

Протестируй на реальных данных через iPython или тесты.