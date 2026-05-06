#!/usr/bin/env python3
from pathlib import Path
import sqlite3
import sys

PROJECT_ROOT = Path("/home/potrzebuje/Projects/alpha_analyzer")
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.market_data.importer import import_csv_file

DB_PATH = PROJECT_ROOT / "data" / "alpha_analyzer.db"
CSV_PATH = PROJECT_ROOT / "storage" / "import_samples" / "2709_sample.csv"
SYMBOL = "2709.n"

def connect(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn

if __name__ == "__main__":
    conn = connect(DB_PATH)
    try:
        result = import_csv_file(conn, SYMBOL, CSV_PATH)
        print(result)
    finally:
        conn.close()
