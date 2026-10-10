"""PrimeHub bot entrypoint: startup health check and long polling."""

import asyncio
import logging

from alembic import command
from alembic.config import Config
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramAPIError
from aiogram.fsm.storage.memory import MemoryStorage

from app.config.channels import MANDATORY_CHANNELS
from app.config.settings import BOT_TOKEN
from app.handlers import admin, catalog, menu, start
from app.middlewares import BlockedUserMiddleware

logger = logging.getLogger(__name__)

_ADMIN_STATUSES = {"administrator", "creator"}


async def _check_bot_is_admin(bot: Bot, bot_id: int, chat_id: int, label: str) -> bool:
    """Verify the bot itself is an admin in the given chat, logging the outcome."""
    try:
        await bot.get_chat(chat_id)
        member = await bot.get_chat_member(chat_id, bot_id)
        if member.status in _ADMIN_STATUSES:
            logger.info("Health check OK: %s (chat_id=%s) — bot is admin", label, chat_id)
            return True
        logger.error(
            "Health check FAILED: %s (chat_id=%s) — bot status is '%s', must be admin",
            label,
            chat_id,
            member.status,
        )
        return False
    except TelegramAPIError:
        logger.exception("Health check FAILED: %s (chat_id=%s) — unreachable", label, chat_id)
        return False


async def run_startup_health_check(bot: Bot) -> None:
    """Verify every mandatory channel before polling starts."""
    bot_user = await bot.me()
    results = []

    for channel in MANDATORY_CHANNELS:
        ok = await _check_bot_is_admin(bot, bot_user.id, channel["chat_id"], f"channel @{channel['username']}")
        results.append(ok)

    if not all(results):
        raise RuntimeError(
            "Startup health check failed — see ERROR lines above for which chat needs the bot added as admin."
        )


async def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )

    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dispatcher = Dispatcher(storage=MemoryStorage())
    dispatcher.message.outer_middleware(BlockedUserMiddleware())
    dispatcher.callback_query.outer_middleware(BlockedUserMiddleware())
    dispatcher.include_router(admin.router)
    dispatcher.include_router(start.router)
    dispatcher.include_router(menu.router)
    dispatcher.include_router(catalog.router)

    logger.info("Running database migrations...")
    await asyncio.to_thread(command.upgrade, Config("alembic.ini"), "head")

    logger.info("Starting PrimeHub health check...")
    await run_startup_health_check(bot)
    logger.info("Health check passed. Starting polling.")

    await bot.delete_webhook(drop_pending_updates=True)
    try:
        await dispatcher.start_polling(bot)
    finally:
        logger.info("Shutting down PrimeHub.")
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
