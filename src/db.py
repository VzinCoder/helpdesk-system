from pathlib import Path
import sqlite3

DB_PATH = Path(__file__).resolve().parent.parent / "banco.db"


def get_connection(db_path: str | Path = DB_PATH) -> sqlite3.Connection:
    """Abre uma conexão SQLite configurada com Row factory e foreign keys ativas."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn
