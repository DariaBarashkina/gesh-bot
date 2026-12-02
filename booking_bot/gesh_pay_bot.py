"""Бот бронирования домика в Шерегеше."""
import re
import os
import logging
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import (
    Application, CommandHandler, MessageHandler, CallbackQueryHandler,
    ConversationHandler, ContextTypes, filters,
)

from database import (
    init_db, create_booking, set_status, get_booking,
    get_active_bookings, get_user_bookings, find_overlapping,
)
from texts_booking import (
    START_TEXT, ASK_DATES, INVALID_DATES, PAST_DATES, TOO_SHORT,
    ASK_GUESTS, INVALID_GUESTS, TOO_MANY_GUESTS, ASK_DOCUMENT,
    WAIT_FOR_ADMIN, ADMIN_APPROVED_USER,
    CONTRACT_TEXT, CONTRACT_CONFIRMED, get_final_caption,
    PAY_INFO, CONTACT_INFO, NO_BLOCK_WARNING,
    REJECT_REASON_PROMPT, REJECTED_WITH_REASON, CANCELLED_BY_ADMIN,
    PAYMENT_SENT, PAYMENT_CONFIRMED_USER, PAYMENT_DECLINED_USER,
    CALENDAR_HEADER, format_booking_row, format_busy_dates,
    get_admin_decision_kb, get_contract_confirm_kb,
    get_order_info, get_final_menu, get_pay_kb, get_admin_payment_kb,
    get_rejected_kb, get_cancelled_kb,
    get_contact_restart_kb, get_paid_menu, get_order_info_kb,
    get_rules_kb, RULES_TEXT,
    CONTACT_PROMPT, CONTACT_SENT, ADMIN_REPLY_HEADER,
    PHOTO_MAIN,
    MY_BOOKINGS_HEADER, get_my_bookings_kb,
)

# -------- Логирование и настройки --------
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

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

init_db()

# -------- Состояния --------
ASK_DATES_STATE, ASK_GUESTS_STATE, ASK_DOC_STATE, ASK_CONTACT_STATE = range(4)


# ====================================================================
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ====================================================================
async def safe_answer(query, text=None, alert=False):
    try:
        await query.answer(text, show_alert=alert)
    except Exception:
        pass


async def edit_or_send_photo(query, text, kb):
    """Пытается edit_caption, при неудаче — отправляет новое фото с подписью."""
    try:
        await query.message.edit_caption(caption=text, reply_markup=kb)
    except Exception:
        with open(PHOTO_MAIN, "rb") as f:
            await query.message.reply_photo(photo=f, caption=text, reply_markup=kb)


def booking_is_finished(booking: dict) -> bool:
    return booking["status"] in ("completed", "cancelled", "rejected")


def menu_for_status(booking: dict) -> tuple[str, InlineKeyboardMarkup]:
    booking_id = booking["id"]
    status = booking["status"]

    if status == "paid":
        return PAYMENT_CONFIRMED_USER, get_paid_menu(booking_id)

    if status == "waiting_payment_confirmation":
        return PAYMENT_SENT, get_pay_kb(booking_id)

    return get_final_caption(booking_id), get_final_menu(booking_id)


# ====================================================================
# ДИАЛОГ БРОНИРОВАНИЯ
# ====================================================================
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

    overlaps = find_overlapping(
        check_in.strftime("%d.%m.%Y"),
        check_out.strftime("%d.%m.%Y"),
    )
    if overlaps:
        busy = format_busy_dates(
            overlaps,
            check_in.strftime("%d.%m.%Y"),
            check_out.strftime("%d.%m.%Y"),
        )
        lines = [f"  • #{b['id']}: {b['check_in']} — {b['check_out']} ({b['nights']} н.)"
                 for b in overlaps]
        msg = "❌ На выбранные даты уже есть бронь.\n\n"
        if busy:
            msg += f"📅 Занятые дни: {busy}\n\n"
        msg += (
            "Активные брони:\n" + "\n".join(lines) + "\n\n"
            "Введите другие даты в формате `01.02.2026 05.02.2026`."
        )
        await update.message.reply_text(msg)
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

    # Проверка, что состояние не потеряно
    required = ("check_in", "check_out", "nights", "guests", "total")
    if not all(k in context.user_data for k in required):
        await update.message.reply_text(
            "⚠️ Сессия устарела. Пожалуйста, начните заново командой /start."
        )
        return ConversationHandler.END

    if update.message.photo:
        file_id = update.message.photo[-1].file_id
    else:
        file_id = update.message.document.file_id

    context.user_data["doc_file_id"] = file_id
    user = update.effective_user

    booking_id = create_booking(
        user_id=user.id,
        username=user.username,
        full_name=user.full_name,
        check_in=context.user_data["check_in"],
        check_out=context.user_data["check_out"],
        nights=context.user_data["nights"],
        guests=context.user_data["guests"],
        total=context.user_data["total"],
        doc_file_id=file_id,
    )
    context.user_data["booking_id"] = booking_id

    admin_text = (
        f"🔔 Заявка #{booking_id}\n\n"
        f"👤 {user.full_name} (@{user.username or '—'})\n"
        f"🆔 ID: {user.id}\n"
        f"📅 {context.user_data['check_in']} — {context.user_data['check_out']} "
        f"({context.user_data['nights']} ноч.)\n"
        f"🕒 Заезд с 15:00, выезд до 12:00\n"
        f"👥 Гостей: {context.user_data['guests']}\n"
        f"💰 Сумма: {context.user_data['total']} ₽"
    )
    try:
        await context.bot.send_photo(
            chat_id=ADMIN_GROUP_ID,
            photo=file_id,
            caption=admin_text,
            reply_markup=get_admin_decision_kb(booking_id, user.id),
        )
    except Exception as e:
        logging.exception("Не удалось отправить заявку админу: %s", e)
        await update.message.reply_text(
            "⚠️ Не удалось отправить заявку администратору. "
            "Попробуйте позже или свяжитесь с нами напрямую."
        )
        return ConversationHandler.END

    await update.message.reply_text(WAIT_FOR_ADMIN)
    return ConversationHandler.END


# ====================================================================
# СВЯЗЬ С АДМИНОМ
# ====================================================================
async def contact_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)

    booking_id = context.user_data.get("booking_id")
    if not booking_id and query.data.startswith("contact_start_"):
        parts = query.data.split("_")
        if len(parts) >= 3 and parts[2].isdigit():
            booking_id = int(parts[2])

    context.user_data["contact_booking_id"] = booking_id
    await query.message.reply_text(CONTACT_PROMPT)
    return ASK_CONTACT_STATE


async def receive_contact_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    question = update.message.text
    username = f"@{user.username}" if user.username else "(без username)"

    booking_id = context.user_data.get("contact_booking_id")
    booking_line = f"📋 Заявка #{booking_id}\n" if booking_id else ""

    await context.bot.send_message(
        chat_id=ADMIN_GROUP_ID,
        text=(
            f"📩 Сообщение от {user.full_name} {username}\n"
            f"🆔 ID: {user.id}\n"
            f"{booking_line}\n{question}"
        ),
    )

    await update.message.reply_text(CONTACT_SENT)
    return ConversationHandler.END


async def admin_contact_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.id != ADMIN_GROUP_ID:
        return
    if not update.message.reply_to_message:
        return

    quoted = update.message.reply_to_message.text or ""

    match_id = re.search(r"ID:\s*(\d+)", quoted)
    if not match_id:
        return
    target_user_id = int(match_id.group(1))

    match_booking = re.search(r"Заявка\s*#(\d+)", quoted)
    booking_id = int(match_booking.group(1)) if match_booking else 0

    if booking_id:
        b = get_booking(booking_id)
        if b and booking_is_finished(b):
            booking_id = 0

    try:
        await context.bot.send_message(
            chat_id=target_user_id,
            text=ADMIN_REPLY_HEADER + update.message.text,
            reply_markup=get_contact_restart_kb(booking_id),
        )
        await update.message.reply_text("✅ Ответ отправлен пользователю.")
    except Exception as e:
        await update.message.reply_text(f"❌ Не удалось отправить: {e}")


# ====================================================================
# РЕШЕНИЕ АДМИНА (approve / reject / cancel)
# ====================================================================
async def admin_decision(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    data = query.data

    # --- Отмена ---
    if data.startswith("admin_cancel_"):
        booking_id = int(data.split("_")[2])
        booking = get_booking(booking_id)
        if not booking:
            await query.answer("Бронь не найдена", show_alert=True)
            return
        if booking_is_finished(booking):
            await query.answer("Уже отменена/завершена", show_alert=True)
            return

        set_status(booking_id, "cancelled")
        await query.edit_message_caption(
            caption=(query.message.caption or "") + "\n\n🚫 Отменено админом",
            reply_markup=None,
        )
        try:
            await context.bot.send_message(
                chat_id=booking["user_id"],
                text=CANCELLED_BY_ADMIN.format(booking_id=booking_id),
                reply_markup=get_cancelled_kb(),
            )
        except Exception:
            pass
        return

    # --- approve / reject ---
    parts = data.split("_")
    decision, booking_id, user_id = parts[0], int(parts[1]), int(parts[2])

    if decision == "approve":
        set_status(booking_id, "approved")
        try:
            await context.bot.send_message(chat_id=user_id, text=ADMIN_APPROVED_USER)
            with open(CONTRACT_PATH, "rb") as f:
                await context.bot.send_document(
                    chat_id=user_id,
                    document=f,
                    caption=CONTRACT_TEXT,
                    reply_markup=get_contract_confirm_kb(booking_id),   # 👈 booking_id
                )
            await query.edit_message_caption(
                caption=(query.message.caption or "") + "\n\n✅ Принято",
                reply_markup=None,
            )
        except Exception as e:
            await query.message.reply_text(f"Ошибка: {e}")
        return

    if decision == "reject":
        context.user_data["reject_booking_id"] = booking_id
        context.user_data["reject_user_id"] = user_id
        try:
            await query.edit_message_caption(
                caption=(query.message.caption or "") + "\n\n✏️ Ожидание причины…",
                reply_markup=None,
            )
        except Exception:
            pass
        await context.bot.send_message(
            chat_id=ADMIN_GROUP_ID,
            text=REJECT_REASON_PROMPT.format(booking_id=booking_id),
        )
        return


async def receive_reject_reason(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.id != ADMIN_GROUP_ID:
        return

    booking_id = context.user_data.get("reject_booking_id")
    user_id = context.user_data.get("reject_user_id")
    if not booking_id or not user_id:
        return

    if update.message.reply_to_message:
        return

    reason = update.message.text
    set_status(booking_id, "rejected")

    try:
        await context.bot.send_message(
            chat_id=user_id,
            text=REJECTED_WITH_REASON.format(booking_id=booking_id, reason=reason),
            reply_markup=get_rejected_kb(booking_id),
        )
    except Exception as e:
        await update.message.reply_text(f"Ошибка отправки: {e}")

    await update.message.reply_text(f"✅ Причина отправлена пользователю {user_id}.")
    context.user_data.pop("reject_booking_id", None)
    context.user_data.pop("reject_user_id", None)


# ====================================================================
# ПОДТВЕРЖДЕНИЕ ДОГОВОРА
# ====================================================================
async def contract_confirmed(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)

    data = query.data
    booking_id = None
    if data.startswith("contract_ok_"):
        parts = data.split("_")
        if len(parts) >= 3 and parts[2].isdigit():
            booking_id = int(parts[2])

    # Fallback: если booking_id нет — ищем approved
    if not booking_id:
        bookings = get_user_bookings(query.from_user.id)
        active = next((b for b in bookings if b["status"] == "approved"), None)
        booking_id = active["id"] if active else None

    try:
        await query.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass

    # Кнопка «💰 Оплатить» прикрепляется сразу к тексту — без отдельного фото
    await context.bot.send_message(
        chat_id=query.from_user.id,
        text=CONTRACT_CONFIRMED,
        reply_markup=get_final_menu(booking_id) if booking_id else None,
    )

    await context.bot.send_message(chat_id=query.from_user.id, text=NO_BLOCK_WARNING)


# ====================================================================
# CALLBACK: оплата, меню, правила, restart
# ====================================================================
async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    data = query.data

    # --- Перезапуск (fallback, если ConversationHandler не поймал) ---
    if data == "restart":
        context.user_data.clear()
        try:
            await query.message.edit_reply_markup(reply_markup=None)
        except Exception:
            pass
        await query.message.reply_text(START_TEXT)
        await query.message.reply_text(ASK_DATES)
        return

    # --- «Я оплатил» ---
    if data.startswith("paid_") and not data.startswith("paid_menu_"):
        booking_id = int(data.split("_")[1])
        booking = get_booking(booking_id)
        if not booking:
            await query.answer("Заявка не найдена", show_alert=True)
            return

        set_status(booking_id, "waiting_payment_confirmation")
        await context.bot.send_message(
            chat_id=ADMIN_GROUP_ID,
            text=(
                f"💰 Пользователь утверждает, что оплатил заявку #{booking_id}\n"
                f"👤 {booking['full_name']} (@{booking['username'] or '—'})\n"
                f"🆔 ID: {booking['user_id']}\n"
                f"💰 Сумма: {booking['total']} ₽"
            ),
            reply_markup=get_admin_payment_kb(booking_id, booking["user_id"]),
        )
        try:
            await query.message.edit_caption(caption=PAYMENT_SENT, reply_markup=None)
        except Exception:
            pass
        return

    # --- Админ подтвердил оплату → paid_menu ---
    if data.startswith("confirm_payment_"):
        parts = data.split("_")
        booking_id, user_id = int(parts[2]), int(parts[3])
        set_status(booking_id, "paid")
        await context.bot.send_message(
            chat_id=user_id,
            text=PAYMENT_CONFIRMED_USER,
            reply_markup=get_paid_menu(booking_id),
        )
        try:
            await query.message.edit_text(
                text=(query.message.text or "") + "\n\n✅ Оплата подтверждена",
                reply_markup=None,
            )
        except Exception:
            pass
        return

    # --- Админ отклонил оплату ---
    if data.startswith("decline_payment_"):
        parts = data.split("_")
        booking_id, user_id = int(parts[2]), int(parts[3])
        await context.bot.send_message(chat_id=user_id, text=PAYMENT_DECLINED_USER)
        try:
            await query.message.edit_text(
                text=(query.message.text or "") + "\n\n❌ Оплата не подтверждена",
                reply_markup=None,
            )
        except Exception:
            pass
        return

    # --- Меню оплаченной заявки ---
    if data.startswith("paid_menu_"):
        booking_id = int(data.split("_")[2])
        await edit_or_send_photo(query, PAYMENT_CONFIRMED_USER, get_paid_menu(booking_id))
        return

    # --- Карточка заявки ---
    if data.startswith("order_info_"):
        booking_id = int(data.split("_")[2])
        booking = get_booking(booking_id)
        if not booking:
            await query.answer("Заявка не найдена", show_alert=True)
            return

        if booking_is_finished(booking):
            kb = InlineKeyboardMarkup([
                [InlineKeyboardButton("🔄 Начать сначала", callback_data="restart")],
            ])
            await edit_or_send_photo(query, get_order_info(booking), kb)
            return

        await edit_or_send_photo(
            query,
            get_order_info(booking),
            get_order_info_kb(booking_id, booking["status"]),
        )
        return

    # --- Правила ---
    if data.startswith("rules_"):
        booking_id = int(data.split("_")[1])
        await edit_or_send_photo(query, RULES_TEXT, get_rules_kb(booking_id))
        return

    # --- Оплата ---
    if data.startswith("pay_info_"):
        booking_id = int(data.split("_")[2])
        await edit_or_send_photo(query, PAY_INFO, get_pay_kb(booking_id))
        return

    # --- Назад в главное меню (до оплаты) ---
    if data.startswith("back_to_menu_"):
        booking_id = int(data.split("_")[3])
        await edit_or_send_photo(
            query,
            get_final_caption(booking_id),
            get_final_menu(booking_id),
        )
        return

    # --- Назад к заявке из ответа админа ---
    if data.startswith("back_to_pay_"):
        booking_id = int(data.split("_")[3])
        booking = get_booking(booking_id)
        if not booking:
            await query.answer("Заявка не найдена", show_alert=True)
            return
        if booking_is_finished(booking):
            await query.answer(
                "Эта заявка уже завершена. Начните новую через /start.",
                show_alert=True,
            )
            return

        text, kb = menu_for_status(booking)
        await edit_or_send_photo(query, text, kb)
        return


# ====================================================================
# КОМАНДЫ АДМИНА
# ====================================================================
def is_admin(update: Update) -> bool:
    return update.effective_chat.id == ADMIN_GROUP_ID


async def calendar_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        return

    bookings = get_active_bookings()
    if not bookings:
        await update.message.reply_text("Активных броней нет.")
        return

    lines = [CALENDAR_HEADER]
    for b in bookings:
        lines.append(format_booking_row(b))
        lines.append("")

    text = "\n".join(lines)
    for chunk in [text[i:i+4000] for i in range(0, len(text), 4000)]:
        await update.message.reply_text(chunk)


async def bookings_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        return
    await calendar_command(update, context)


async def cancel_booking_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        return

    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text("Формат: /cancel_booking <booking_id>")
        return

    booking_id = int(context.args[0])
    booking = get_booking(booking_id)
    if not booking:
        await update.message.reply_text(f"Бронь #{booking_id} не найдена.")
        return
    if booking_is_finished(booking):
        await update.message.reply_text(f"Бронь #{booking_id} уже отменена.")
        return

    set_status(booking_id, "cancelled")
    await update.message.reply_text(f"🚫 Бронь #{booking_id} отменена.")
    try:
        await context.bot.send_message(
            chat_id=booking["user_id"],
            text=CANCELLED_BY_ADMIN.format(booking_id=booking_id),
            reply_markup=get_cancelled_kb(),
        )
    except Exception:
        pass


# ====================================================================
# КОМАНДА ПОЛЬЗОВАТЕЛЯ
# ====================================================================
async def my_bookings_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    bookings = get_user_bookings(update.effective_user.id)
    if not bookings:
        await update.message.reply_text("У вас пока нет заявок.")
        return

    await update.message.reply_text(
        MY_BOOKINGS_HEADER,
        reply_markup=get_my_bookings_kb(bookings),
    )


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    logging.error("Ошибка при обработке обновления:", exc_info=context.error)


# ====================================================================
# ЗАПУСК
# ====================================================================
def main():
    app = Application.builder().token(TOKEN).build()
    app.add_error_handler(error_handler)

    conv = ConversationHandler(
        entry_points=[
            CommandHandler("start", start),
            CallbackQueryHandler(contact_start, pattern="^contact_start(_\\d+)?$"),
            # restart убран — обрабатывается в on_callback
        ],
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
            ASK_CONTACT_STATE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_contact_question),
            ],
        },
        fallbacks=[],
    )
    app.add_handler(conv)

    # Админ-группа: причина отклонения (не Reply)
    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND & filters.Chat(ADMIN_GROUP_ID),
            receive_reject_reason,
        ),
        group=1,
    )

    # Админ-группа: Reply на сообщение с ID
    app.add_handler(
        MessageHandler(
            filters.REPLY & filters.TEXT & filters.Chat(ADMIN_GROUP_ID),
            admin_contact_reply,
        ),
        group=2,
    )

    # Решение админа
    app.add_handler(CallbackQueryHandler(
        admin_decision, pattern="^(approve|reject|admin_cancel)_"
    ))

    # Договор (с booking_id и без)
    app.add_handler(CallbackQueryHandler(
        contract_confirmed, pattern="^contract_ok(_\\d+)?$"   # 👈
    ))

    # Всё остальное (включая restart)
    app.add_handler(CallbackQueryHandler(
        on_callback,
        pattern=(
            "^(order_info_\\d+|paid_menu_\\d+|rules_\\d+"
            "|pay_info_\\d+|contact_info|back_to_menu_\\d+"
            "|back_to_pay_\\d+"
            "|paid_\\d+|confirm_payment_\\d+_\\d+|decline_payment_\\d+_\\d+"
            "|restart)$"   # 👈
        ),
    ))

    # Команды
    app.add_handler(CommandHandler("calendar", calendar_command))
    app.add_handler(CommandHandler("bookings", bookings_command))
    app.add_handler(CommandHandler("cancel_booking", cancel_booking_command))
    app.add_handler(CommandHandler("my", my_bookings_command))

    print("Бот бронирования запущен...")
    app.run_polling()


if __name__ == "__main__":
    main()
