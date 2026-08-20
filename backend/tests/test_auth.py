from datetime import datetime, timedelta, timezone

from jose import jwt

from auth import create_access_token, hash_password, verify_password
from config import JWT_ALGORITHM, JWT_SECRET


def test_password_hash_roundtrip():
    hashed = hash_password("secret-pass")
    assert hashed != "secret-pass"
    assert verify_password("secret-pass", hashed)
    assert not verify_password("wrong", hashed)


def test_create_access_token_contains_claims():
    token = create_access_token("user123", "demo@nexus.ai")
    payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    assert payload["sub"] == "user123"
    assert payload["email"] == "demo@nexus.ai"
    exp = datetime.fromtimestamp(payload["exp"], tz=timezone.utc)
    assert exp > datetime.now(timezone.utc)
    assert exp < datetime.now(timezone.utc) + timedelta(days=10)
