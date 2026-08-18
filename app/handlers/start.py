"""/start, phone verification (once ever), and live mandatory-channel verification."""

import logging
from datetime import datetime, timezone

from aiogram import F, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

from app import storage
from app.config.channels import MANDATORY_CHANNELS
from app.config.settings import ADMIN_LOG_CHANNEL_ID
from app.keyboards import channel_verification_keyboard, contact_request_keyboard, main_menu_keyboard
from app.texts import (
    CHANNEL_STILL_MISSING,
    CHANNEL_VERIFICATION_INTRO,
    CONTACT_REJECTED_COUNTRY,
    CONTACT_REJECTED_FORWARDED,
    MAIN_MENU,
    PHONE_VERIFIED,
    WELCOME,
)
from app.utils import check_subscriptions, normalize_phone, safe_edit_text

logger = logging.getLogger(__name__)

router = Router(name="start")


class VerificationStates(StatesGroup):
    waiting_for_contact = State()
    waiting_for_subscription = State()
    verified = State()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    """Phone verification happens once ever; every /start after that re-checks channels live."""
    await state.clear()

    if not storage.is_verified(message.from_user.id):
        await state.set_state(VerificationStates.waiting_for_contact)
        await message.answer(WELCOME, reply_markup=contact_request_keyboard())
        return

    await _send_post_verification_screen(message, state)


@router.message(VerificationStates.waiting_for_contact, F.contact)
async def process_contact(message: Message, state: FSMContext) -> None:
    """Validate the shared contact belongs to the sender and is a UZ number, then persist it."""
    contact = message.contact
    if contact.user_id != message.from_user.id:
        await message.answer(CONTACT_REJECTED_FORWARDED, reply_markup=contact_request_keyboard())
        return

    phone = normalize_phone(contact.phone_number)
    if phone is None:
        await message.answer(CONTACT_REJECTED_COUNTRY, reply_markup=contact_request_keyboard())
        return

    is_new_user = await storage.add_user(
        message.from_user.id, message.from_user.username, message.from_user.full_name, phone
    )
    logger.info("User verified phone: user_id=%s", message.from_user.id)

    if is_new_user:
        await _log_verified_user(message, phone)

    await message.answer(PHONE_VERIFIED, reply_markup=ReplyKeyboardRemove())
    await _send_post_verification_screen(message, state)


async def _send_post_verification_screen(message: Message, state: FSMContext) -> None:
    """Run the live channel check and show either the join screen or the main menu."""
    missing = await check_subscriptions(message.bot, message.from_user.id)
    if missing:
        await state.set_state(VerificationStates.waiting_for_subscription)
        await message.answer(
            CHANNEL_VERIFICATION_INTRO,
            reply_markup=channel_verification_keyboard(MANDATORY_CHANNELS),
        )
        return

    await state.set_state(VerificationStates.verified)
    await message.answer(MAIN_MENU, reply_markup=main_menu_keyboard())


async def _log_verified_user(message: Message, phone: str) -> None:
    """Send a newly verified user's details to the admin log channel. Never breaks the user's flow."""
    user_id = message.from_user.id
    username = f"@{message.from_user.username}" if message.from_user.username else "—"
    full_name = message.from_user.full_name
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    text = (
        "🆕 New verified user\n\n"
        f"ID: {user_id}\n"
        f"Username: {username}\n"
        f"Name: {full_name}\n"
        f"Phone: +{phone}\n"
        f"Time: {timestamp}"
    )

    try:
        await message.bot.send_message(ADMIN_LOG_CHANNEL_ID, text)
    except TelegramAPIError:
        logger.exception("Failed to log verified user_id=%s to admin channel", user_id)


@router.callback_query(VerificationStates.waiting_for_subscription, F.data == "check_sub")
async def process_check_subscriptions(callback: CallbackQuery, state: FSMContext) -> None:
    """Re-check membership in every mandatory channel, live, on each press."""
    missing = await check_subscriptions(callback.bot, callback.from_user.id)
    if missing:
        names = ", ".join(f"@{channel['username']}" for channel in missing)
        await callback.answer(CHANNEL_STILL_MISSING.format(channels=names), show_alert=True)
        return

    await state.set_state(VerificationStates.verified)
    await safe_edit_text(callback.message, MAIN_MENU, main_menu_keyboard())
    await callback.answer()
