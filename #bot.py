from aiogram import Bot, Dispatcher, Router, types
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import CommandStart
from decouple import config

BOT_TOKEN = config("BOT_TOKEN")
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
router = Router()

# Создаём клавиатуру с двумя кнопками
keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Помощь"), KeyboardButton(text="О боте")]
    ],
    resize_keyboard=True  # делает кнопки компактными
)
@router.message(CommandStart())
async def send_welcome(message: Message):
    await message.answer(
        "Привет! Я твой бот. Нажми на кнопку ниже:",
        reply_markup=keyboard  # прикрепляем клавиатуру к сообщению
    )

@router.message()
async def handle_buttons(message: Message):
    if message.text == "Помощь":
        await message.answer("Я могу повторять за тобой и отвечать на кнопки!")
    elif message.text == "О боте":
        await message.answer("Это мой первый бот на Python 🐍")
    else:
        await message.answer(f"Ты написал: {message.text}")

async def main():
    dp.include_router(router)
    await dp.start_polling(bot)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
