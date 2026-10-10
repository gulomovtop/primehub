"""/start: mandatory-channel verification, user registration, main menu."""

from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.types import CallbackQuery, Message

from app import db
from app.config.channels import MANDATORY_CHANNELS
from app.keyboards import channel_verification_keyboard, main_menu_keyboard
from app.texts import CHANNEL_STILL_MISSING, CHANNEL_VERIFICATION_INTRO, MAIN_MENU
from app.utils import check_subscriptions, safe_edit_text

router = Router(name="start")


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    """Check channels live; register the user and show the menu once they pass."""
    if await check_subscriptions(message.bot, message.from_user.id):
        await message.answer(CHANNEL_VERIFICATION_INTRO, reply_markup=channel_verification_keyboard(MANDATORY_CHANNELS))
        return

    await db.register_user(message.from_user.id, message.from_user.username)
    await message.answer(MAIN_MENU, reply_markup=main_menu_keyboard())


@router.callback_query(F.data == "check_sub")
async def process_check_subscriptions(callback: CallbackQuery) -> None:
    """Re-check membership on each press."""
    missing = await check_subscriptions(callback.bot, callback.from_user.id)
    if missing:
        names = ", ".join(f"@{channel['username']}" for channel in missing)
        await callback.answer(CHANNEL_STILL_MISSING.format(channels=names), show_alert=True)
        return

    await db.register_user(callback.from_user.id, callback.from_user.username)
    await safe_edit_text(callback.message, MAIN_MENU, main_menu_keyboard())
    await callback.answer()
