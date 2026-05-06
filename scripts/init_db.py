#!/usr/bin/env python3
from pathlib import Path
import sys

PROJECT_ROOT = Path("/home/potrzebuje/Projects/alpha_analyzer")
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.db import init_db

DB_PATH = PROJECT_ROOT / "data" / "alpha_analyzer.db"

if __name__ == "__main__":
    init_db(DB_PATH)
    print(f"DB initialized: {DB_PATH}")
