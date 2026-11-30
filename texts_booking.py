from telegram import InlineKeyboardMarkup, InlineKeyboardButton
"""Все тексты и клавиатуры бота бронирования."""
import os
from pathlib import Path
from dotenv import load_dotenv

from telegram import InlineKeyboardMarkup, InlineKeyboardButton

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
PHOTO_MAIN = BASE_DIR / "assets" / "house.jpg"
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

START_TEXT = (
    "🏠 Добро пожаловать в бот бронирования домика в Шерегеше!\n\n"
    "Я помогу вам забронировать дом. Пожалуйста, следуйте инструкциям."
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

ASK_DOCUMENT = (
    "📎 Теперь отправьте фото или скан вашего документа (например водительские права), подтверждающие вашу личность.\n"
    "Это нужно для оформления брони."
)

WAIT_FOR_ADMIN = (
    "✅ Ваша заявка отправлена администратору.\n"
    "Пожалуйста, ожидайте решения. Мы свяжемся с вами."
)

ADMIN_APPROVED_USER = "🎉 Ваша заявка принята! Сейчас отправим договор."

ADMIN_REJECTED_USER = "😔 К сожалению, ваша заявка отклонена. Свяжитесь с администратором для уточнения деталей."

CONTRACT_TEXT = (
    "📄 Договор аренды.\n"
    "Пожалуйста, ознакомьтесь с условиями и нажмите кнопку ниже, чтобы подтвердить."
)

CONTRACT_CONFIRMED = "✅ Договор подтверждён."

BOOKING_DONE = (
    "🎉 Бронирование завершено!\n"
    "Ждём вас в Шерегеше. Если появятся вопросы — напишите в основной бот."
)

FINAL_CAPTION = (
    "🎉 Бронирование подтверждено!\n\n"
    "Ваша заявка принята. Ниже — детали вашего заказа."
)

# Текст для кнопки «📋 Моя заявка»
def get_order_info(user_data: dict) -> str:
    return (
        "📋 Детали вашего заказа:\n\n"
        f"📅 Даты: {user_data.get('check_in', '—')} — {user_data.get('check_out', '—')}\n"
        f"🌙 Ночей: {user_data.get('nights', '—')}\n"
        f"🕒 Заезд: с 15:00\n"
        f"🛥 Выезд: до 12:00\n"
        f"👥 Гостей: {user_data.get('guests', '—')}\n"
        f"💰 Сумма: {user_data.get('total', '—')} ₽\n"
        "✅ Статус: подтверждено\n\n"
        "Ждём вас в Шерегеше! 🏔"
    )

# Текст для кнопки «💰 Оплатить»
PAY_INFO = (
    "💳 Оплата брони:\n\n"
    "Реквизиты для перевода:\n"
    "• Карта: 0000 0000 0000 0000\n"
    "• Получатель: Иванов И.И.\n\n"
    "После оплаты пришлите скриншот администратору "
    "или напишите в основной бот.\n\n"
    "⚠️ Бронь закрепляется после поступления оплаты."
)

# Текст для кнопки «📞 Связаться с нами»
CONTACT_INFO = (
    "📞 Связаться с нами:\n\n"
    "• Телефон/WhatsApp: +7 (XXX) XXX-XX-XX\n"
    "• Telegram: @username\n\n"
    "⏰ Отвечаем ежедневно с 9:00 до 21:00."
)


def get_final_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("📋 Моя заявка", callback_data="order_info"),
        ],
        [
            InlineKeyboardButton("💰 Оплатить", callback_data="pay_info"),
            InlineKeyboardButton("📞 Связаться с нами", callback_data="contact_info"),
        ],
        [
            InlineKeyboardButton("🏠 В главное меню", callback_data="back_to_menu"),
        ],
    ])


def get_admin_decision_kb(user_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ Принять", callback_data=f"approve_{user_id}"),
            InlineKeyboardButton("❌ Отклонить", callback_data=f"reject_{user_id}"),
        ]
    ])


def get_contract_confirm_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("✅ Ознакомлен и согласен", callback_data="contract_ok")],
    ])
