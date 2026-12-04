from datetime import UTC, datetime
from uuid import UUID

import jwt
from pwdlib import PasswordHash

from app.config.config import settings

password_hash = PasswordHash.recommended()
ISSUER = "codesmiths"


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, stored_hash: str) -> bool:
    return password_hash.verify(password, stored_hash)


def issue_token(user_id: UUID, session_id: UUID, expires_at: datetime) -> str:
    return jwt.encode(
        {"sub": str(user_id), "sid": str(session_id), "iss": ISSUER, "iat": datetime.now(UTC), "exp": expires_at},
        settings.SECRET_KEY,
        algorithm="HS256",
    )


def decode_token(token: str) -> tuple[UUID, UUID]:
    payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"], issuer=ISSUER, options={"require": ["sub", "sid", "iss", "exp"]})
    return UUID(payload["sub"]), UUID(payload["sid"])
