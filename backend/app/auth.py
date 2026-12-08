"""Email + password accounts with opaque bearer tokens (only the token's SHA-256 is stored)."""
import hashlib
import hmac
import os
import re
import secrets
import threading
import time
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone

from fastapi import Header, HTTPException

from . import db

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
SCRYPT = dict(n=2**14, r=8, p=1, dklen=32)
SESSION_DAYS = 30


# ---------- rate limiting ----------
# shortcut: in-memory, per process. Fine for one API instance; use Redis/Upstash when running several.
_hits: dict[str, deque] = defaultdict(deque)
_lock = threading.Lock()


def too_many(key: str, limit: int, window_s: int, record: bool = True) -> bool:
    """True if `key` already has `limit` hits in the last `window_s` seconds; otherwise records one (if `record`)."""
    now = time.monotonic()
    with _lock:
        q = _hits[key]
        while q and q[0] <= now - window_s:
            q.popleft()
        if len(q) >= limit:
            return True
        if record:
            q.append(now)
        return False


def record_hit(key: str) -> None:
    with _lock:
        _hits[key].append(time.monotonic())


def limit(key: str, max_hits: int, window_s: int, message: str = "Too many attempts. Please wait a few minutes and try again."):
    if too_many(key, max_hits, window_s):
        raise HTTPException(429, message)


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    return salt.hex() + "$" + hashlib.scrypt(password.encode(), salt=salt, **SCRYPT).hex()


def check_password(password: str, stored: str) -> bool:
    try:
        salt_hex, digest_hex = stored.split("$")
        got = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt_hex), **SCRYPT)
    except (ValueError, AttributeError):
        return False
    return hmac.compare_digest(got.hex(), digest_hex)


def _token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def new_session(learner_id: str) -> str:
    token = secrets.token_urlsafe(32)
    with db.conn() as c:
        c.execute("INSERT INTO sessions (token_hash, learner_id) VALUES (?, ?)", (_token_hash(token), learner_id))
    return token


def end_session(token: str):
    with db.conn() as c:
        c.execute("DELETE FROM sessions WHERE token_hash = ?", (_token_hash(token),))


def end_all_sessions(learner_id: str):
    with db.conn() as c:
        c.execute("DELETE FROM sessions WHERE learner_id = ?", (learner_id,))


def learner_for_token(authorization: str | None) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Please log in")
    th = _token_hash(authorization[7:])
    with db.conn() as c:
        row = c.execute("SELECT learner_id, created_at FROM sessions WHERE token_hash = ?", (th,)).fetchone()
        expired = row is not None and datetime.fromisoformat(row["created_at"]).replace(tzinfo=timezone.utc) < datetime.now(timezone.utc) - timedelta(days=SESSION_DAYS)
        if expired:
            c.execute("DELETE FROM sessions WHERE token_hash = ?", (th,))
    if not row or expired:
        raise HTTPException(401, "Your session has expired. Please log in again")
    return row["learner_id"]


# ---------- one-time email tokens (verify email, reset password) ----------
def make_email_token(learner_id: str, kind: str, ttl_s: int) -> str:
    token = secrets.token_urlsafe(32)
    with db.conn() as c:
        c.execute("DELETE FROM email_tokens WHERE learner_id = ? AND kind = ?", (learner_id, kind))  # only the newest link works
        c.execute("INSERT INTO email_tokens (token_hash, learner_id, kind, expires_at) VALUES (?, ?, ?, ?)",
                  (_token_hash(token), learner_id, kind, int(time.time()) + ttl_s))
    return token


def use_email_token(token: str, kind: str) -> str | None:
    """Returns the learner id and deletes the token, or None if it is unknown, used or expired."""
    th = _token_hash(token)
    with db.conn() as c:
        row = c.execute("SELECT learner_id, expires_at FROM email_tokens WHERE token_hash = ? AND kind = ?", (th, kind)).fetchone()
        if row:
            c.execute("DELETE FROM email_tokens WHERE token_hash = ?", (th,))
    return row["learner_id"] if row and row["expires_at"] >= time.time() else None


def admin_emails() -> set[str]:
    return {e.strip().lower() for e in os.getenv("SKILLMIND_ADMIN_EMAILS", "").split(",") if e.strip()}


def require_admin(authorization: str | None = Header(default=None)) -> str:
    lid = learner_for_token(authorization)
    with db.conn() as c:
        row = c.execute("SELECT email FROM learners WHERE id = ?", (lid,)).fetchone()
    if not row or (row["email"] or "").lower() not in admin_emails():
        raise HTTPException(403, "Admins only")
    return lid


def require_owner(lid: str, authorization: str | None = Header(default=None)) -> str:
    """FastAPI dependency: the bearer token must belong to the learner in the URL."""
    if learner_for_token(authorization) != lid:
        raise HTTPException(403, "This isn't your account")
    return lid
