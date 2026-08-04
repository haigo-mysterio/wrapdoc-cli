"""SQLite storage for named width presets."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

DEFAULT_DB = Path.home() / ".wrapdoc" / "presets.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS presets (
    name TEXT PRIMARY KEY,
    width INTEGER NOT NULL CHECK (width > 0),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
)
"""


def connect(db_path=DEFAULT_DB):
    """Open the preset database, creating its directory on first use."""
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.execute(SCHEMA)
    return conn


def save_preset(db_path, name, width):
    """Insert or update a preset, keyed by name."""
    if not name.strip():
        raise ValueError("preset name must not be blank")
    with closing(connect(db_path)) as conn, conn:
        conn.execute(
            "INSERT INTO presets (name, width) VALUES (?, ?) "
            "ON CONFLICT(name) DO UPDATE SET width = excluded.width, "
            "updated_at = datetime('now')",
            (name, int(width)),
        )


def load_preset(db_path, name):
    """Return the stored width for name, or None when it is missing."""
    with closing(connect(db_path)) as conn:
        row = conn.execute(
            "SELECT width FROM presets WHERE name = ?", (name,)
        ).fetchone()
    return None if row is None else int(row[0])


def list_presets(db_path):
    """Return every preset as (name, width), sorted by name."""
    with closing(connect(db_path)) as conn:
        rows = conn.execute("SELECT name, width FROM presets ORDER BY name").fetchall()
    return [(str(name), int(width)) for name, width in rows]
