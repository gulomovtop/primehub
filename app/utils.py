"""Small pure/async helpers shared across handlers."""

import logging

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError, TelegramBadRequest
from aiogram.types import InlineKeyboardMarkup, Message

from app.config.channels import MANDATORY_CHANNELS

logger = logging.getLogger(__name__)

_VALID_MEMBER_STATUSES = {"member", "administrator", "creator"}


def normalize_phone(raw: str) -> str | None:
    """Normalize a raw phone string and return it only if it is a valid UZ number."""
    cleaned = raw.strip()
    for char in (" ", "-", "(", ")"):
        cleaned = cleaned.replace(char, "")
    if cleaned.startswith("+"):
        cleaned = cleaned[1:]

    if len(cleaned) == 12 and cleaned.startswith("998") and cleaned.isdigit():
        return cleaned
    return None


async def check_subscriptions(bot: Bot, user_id: int) -> list[dict]:
    """Return the mandatory channels the given user has NOT joined."""
    missing: list[dict] = []
    for channel in MANDATORY_CHANNELS:
        try:
            member = await bot.get_chat_member(channel["chat_id"], user_id)
            if member.status not in _VALID_MEMBER_STATUSES:
                missing.append(channel)
        except TelegramAPIError:
            logger.exception(
                "Failed to check membership for user_id=%s in channel_id=%s",
                user_id,
                channel["chat_id"],
            )
            missing.append(channel)
    return missing


async def safe_edit_text(message: Message, text: str, reply_markup: InlineKeyboardMarkup) -> None:
    """Edit a message's text/markup, ignoring the harmless 'not modified' case."""
    try:
        await message.edit_text(text, reply_markup=reply_markup)
    except TelegramBadRequest as error:
        if "message is not modified" not in str(error):
            raise
