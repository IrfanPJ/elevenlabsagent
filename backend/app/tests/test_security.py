from __future__ import annotations

import pytest
from fastapi import HTTPException

from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_elevenlabs_signature,
    verify_password,
)


def test_password_hash_roundtrip():
    password = "super-secret-123"
    hashed = hash_password(password)
    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("wrong-password", hashed)


def test_verify_password_empty_hash_returns_false():
    assert not verify_password("anything", "")


def test_access_token_roundtrip(settings):
    token = create_access_token("admin", settings)
    payload = decode_access_token(token, settings)
    assert payload["sub"] == "admin"


def test_decode_invalid_token_raises(settings):
    with pytest.raises(HTTPException):
        decode_access_token("not-a-real-token", settings)


def test_verify_elevenlabs_signature_valid():
    import hashlib
    import hmac
    import time

    secret = "whsec_test"
    timestamp = str(int(time.time()))
    body = b'{"hello": "world"}'
    signed_payload = f"{timestamp}.{body.decode()}"
    signature = hmac.new(secret.encode(), signed_payload.encode(), hashlib.sha256).hexdigest()
    header = f"t={timestamp},v0={signature}"

    assert verify_elevenlabs_signature(body, header, secret)


def test_verify_elevenlabs_signature_invalid():
    assert not verify_elevenlabs_signature(b"{}", "t=123,v0=bad", "whsec_test")
    assert not verify_elevenlabs_signature(b"{}", None, "whsec_test")
    assert not verify_elevenlabs_signature(b"{}", "t=123,v0=bad", "")
