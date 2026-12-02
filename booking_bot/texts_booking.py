"""Все тексты и клавиатуры бота бронирования."""
from pathlib import Path
from datetime import datetime, timedelta
from dotenv import load_dotenv

from telegram import InlineKeyboardMarkup, InlineKeyboardButton

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
PHOTO_MAIN = BASE_DIR / "assets" / "house.jpg"

# -------- Стартовые тексты --------
START_TEXT = (
    "🏠 Добро пожаловать в бот бронирования домика в Шерегеше!\n\n"
    "Я помогу вам забронировать дом. Пожалуйста, следуйте инструкциям.\n\n"
    "📋 Посмотреть свои заявки можно командой /my — "
    "там же можно открыть заявку и посмотреть детали."
)

ASK_DATES = (
    "📅 Введите даты заезда и выезда в формате:\n"
    "`ДД.ММ.ГГГГ ДД.ММ.ГГГГ`\n\n"
    "Например: `01.02.2026 05.02.2026`"
)

INVALID_DATES = (
    "❌ Не удалось распознать даты или дата выезда раньше заезда.\n"
    "Попробуйте снова в формате `01.02.2026 05.02.2026`."
)

PAST_DATES = (
    "❌ Нельзя забронировать даты в прошлом.\n"
    "Введите будущие даты в формате `01.02.2026 05.02.2026`."
)

TOO_SHORT = (
    "❌ Минимальный срок бронирования — 2 ночи.\n"
    "Введите даты ещё раз в формате `01.02.2026 05.02.2026`."
)

ASK_GUESTS = "👥 Сколько гостей заедет? (от 1 до 10)"
INVALID_GUESTS = "❌ Введите число гостей цифрами (например, 4)."
TOO_MANY_GUESTS = "❌ Максимум 10 гостей. Введите меньшее число."

ASK_DOCUMENT = (
    "📎 Теперь отправьте фото или скан вашего документа "
    "(например, водительские права), подтверждающие вашу личность.\n"
    "Это нужно для оформления брони."
)

WAIT_FOR_ADMIN = (
    "✅ Ваша заявка отправлена администратору.\n"
    "Пожалуйста, ожидайте решения. Мы свяжемся с вами."
)

# -------- Сообщения пользователю --------
ADMIN_APPROVED_USER = "🎉 Ваша заявка принята! Сейчас отправим договор."

CONTRACT_TEXT = (
    "📄 Договор аренды.\n"
    "Пожалуйста, ознакомьтесь с условиями и нажмите кнопку ниже, "
    "чтобы подтвердить."
)

CONTRACT_CONFIRMED = (
    "✅ Договор подтверждён!\n\n"
    "💰 Для закрепления брони необходимо внести оплату.\n"
    "Нажмите «💰 Оплатить» ниже, чтобы увидеть реквизиты и подтвердить платёж."
)

RULES_TEXT = (
    "📜 Правила проживания:\n\n"
    "• Заезд с 15:00, выезд до 12:00\n"
    "• Вместимость: до 10 гостей\n"
    "• Можно с детьми\n"
    "• Можно с питомцем: +5 000 ₽ за бронь\n"
    "• Курить в доме нельзя\n"
    "• Вечеринки разрешены, шуметь на участке — до 23:00\n"
    "• Бесконтактное заселение\n"
    "• Залог: 10 000 ₽ (возвращается при выезде)\n"
    "• Отчётные документы: нет\n\n"
    "Если что-то непонятно — напишите администратору."
)


def get_final_caption(booking_id: int) -> str:
    return (
        f"📋 Ваша заявка #{booking_id}\n\n"
        "📌 Статус: ожидает оплаты\n\n"
        "Нажмите «💰 Оплатить», чтобы получить реквизиты.\n"
        "После оплаты нажмите «✅ Я оплатил» — администратор подтвердит платёж."
    )


NO_BLOCK_WARNING = (
    "⚠️ Важно: не блокируйте бота!\n\n"
    "Если вы заблокируете бота, мы не сможем отправлять вам "
    "уведомления о статусе брони, напоминания о заезде и ответы администратора.\n\n"
    "Если бот вам мешает — просто не пишите ему, но не блокируйте."
)

REJECT_REASON_PROMPT = (
    "✏️ Напишите причину отклонения заявки #{booking_id} "
    "одним сообщением — она уйдёт пользователю."
)

REJECTED_WITH_REASON = (
    "😔 Ваша заявка #{booking_id} отклонена.\n\n"
    "Причина: {reason}\n\n"
    "Вы можете связаться с администратором или начать новую заявку."
)

CANCELLED_BY_ADMIN = (
    "🚫 Ваша заявка #{booking_id} отменена администратором.\n\n"
    "Вы можете связаться с администратором или начать новую заявку."
)

# -------- Оплата --------
PAY_INFO = (
    "💳 Оплата брони:\n\n"
    "Реквизиты для перевода:\n"
    "• Карта: 0000 0000 0000 0000\n"
    "• Получатель: Иванов И.И.\n\n"
    "После оплаты нажмите кнопку ниже.\n\n"
    "⚠️ Бронь закрепляется после подтверждения оплаты администратором."
)

PAYMENT_SENT = (
    "⏳ Ожидаем подтверждения оплаты администратором.\n"
    "Мы сообщим, как только оплата будет подтверждена."
)

PAYMENT_CONFIRMED_USER = (
    "✅ Оплата подтверждена! Ваша бронь закреплена.\n"
    "Ждём вас в Шерегеше 🏔"
)

PAYMENT_DECLINED_USER = (
    "❌ Оплата не подтверждена. Пожалуйста, свяжитесь с администратором "
    "или проверьте реквизиты."
)

# -------- Контакты --------
CONTACT_INFO = (
    "📞 Связаться с нами:\n\n"
    "• Телефон/WhatsApp: +7 (XXX) XXX-XX-XX\n"
    "• Telegram: @username\n\n"
    "⏰ Отвечаем ежедневно с 9:00 до 21:00."
)

CONTACT_PROMPT = (
    "📝 Напишите ваш вопрос администратору одним сообщением — "
    "мы перешлём его в чат администраторов и ответим здесь."
)

CONTACT_SENT = (
    "✅ Ваше сообщение отправлено администратору.\n"
    "Ожидайте ответа — он придёт в этот чат."
)

ADMIN_REPLY_HEADER = "📬 Ответ администратора:\n\n"

# -------- Календарь админа --------
CALENDAR_HEADER = "📅 Занятые даты (активные брони):\n\n"

STATUS_EMOJI = {
    "pending": "⏳",
    "approved": "✅",
    "rejected": "❌",
    "cancelled": "🚫",
    "paid": "💰",
    "waiting_payment_confirmation": "🕓",
    "completed": "🏁",
}

STATUS_TEXT = {
    "pending": "ожидает подтверждения",
    "approved": "подтверждено",
    "rejected": "отклонено",
    "cancelled": "отменено",
    "paid": "оплачено",
    "waiting_payment_confirmation": "ожидает подтверждения оплаты",
    "completed": "завершено",
}


def format_booking_row(b: dict) -> str:
    emoji = STATUS_EMOJI.get(b["status"], "❓")
    return (
        f"{emoji} #{b['id']} | {b['check_in']} — {b['check_out']} "
        f"({b['nights']} н., {b['guests']} гост.) | {b['full_name']} | "
        f"ID: {b['user_id']}"
    )


def format_busy_dates(overlaps: list, requested_in: str, requested_out: str) -> str:
    req_in = datetime.strptime(requested_in, "%d.%m.%Y").date()
    req_out = datetime.strptime(requested_out, "%d.%m.%Y").date()

    busy = set()
    for b in overlaps:
        b_in = datetime.strptime(b["check_in"], "%d.%m.%Y").date()
        b_out = datetime.strptime(b["check_out"], "%d.%m.%Y").date()
        d = b_in
        while d < b_out:
            if req_in <= d < req_out:
                busy.add(d)
            d += timedelta(days=1)

    if not busy:
        return ""
    return ", ".join(d.strftime("%d.%m.%Y") for d in sorted(busy))


def get_order_info(booking: dict) -> str:
    status_text = STATUS_TEXT.get(booking.get("status"), booking.get("status", "—"))
    return (
        "📋 Детали вашего заказа:\n\n"
        f"🆔 Заявка: #{booking.get('id', '—')}\n"
        f"📅 Даты: {booking.get('check_in', '—')} — {booking.get('check_out', '—')}\n"
        f"🌙 Ночей: {booking.get('nights', '—')}\n"
        f"🕒 Заезд: с 15:00\n"
        f"🛥 Выезд: до 12:00\n"
        f"👥 Гостей: {booking.get('guests', '—')}\n"
        f"💰 Сумма: {booking.get('total', '—')} ₽\n"
        f"📌 Статус: {status_text}\n\n"
        "Ждём вас в Шерегеше! 🏔"
    )


# ====================================================================
# КЛАВИАТУРЫ
# ====================================================================
def get_admin_decision_kb(booking_id: int, user_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ Принять", callback_data=f"approve_{booking_id}_{user_id}"),
            InlineKeyboardButton("❌ Отклонить", callback_data=f"reject_{booking_id}_{user_id}"),
        ],
        [
            InlineKeyboardButton("🚫 Отменить бронь", callback_data=f"admin_cancel_{booking_id}"),
        ],
    ])


def get_contract_confirm_kb(booking_id: int = 0) -> InlineKeyboardMarkup:
    """Кнопка «Ознакомлен» с booking_id, чтобы точно знать, к какой заявке."""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(
            "✅ Ознакомлен и согласен",
            callback_data=f"contract_ok_{booking_id}",
        )],
    ])


def get_final_menu(booking_id: int) -> InlineKeyboardMarkup:
    """Меню до оплаты. Только «Оплатить» и «Связаться»."""
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("💰 Оплатить", callback_data=f"pay_info_{booking_id}"),
            InlineKeyboardButton(
                "📞 Связаться с администратором",
                callback_data=f"contact_start_{booking_id}",
            ),
        ],
    ])


def get_pay_kb(booking_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("✅ Я оплатил", callback_data=f"paid_{booking_id}")],
        [InlineKeyboardButton("⬅️ Назад", callback_data=f"back_to_menu_{booking_id}")],
    ])


def get_admin_payment_kb(booking_id: int, user_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "✅ Подтвердить оплату",
                callback_data=f"confirm_payment_{booking_id}_{user_id}",
            ),
            InlineKeyboardButton(
                "❌ Не пришло",
                callback_data=f"decline_payment_{booking_id}_{user_id}",
            ),
        ],
    ])


def get_contact_restart_kb(booking_id: int = 0) -> InlineKeyboardMarkup:
    """
    Под ответом админа.
    Если есть активная заявка — только «⬅️ Назад к заявке».
    Если заявки нет — «🔄 Начать сначала».
    """
    if booking_id:
        return InlineKeyboardMarkup([
            [InlineKeyboardButton(
                "⬅️ Назад к заявке",
                callback_data=f"back_to_pay_{booking_id}",
            )],
        ])
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔄 Начать сначала", callback_data="restart")],
    ])


def get_rejected_kb(booking_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(
            "📞 Связаться с администратором",
            callback_data=f"contact_start_{booking_id}",
        )],
        [InlineKeyboardButton("🔄 Начать сначала", callback_data="restart")],
    ])


def get_cancelled_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(
            "📞 Связаться с администратором",
            callback_data="contact_start",
        )],
        [InlineKeyboardButton("🔄 Начать сначала", callback_data="restart")],
    ])


def get_paid_menu(booking_id: int) -> InlineKeyboardMarkup:
    """Меню после оплаты. Без «Оплатить» и без «В главное меню»."""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📋 Моя заявка", callback_data=f"order_info_{booking_id}")],
        [
            InlineKeyboardButton("📜 Правила проживания", callback_data=f"rules_{booking_id}"),
            InlineKeyboardButton(
                "📞 Связаться с администратором",
                callback_data=f"contact_start_{booking_id}",
            ),
        ],
    ])


def get_order_info_kb(booking_id: int, status: str = "approved") -> InlineKeyboardMarkup:
    """Карточка заявки. «Назад» ведёт туда, откуда пришли."""
    if status == "paid":
        back_data = f"paid_menu_{booking_id}"
    else:
        back_data = f"back_to_menu_{booking_id}"

    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📜 Правила проживания", callback_data=f"rules_{booking_id}")],
        [InlineKeyboardButton(
            "📞 Связаться с администратором",
            callback_data=f"contact_start_{booking_id}",
        )],
        [InlineKeyboardButton("⬅️ Назад", callback_data=back_data)],
    ])


def get_rules_kb(booking_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("⬅️ Назад к заявке", callback_data=f"order_info_{booking_id}")],
    ])


def get_my_bookings_kb(bookings: list) -> InlineKeyboardMarkup:
    """Inline-кнопки: одна заявка = одна кнопка."""
    buttons = []
    for b in bookings:
        emoji = STATUS_EMOJI.get(b["status"], "❓")
        label = (
            f"{emoji} #{b['id']} | {b['check_in']} — {b['check_out']} "
            f"({b['guests']} гост.)"
        )
        buttons.append([
            InlineKeyboardButton(
                label,
                callback_data=f"order_info_{b['id']}",
            ),
        ])
    return InlineKeyboardMarkup(buttons)


MY_BOOKINGS_HEADER = "📋 Ваши заявки — нажмите на заявку, чтобы открыть её:\n"
