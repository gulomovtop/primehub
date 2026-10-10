"""Admin panel: statistics, user management, broadcast. Access limited to ADMIN_IDS."""

import asyncio
import logging
from math import ceil

from aiogram import F, Router
from aiogram.exceptions import TelegramAPIError, TelegramForbiddenError, TelegramRetryAfter
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from app import db
from app.config.settings import ADMIN_IDS
from app.utils import safe_edit_text

logger = logging.getLogger(__name__)

PER_PAGE = 10
BROADCAST_DELAY = 0.04  # ~25 messages/second

router = Router(name="admin")
router.message.filter(F.from_user.id.in_(ADMIN_IDS))
router.callback_query.filter(F.from_user.id.in_(ADMIN_IDS))


class AdminStates(StatesGroup):
    waiting_search = State()
    waiting_broadcast = State()


def _kb(*rows: list[tuple[str, str]]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=t, callback_data=d) for t, d in row] for row in rows]
    )


def _fmt(n: int) -> str:
    return f"{n:,}"


MENU_TEXT = "🔐 <b>Admin Panel</b>"
MENU_KB = _kb([("📊 Statistics", "adm:stats")], [("👥 Users", "adm:users")], [("📢 Broadcast", "adm:bcast")])


@router.message(Command("admin"))
async def cmd_admin(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(MENU_TEXT, reply_markup=MENU_KB)


@router.callback_query(F.data == "adm:menu")
async def show_menu(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await safe_edit_text(callback.message, MENU_TEXT, MENU_KB)
    await callback.answer()


@router.callback_query(F.data == "adm:stats")
async def show_stats(callback: CallbackQuery) -> None:
    text = (
        "📊 <b>Statistics</b>\n\n"
        f"👥 Total Users: {_fmt(await db.count_users())}\n"
        f"📅 This Month: {_fmt(await db.count_users_this_month())}"
    )
    await safe_edit_text(callback.message, text, _kb([("⬅️ Back", "adm:menu")]))
    await callback.answer()


@router.callback_query(F.data == "adm:users")
async def show_users_menu(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    text = f"👥 <b>Users</b>\n\nTotal: {_fmt(await db.count_users())}"
    kb = _kb(
        [("🔎 Search", "adm:search")],
        [("📋 All Users", "adm:list:a:0")],
        [("🚫 Blocked Users", "adm:list:b:0")],
        [("⬅️ Back", "adm:menu")],
    )
    await safe_edit_text(callback.message, text, kb)
    await callback.answer()


# --- search -----------------------------------------------------------------


@router.callback_query(F.data == "adm:search")
async def ask_search(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(AdminStates.waiting_search)
    await safe_edit_text(
        callback.message,
        "🔎 <b>Search</b>\n\nSend a Telegram ID or @username.",
        _kb([("⬅️ Back", "adm:users")]),
    )
    await callback.answer()


@router.message(AdminStates.waiting_search, F.text)
async def process_search(message: Message, state: FSMContext) -> None:
    user = await db.search_user(message.text)
    if user is None:
        await message.answer("User not found. Try again.", reply_markup=_kb([("⬅️ Back", "adm:users")]))
        return
    await state.clear()
    text, kb = _user_details(user, "s", 0)
    await message.answer(text, reply_markup=kb)


# --- lists and details ---------------------------------------------------------


def _label(user: db.User) -> str:
    return f"@{user.username}" if user.username else f"User ID: {user.telegram_id}"


@router.callback_query(F.data.startswith("adm:list:"))
async def show_list(callback: CallbackQuery) -> None:
    _, _, kind, page_s = callback.data.split(":")
    blocked = kind == "b"
    total = await db.count_users(blocked_only=blocked)
    pages = max(1, ceil(total / PER_PAGE))
    page = min(max(int(page_s), 0), pages - 1)
    users = await db.list_users(blocked, page, PER_PAGE)

    title = "🚫 <b>Blocked Users</b>" if blocked else "👥 <b>All Users</b>"
    lines = [title, ""]
    rows = []
    for i, user in enumerate(users, start=page * PER_PAGE + 1):
        name = _label(user)
        lines.append(f"{i}. {name}\n   ID: {user.telegram_id}")
        rows.append([(f"{i}. {name}", f"adm:user:{user.telegram_id}:{kind}:{page}")])
    if not users:
        lines.append("No users.")
    rows.append([("◀️", f"adm:list:{kind}:{max(page - 1, 0)}"), (f"{page + 1}/{pages}", "adm:noop"), ("▶️", f"adm:list:{kind}:{min(page + 1, pages - 1)}")])
    rows.append([("⬅️ Back", "adm:users")])
    await safe_edit_text(callback.message, "\n".join(lines), _kb(*rows))
    await callback.answer()


@router.callback_query(F.data == "adm:noop")
async def noop(callback: CallbackQuery) -> None:
    await callback.answer()


def _user_details(user: db.User, kind: str, page: int) -> tuple[str, InlineKeyboardMarkup]:
    lines = ["👤 <b>User</b>", "", f"Telegram ID: {user.telegram_id}"]
    if user.username:
        lines.append(f"Username: @{user.username}")
    lines.append(f"Registered: {user.created_at:%d %b %Y}")
    if user.is_blocked:
        action = ("✅ Unblock User", f"adm:unblock:{user.telegram_id}:{kind}:{page}")
    else:
        action = ("🚫 Block User", f"adm:block:{user.telegram_id}:{kind}:{page}")
    back = f"adm:list:{kind}:{page}" if kind in ("a", "b") else "adm:users"
    return "\n".join(lines), _kb([action], [("⬅️ Back", back)])


@router.callback_query(F.data.startswith("adm:user:"))
async def show_user(callback: CallbackQuery) -> None:
    _, _, tg_id, kind, page = callback.data.split(":")
    user = await db.get_user(int(tg_id))
    if user is None:
        await callback.answer("User not found.", show_alert=True)
        return
    text, kb = _user_details(user, kind, int(page))
    await safe_edit_text(callback.message, text, kb)
    await callback.answer()


@router.callback_query(F.data.regexp(r"^adm:(block|unblock):"))
async def toggle_block(callback: CallbackQuery) -> None:
    _, action, tg_id, kind, page = callback.data.split(":")
    await db.set_blocked(int(tg_id), action == "block")
    user = await db.get_user(int(tg_id))
    text, kb = _user_details(user, kind, int(page))
    await safe_edit_text(callback.message, text, kb)
    await callback.answer()


# --- broadcast --------------------------------------------------------------------


@router.callback_query(F.data == "adm:bcast")
async def ask_broadcast(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(AdminStates.waiting_broadcast)
    await safe_edit_text(
        callback.message,
        "📢 <b>Broadcast</b>\n\nSend the message you want to broadcast.",
        _kb([("⬅️ Back", "adm:menu")]),
    )
    await callback.answer()


@router.message(AdminStates.waiting_broadcast)
async def preview_broadcast(message: Message, state: FSMContext) -> None:
    await state.update_data(chat_id=message.chat.id, message_id=message.message_id)
    recipients = len(await db.recipient_ids())
    await message.answer("📢 <b>Broadcast Preview</b>")
    await message.bot.copy_message(message.chat.id, message.chat.id, message.message_id)
    await message.answer(
        f"Recipients: {_fmt(recipients)}",
        reply_markup=_kb([("✅ Send", "adm:send"), ("❌ Cancel", "adm:menu")]),
    )


async def _copy(bot, user_id: int, chat_id: int, message_id: int) -> bool:
    """Copy the message to one user. Returns True on success; never raises."""
    for _ in range(2):
        try:
            await bot.copy_message(user_id, chat_id, message_id)
            return True
        except TelegramRetryAfter as error:
            await asyncio.sleep(error.retry_after)
        except TelegramForbiddenError:
            await db.set_blocked(user_id, True)
            return False
        except TelegramAPIError:
            return False
    return False


@router.callback_query(AdminStates.waiting_broadcast, F.data == "adm:send")
async def send_broadcast(callback: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    await state.clear()
    if "message_id" not in data:
        await callback.answer("Nothing to send.", show_alert=True)
        return

    await safe_edit_text(callback.message, "📢 Sending...", _kb())
    await callback.answer()

    sent = failed = 0
    for user_id in await db.recipient_ids():
        if await _copy(callback.bot, user_id, data["chat_id"], data["message_id"]):
            sent += 1
        else:
            failed += 1
        await asyncio.sleep(BROADCAST_DELAY)

    logger.info("Broadcast complete: sent=%s failed=%s", sent, failed)
    await safe_edit_text(
        callback.message,
        f"📢 <b>Broadcast Complete</b>\n\nSent: {_fmt(sent)}\nFailed: {_fmt(failed)}",
        _kb([("⬅️ Back", "adm:menu")]),
    )
