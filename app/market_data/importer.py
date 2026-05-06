from __future__ import annotations

import csv
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from .repository import (
    get_instrument_by_symbol,
    insert_import_run_started,
    finalize_import_run,
    insert_price_row,
)


HEADER_ALIASES = {
    "date": ["Date", "Data"],
    "open": ["Open", "Otwarcie"],
    "high": ["High", "Najwyzszy"],
    "low": ["Low", "Najnizszy"],
    "close": ["Close", "Zamkniecie"],
    "volume": ["Volume", "Wolumen"],
}


def _pick_field(fieldnames, aliases):
    for alias in aliases:
        if alias in fieldnames:
            return alias
    return None


def _to_float(value: str):
    value = (value or "").strip()
    if value == "":
        return None
    return float(value)


def import_csv_file(conn: sqlite3.Connection, symbol: str, csv_path: Path) -> dict:
    instrument = get_instrument_by_symbol(conn, symbol)
    if instrument is None:
        raise RuntimeError(f"Instrument not found: {symbol}")

    started_at = datetime.now(timezone.utc).isoformat()
    run_id = insert_import_run_started(conn, instrument["provider"], symbol, started_at)

    rows_fetched = 0
    rows_inserted = 0
    rows_skipped = 0

    try:
        source_imported_at = datetime.now(timezone.utc).isoformat()
        with csv_path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            fieldnames = reader.fieldnames or []

            date_field = _pick_field(fieldnames, HEADER_ALIASES["date"])
            open_field = _pick_field(fieldnames, HEADER_ALIASES["open"])
            high_field = _pick_field(fieldnames, HEADER_ALIASES["high"])
            low_field = _pick_field(fieldnames, HEADER_ALIASES["low"])
            close_field = _pick_field(fieldnames, HEADER_ALIASES["close"])
            volume_field = _pick_field(fieldnames, HEADER_ALIASES["volume"])

            required_missing = [
                name for name, field in [
                    ("date", date_field),
                    ("open", open_field),
                    ("high", high_field),
                    ("low", low_field),
                    ("close", close_field),
                ] if field is None
            ]
            if required_missing:
                raise RuntimeError(
                    f"CSV missing required logical columns: {required_missing}. Found: {fieldnames}"
                )

            for row in reader:
                rows_fetched += 1
                created_at = datetime.now(timezone.utc).isoformat()
                inserted = insert_price_row(
                    conn=conn,
                    instrument_id=instrument["id"],
                    price_date=row[date_field].strip(),
                    open_value=_to_float(row[open_field]),
                    high_value=_to_float(row[high_field]),
                    low_value=_to_float(row[low_field]),
                    close_value=float(row[close_field]),
                    volume_value=_to_float(row[volume_field]) if volume_field else None,
                    source_imported_at=source_imported_at,
                    created_at=created_at,
                )
                if inserted:
                    rows_inserted += 1
                else:
                    rows_skipped += 1

        finished_at = datetime.now(timezone.utc).isoformat()
        finalize_import_run(
            conn=conn,
            run_id=run_id,
            finished_at=finished_at,
            status="success",
            rows_fetched=rows_fetched,
            rows_inserted=rows_inserted,
            rows_skipped=rows_skipped,
            error_message=None,
        )
        conn.commit()
        return {
            "run_id": run_id,
            "symbol": symbol,
            "rows_fetched": rows_fetched,
            "rows_inserted": rows_inserted,
            "rows_skipped": rows_skipped,
            "status": "success",
        }
    except Exception as exc:
        finished_at = datetime.now(timezone.utc).isoformat()
        finalize_import_run(
            conn=conn,
            run_id=run_id,
            finished_at=finished_at,
            status="failed",
            rows_fetched=rows_fetched,
            rows_inserted=rows_inserted,
            rows_skipped=rows_skipped,
            error_message=str(exc),
        )
        conn.commit()
        raise
