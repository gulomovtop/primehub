"""Static catalog of subscriptions offered by PrimeHub."""

SERVICES = [
    {
        "id": "gemini_pro",
        "name": "🤖 Gemini Pro",
        "price": "39000 uzs",
        "description": (
            "✨ Google AI Pro - 18 oylik\n\n"
            "• Gemini Advanced\n"
            "• 2 TB Google One\n"
            "• NotebookLM, Gmail, Google Slides, Google Docs va boshqa Google ilovalar uchun koproq imkoniyatlar\n"
            "• Mobil va desktop ilovalarda ishlash\n"
            "• 18 oylik obunani o'z shaxsiy hisobingizga birgina link orqali ulashingiz mumkin!"
        ),
    },
    {
        "id": "capcut",
        "name": "🎥Capcut Pro",
        "price": "39.000 uzs",
        "description": (
            " 🪄Barcha Pro effektlar va filtrlar\n\n"
            "• Pro AI funskiyalar&4K HD video sifatini oshirish\n"
            "• Hechqanday watermarksiz yuklash\n"
            "• Turli xil Pro shablonlar\n"
            "• Mobil va desktop ilovalarda ishlash"
        ),
    },
    {
        "id": "netflix",
        "name": "🎬 Netflix Premium",
        "price": "39.000 uzs",
        "description": (
            "📺 4K Ultra HD sifat\n\n"
            "• Oilangiz va siz uchun\n"
            "• To'liq kino va seriallaringiz bir kutubxonada\n"
            "• Hech qanday reklamalarsiz\n"
            "• Mobil va desktop ilovalarda ishlash\n"
            "• Obuna amal qilish muddati: 25-30 kun"
        ),
    },
    {
        "id": "duolingo_premium",
        "name": "▶️ Duolingo Premium",
        "price": "39.000 uzs",
        "description": (
            "🚫 Reklamalarsiz erkin darslar\n\n"
            "• Premium darslar\n"
            "• Koproq imkoniyatlar\n"
            "• Email va username orqali premium obunaga taklif\n"
            "• Koproq malumotlar uchun adminga murojaat qilishingiz mumkin"
        ),
    },
    {
        "id": "telegram_premium",
        "name": "⚡Telegram premium",
        "price": "40.000 uzs",
        "description": (
            "⭐ Telegram Premium\n\n"
            "• 🚀 Tezroq yuklash • 📁 4 GB fayl • 🎨 Premium emoji va stikerlar • 🛡️ Reklamasiz Telegram\n"
            "• 🌟Ko'proq stories qo'yish imoniyati\n"
            "• Premium imkoniyatlardan to‘liq foydalaning — qulay, tez va reklamasiz Telegram! 🔥"
        ),
    },
    {
        "id": "telegram_stars",
        "name": "🌟Telegram stars",
        "price": "200 so'm / 1 dona",
        "description": (
            "Telegramda gift va to'lovlar uchun🪄\n\n"
            "• 🛑Eng kamida 50 ta xarid qila olasiz\n"
            "• 50⭐ - 10.000 uzs\n"
            "• 100⭐ - 20.000 uzs va shunday ko'rinishda ketadi...\n"
            "• Shuningdek postga ham stars bosib beriladi☄"
        ),
    },
        {
        "id": "canva_pro",
        "name": "🎨 Canva Pro",
        "price": "39.000 uzs",
        "description": (
            "🖌 Professional design imkoniyatlari\n\n"
            "• Premium shablonlar\n"
            "• Koproq bulut xotira\n"
            "• Mobil va desktop ilovalarda ishlash\n"
            "• 100 tagacha dostlaringiz chaqirish imoniyati"
        ),
    },
]


def get_service(service_id: str) -> dict | None:
    """Return the service dict matching service_id, or None if not found."""
    for service in SERVICES:
        if service["id"] == service_id:
            return service
    return None
