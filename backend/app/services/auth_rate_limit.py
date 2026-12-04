"""Shared login attempt limit backed by the existing Redis service."""

from hashlib import sha256
from hmac import new as hmac_new

from fastapi import HTTPException, Request
from redis.asyncio import Redis
from redis.exceptions import RedisError

from app.config.config import settings

_WINDOW_SECONDS = 15 * 60
_MAX_ATTEMPTS = 5
_INCREMENT_WITH_EXPIRY = """
local count = redis.call('INCR', KEYS[1])
if count == 1 then redis.call('EXPIRE', KEYS[1], ARGV[1]) end
return {count, redis.call('TTL', KEYS[1])}
"""


def _key(request: Request, email: str) -> str:
    address = request.client.host if request.client else "unknown"
    subject = f"{address}:{email.lower()}".encode()
    digest = hmac_new(settings.SECRET_KEY.encode(), subject, sha256).hexdigest()
    return f"auth:login:{digest}"


async def limit_login_attempts(request: Request, email: str) -> None:
    key = _key(request, email)
    try:
        async with Redis.from_url(settings.REDIS_URL, socket_connect_timeout=2, socket_timeout=2) as redis:
            count, ttl = await redis.eval(_INCREMENT_WITH_EXPIRY, 1, key, _WINDOW_SECONDS)
    except (RedisError, OSError, TimeoutError):
        raise HTTPException(status_code=503, detail="Sign-in is temporarily unavailable") from None
    if count > _MAX_ATTEMPTS:
        raise HTTPException(
            status_code=429,
            detail="Too many sign-in attempts. Try again later.",
            headers={"Retry-After": str(max(1, ttl))},
        )


async def clear_login_attempts(request: Request, email: str) -> None:
    try:
        async with Redis.from_url(settings.REDIS_URL, socket_connect_timeout=2, socket_timeout=2) as redis:
            await redis.delete(_key(request, email))
    except (RedisError, OSError, TimeoutError):
        pass
