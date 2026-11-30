"""Работа с SQLite: заявки на бронь."""
import os
import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path(os.getenv("BOOKING_DB_PATH", "/app/data/bookings.db"))


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                username TEXT,
                full_name TEXT,
                check_in TEXT NOT NULL,
                check_out TEXT NOT NULL,
                nights INTEGER NOT NULL,
                guests INTEGER NOT NULL,
                total INTEGER NOT NULL,
                doc_file_id TEXT,
                status TEXT NOT NULL DEFAULT 'pending',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        conn.commit()


def create_booking(user_id, username, full_name, check_in, check_out,
                   nights, guests, total, doc_file_id) -> int:
    now = datetime.now().isoformat(timespec="seconds")
    with get_conn() as conn:
        cur = conn.execute("""
            INSERT INTO bookings
                (user_id, username, full_name, check_in, check_out,
                 nights, guests, total, doc_file_id, status,
                 created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending', ?, ?)
        """, (user_id, username, full_name, check_in, check_out,
              nights, guests, total, doc_file_id, now, now))
        conn.commit()
        return cur.lastrowid


def get_booking(booking_id: int):
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM bookings WHERE id = ?", (booking_id,)
        ).fetchone()
        return dict(row) if row else None


def get_user_bookings(user_id: int):
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM bookings WHERE user_id = ? ORDER BY id DESC",
            (user_id,),
        ).fetchall()
        return [dict(r) for r in rows]


def set_status(booking_id: int, status: str):
    now = datetime.now().isoformat(timespec="seconds")
    with get_conn() as conn:
        conn.execute(
            "UPDATE bookings SET status = ?, updated_at = ? WHERE id = ?",
            (status, now, booking_id),
        )
        conn.commit()


def delete_booking(booking_id: int):
    with get_conn() as conn:
        conn.execute("DELETE FROM bookings WHERE id = ?", (booking_id,))
        conn.commit()


def get_active_bookings():
    """Активные брони (pending/approved/paid) — для календаря."""
    with get_conn() as conn:
        rows = conn.execute("""
            SELECT * FROM bookings
            WHERE status IN ('pending', 'approved', 'paid')
            ORDER BY check_in
        """).fetchall()
        return [dict(r) for r in rows]


def find_overlapping(check_in: str, check_out: str, exclude_id: int = None):
    """Находит пересекающиеся брони (pending/approved/paid)."""
    with get_conn() as conn:
        rows = conn.execute("""
            SELECT * FROM bookings
            WHERE status IN ('pending', 'approved', 'paid')
        """).fetchall()

    ci_d = datetime.strptime(check_in, "%d.%m.%Y")
    co_d = datetime.strptime(check_out, "%d.%m.%Y")

    result = []
    for r in rows:
        r_ci = datetime.strptime(r["check_in"], "%d.%m.%Y")
        r_co = datetime.strptime(r["check_out"], "%d.%m.%Y")
        # Пересечение: не (r_co <= ci_d или r_ci >= co_d)
        if not (r_co <= ci_d or r_ci >= co_d):
            if exclude_id is None or r["id"] != exclude_id:
                result.append(dict(r))
    return result
