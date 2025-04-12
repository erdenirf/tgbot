import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters.command import Command
from datetime import datetime
from aiogram.types import Message
from aiogram import F
from openai import OpenAI

client = OpenAI(
  base_url="https://openrouter.ai/api/v1",
  api_key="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"
)

# Включаем логирование, чтобы не пропустить важные сообщения
logging.basicConfig(level=logging.INFO)
# Объект бота
bot = Bot(token="8065170250:AAH1tZel8LU2Qowm90VWXrHDuz64A8vPjWs")
# Диспетчер
dp = Dispatcher()

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    kb = [
        [
            types.KeyboardButton(text="С пюрешкой"),
            types.KeyboardButton(text="Без пюрешки")
        ],
    ]
    keyboard = types.ReplyKeyboardMarkup(
        keyboard=kb,
        resize_keyboard=True,
        input_field_placeholder="Выберите способ подачи"
    )
    await message.answer("Как подавать котлеты?", reply_markup=keyboard)

@dp.message(F.animation)
async def echo_gif(message: Message):
    await message.reply_animation(message.animation.file_id)

@dp.message(F.photo)
async def echo_photo(message: Message):

    file_id = message.photo[-1].file_id
    file = await bot.get_file(file_id=file_id)
    file_path = file.file_path
    url = f"https://api.telegram.org/file/bot{bot.token}/{file_path}"
    
    completion = client.chat.completions.create(
        model="google/gemini-2.5-pro-exp-03-25:free",
        messages=[
            {
            "role": "user",
            "content": [
                {
                "type": "text",
                "text": "What is in this image? Answer on Russian."
                },
                {
                "type": "image_url",
                "image_url": {
                    "url": url
                }
                }
            ]
            }
        ]
        )

    await message.reply(completion.choices[0].message.content)

@dp.message(F.text.lower() == "с пюрешкой")
async def with_puree(message: types.Message):
    await message.reply("Отличный выбор!")

@dp.message(F.text.lower() == "без пюрешки")
async def without_puree(message: types.Message):
    await message.reply("Так невкусно!")

@dp.message(F.text)
async def echo_with_time(message: Message):

    completion = client.chat.completions.create(
        extra_headers={
            "HTTP-Referer": "<YOUR_SITE_URL>", # Optional. Site URL for rankings on openrouter.ai.
            "X-Title": "<YOUR_SITE_NAME>", # Optional. Site title for rankings on openrouter.ai.
        },
        model="google/gemini-2.5-pro-exp-03-25:free",
        messages=[
            {
            "role": "user",
            "content": message.text
            }
        ]
        )

    await message.reply(completion.choices[0].message.content)

# Запуск процесса поллинга новых апдейтов
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())