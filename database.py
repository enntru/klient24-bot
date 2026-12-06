"""Хранилище заявок — SQLite. Файл leads.db создастся сам при первом запуске."""
import sqlite3
from contextlib import closing

from config import BASE_DIR

DB_PATH = BASE_DIR / "leads.db"


def _connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # результаты вида row["name"], а не row[0]
    return conn


def init_db():
    """Создаёт таблицу заявок, если её ещё нет."""
    with closing(_connect()) as conn, conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS leads (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id    INTEGER NOT NULL,
                username   TEXT    DEFAULT '',
                name       TEXT    NOT NULL,
                phone      TEXT    NOT NULL,
                category   TEXT    NOT NULL,
                comment    TEXT    DEFAULT '',
                status     TEXT    DEFAULT 'new',
                created_at TEXT    DEFAULT (datetime('now', 'localtime'))
            )
            """
        )


def add_lead(user_id: int, username: str, name: str, phone: str, category: str, comment: str) -> int:
    """Сохраняет заявку и возвращает её номер (id)."""
    with closing(_connect()) as conn, conn:
        cur = conn.execute(
            """
            INSERT INTO leads (user_id, username, name, phone, category, comment)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (user_id, username, name, phone, category, comment),
        )
        return cur.lastrowid


def _count(sql: str, args: tuple = ()) -> int:
    with closing(_connect()) as conn:
        row = conn.execute(sql, args).fetchone()
        return row[0] if row else 0


def total_count() -> int:
    return _count("SELECT COUNT(*) FROM leads")


def today_count() -> int:
    return _count("SELECT COUNT(*) FROM leads WHERE date(created_at) = date('now', 'localtime')")


def week_count() -> int:
    return _count(
        "SELECT COUNT(*) FROM leads WHERE created_at >= datetime('now', 'localtime', '-7 days')"
    )


def category_stats():
    """Сколько заявок по каждой теме за последние 30 дней. Возвращает [(тема, количество)]."""
    with closing(_connect()) as conn:
        rows = conn.execute(
            """
            SELECT category, COUNT(*) AS n
            FROM leads
            WHERE created_at >= datetime('now', 'localtime', '-30 days')
            GROUP BY category
            ORDER BY n DESC
            """
        ).fetchall()
        return [(r["category"], r["n"]) for r in rows]


def recent_leads(limit: int = 5):
    """Последние заявки для админ-панели."""
    with closing(_connect()) as conn:
        rows = conn.execute(
            """
            SELECT id, name, phone, status, created_at
            FROM leads
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]


def get_lead(lead_id: int):
    """Одна заявка по номеру."""
    with closing(_connect()) as conn:
        row = conn.execute("SELECT * FROM leads WHERE id = ?", (lead_id,)).fetchone()
        return dict(row) if row else None


def set_status(lead_id: int, status: str):
    with closing(_connect()) as conn, conn:
        conn.execute("UPDATE leads SET status = ? WHERE id = ?", (status, lead_id))
