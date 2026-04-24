import os
import tempfile
from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from handlers.commands import ImportState
from services.llm import ingest, ask
from services.stt import recognize

router = Router()


@router.message(ImportState.waiting_for_file, F.document)
async def handle_document(message: Message, state: FSMContext):
    file = await message.bot.get_file(message.document.file_id)
    ext = os.path.splitext(message.document.file_name or "")[1]

    with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tmp:
        await message.bot.download_file(file.file_path, tmp)
        tmp_path = tmp.name

    await message.answer("Обрабатываю документ...")
    await ingest(tmp_path, str(message.chat.id))
    os.unlink(tmp_path)
    await state.clear()
    await message.answer("Документ проиндексирован. Задавайте вопросы текстом или голосом.")


@router.message(F.voice)
async def handle_voice(message: Message):
    file = await message.bot.get_file(message.voice.file_id)

    with tempfile.NamedTemporaryFile(suffix=".ogg", delete=False) as tmp:
        await message.bot.download_file(file.file_path, tmp)
        tmp_path = tmp.name

    with open(tmp_path, "rb") as f:
        audio_bytes = f.read()
    os.unlink(tmp_path)

    text = await recognize(audio_bytes)
    if not text:
        await message.answer("Не удалось распознать речь.")
        return

    await message.answer(f"Распознано: {text}")
    answer = await ask(text, str(message.chat.id))
    await message.answer(answer)


@router.message(F.text)
async def handle_text(message: Message):
    answer = await ask(message.text, str(message.chat.id))
    await message.answer(answer)
