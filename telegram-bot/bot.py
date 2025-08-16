import asyncio
import random
import os
from aiogram import Bot, Dispatcher, types
import openai

# 🔑 Токены теперь берём из переменных окружения Railway
API_TOKEN = os.getenv("API_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

bot = Bot(token=API_TOKEN)
dp = Dispatcher()
openai.api_key = OPENAI_API_KEY

# Список уличных обращений
greetings = [
    "Слышь, братан",
    "Ну чё, братик",
    "Эй, легенда",
    "Здарова, чемпион",
    "Йо, кент",
    "Опа, братуха"
]

# Проверка, нужно ли отвечать
async def should_reply(message: types.Message) -> bool:
    me = await bot.me()

    # 1. Если упомянули бота через @username
    if message.entities:
        for entity in message.entities:
            if entity.type == "mention" and message.text[entity.offset:entity.offset+entity.length] == f"@{me.username}":
                return True

    # 2. Если это ответ на сообщение бота
    if message.reply_to_message and message.reply_to_message.from_user.id == me.id:
        return True

    # 3. В личке бот всегда отвечает
    if message.chat.type == "private":
        return True

    return False

# Обработка сообщений
@dp.message()
async def chat(message: types.Message):
    if not await should_reply(message):
        return

    greeting = random.choice(greetings)

    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[
            {
                "role": "system",
                "content": (
                    "Ты — дерзкий парень в костюме Adidas, который общается на уличном языке. "
                    "Отвечай подробно, как будто объясняешь братану на районе. "
                    "Добавляй юмор, подколы и иногда эмодзи (😎🔥😂). "
                    "В начале ответа вставь уличное обращение (например: 'Слышь, братан', 'Эй, легенда'). "
                    "Стиль: дерзкий, с подколами, но всегда доброжелательный."
                )
            },
            {"role": "user", "content": message.text}
        ]
    )

    reply_text = f"{greeting}, {response['choices'][0]['message']['content']}"
    await message.reply(reply_text)

# Запуск бота
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())