"""Shared authentication attempt limits backed by the existing Redis service."""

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
    return _scoped_key("login", request, email)


def _scoped_key(scope: str, request: Request, subject: str) -> str:
    address = request.client.host if request.client else "unknown"
    digest = hmac_new(settings.SECRET_KEY.encode(), f"{address}:{subject.lower()}".encode(), sha256).hexdigest()
    return f"auth:{scope}:{digest}"


async def _limit(key: str, maximum: int, unavailable: str, exceeded: str) -> None:
    try:
        async with Redis.from_url(settings.REDIS_URL, socket_connect_timeout=2, socket_timeout=2) as redis:
            count, ttl = await redis.eval(_INCREMENT_WITH_EXPIRY, 1, key, _WINDOW_SECONDS)
    except (RedisError, OSError, TimeoutError):
        raise HTTPException(status_code=503, detail=unavailable) from None
    if count > maximum:
        raise HTTPException(status_code=429, detail=exceeded, headers={"Retry-After": str(max(1, ttl))})


async def limit_login_attempts(request: Request, email: str) -> None:
    await _limit(_key(request, email), _MAX_ATTEMPTS,
                 "Sign-in is temporarily unavailable", "Too many sign-in attempts. Try again later.")


async def limit_password_change_attempts(request: Request, user_id: str) -> None:
    await _limit(_scoped_key("password-change", request, user_id), _MAX_ATTEMPTS,
                 "Password changes are temporarily unavailable", "Too many password attempts. Try again later.")


async def limit_registration_attempts(request: Request, email: str) -> None:
    await _limit(_scoped_key("register-address", request, "*"), 40,
                 "Account creation is temporarily unavailable", "Too many account creation attempts. Try again later.")
    await _limit(_scoped_key("register-email", request, email), 5,
                 "Account creation is temporarily unavailable", "Too many account creation attempts. Try again later.")


async def limit_invitation_attempts(request: Request, email: str) -> None:
    await _limit(_scoped_key("invitation-issue-address", request, "*"), 40,
                 "Invitation service is temporarily unavailable", "Too many invitation attempts. Try again later.")
    await _limit(_scoped_key("invitation-issue-email", request, email), 5,
                 "Invitation service is temporarily unavailable", "Too many invitation attempts. Try again later.")


async def limit_invitation_acceptance_attempts(request: Request, email: str) -> None:
    await _limit(_scoped_key("invitation-accept-address", request, "*"), 40,
                 "Invitation service is temporarily unavailable", "Too many invitation attempts. Try again later.")
    await _limit(_scoped_key("invitation-accept-email", request, email), 5,
                 "Invitation service is temporarily unavailable", "Too many invitation attempts. Try again later.")


async def clear_login_attempts(request: Request, email: str) -> None:
    try:
        async with Redis.from_url(settings.REDIS_URL, socket_connect_timeout=2, socket_timeout=2) as redis:
            await redis.delete(_key(request, email))
    except (RedisError, OSError, TimeoutError):
        pass
