"""Open Badges 3.0 / W3C Verifiable Credential certificates, signed with Ed25519 (Data Integrity, eddsa-jcs-2022).

The issuer key is created on first run in keys/ (gitignored). Anyone can verify a certificate through
GET /api/certificates/{id}, or offline with the public key from GET /api/issuer."""
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

KEY_DIR = Path(os.getenv("SKILLMIND_KEY_DIR", Path(__file__).resolve().parent.parent / "keys"))
SITE = os.getenv("SKILLMIND_SITE_URL", "http://localhost:3000").rstrip("/")
ISSUER_ID = f"{SITE}/issuer"
KEY_ID = f"{ISSUER_ID}#key-1"
B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def b58encode(data: bytes) -> str:
    n = int.from_bytes(data, "big")
    out = ""
    while n:
        n, r = divmod(n, 58)
        out = B58[r] + out
    return "1" * (len(data) - len(data.lstrip(b"\0"))) + out


def b58decode(s: str) -> bytes:
    n = 0
    for ch in s:
        n = n * 58 + B58.index(ch)
    body = n.to_bytes((n.bit_length() + 7) // 8, "big")
    return b"\0" * (len(s) - len(s.lstrip("1"))) + body


def jcs(obj) -> bytes:
    """JSON Canonicalization (RFC 8785) for our data: only strings, ints, bools, lists and objects (no floats)."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def _private_key() -> Ed25519PrivateKey:
    # On a host with a throwaway disk the key must come from a secret: a new key would invalidate every certificate.
    if pem := os.getenv("SKILLMIND_ISSUER_KEY_PEM"):
        return serialization.load_pem_private_key(pem.replace("\\n", "\n").encode(), password=None)
    if os.getenv("SKILLMIND_ENV") == "production":
        raise RuntimeError("Set SKILLMIND_ISSUER_KEY_PEM (run: python -m app.credential --export-key)")
    path = KEY_DIR / "issuer_ed25519.pem"
    if path.exists():
        return serialization.load_pem_private_key(path.read_bytes(), password=None)
    KEY_DIR.mkdir(parents=True, exist_ok=True)
    key = Ed25519PrivateKey.generate()
    path.write_bytes(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    return key


def public_multibase() -> str:
    raw = _private_key().public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return "z" + b58encode(b"\xed\x01" + raw)  # multicodec ed25519-pub


def issuer_document() -> dict:
    return {
        "@context": ["https://www.w3.org/ns/did/v1", "https://w3id.org/security/multikey/v1"],
        "id": ISSUER_ID, "name": "SkillMind",
        "verificationMethod": [{"id": KEY_ID, "type": "Multikey", "controller": ISSUER_ID, "publicKeyMultibase": public_multibase()}],
        "assertionMethod": [KEY_ID],
    }


def _hash_data(doc: dict, proof_config: dict) -> bytes:
    return hashlib.sha256(jcs(proof_config)).digest() + hashlib.sha256(jcs(doc)).digest()


def build(cert_id: str, name: str, persona: str, transcript: list[dict], issued: datetime | None = None) -> dict:
    issued_at = (issued or datetime.now(timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {
        "@context": ["https://www.w3.org/ns/credentials/v2", "https://purl.imsglobal.org/spec/ob/v3p0/context-3.0.3.json"],
        "id": f"{SITE}/certificate/{cert_id}",
        "type": ["VerifiableCredential", "OpenBadgeCredential"],
        "issuer": {"id": ISSUER_ID, "type": ["Profile"], "name": "SkillMind"},
        "validFrom": issued_at,
        "name": "SkillMind Certified: Python Foundations",
        "credentialSubject": {
            "type": ["AchievementSubject"],
            "name": name,
            "learningStyle": persona,
            "skillTranscript": transcript,  # [{"module": ..., "masteryPercent": int}]
            "achievement": {
                "id": f"{SITE}/achievements/python-foundations",
                "type": ["Achievement"],
                "name": "Python Foundations",
                "description": "Mastered Python fundamentals: control flow, data structures, functions and classes, files, error handling, testing and libraries.",
                "criteria": {"narrative": "Mastered every concept (exercise + quiz), passed a server-graded final exam of 3 integration problems with hidden tests, and passed a viva explaining each solution."},
            },
        },
    }


def sign(doc: dict) -> dict:
    proof = {"type": "DataIntegrityProof", "cryptosuite": "eddsa-jcs-2022", "created": doc["validFrom"],
             "verificationMethod": KEY_ID, "proofPurpose": "assertionMethod"}
    config = {**proof, "@context": doc["@context"]}
    sig = _private_key().sign(_hash_data(doc, config))
    return {**doc, "proof": {**proof, "proofValue": "z" + b58encode(sig)}}


def verify(signed: dict) -> tuple[bool, str]:
    try:
        doc = {k: v for k, v in signed.items() if k != "proof"}
        proof = dict(signed["proof"])
        sig = b58decode(proof.pop("proofValue")[1:])
        if proof.get("verificationMethod") != KEY_ID:
            return False, "Signed by an unknown key"
        pub = Ed25519PublicKey.from_public_bytes(b58decode(public_multibase()[1:])[2:])
        pub.verify(sig, _hash_data(doc, {**proof, "@context": doc["@context"]}))
        return True, "Signature valid: issued by SkillMind and not modified"
    except InvalidSignature:
        return False, "Signature does not match: this certificate was modified"
    except (KeyError, ValueError, TypeError) as e:
        return False, f"Malformed certificate ({e})"


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["--export-key"]:
        # One line, newlines escaped: paste it into the host's SKILLMIND_ISSUER_KEY_PEM secret. Keep it private.
        pem = _private_key().private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
        print(pem.decode().strip().replace("\n", "\\n"))
    else:
        print("usage: python -m app.credential --export-key")
