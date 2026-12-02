from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from fastapi import HTTPException

from app.db.session import async_session_maker
from app.dependencies.auth import get_current_identity
from app.models.auth import AuthSession, Tenant, User
from app.services.auth_tokens import issue_token


@pytest.mark.asyncio
async def test_identity_requires_live_session_and_active_membership():
    async with async_session_maker() as db:
        async with db.begin():
            tenant = Tenant(name=f"identity-test-{uuid4()}")
            db.add(tenant)
            await db.flush()
            user = User(tenant_id=tenant.id, email=f"{uuid4()}@example.test", password_hash="unused")
            db.add(user)
            await db.flush()
            session = AuthSession(tenant_id=tenant.id, user_id=user.id, expires_at=datetime.now(UTC) + timedelta(minutes=5))
            db.add(session)
            await db.flush()
            token = issue_token(user.id, session.id, session.expires_at)
            identity = await get_current_identity(token, db)
            assert identity.user.id == user.id and identity.tenant.id == tenant.id
            with pytest.raises(HTTPException) as missing:
                await get_current_identity(None, db)
            assert missing.value.status_code == 401
            session.revoked_at = datetime.now(UTC)
            await db.flush()
            with pytest.raises(HTTPException) as revoked:
                await get_current_identity(token, db)
            assert revoked.value.status_code == 401
            session.revoked_at = None
            tenant.is_active = False
            await db.flush()
            with pytest.raises(HTTPException):
                await get_current_identity(token, db)
            tenant.is_active = True
            user.is_active = False
            await db.flush()
            with pytest.raises(HTTPException):
                await get_current_identity(token, db)
            await db.rollback()
