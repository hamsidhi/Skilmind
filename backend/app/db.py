"""Storage: SQLite by default (local dev, tests), Postgres (Supabase) when DATABASE_URL is set.

Queries are written once with `?` placeholders and portable SQL; the Postgres connection translates them."""
import json
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = os.getenv("SKILLMIND_DB", str(Path(__file__).resolve().parent.parent / "skillmind.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS learners (
  id TEXT PRIMARY KEY, name TEXT NOT NULL, dims TEXT NOT NULL, motivation TEXT NOT NULL,
  answers TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT {NOW});
CREATE TABLE IF NOT EXISTS mastery (
  learner_id TEXT NOT NULL REFERENCES learners(id), concept_id TEXT NOT NULL,
  value {REAL} NOT NULL DEFAULT 0, attempts INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (learner_id, concept_id));
CREATE TABLE IF NOT EXISTS events (
  id {AUTO}, learner_id TEXT NOT NULL REFERENCES learners(id),
  type TEXT NOT NULL, concept_id TEXT, data TEXT, created_at TEXT NOT NULL DEFAULT {NOW});
CREATE TABLE IF NOT EXISTS sessions (
  token_hash TEXT PRIMARY KEY, learner_id TEXT NOT NULL REFERENCES learners(id),
  created_at TEXT NOT NULL DEFAULT {NOW});
CREATE TABLE IF NOT EXISTS exam_attempts (
  id {AUTO}, learner_id TEXT NOT NULL REFERENCES learners(id),
  passed INTEGER NOT NULL, result TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT {NOW});
CREATE TABLE IF NOT EXISTS certificates (
  id TEXT PRIMARY KEY, learner_id TEXT NOT NULL UNIQUE REFERENCES learners(id), credential TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT {NOW});
CREATE TABLE IF NOT EXISTS lessons (
  concept_id TEXT NOT NULL, style_key TEXT NOT NULL, markdown TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT {NOW}, PRIMARY KEY (concept_id, style_key));
CREATE TABLE IF NOT EXISTS email_tokens (
  token_hash TEXT PRIMARY KEY, learner_id TEXT NOT NULL REFERENCES learners(id),
  kind TEXT NOT NULL, expires_at BIGINT NOT NULL);
CREATE TABLE IF NOT EXISTS feedback (
  id {AUTO}, learner_id TEXT NOT NULL REFERENCES learners(id), concept_id TEXT NOT NULL,
  helpful INTEGER NOT NULL, comment TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL DEFAULT {NOW});
"""
TABLES = ["learners", "mastery", "events", "sessions", "exam_attempts", "certificates", "lessons", "email_tokens", "feedback"]

# Columns added after the Phase 1 pilot; added in place so an existing database keeps its data.
LEARNER_COLUMNS = {
    "email": "TEXT", "password_hash": "TEXT",
    "language": "TEXT NOT NULL DEFAULT 'en'", "public_profile": "INTEGER NOT NULL DEFAULT 0",
    "email_verified": "INTEGER NOT NULL DEFAULT 0",
}

DIALECT = {
    "sqlite": {"NOW": "(datetime('now'))", "AUTO": "INTEGER PRIMARY KEY AUTOINCREMENT", "REAL": "REAL"},
    "postgres": {"NOW": "(to_char(now() AT TIME ZONE 'utc', 'YYYY-MM-DD HH24:MI:SS'))",
                 "AUTO": "BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY", "REAL": "DOUBLE PRECISION"},
}


def is_postgres() -> bool:
    return bool(os.getenv("DATABASE_URL"))


def schema_sql(dialect: str) -> str:
    return SCHEMA.format(**DIALECT[dialect])


class _PgConn:
    """Gives a psycopg connection the small sqlite3 surface the app uses (`?` placeholders, dict rows)."""

    def __init__(self, raw):
        self.raw = raw

    def execute(self, sql: str, params=()):
        return self.raw.execute(sql.replace("?", "%s"), params)


_pool = None


def _pg_pool():
    global _pool
    if _pool is None:
        from psycopg.rows import dict_row
        from psycopg_pool import ConnectionPool
        # prepare_threshold=None: works through Supabase's transaction pooler (no prepared statements).
        _pool = ConnectionPool(os.environ["DATABASE_URL"], min_size=1, max_size=int(os.getenv("SKILLMIND_DB_POOL", "5")),
                               kwargs={"row_factory": dict_row, "prepare_threshold": None}, open=True)
    return _pool


def close():
    global _pool
    if _pool is not None:
        _pool.close()
        _pool = None


@contextmanager
def conn():
    if is_postgres():
        with _pg_pool().connection() as raw:  # commits on success, rolls back on error
            yield _PgConn(raw)
        return
    c = sqlite3.connect(os.getenv("SKILLMIND_DB", DB_PATH))
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys = ON")
    try:
        yield c
        c.commit()
    finally:
        c.close()


def init():
    if os.getenv("SKILLMIND_ENV") == "production" and not is_postgres():
        raise RuntimeError("Set DATABASE_URL: a hosted server's disk is wiped on every deploy, so SQLite would lose all data")
    with conn() as c:
        if is_postgres():
            for stmt in filter(str.strip, schema_sql("postgres").split(";")):
                c.execute(stmt)
            for col, decl in LEARNER_COLUMNS.items():
                c.execute(f"ALTER TABLE learners ADD COLUMN IF NOT EXISTS {col} {decl}")
            for t in TABLES:  # Supabase exposes `public` over its REST API: RLS with no policies keeps it closed
                c.execute(f"ALTER TABLE {t} ENABLE ROW LEVEL SECURITY")
        else:
            c.executescript(schema_sql("sqlite"))
            have = {r["name"] for r in c.execute("PRAGMA table_info(learners)")}
            for col, decl in LEARNER_COLUMNS.items():
                if col not in have:
                    c.execute(f"ALTER TABLE learners ADD COLUMN {col} {decl}")
        c.execute("CREATE UNIQUE INDEX IF NOT EXISTS learners_email ON learners(email)")
        c.execute("CREATE INDEX IF NOT EXISTS events_learner ON events(learner_id)")


def dumps(x) -> str:
    return json.dumps(x, sort_keys=True)
