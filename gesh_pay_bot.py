import os
import re
import logging
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from telegram import Update, InputMediaPhoto
from telegram.ext import (
    Application, CommandHandler, MessageHandler, CallbackQueryHandler,
    ConversationHandler, ContextTypes, filters,
)

from texts_booking import (
    START_TEXT, ASK_DATES, INVALID_DATES, PAST_DATES, TOO_SHORT,
    ASK_GUESTS, INVALID_GUESTS, TOO_MANY_GUESTS,
    ASK_DOCUMENT,
    WAIT_FOR_ADMIN, ADMIN_APPROVED_USER, ADMIN_REJECTED_USER,
    CONTRACT_TEXT, CONTRACT_CONFIRMED, BOOKING_DONE,
    FINAL_CAPTION, PAY_INFO, CONTACT_INFO,
    get_admin_decision_kb, get_contract_confirm_kb,
    get_order_info, get_final_menu,
    PHOTO_MAIN,
)

# -------- Логирование --------
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

# -------- Настройки --------
load_dotenv()

TOKEN = os.getenv("BOOKING_BOT_TOKEN")
ADMIN_GROUP_ID = int(os.getenv("BOOKING_ADMIN_GROUP_ID", "0"))
PRICE_PER_NIGHT = 9000
MAX_GUESTS = 10
MIN_NIGHTS = 2

BASE_DIR = Path(__file__).resolve().parent
CONTRACT_PATH = BASE_DIR / "assets" / "contract.pdf"

if not TOKEN:
    raise ValueError("BOOKING_BOT_TOKEN не найден в .env")
if not ADMIN_GROUP_ID:
    raise ValueError("BOOKING_ADMIN_GROUP_ID не найден в .env")

# -------- Состояния --------
ASK_DATES_STATE, ASK_GUESTS_STATE, ASK_DOC_STATE = range(3)


# -------- Хэндлеры --------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(START_TEXT)
    await update.message.reply_text(ASK_DATES)
    return ASK_DATES_STATE


async def receive_dates(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    try:
        parts = text.replace(",", " ").split()
        if len(parts) < 2:
            raise ValueError
        check_in = datetime.strptime(parts[0], "%d.%m.%Y").date()
        check_out = datetime.strptime(parts[1], "%d.%m.%Y").date()
    except ValueError:
        await update.message.reply_text(INVALID_DATES)
        return ASK_DATES_STATE

    today = datetime.now().date()

    if check_in < today:
        await update.message.reply_text(PAST_DATES)
        return ASK_DATES_STATE

    if check_out <= check_in:
        await update.message.reply_text(INVALID_DATES)
        return ASK_DATES_STATE

    nights = (check_out - check_in).days
    if nights < MIN_NIGHTS:
        await update.message.reply_text(TOO_SHORT)
        return ASK_DATES_STATE

    total = nights * PRICE_PER_NIGHT

    context.user_data.update({
        "check_in": check_in.strftime("%d.%m.%Y"),
        "check_out": check_out.strftime("%d.%m.%Y"),
        "nights": nights,
        "total": total,
    })

    await update.message.reply_text(
        f"📅 Даты: {context.user_data['check_in']} — {context.user_data['check_out']}\n"
        f"🌙 Ночей: {nights}\n"
        f"🕒 Заезд: с 15:00\n"
        f"🕛 Выезд: до 12:00\n"
        f"💰 Сумма: {total} ₽\n\n"
        f"{ASK_GUESTS}"
    )
    return ASK_GUESTS_STATE


async def receive_guests(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if not text.isdigit():
        await update.message.reply_text(INVALID_GUESTS)
        return ASK_GUESTS_STATE

    guests = int(text)
    if guests < 1:
        await update.message.reply_text(INVALID_GUESTS)
        return ASK_GUESTS_STATE
    if guests > MAX_GUESTS:
        await update.message.reply_text(TOO_MANY_GUESTS)
        return ASK_GUESTS_STATE

    context.user_data["guests"] = guests
    await update.message.reply_text(f"👥 Гостей: {guests}\n\n{ASK_DOCUMENT}")
    return ASK_DOC_STATE


async def receive_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.photo and not update.message.document:
        await update.message.reply_text("Пожалуйста, отправьте фото или файл документа.")
        return ASK_DOC_STATE

    if update.message.photo:
        file_id = update.message.photo[-1].file_id
    else:
        file_id = update.message.document.file_id

    context.user_data["doc_file_id"] = file_id
    user = update.effective_user

    admin_text = (
        f"🔔 Новая заявка на бронь\n\n"
        f"👤 {user.full_name} (@{user.username or '—'})\n"
        f"🆔 ID: {user.id}\n"
        f"📅 {context.user_data['check_in']} — {context.user_data['check_out']} "
        f"({context.user_data['nights']} ноч.)\n"
        f"🕒 Заезд с 15:00, выезд до 12:00\n"
        f"👥 Гостей: {context.user_data['guests']}\n"
        f"💰 Сумма: {context.user_data['total']} ₽"
    )
    await context.bot.send_photo(
        chat_id=ADMIN_GROUP_ID,
        photo=file_id,
        caption=admin_text,
        reply_markup=get_admin_decision_kb(user.id),
    )

    await update.message.reply_text(WAIT_FOR_ADMIN)
    return ConversationHandler.END


async def admin_decision(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    decision, user_id_str = query.data.split("_")
    user_id = int(user_id_str)

    if decision == "approve":
        try:
            await context.bot.send_message(chat_id=user_id, text=ADMIN_APPROVED_USER)
            with open(CONTRACT_PATH, "rb") as f:
                await context.bot.send_document(
                    chat_id=user_id,
                    document=f,
                    caption=CONTRACT_TEXT,
                    reply_markup=get_contract_confirm_kb(),
                )
            await query.edit_message_caption(
                caption=(query.message.caption or "") + "\n\n✅ Принято",
                reply_markup=None,
            )
        except Exception as e:
            await query.message.reply_text(f"Ошибка: {e}")

    elif decision == "reject":
        try:
            await context.bot.send_message(chat_id=user_id, text=ADMIN_REJECTED_USER)
            await query.edit_message_caption(
                caption=(query.message.caption or "") + "\n\n❌ Отклонено",
                reply_markup=None,
            )
        except Exception as e:
            await query.message.reply_text(f"Ошибка: {e}")


async def contract_confirmed(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    # Убираем кнопку с договора
    try:
        await query.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass

    await context.bot.send_message(chat_id=query.from_user.id, text=CONTRACT_CONFIRMED)

    # Финальное сообщение с фото и меню
    with open(PHOTO_MAIN, "rb") as f:
        await context.bot.send_photo(
            chat_id=query.from_user.id,
            photo=f,
            caption=FINAL_CAPTION,
            reply_markup=get_final_menu(),
        )


async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка кнопок финального меню."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    data = query.data
    user_data = context.user_data or {}

    if data == "order_info":
        text = get_order_info(user_data)
    elif data == "pay_info":
        text = PAY_INFO
    elif data == "contact_info":
        text = CONTACT_INFO
    elif data == "back_to_menu":
        text = FINAL_CAPTION
    else:
        return

    try:
        await query.message.edit_caption(
            caption=text,
            reply_markup=get_final_menu(),
        )
    except Exception:
        # Если сообщение без фото или старое — отправляем новое фото
        with open(PHOTO_MAIN, "rb") as f:
            await query.message.reply_photo(
                photo=f,
                caption=text,
                reply_markup=get_final_menu(),
            )


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    logging.error("Ошибка при обработке обновления:", exc_info=context.error)


# -------- Запуск --------
def main():
    app = Application.builder().token(TOKEN).build()

    app.add_error_handler(error_handler)

    conv = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            ASK_DATES_STATE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_dates),
            ],
            ASK_GUESTS_STATE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_guests),
            ],
            ASK_DOC_STATE: [
                MessageHandler(filters.PHOTO | filters.Document.ALL, receive_document),
            ],
        },
        fallbacks=[],
    )
    app.add_handler(conv)
    app.add_handler(CallbackQueryHandler(admin_decision, pattern="^(approve|reject)_"))
    app.add_handler(CallbackQueryHandler(contract_confirmed, pattern="^contract_ok$"))
    app.add_handler(CallbackQueryHandler(
        on_callback,
        pattern="^(order_info|pay_info|contact_info|back_to_menu)$",
    ))

    print("Бот бронирования запущен...")
    app.run_polling()


if __name__ == "__main__":
    main()
