import pytest
from fastapi import HTTPException
from starlette.requests import Request

from app.config.config import settings
from app.dependencies.auth import session_token


def request(method: str, origin: str | None = None) -> Request:
    headers = [(b"cookie", b"codesmiths_session=test-token")]
    if origin:
        headers.append((b"origin", origin.encode()))
    return Request({"type": "http", "method": method, "path": "/", "headers": headers})


@pytest.mark.asyncio
async def test_cookie_session_requires_allowed_origin_for_writes():
    assert await session_token(request("GET"), None) == "test-token"
    assert await session_token(request("POST", settings.FRONTEND_ORIGIN), None) == "test-token"
    for origin in (None, "https://attacker.example"):
        with pytest.raises(HTTPException) as exc:
            await session_token(request("POST", origin), None)
        assert exc.value.status_code == 403


@pytest.mark.asyncio
async def test_bearer_authentication_remains_available():
    assert await session_token(request("POST", "https://attacker.example"), "bearer-token") == "bearer-token"
