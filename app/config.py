from pathlib import Path


class Config:
    PROJECT_ROOT = Path("/home/potrzebuje/Projects/alpha_analyzer")
    DATA_DIR = PROJECT_ROOT / "data"
    LOGS_DIR = PROJECT_ROOT / "logs"
    STORAGE_DIR = PROJECT_ROOT / "storage"
    TMP_DIR = PROJECT_ROOT / "tmp"
    ARCHIVE_DIR = PROJECT_ROOT / "archive"
    DB_PATH = DATA_DIR / "alpha_analyzer.db"
    APP_TITLE = "Alpha Analyzer"
    DEFAULT_PROVIDER = "stooq"
    DEFAULT_SYMBOL = "2709.n"
    LOCAL_CSV_DIR = Path("/home/potrzebuje/ftphost")
    LOCAL_CSV_MAP = {
        "2709.n": LOCAL_CSV_DIR / "2709_n_d.csv",
    }
    SECRET_KEY = "alpha-analyzer-dev-key-change-later"
    ADMIN_UPDATE_TOKEN_FILE = DATA_DIR / "admin_update_token.txt"
