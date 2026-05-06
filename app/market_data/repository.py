from __future__ import annotations

import sqlite3


def get_instrument_by_symbol(conn: sqlite3.Connection, symbol: str):
    return conn.execute(
        """
        SELECT id, symbol, name, provider, provider_symbol, currency, is_active
        FROM instruments
        WHERE symbol = ?
        """,
        (symbol,),
    ).fetchone()


def insert_import_run_started(conn: sqlite3.Connection, provider: str, symbol: str, started_at: str) -> int:
    cur = conn.execute(
        """
        INSERT INTO import_runs(provider, symbol, started_at, status, rows_fetched, rows_inserted, rows_skipped)
        VALUES(?, ?, ?, 'started', 0, 0, 0)
        """,
        (provider, symbol, started_at),
    )
    return int(cur.lastrowid)


def finalize_import_run(
    conn: sqlite3.Connection,
    run_id: int,
    finished_at: str,
    status: str,
    rows_fetched: int,
    rows_inserted: int,
    rows_skipped: int,
    error_message: str | None = None,
) -> None:
    conn.execute(
        """
        UPDATE import_runs
        SET finished_at = ?,
            status = ?,
            rows_fetched = ?,
            rows_inserted = ?,
            rows_skipped = ?,
            error_message = ?
        WHERE id = ?
        """,
        (finished_at, status, rows_fetched, rows_inserted, rows_skipped, error_message, run_id),
    )


def insert_price_row(
    conn: sqlite3.Connection,
    instrument_id: int,
    price_date: str,
    open_value: float | None,
    high_value: float | None,
    low_value: float | None,
    close_value: float,
    volume_value: float | None,
    source_imported_at: str,
    created_at: str,
) -> int:
    cur = conn.execute(
        """
        INSERT OR IGNORE INTO price_history(
            instrument_id, price_date, open, high, low, close, volume, source_imported_at, created_at
        )
        VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            instrument_id,
            price_date,
            open_value,
            high_value,
            low_value,
            close_value,
            volume_value,
            source_imported_at,
            created_at,
        ),
    )
    return int(cur.rowcount)


def count_price_rows_for_symbol(conn: sqlite3.Connection, symbol: str) -> int:
    row = conn.execute(
        """
        SELECT COUNT(*) AS cnt
        FROM price_history ph
        JOIN instruments i ON i.id = ph.instrument_id
        WHERE i.symbol = ?
        """,
        (symbol,),
    ).fetchone()
    return int(row["cnt"]) if row else 0


def get_last_import_runs(conn: sqlite3.Connection, limit: int = 10):
    return conn.execute(
        """
        SELECT id, provider, symbol, started_at, finished_at, status, rows_fetched, rows_inserted, rows_skipped, error_message
        FROM import_runs
        ORDER BY id DESC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()


def get_price_history_for_symbol(conn: sqlite3.Connection, symbol: str):
    return conn.execute(
        """
        SELECT ph.price_date, ph.open, ph.high, ph.low, ph.close, ph.volume
        FROM price_history ph
        JOIN instruments i ON i.id = ph.instrument_id
        WHERE i.symbol = ?
        ORDER BY ph.price_date ASC
        """,
        (symbol,),
    ).fetchall()
