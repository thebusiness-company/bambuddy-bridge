import os

import aiosqlite

SCHEMA = """
CREATE TABLE IF NOT EXISTS processed_archives (
    archive_id   TEXT PRIMARY KEY,
    processed_at TEXT NOT NULL DEFAULT (datetime('now')),
    status       TEXT NOT NULL DEFAULT 'done',
    details      TEXT
);
CREATE TABLE IF NOT EXISTS idempotency_keys (
    key         TEXT PRIMARY KEY,
    scope       TEXT,
    response    TEXT,
    created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS triage_queue (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    archive_id  TEXT,
    reason      TEXT NOT NULL,
    payload     TEXT,
    status      TEXT NOT NULL DEFAULT 'open',
    created_at  TEXT NOT NULL DEFAULT (datetime('now')),
    resolved_at TEXT
);
"""

TABLES = ("processed_archives", "idempotency_keys", "triage_queue")


async def init_db(db_path: str) -> None:
    parent = os.path.dirname(db_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    async with aiosqlite.connect(db_path) as db:
        await db.executescript(SCHEMA)
        await db.commit()


async def check_db(db_path: str) -> bool:
    try:
        async with aiosqlite.connect(db_path) as db:
            await db.execute("SELECT 1")
        return True
    except Exception:
        return False
