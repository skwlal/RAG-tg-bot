from aiogram import Router
from aiogram.filters import CommandStart, Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from services.llm import reset

router = Router()


class ImportState(StatesGroup):
    waiting_for_file = State()


@router.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "Привет! Я RAG-ассистент для работы с документами.\n\n"
        "Команды:\n"
        "/import — загрузить документ (PDF или DOCX)\n"
        "/reset — сбросить контекст и загрузить другой файл\n"
        "/help — справка\n\n"
        "Начните с /import и отправьте документ."
    )


@router.message(Command("help"))
async def help_cmd(message: Message):
    await message.answer(
        "/import — загрузить PDF или DOCX для анализа\n"
        "/reset — очистить контекст (документ и историю диалога)\n\n"
        "После загрузки документа задавайте вопросы текстом или голосом."
    )


@router.message(Command("import"))
async def import_cmd(message: Message, state: FSMContext):
    await state.set_state(ImportState.waiting_for_file)
    await message.answer("Отправьте PDF или DOCX файл.")


@router.message(Command("reset"))
async def reset_cmd(message: Message, state: FSMContext):
    await state.clear()
    await reset(str(message.chat.id))
    await message.answer("Контекст сброшен. Используйте /import для загрузки нового документа.")
