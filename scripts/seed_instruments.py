#!/usr/bin/env python3
from pathlib import Path
from datetime import datetime, timezone
import sqlite3
import sys

PROJECT_ROOT = Path("/home/potrzebuje/Projects/alpha_analyzer")
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

DB_PATH = PROJECT_ROOT / "data" / "alpha_analyzer.db"

SEED_ROWS = [
    {
        "symbol": "2709.n",
        "name": "Goldman Sachs SFIO Globalny Spółek Dywidendowych",
        "provider": "stooq",
        "provider_symbol": "2709.n",
        "currency": "PLN",
        "is_active": 1,
    }
]

def connect(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn

def main() -> None:
    now_ts = datetime.now(timezone.utc).isoformat()
    conn = connect(DB_PATH)
    try:
        for row in SEED_ROWS:
            conn.execute(
                """
                INSERT INTO instruments(symbol, name, provider, provider_symbol, currency, is_active, created_at, updated_at)
                VALUES(?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(symbol) DO UPDATE SET
                    name=excluded.name,
                    provider=excluded.provider,
                    provider_symbol=excluded.provider_symbol,
                    currency=excluded.currency,
                    is_active=excluded.is_active,
                    updated_at=excluded.updated_at
                """,
                (
                    row["symbol"],
                    row["name"],
                    row["provider"],
                    row["provider_symbol"],
                    row["currency"],
                    row["is_active"],
                    now_ts,
                    now_ts,
                ),
            )
        conn.commit()
        rows = conn.execute(
            "SELECT id, symbol, name, provider, provider_symbol, currency, is_active FROM instruments ORDER BY id"
        ).fetchall()
        for r in rows:
            print(dict(r))
    finally:
        conn.close()

if __name__ == "__main__":
    main()
