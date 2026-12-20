"""SQLite persistence for farmer profile, advisory history, soil logs, and support tickets."""

from __future__ import annotations

import os
import sqlite3
from datetime import datetime
from typing import Any

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "krishisahay.db")


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create application tables if they do not already exist."""
    with _connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS farmer_profile (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                farmer_name TEXT NOT NULL DEFAULT 'Farmer Profile',
                district TEXT NOT NULL DEFAULT 'Karnal',
                state TEXT NOT NULL DEFAULT 'Haryana',
                primary_crops TEXT NOT NULL DEFAULT 'Wheat, Mustard, Potato',
                land_acres REAL NOT NULL DEFAULT 3.5,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS query_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query TEXT NOT NULL,
                mode TEXT NOT NULL,
                source TEXT NOT NULL DEFAULT 'text',
                offline_context TEXT NOT NULL,
                ai_answer TEXT,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS soil_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                plot_name TEXT NOT NULL,
                crop TEXT NOT NULL,
                ph REAL NOT NULL,
                organic_carbon REAL NOT NULL,
                nitrogen REAL NOT NULL,
                phosphorus REAL NOT NULL,
                potassium REAL NOT NULL,
                ec REAL NOT NULL DEFAULT 0.4,
                notes TEXT DEFAULT '',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS support_tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                contact TEXT NOT NULL,
                category TEXT NOT NULL,
                message TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Submitted',
                created_at TEXT NOT NULL
            );
            """
        )
        cur = conn.execute("SELECT id FROM farmer_profile WHERE id = 1")
        if cur.fetchone() is None:
            conn.execute(
                """
                INSERT INTO farmer_profile (id, farmer_name, district, state, primary_crops, land_acres, updated_at)
                VALUES (1, 'Farmer Profile', 'Karnal', 'Haryana', 'Wheat, Mustard, Potato', 3.5, ?)
                """,
                (datetime.now().isoformat(timespec="seconds"),),
            )


def get_profile() -> dict[str, Any]:
    init_db()
    with _connect() as conn:
        row = conn.execute("SELECT * FROM farmer_profile WHERE id = 1").fetchone()
        return dict(row) if row else {}


def save_profile(
    farmer_name: str,
    district: str,
    state: str,
    primary_crops: str,
    land_acres: float,
) -> None:
    init_db()
    with _connect() as conn:
        conn.execute(
            """
            UPDATE farmer_profile
            SET farmer_name = ?, district = ?, state = ?, primary_crops = ?, land_acres = ?, updated_at = ?
            WHERE id = 1
            """,
            (
                farmer_name.strip() or "Farmer Profile",
                district.strip() or "Karnal",
                state.strip() or "Haryana",
                primary_crops.strip() or "Wheat, Mustard",
                float(land_acres),
                datetime.now().isoformat(timespec="seconds"),
            ),
        )


def log_query(
    query: str,
    mode: str = "Online (Gemini 2.5 Flash)",
    offline_context: str = "",
    ai_answer: str | None = None,
    source: str = "text",
) -> None:
    init_db()
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO query_history (query, mode, source, offline_context, ai_answer, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                query.strip(),
                mode,
                source,
                offline_context,
                ai_answer or "",
                datetime.now().strftime("%Y-%m-%d %H:%M"),
            ),
        )


def get_recent_queries(limit: int = 12) -> list[dict[str, Any]]:
    init_db()
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM query_history ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        return [dict(r) for r in rows]


def get_query_count() -> int:
    init_db()
    with _connect() as conn:
        row = conn.execute("SELECT COUNT(*) AS cnt FROM query_history").fetchone()
        return int(row["cnt"]) if row else 0


def save_soil_log(
    plot_name: str,
    crop: str,
    ph: float,
    organic_carbon: float,
    nitrogen: float,
    phosphorus: float,
    potassium: float,
    ec: float = 0.4,
    notes: str = "",
) -> None:
    init_db()
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO soil_logs (plot_name, crop, ph, organic_carbon, nitrogen, phosphorus, potassium, ec, notes, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                plot_name.strip() or "Main Plot",
                crop.strip() or "Wheat",
                float(ph),
                float(organic_carbon),
                float(nitrogen),
                float(phosphorus),
                float(potassium),
                float(ec),
                notes.strip(),
                datetime.now().strftime("%Y-%m-%d %H:%M"),
            ),
        )


def get_soil_logs(limit: int = 10) -> list[dict[str, Any]]:
    init_db()
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM soil_logs ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        return [dict(r) for r in rows]


def save_support_ticket(name: str, contact: str, category: str, message: str) -> None:
    init_db()
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO support_tickets (name, contact, category, message, status, created_at)
            VALUES (?, ?, ?, ?, 'Submitted', ?)
            """,
            (
                name.strip(),
                contact.strip(),
                category.strip(),
                message.strip(),
                datetime.now().strftime("%Y-%m-%d %H:%M"),
            ),
        )


def get_support_tickets(limit: int = 10) -> list[dict[str, Any]]:
    init_db()
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM support_tickets ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        return [dict(r) for r in rows]
