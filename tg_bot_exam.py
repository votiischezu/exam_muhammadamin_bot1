import asyncio
import csv
import logging
import sys

from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import Message, KeyboardButton, \
    ReplyKeyboardMarkup
from aiogram.utils.keyboard import ReplyKeyboardBuilder

from main import callback_handler
from models.tg_bot import Users
from config import settings

ADMIN_ID = 5449680954
dp = Dispatcher()


def table_users():
    with open('Users.csv', encoding='utf-8-sig') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            print(row)
            data = {
                'id': int(row['id']),
                'user_id': int(row['user_id']),
                'name': row['name'],
                'birthyear': int(row['birthyear']),
                'phone': row['phone'],
            }
            Users.create(**data)


@dp.message(CommandStart())
async def start_handler(message: Message, state: FSMContext):
    user_id = int(message.from_user.id)
    if False:
        await message.answer("Xush kelibsiz!")
    else:
        await message.answer("Xush kelibsiz! Ro'yxatdan o'tamiz: ")
        await message.answer("Ismingizni kiriting: ")
        await state.set_state(Form.name)


class Form(StatesGroup):
    name = State()
    birthyear = State()
    phone = State()


@dp.message(Form.name)
async def get_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Tug'ilgan yilingizni kiriting:")
    await state.set_state(Form.birthyear)


@dp.message(Form.birthyear)
async def get_birthyear(message: Message, state: FSMContext):
    await state.update_data(birthyear=int(message.text))

    kb = ReplyKeyboardBuilder()
    kb.add(
        KeyboardButton(
            text="Telefonni yuborish",
            request_contact=True
        )
    )

    await message.answer(
        "Telefonni yuboring:",
        reply_markup=kb.as_markup(resize_keyboard=True)
    )

    await state.set_state(Form.phone)


@dp.message(Form.phone, F.contact)
async def get_phone(message: Message, state: FSMContext):
    await state.update_data(phone=message.text)
    await message.answer("Ro'yxatdan o'tdingiz ✅")
    await state.clear()


@dp.message(Command("search"))
async def search_command(message: Message):
    await message.answer("Telefon kiriting:")


@dp.callback_query('search')
async def search_handler(message: Message, state: FSMContext):
    text = message.text
    results = []
    for user in Users.phone:
        if text in user.phone:
            results.append(user)

    if not results:
        await message.answer("Topilmadi ❌")
    else:
        response = ""
        for user in results:
            response += (
                f"👤 {user['name']}\n"
                f"📅 {user['birthyear']}\n"
                f"📞 {user['phone']}\n\n"
            )

        await message.answer(response)
    await state.clear()


@dp.message(Command('migrate'))
async def migrate_handler(message: Message) -> None:
    with open('Users.csv', encoding='utf-8-sig') as f1:
        users = csv.DictReader(f1)
        Users.bulk_create(list(users))
    await message.answer('Bazaga yozildi')


async def main() -> None:
    bot = Bot(settings.TELEGRAM_BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    await dp.start_polling(bot)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    asyncio.run(main())
