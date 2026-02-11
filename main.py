from aiogram import Dispatcher, executor, Bot, types
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import State, StatesGroup
from dotenv import load_dotenv
import os
from docx import Document
from ai import gpt_requests

load_dotenv()

bot = Bot('8326060757:AAElCquTZmyzwFqUVlVpXRfxF1EolusaLMA')
storage = MemoryStorage()
dp = Dispatcher(bot, storage=storage)

DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)


class Form(StatesGroup):
    text_analys = State()


@dp.message_handler(commands=['start'])
async def start_handler(message: types.Message):
    await message.answer('Здравствуйте\nОтправьте файл .docx')
    await Form.text_analys.set()


@dp.message_handler(content_types=['text'])
async def text_handler(message: types.Message):
    if message.text == 'Загрузить еще':
        await message.answer('Отправьте файл .docx')
        await Form.text_analys.set()


@dp.message_handler(content_types=['document'], state=Form.text_analys)
async def docx_file(message: types.Message, state: FSMContext):
    document = message.document
    original_name = document.file_name or "file.docx"

    # Проверка расширения безопасным способом
    _, ext = os.path.splitext(original_name)
    ext = ext.lower()

    # Сохраняем под безопасным именем
    safe_name = f"{document.file_id}.docx"
    dest_path = os.path.join(DOWNLOAD_DIR, safe_name)

    try:
        tg_file = await bot.get_file(document.file_id)
        await bot.download_file(tg_file.file_path, dest_path)

        doc = Document(dest_path)
        text = "\n".join(p.text for p in doc.paragraphs).strip()

        if not text:
            await message.answer("Файл прочитан, но текст в документе пустой.")
            return

        kb = types.ReplyKeyboardMarkup(resize_keyboard=True).add(types.KeyboardButton('Загрузить еще'))
        req = await gpt_requests(text)
        await message.answer(req, reply_markup=kb)


    except Exception as e:
        await message.answer(f"Ошибка при обработке файла: {e}")
    finally:
        await state.finish()


@dp.message_handler(state=Form.text_analys)
async def wrong_input(message: types.Message):
    await message.answer("Отправьте файл формата .docx")


if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)

