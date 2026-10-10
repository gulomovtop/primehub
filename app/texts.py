"""All user-facing copy for PrimeHub."""

from app.config.settings import BOT_NAME

CHANNEL_VERIFICATION_INTRO = (
    "📢 Iltimos, quyidagi kanallarga a'zo bo'ling, so'ng <b>✅ A'zo bo'ldim</b> tugmasini bosing."
)

CHANNEL_STILL_MISSING = "❗ Siz hali a'zo bo'lmagan kanallar: {channels}"

JOINED_BUTTON = "✅ A'zo bo'ldim"

MAIN_MENU = f"🏠 <b>{BOT_NAME}</b> — Asosiy menyu\n\nQuyidagilardan birini tanlang👇:"

SUBSCRIPTIONS_BUTTON = "🛍 Obunalar"
SUPPORT_BUTTON = "📞 Yordam"
PROOFS_BUTTON = "📢 Isbotlar"
BACK_BUTTON = "⬅ Orqaga"
BUY_BUTTON = "🛒 Sotib olish"

SUBSCRIPTIONS_LIST_TITLE = "🛍 <b>Mavjud obunalar</b>\n\nMa'lumot olish uchun birini tanlang😉:"

SERVICE_NOT_FOUND = "⚠️ Bu obuna topilmadi. Iltimos, ro'yxatdan birini tanlang."

SERVICE_DETAILS = "{name}\n\n💵 Narx: <b>{price}</b>\n\n{description}"
