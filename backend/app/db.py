"""Saved meetings, kept in a small SQLite file."""

import json
import sqlite3
from contextlib import closing
from pathlib import Path

DATA_DIR = Path("data")
JSON_FIELDS = ("result", "segments", "chat")


def run(sql: str, values: tuple = ()) -> list[dict]:
    DATA_DIR.mkdir(exist_ok=True)
    with closing(sqlite3.connect(DATA_DIR / "meetings.db", timeout=30)) as db, db:
        db.row_factory = sqlite3.Row
        db.execute(
            "CREATE TABLE IF NOT EXISTS meetings (id TEXT PRIMARY KEY, "
            "created TEXT DEFAULT CURRENT_TIMESTAMP, title TEXT, source TEXT, language TEXT, "
            "status TEXT DEFAULT 'queued', step TEXT DEFAULT 'Waiting', progress INTEGER DEFAULT 0, "
            "error TEXT, result TEXT, segments TEXT, chat TEXT, media TEXT)"
        )
        rows = [dict(row) for row in db.execute(sql, values)]
    for row in rows:
        for field in JSON_FIELDS:
            if row.get(field):
                row[field] = json.loads(row[field])
    return rows


def create(meeting_id: str, **fields) -> None:
    fields = {"id": meeting_id, **fields}
    marks = ", ".join("?" for _ in fields)
    run(f"INSERT INTO meetings ({', '.join(fields)}) VALUES ({marks})", tuple(fields.values()))


def update(meeting_id: str, **fields) -> None:
    for name in JSON_FIELDS:
        if name in fields:
            fields[name] = json.dumps(fields[name])
    columns = ", ".join(f"{name} = ?" for name in fields)  # names come from our code only
    run(f"UPDATE meetings SET {columns} WHERE id = ?", (*fields.values(), meeting_id))


def get(meeting_id: str) -> dict | None:
    rows = run("SELECT * FROM meetings WHERE id = ?", (meeting_id,))
    return rows[0] if rows else None
