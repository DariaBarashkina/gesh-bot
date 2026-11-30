"""Тесты работы с БД. Используют временный файл."""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import database


def setup_module(module):
    """Подменяем путь БД на временный файл."""
    module._orig_db = database.DB_PATH
    tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
    database.DB_PATH = Path(tmp.name)
    database.init_db()


def teardown_module(module):
    """Возвращаем путь и удаляем файл."""
    Path(database.DB_PATH).unlink(missing_ok=True)
    database.DB_PATH = module._orig_db


def test_create_and_get_booking():
    booking_id = database.create_booking(
        user_id=1, username="ivan", full_name="Иван",
        check_in="01.12.2026", check_out="05.12.2026",
        nights=4, guests=2, total=36000, doc_file_id="abc",
    )
    assert booking_id > 0

    b = database.get_booking(booking_id)
    assert b is not None
    assert b["user_id"] == 1
    assert b["status"] == "pending"
    assert b["total"] == 36000


def test_set_status():
    booking_id = database.create_booking(
        user_id=2, username=None, full_name="Пётр",
        check_in="10.12.2026", check_out="12.12.2026",
        nights=2, guests=1, total=18000, doc_file_id=None,
    )
    database.set_status(booking_id, "approved")
    b = database.get_booking(booking_id)
    assert b["status"] == "approved"


def test_find_overlapping():
    database.create_booking(
        user_id=3, username=None, full_name="A",
        check_in="01.01.2027", check_out="05.01.2027",
        nights=4, guests=2, total=36000, doc_file_id=None,
    )
    overlaps = database.find_overlapping("03.01.2027", "06.01.2027")
    assert len(overlaps) > 0

    overlaps = database.find_overlapping("10.01.2027", "12.01.2027")
    assert len(overlaps) == 0


def test_get_user_bookings():
    database.create_booking(
        user_id=99, username=None, full_name="Тест",
        check_in="01.02.2027", check_out="03.02.2027",
        nights=2, guests=1, total=18000, doc_file_id=None,
    )
    bookings = database.get_user_bookings(99)
    assert len(bookings) >= 1
