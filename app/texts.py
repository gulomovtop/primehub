"""All user-facing copy for PrimeHub."""

from app.config.settings import BOT_NAME

WELCOME = f"👋 Xush kelibsiz, siz bilan <b>{BOT_NAME}</b>!\n\nDavom etish uchun raqamingizni ulashing."

REQUEST_CONTACT_BUTTON = "📱 Raqamni ulashish"

CONTACT_REJECTED_FORWARDED = (
    "⚠️ Iltimos, quyidagi tugma orqali <b>o'zingizning</b> kontaktingizni ulashing — "
    "forwarded or manually entered contacts are not accepted."
)

CONTACT_REJECTED_COUNTRY = (
    "⚠️ Faqat O'zbekiston telefon raqamlari (+998) qabul qilinadi.\n"
    "Iltimos, quyidagi tugma orqali raqamingizni ulashing."
)

PHONE_VERIFIED = "✅ Telefon raqami tasdiqlandi!"

CHANNEL_VERIFICATION_INTRO = (
    "📢 Iltimos, quyidagi kanallarga a'zo bo'ling, so'ng <b>✅ A'zo bo'ldim</b> tugmasini bosing."
)

CHANNEL_STILL_MISSING = "❗ Siz hali a'zo bo'lmagan kanallar: {channels}"

CHANNEL_VERIFIED = "✅ Ajoyib!. Davom etishingiz mumkin."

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

GENERIC_ERROR = "⚠️ Xatolik yuz berdi. Iltimos, qaytadan urinib ko'ring."
