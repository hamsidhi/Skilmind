"""Email + password accounts with opaque bearer tokens (only the token's SHA-256 is stored)."""
import hashlib
import hmac
import re
import secrets

from fastapi import Header, HTTPException

from . import db

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
SCRYPT = dict(n=2**14, r=8, p=1, dklen=32)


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


def learner_for_token(authorization: str | None) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Please log in")
    with db.conn() as c:
        row = c.execute("SELECT learner_id FROM sessions WHERE token_hash = ?", (_token_hash(authorization[7:]),)).fetchone()
    if not row:
        raise HTTPException(401, "Your session has expired. Please log in again")
    return row["learner_id"]


def require_owner(lid: str, authorization: str | None = Header(default=None)) -> str:
    """FastAPI dependency: the bearer token must belong to the learner in the URL."""
    if learner_for_token(authorization) != lid:
        raise HTTPException(403, "This isn't your account")
    return lid
