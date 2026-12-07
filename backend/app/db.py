"""SQLite storage. shortcut: single-file SQLite is fine for the pilot (tens of learners); move to Supabase Postgres before public launch."""
import json
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = os.getenv("SKILLMIND_DB", str(Path(__file__).resolve().parent.parent / "skillmind.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS learners (
  id TEXT PRIMARY KEY, name TEXT NOT NULL, dims TEXT NOT NULL, motivation TEXT NOT NULL,
  answers TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT (datetime('now')));
CREATE TABLE IF NOT EXISTS mastery (
  learner_id TEXT NOT NULL REFERENCES learners(id), concept_id TEXT NOT NULL,
  value REAL NOT NULL DEFAULT 0, attempts INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (learner_id, concept_id));
CREATE TABLE IF NOT EXISTS events (
  id INTEGER PRIMARY KEY AUTOINCREMENT, learner_id TEXT NOT NULL REFERENCES learners(id),
  type TEXT NOT NULL, concept_id TEXT, data TEXT, created_at TEXT NOT NULL DEFAULT (datetime('now')));
CREATE TABLE IF NOT EXISTS sessions (
  token_hash TEXT PRIMARY KEY, learner_id TEXT NOT NULL REFERENCES learners(id),
  created_at TEXT NOT NULL DEFAULT (datetime('now')));
CREATE TABLE IF NOT EXISTS exam_attempts (
  id INTEGER PRIMARY KEY AUTOINCREMENT, learner_id TEXT NOT NULL REFERENCES learners(id),
  passed INTEGER NOT NULL, result TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT (datetime('now')));
CREATE TABLE IF NOT EXISTS certificates (
  id TEXT PRIMARY KEY, learner_id TEXT NOT NULL UNIQUE REFERENCES learners(id), credential TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT (datetime('now')));
CREATE TABLE IF NOT EXISTS lessons (
  concept_id TEXT NOT NULL, style_key TEXT NOT NULL, markdown TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT (datetime('now')), PRIMARY KEY (concept_id, style_key));
"""


@contextmanager
def conn():
    c = sqlite3.connect(os.getenv("SKILLMIND_DB", DB_PATH))
    c.row_factory = sqlite3.Row
    try:
        yield c
        c.commit()
    finally:
        c.close()


# Columns added after the Phase 1 pilot; added in place so an existing database keeps its data.
LEARNER_COLUMNS = {
    "email": "TEXT", "password_hash": "TEXT",
    "language": "TEXT NOT NULL DEFAULT 'en'", "public_profile": "INTEGER NOT NULL DEFAULT 0",
}


def init():
    with conn() as c:
        c.executescript(SCHEMA)
        have = {r["name"] for r in c.execute("PRAGMA table_info(learners)")}
        for col, decl in LEARNER_COLUMNS.items():
            if col not in have:
                c.execute(f"ALTER TABLE learners ADD COLUMN {col} {decl}")
        c.execute("CREATE UNIQUE INDEX IF NOT EXISTS learners_email ON learners(email)")


def dumps(x) -> str:
    return json.dumps(x, sort_keys=True)
