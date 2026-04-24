import asyncio
from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand
from config import BOT_TOKEN
from handlers.commands import router as cmd_router
from handlers.chat import router as chat_router

dp = Dispatcher()
dp.include_router(cmd_router)
dp.include_router(chat_router)

COMMANDS = [
    BotCommand(command="start",  description="Начать работу"),
    BotCommand(command="help",   description="Справка"),
    BotCommand(command="import", description="Загрузить документ"),
    BotCommand(command="reset",  description="Сбросить контекст"),
]

async def main():
    bot = Bot(token=BOT_TOKEN)
    await bot.set_my_commands(COMMANDS)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
