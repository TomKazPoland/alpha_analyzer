from __future__ import annotations

import sqlite3
from typing import Optional


def get_instrument_by_symbol(conn: sqlite3.Connection, symbol: str):
    return conn.execute(
        """
        SELECT id, symbol, name, provider, provider_symbol, currency, is_active, created_at, updated_at
        FROM instruments
        WHERE symbol = ?
        """,
        (symbol,),
    ).fetchone()


def list_active_instruments(conn: sqlite3.Connection):
    return conn.execute(
        """
        SELECT id, symbol, name, provider, provider_symbol, currency, is_active, created_at, updated_at
        FROM instruments
        WHERE is_active = 1
        ORDER BY name ASC
        """
    ).fetchall()
