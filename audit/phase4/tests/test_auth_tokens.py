from datetime import UTC, datetime, timedelta
from uuid import uuid4

import jwt
import pytest

from app.services.auth_tokens import decode_token, hash_password, issue_token, verify_password


def test_argon2_hash_verifies_only_the_correct_password():
    stored = hash_password("synthetic test password")
    assert stored.startswith("$argon2id$")
    assert verify_password("synthetic test password", stored)
    assert not verify_password("wrong password", stored)


def test_token_identifies_only_its_user_and_session():
    user_id, session_id = uuid4(), uuid4()
    token = issue_token(user_id, session_id, datetime.now(UTC) + timedelta(minutes=5))
    assert decode_token(token) == (user_id, session_id)
    with pytest.raises(jwt.InvalidTokenError):
        decode_token(token + "tampered")


def test_expired_token_is_rejected():
    token = issue_token(uuid4(), uuid4(), datetime.now(UTC) - timedelta(seconds=1))
    with pytest.raises(jwt.ExpiredSignatureError):
        decode_token(token)
