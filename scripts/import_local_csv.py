#!/usr/bin/env python3
from pathlib import Path
import sqlite3
import sys

PROJECT_ROOT = Path("/home/potrzebuje/Projects/alpha_analyzer")
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.config import Config
from app.market_data.importer import import_csv_file

DB_PATH = PROJECT_ROOT / "data" / "alpha_analyzer.db"

def connect(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn

if __name__ == "__main__":
    symbol = sys.argv[1] if len(sys.argv) > 1 else "2709.n"
    csv_path = Config.LOCAL_CSV_MAP.get(symbol)
    if csv_path is None:
        raise SystemExit(f"No local CSV mapping for symbol: {symbol}")
    if not csv_path.exists():
        raise SystemExit(f"CSV file not found: {csv_path}")

    conn = connect(DB_PATH)
    try:
        result = import_csv_file(conn, symbol, csv_path)
        print(result)
    finally:
        conn.close()
