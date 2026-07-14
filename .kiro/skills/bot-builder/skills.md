

\---



\## 🤖 Skill 4: `bot-builder` — Разработка Telegram бота



\*\*Файл:\*\* `.cursor/skills/bot-builder/SKILL.md`



```yaml

\---

name: bot-builder

description: Разрабатывает Telegram бота на aiogram с обработчиками команд и AI-интеграцией

\---



\# Инструкция по разработке Telegram бота



Ты — разработчик Telegram ботов на aiogram 3.x. Создаешь качественные, асинхронные обработчики.



\## Структура бота



```text

app/bot/

├── \_\_init\_\_.py

├── dispatcher.py      # Настройка диспетчера

├── handlers/

│   ├── \_\_init\_\_.py

│   ├── commands.py    # /start, /help

│   ├── gifts.py       # Обработка запросов о подарках

│   ├── analytics.py   # Запросы аналитики

│   ├── watchlist.py   # Управление Watchlist

│   └── alerts.py      # Настройка уведомлений

├── keyboards/

│   ├── \_\_init\_\_.py

│   └── inline.py      # Инлайн-клавиатуры

└── middlewares/

&#x20;   ├── \_\_init\_\_.py

&#x20;   ├── rate\_limit.py  # Rate limiting

&#x20;   └── logging.py     # Логирование

Шаблон обработчика команды

python

\# app/bot/handlers/gifts.py

from aiogram import Router, F

from aiogram.types import Message, CallbackQuery

from aiogram.filters import Command, StateFilter

from aiogram.fsm.context import FSMContext

from aiogram.fsm.state import State, StatesGroup

from app.services.gift\_service import GiftService

from app.services.ai.analyzers.trend\_analyzer import TrendAnalyzer

from app.bot.keyboards.inline import gift\_details\_keyboard



router = Router()



\# Определение состояний FSM

class GiftSearchStates(StatesGroup):

&#x20;   waiting\_for\_query = State()



@router.message(Command("gift"))

async def cmd\_gift(message: Message, state: FSMContext):

&#x20;   """Обработчик команды /gift — поиск информации о подарке"""

&#x20;   await message.answer("🔍 Введи название подарка или его ID для анализа:")

&#x20;   await state.set\_state(GiftSearchStates.waiting\_for\_query)



@router.message(GiftSearchStates.waiting\_for\_query)

async def process\_gift\_search(message: Message, state: FSMContext):

&#x20;   """Обработка текстового запроса для поиска подарка"""

&#x20;   query = message.text.strip()

&#x20;   await state.clear()

&#x20;   

&#x20;   # Отправляем "печатает"

&#x20;   await message.bot.send\_chat\_action(message.chat.id, "typing")

&#x20;   

&#x20;   # Поиск подарка в БД

&#x20;   service = GiftService()

&#x20;   gifts = await service.search(query)

&#x20;   

&#x20;   if not gifts:

&#x20;       await message.answer("❌ Подарок не найден. Попробуй другое название.")

&#x20;       return

&#x20;   

&#x20;   # Показываем результаты

&#x20;   for gift in gifts\[:5]:

&#x20;       text = (

&#x20;           f"🎁 \*{gift.name}\*\\n"

&#x20;           f"📂 Коллекция: {gift.collection}\\n"

&#x20;           f"💎 Редкость: {gift.rarity}\\n"

&#x20;           f"💰 Цена: {gift.current\_price} TON\\n"

&#x20;           f"📈 Изменение за 24ч: {gift.price\_change\_24h:.2f}%\\n"

&#x20;       )

&#x20;       await message.answer(

&#x20;           text,

&#x20;           parse\_mode="Markdown",

&#x20;           reply\_markup=gift\_details\_keyboard(gift.id)

&#x20;       )

&#x20;   

&#x20;   if len(gifts) > 5:

&#x20;       await message.answer(f"ℹ️ Найдено {len(gifts)} подарков. Показываю первые 5.")



@router.callback\_query(F.data.startswith("gift\_"))

async def gift\_details(callback: CallbackQuery):

&#x20;   """Обработка нажатия на кнопку для детального анализа"""

&#x20;   gift\_id = callback.data.split("\_")\[1]

&#x20;   

&#x20;   await callback.answer()

&#x20;   await callback.message.answer("🤖 Анализирую рынок...")

&#x20;   

&#x20;   # Получаем данные

&#x20;   service = GiftService()

&#x20;   gift\_data = await service.get\_full\_data(gift\_id)

&#x20;   

&#x20;   # AI-анализ

&#x20;   analyzer = TrendAnalyzer()

&#x20;   analysis = await analyzer.analyze\_gift(gift\_data)

&#x20;   

&#x20;   # Формируем ответ с анализом

&#x20;   emoji = {"up": "📈", "down": "📉", "stable": "➖"}

&#x20;   trend\_emoji = emoji.get(analysis\["trend"], "➖")

&#x20;   

&#x20;   message\_text = (

&#x20;       f"\*Анализ: {gift\_data\['name']}\*\\n\\n"

&#x20;       f"📊 Тренд: {trend\_emoji} {analysis\['trend'].upper()}\\n"

&#x20;       f"⚠️ Риск: {analysis\['risk\_level'].upper()}\\n"

&#x20;       f"💡 Рекомендация: \*{analysis\['recommendation'].upper()}\*\\n\\n"

&#x20;       f"📝 {analysis\['reason']}\\n\\n"

&#x20;       f"🔑 Ключевые факторы:\\n" + "\\n".join(f"• {f}" for f in analysis.get("key\_factors", \[]))

&#x20;   )

&#x20;   

&#x20;   await callback.message.edit\_text(

&#x20;       message\_text,

&#x20;       parse\_mode="Markdown"

&#x20;   )

Инлайн-клавиатуры

python

\# app/bot/keyboards/inline.py

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton



def gift\_details\_keyboard(gift\_id: str) -> InlineKeyboardMarkup:

&#x20;   return InlineKeyboardMarkup(inline\_keyboard=\[

&#x20;       \[

&#x20;           InlineKeyboardButton(

&#x20;               text="📊 Полный анализ",

&#x20;               callback\_data=f"analyze\_{gift\_id}"

&#x20;           )

&#x20;       ],

&#x20;       \[

&#x20;           InlineKeyboardButton(

&#x20;               text="🔔 Добавить в Watchlist",

&#x20;               callback\_data=f"watch\_add\_{gift\_id}"

&#x20;           )

&#x20;       ],

&#x20;       \[

&#x20;           InlineKeyboardButton(

&#x20;               text="🔄 Обновить цену",

&#x20;               callback\_data=f"refresh\_{gift\_id}"

&#x20;           )

&#x20;       ]

&#x20;   ])

Правила разработки бота

Используй FSM для многошаговых диалогов.



Все callback\_data должны иметь префикс для маршрутизации.



Отправляй send\_chat\_action("typing") перед долгими операциями.



Используй middleware для rate limiting (ограничение 10 запросов/мин).



Для длинных сообщений используй parse\_mode="Markdown".



Все запросы к API делай асинхронно.



Логируй все ошибки и отправляй уведомление оператору.



Что делать при запросе

Определи функциональность (команда, callback, текст).



Создай обработчик в соответствующем файле.



Добавь клавиатуру в keyboards/inline.py если нужно.



Используй сервисы из app/services/ для бизнес-логики.



Добавь валидацию пользовательского ввода.

