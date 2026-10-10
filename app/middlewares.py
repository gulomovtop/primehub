"""Blocks banned users from every handler in one place."""

from aiogram import BaseMiddleware
from aiogram.types import CallbackQuery

from app import db
from app.config.settings import ADMIN_IDS


class BlockedUserMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        user = event.from_user
        if user and user.id not in ADMIN_IDS and await db.is_blocked(user.id):
            if isinstance(event, CallbackQuery):
                await event.answer("🚫", show_alert=True)
            return None
        return await handler(event, data)
