"""SQLite storage for sensor readings, shared by ingest.py and the dashboard.

The database file lives outside the repository by default, because a
cloud-synced folder (OneDrive, Dropbox) can corrupt a SQLite file that is being
written:

- Windows: %LOCALAPPDATA%\\envnet\\envnet.db
- macOS / Linux: ~/.local/share/envnet/envnet.db

Set the ENVNET_DB environment variable to use another file.
"""

import os
import sqlite3
from pathlib import Path

SCHEMA_PATH = Path(__file__).with_name("schema.sql")


def default_db_path() -> Path:
    if os.environ.get("ENVNET_DB"):
        return Path(os.environ["ENVNET_DB"])
    if os.name == "nt" and os.environ.get("LOCALAPPDATA"):
        base = Path(os.environ["LOCALAPPDATA"])
    else:
        base = Path.home() / ".local" / "share"
    return base / "envnet" / "envnet.db"


def connect(path=None, read_only=False) -> sqlite3.Connection:
    """Open the database, creating it and its tables if needed.

    read_only=True is for the dashboard: it never writes, and fails clearly
    if ingest.py has not created the file yet.
    """
    path = Path(path) if path else default_db_path()
    if read_only:
        if not path.exists():
            raise FileNotFoundError(
                f"No database at {path}. Start coordinator/ingest.py first."
            )
        conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True, check_same_thread=False)
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(path)
        # WAL lets the dashboard read while ingest writes.
        conn.execute("PRAGMA journal_mode = WAL")
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn
