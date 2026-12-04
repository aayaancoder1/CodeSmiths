"""New local workspace creators receive a scoped owner role."""

from secrets import token_urlsafe
from uuid import uuid4

import httpx
import pytest
from sqlalchemy import delete, select

from app.config.config import settings
from app.db.session import async_session_maker
from app.main import app
from app.models.auth import AuthSession, Role, Tenant, User, user_roles


@pytest.mark.asyncio
async def test_registration_creates_workspace_owner_role():
    assert settings.POSTGRES_HOST in {"127.0.0.1", "localhost"} and settings.POSTGRES_PORT == 15432
    email = f"owner-{uuid4()}@example.com"
    workspace = f"Owner test {uuid4()}"
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test.local") as client:
        response = await client.post("/auth/register", json={"email": email, "workspace_name": workspace, "password": token_urlsafe(24)})
        assert response.status_code == 201, response.text
    async with async_session_maker() as db:
        tenant = (await db.execute(select(Tenant).where(Tenant.name == workspace))).scalar_one()
        try:
            user = (await db.execute(select(User).where(User.tenant_id == tenant.id, User.email == email))).scalar_one()
            assert len(user.roles) == 1
            assert user.roles[0].tenant_id == tenant.id and user.roles[0].name == "Owner"
            assert user.roles[0].scopes == ["admin:all"]
        finally:
            await db.execute(delete(AuthSession).where(AuthSession.tenant_id == tenant.id))
            await db.execute(delete(user_roles).where(user_roles.c.user_id == user.id))
            await db.execute(delete(User).where(User.tenant_id == tenant.id))
            await db.execute(delete(Role).where(Role.tenant_id == tenant.id))
            await db.execute(delete(Tenant).where(Tenant.id == tenant.id))
            await db.commit()
