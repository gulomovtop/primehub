"""Main menu callback handling."""

from aiogram import F, Router
from aiogram.types import CallbackQuery

from app.keyboards import main_menu_keyboard
from app.texts import MAIN_MENU
from app.utils import safe_edit_text

router = Router(name="menu")


@router.callback_query(F.data == "menu:main")
async def show_main_menu(callback: CallbackQuery) -> None:
    """Return to the main menu."""
    await safe_edit_text(callback.message, MAIN_MENU, main_menu_keyboard())
    await callback.answer()
