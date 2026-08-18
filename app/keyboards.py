"""All keyboard construction for PrimeHub.

Callback data scheme:
    menu:main            -> show main menu
    menu:services         -> show subscription list
    service:<service_id>  -> show subscription details
    check_sub              -> re-check mandatory channel membership
"""

from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)

from app.config.services import SERVICES
from app.config.settings import PROOFS_CHANNEL, SHOP_ADMIN_USERNAME, SUPPORT_USERNAME
from app.texts import (
    BACK_BUTTON,
    BUY_BUTTON,
    JOINED_BUTTON,
    PROOFS_BUTTON,
    REQUEST_CONTACT_BUTTON,
    SUBSCRIPTIONS_BUTTON,
    SUPPORT_BUTTON,
)


def contact_request_keyboard() -> ReplyKeyboardMarkup:
    """Reply keyboard with a single request-contact button."""
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=REQUEST_CONTACT_BUTTON, request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def channel_verification_keyboard(channels: list[dict]) -> InlineKeyboardMarkup:
    """One join-link button per mandatory channel, plus a single check button."""
    rows = [
        [InlineKeyboardButton(text=f"📢 {channel['title']}", url=f"https://t.me/{channel['username']}")]
        for channel in channels
    ]
    rows.append([InlineKeyboardButton(text=JOINED_BUTTON, callback_data="check_sub")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def main_menu_keyboard() -> InlineKeyboardMarkup:
    """Main menu: subscriptions, support, proofs."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=SUBSCRIPTIONS_BUTTON, callback_data="menu:services")],
            [InlineKeyboardButton(text=SUPPORT_BUTTON, url=f"https://t.me/{SUPPORT_USERNAME}")],
            [InlineKeyboardButton(text=PROOFS_BUTTON, url=f"https://t.me/{PROOFS_CHANNEL}")],
        ]
    )


def subscriptions_list_keyboard() -> InlineKeyboardMarkup:
    """Flat list of every service, plus a back button."""
    rows = [
        [InlineKeyboardButton(text=f"{service['name']} — {service['price']}", callback_data=f"service:{service['id']}")]
        for service in SERVICES
    ]
    rows.append([InlineKeyboardButton(text=BACK_BUTTON, callback_data="menu:main")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def service_details_keyboard() -> InlineKeyboardMarkup:
    """Buy (url) and back-to-list buttons for a subscription's detail view."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=BUY_BUTTON, url=f"https://t.me/{SHOP_ADMIN_USERNAME}")],
            [InlineKeyboardButton(text=BACK_BUTTON, callback_data="menu:services")],
        ]
    )
