from aiogram import Bot, Dispatcher, Router, F
from aiogram.types import Message
from aiogram.filters import CommandStart, Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from decouple import config

# --- 1. Читаем токен ---
BOT_TOKEN = config("BOT_TOKEN")

# --- 2. Создаём объекты ---
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
router = Router()

# --- 3. Определяем состояния анкеты ---
class Anketa(StatesGroup):
    """Этот класс описывает шаги анкеты."""
    name = State()  # Состояние: ожидаем имя
    age = State()  # Состояние: ожидаем возраст
    city = State()  # Состояние: ожидаем город

    # --- 4. Обработчик команды /start ---


@router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer("Привет! Напиши /anketa, чтобы заполнить анкету.")


# --- 5. Начало анкеты: команда /anketa ---
@router.message(Command("anketa"))
async def start_anketa(message: Message, state: FSMContext):
    """Когда пользователь пишет /anketa — начинаем анкету."""
    await message.answer("Как тебя зовут?")
    # Устанавливаем состояние: теперь бот ждёт имя
    await state.set_state(Anketa.name)


# --- 6. Обработчик для имени ---
@router.message(Anketa.name)
async def get_name(message: Message, state: FSMContext):
    """Этот обработчик сработает ТОЛЬКО если пользователь в состоянии 'ожидание имени'."""
    # Сохраняем имя в память FSM
    await state.update_data(name=message.text)
    await message.answer("Сколько тебе лет?")
    # Переходим к следующему состоянию — возраст
    await state.set_state(Anketa.age)


# --- 7. Обработчик для возраста ---
@router.message(Anketa.age)
async def get_age(message: Message, state: FSMContext):
    # Проверяем, что возраст — это число
    if not message.text.isdigit():
        await message.answer("Пожалуйста, введи возраст цифрами.")
        return  # Остаёмся в том же состоянии, не переходим дальше

    # Сохраняем возраст
    await state.update_data(age=int(message.text))
    await message.answer("Из какого ты города?")
    # Переходим к состоянию "город"
    await state.set_state(Anketa.city)


# --- 8. Получение города и показ подтверждения ---
@router.message(Anketa.city)
async def get_city(message: Message, state: FSMContext):
    await state.update_data(city=message.text)
    data = await state.get_data()

    # Формируем сообщение с анкетой
    text = (
        f"Проверь данные:\n\n"
        f"Имя: {data['name']}\n"
        f"Возраст: {data['age']}\n"
        f"Город: {data['city']}\n\n"
        f"Всё верно?"
    )

    # Создаём inline-кнопки "Да" и "Нет"
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Да", callback_data="confirm_yes"),
            InlineKeyboardButton(text="❌ Нет", callback_data="confirm_no")
        ]
    ])

    await message.answer(text, reply_markup=keyboard)
    await state.set_state(Anketa.confirm)  # Ждём выбора кнопки


# --- 9. Обработка нажатия на inline-кнопки ---
@router.callback_query(Anketa.confirm, F.data == "confirm_yes")
async def confirm_yes(callback: types.CallbackQuery, state: FSMContext):
    # Получаем данные
    data = await state.get_data()

    # Сохраняем в CSV-файл
    with open(CSV_FILE, mode='a', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([data['name'], data['age'], data['city']])

    await callback.message.edit_text("✅ Анкета сохранена! Спасибо!")
    await state.clear()
    await callback.answer()  # Убирает "часики" на кнопке


@router.callback_query(Anketa.confirm, F.data == "confirm_no")
async def confirm_no(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.edit_text("Хорошо, давай заполним заново!\nКак тебя зовут?")
    await state.set_state(Anketa.name)
    await callback.answer()


# --- 10. Запуск бота ---
async def main():
    dp.include_router(router)
    await dp.start_polling(bot)


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
