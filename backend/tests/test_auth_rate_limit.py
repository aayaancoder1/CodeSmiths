from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi import HTTPException
from redis.exceptions import ConnectionError

from app.services.auth_rate_limit import (
    clear_login_attempts, limit_invitation_acceptance_attempts,
    limit_invitation_attempts, limit_login_attempts,
    limit_registration_attempts,
)


@pytest.mark.asyncio
async def test_login_limit_uses_shared_hashed_key_and_retry_time():
    request = SimpleNamespace(client=SimpleNamespace(host="127.0.0.1"))
    redis = AsyncMock()
    redis.eval.return_value = [6, 317]
    context = MagicMock()
    context.__aenter__ = AsyncMock(return_value=redis)
    context.__aexit__ = AsyncMock(return_value=False)
    with patch("app.services.auth_rate_limit.Redis.from_url", return_value=context):
        with pytest.raises(HTTPException) as exc:
            await limit_login_attempts(request, "Private@Example.test")

    assert exc.value.status_code == 429
    assert exc.value.headers == {"Retry-After": "317"}
    assert "private" not in redis.eval.call_args.args[2]


@pytest.mark.asyncio
async def test_login_fails_closed_if_rate_limit_store_is_unavailable():
    request = SimpleNamespace(client=SimpleNamespace(host="127.0.0.1"))
    redis = AsyncMock()
    redis.eval.side_effect = ConnectionError("internal Redis address")
    context = MagicMock()
    context.__aenter__ = AsyncMock(return_value=redis)
    context.__aexit__ = AsyncMock(return_value=False)
    with patch("app.services.auth_rate_limit.Redis.from_url", return_value=context):
        with pytest.raises(HTTPException) as exc:
            await limit_login_attempts(request, "user@example.test")

    assert exc.value.status_code == 503
    assert "internal" not in exc.value.detail


@pytest.mark.asyncio
async def test_successful_login_clears_attempts_for_same_subject():
    request = SimpleNamespace(client=SimpleNamespace(host="127.0.0.1"))
    redis = AsyncMock()
    context = MagicMock()
    context.__aenter__ = AsyncMock(return_value=redis)
    context.__aexit__ = AsyncMock(return_value=False)
    with patch("app.services.auth_rate_limit.Redis.from_url", return_value=context):
        await clear_login_attempts(request, "USER@example.test")

    key = redis.delete.call_args.args[0]
    assert key.startswith("auth:login:")
    assert "user@example.test" not in key


@pytest.mark.asyncio
@pytest.mark.parametrize("limiter,prefix", [
    (limit_registration_attempts, "register"),
    (limit_invitation_attempts, "invitation-issue"),
    (limit_invitation_acceptance_attempts, "invitation-accept"),
])
async def test_account_creation_and_invitations_have_address_and_email_limits(limiter, prefix):
    request = SimpleNamespace(client=SimpleNamespace(host="127.0.0.1"))
    redis = AsyncMock()
    redis.eval.side_effect = [[1, 900], [6, 420]]
    context = MagicMock()
    context.__aenter__ = AsyncMock(return_value=redis)
    context.__aexit__ = AsyncMock(return_value=False)
    with patch("app.services.auth_rate_limit.Redis.from_url", return_value=context):
        with pytest.raises(HTTPException) as exc:
            await limiter(request, "Private@Example.test")

    assert exc.value.status_code == 429
    assert exc.value.headers == {"Retry-After": "420"}
    keys = [call.args[2] for call in redis.eval.call_args_list]
    assert keys[0].startswith(f"auth:{prefix}-address:")
    assert keys[1].startswith(f"auth:{prefix}-email:")
    assert all("private" not in key for key in keys)


@pytest.mark.asyncio
async def test_registration_fails_closed_when_shared_limit_store_is_unavailable():
    request = SimpleNamespace(client=SimpleNamespace(host="127.0.0.1"))
    redis = AsyncMock()
    redis.eval.side_effect = ConnectionError("internal Redis address")
    context = MagicMock()
    context.__aenter__ = AsyncMock(return_value=redis)
    context.__aexit__ = AsyncMock(return_value=False)
    with patch("app.services.auth_rate_limit.Redis.from_url", return_value=context):
        with pytest.raises(HTTPException) as exc:
            await limit_registration_attempts(request, "user@example.test")

    assert exc.value.status_code == 503
    assert "internal" not in exc.value.detail
