"""Small pure/async helpers shared across handlers."""

import asyncio
import logging

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError, TelegramBadRequest
from aiogram.types import InlineKeyboardMarkup, Message

from app.config.channels import MANDATORY_CHANNELS

logger = logging.getLogger(__name__)

_VALID_MEMBER_STATUSES = {"member", "administrator", "creator"}


async def _is_missing(bot: Bot, channel: dict, user_id: int) -> bool:
    try:
        member = await bot.get_chat_member(channel["chat_id"], user_id)
        return member.status not in _VALID_MEMBER_STATUSES
    except TelegramAPIError:
        logger.exception("Failed to check membership for user_id=%s in channel_id=%s", user_id, channel["chat_id"])
        return True


async def check_subscriptions(bot: Bot, user_id: int) -> list[dict]:
    """Return the mandatory channels the given user has NOT joined (checked concurrently)."""
    results = await asyncio.gather(*(_is_missing(bot, c, user_id) for c in MANDATORY_CHANNELS))
    return [c for c, missing in zip(MANDATORY_CHANNELS, results) if missing]


async def safe_edit_text(message: Message, text: str, reply_markup: InlineKeyboardMarkup) -> None:
    """Edit a message's text/markup, ignoring the harmless 'not modified' case."""
    try:
        await message.edit_text(text, reply_markup=reply_markup)
    except TelegramBadRequest as error:
        if "message is not modified" not in str(error):
            raise
