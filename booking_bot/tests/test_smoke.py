"""Smoke-тесты бота бронирования."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def test_imports():
    """Все модули импортируются без ошибок."""
    from texts_booking import (
        START_TEXT, ASK_DATES, ASK_GUESTS, ASK_DOCUMENT,
        get_admin_decision_kb, get_contract_confirm_kb,
        get_final_menu, get_pay_kb, get_admin_payment_kb,
        get_rejected_kb, get_cancelled_kb,
        get_paid_menu, get_order_info_kb, get_rules_kb,
        get_my_bookings_kb, MY_BOOKINGS_HEADER,
        PHOTO_MAIN,
    )
    from database import init_db
    assert callable(init_db)


def test_assets_exist():
    """Файлы картинок и договор существуют."""
    from texts_booking import PHOTO_MAIN
    assert PHOTO_MAIN.exists(), f"Нет файла: {PHOTO_MAIN}"

    contract = Path(__file__).resolve().parent.parent / "assets" / "contract.pdf"
    assert contract.exists(), f"Нет файла: {contract}"


def test_keyboards_are_valid():
    """Все клавиатуры возвращают InlineKeyboardMarkup с кнопками."""
    from texts_booking import (
        get_admin_decision_kb, get_contract_confirm_kb,
        get_final_menu, get_pay_kb, get_paid_menu,
    )
    assert len(get_admin_decision_kb(1, 2).inline_keyboard) > 0
    assert len(get_contract_confirm_kb().inline_keyboard) > 0
    assert len(get_final_menu(1).inline_keyboard) > 0
    assert len(get_pay_kb(1).inline_keyboard) > 0
    assert len(get_paid_menu(1).inline_keyboard) > 0


def test_order_info_formatting():
    """get_order_info возвращает текст с ключевыми полями."""
    from texts_booking import get_order_info
    booking = {
        "id": 5, "check_in": "01.12.2026", "check_out": "05.12.2026",
        "nights": 4, "guests": 3, "total": 36000, "status": "paid",
    }
    text = get_order_info(booking)
    assert "#5" in text
    assert "01.12.2026" in text
    assert "36000" in text
    assert "оплачено" in text


def test_booking_row_formatting():
    """format_booking_row возвращает строку с эмодзи и ID."""
    from texts_booking import format_booking_row
    b = {
        "id": 1, "check_in": "01.12.2026", "check_out": "03.12.2026",
        "nights": 2, "guests": 2, "full_name": "Иван", "user_id": 123,
        "status": "pending",
    }
    row = format_booking_row(b)
    assert "⏳" in row
    assert "#1" in row
    assert "Иван" in row
