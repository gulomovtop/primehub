"""Subscription list, details, and buy flow for verified users."""

from aiogram import F, Router
from aiogram.types import CallbackQuery

from app.config.services import get_service
from app.handlers.start import VerificationStates
from app.keyboards import service_details_keyboard, subscriptions_list_keyboard
from app.texts import SERVICE_DETAILS, SERVICE_NOT_FOUND, SUBSCRIPTIONS_LIST_TITLE
from app.utils import safe_edit_text

router = Router(name="catalog")


@router.callback_query(VerificationStates.verified, F.data == "menu:services")
async def show_subscriptions(callback: CallbackQuery) -> None:
    """Show the flat list of every subscription."""
    await safe_edit_text(callback.message, SUBSCRIPTIONS_LIST_TITLE, subscriptions_list_keyboard())
    await callback.answer()


@router.callback_query(VerificationStates.verified, F.data.startswith("service:"))
async def show_service_details(callback: CallbackQuery) -> None:
    """Show details for a single subscription."""
    service_id = callback.data.removeprefix("service:")
    service = get_service(service_id)
    if service is None:
        await callback.answer(SERVICE_NOT_FOUND, show_alert=True)
        return

    text = SERVICE_DETAILS.format(
        name=service["name"], price=service["price"], description=service["description"]
    )
    await safe_edit_text(callback.message, text, service_details_keyboard())
    await callback.answer()
