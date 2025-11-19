from aiogram import Bot, Dispatcher, Router, types
from aiogram.types import Message
from aiogram.filters import CommandStart
from decouple import config

BOT_TOKEN = config("BOT_TOKEN")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
router = Router()

@router.message(CommandStart())
async def send_welcome(message: Message):
    await message.answer("Привет! Я твой первый бот. Напиши мне что-нибудь!")

@router.message()
async def echo_message(message: Message):
    # Отправляем пользователю его же сообщение
    await message.answer(f"Ты написал: {message.text}")

async def main():
    # Подключаем наш роутер (набор обработчиков)
    dp.include_router(router)
    await dp.start_polling(bot)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())