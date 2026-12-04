"""New local workspace creators receive a scoped owner role."""

from secrets import token_urlsafe
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import httpx
import pytest
from sqlalchemy import delete, select

from app.config.config import settings
from app.db.session import async_session_maker
from app.main import app
from app.models.auth import AuthSession, Role, Tenant, User, user_roles
from app.services.auth_tokens import issue_token


@pytest.mark.asyncio
async def test_registration_creates_workspace_owner_role():
    assert settings.POSTGRES_HOST in {"127.0.0.1", "localhost"} and settings.POSTGRES_PORT == 15432
    email = f"owner-{uuid4()}@example.com"
    workspace = f"Owner test {uuid4()}"
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test.local") as client:
        response = await client.post("/auth/register", json={"email": email, "workspace_name": workspace, "password": token_urlsafe(24)})
        assert response.status_code == 201, response.text
        assert "httponly" in response.headers["set-cookie"].lower()
        assert "samesite=strict" in response.headers["set-cookie"].lower()
        assert (await client.get("/auth/me")).status_code == 200
    async with async_session_maker() as db:
        tenant = (await db.execute(select(Tenant).where(Tenant.name == workspace))).scalar_one()
        try:
            user = (await db.execute(select(User).where(User.tenant_id == tenant.id, User.email == email))).scalar_one()
            assert len(user.roles) == 1
            assert user.roles[0].tenant_id == tenant.id and user.roles[0].name == "Owner"
            assert user.roles[0].scopes == ["admin:all"]
            outsider = User(tenant_id=tenant.id, email=f"{uuid4()}@example.com", password_hash="unused")
            db.add(outsider)
            await db.flush()
            session = AuthSession(tenant_id=tenant.id, user_id=outsider.id, expires_at=datetime.now(UTC) + timedelta(minutes=10))
            db.add(session)
            await db.commit()
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test.local") as client:
                owner_headers = {"Authorization": f"Bearer {response.json()['access_token']}"}
                assert (await client.get("/audit", headers=owner_headers)).status_code == 200
                assert (await client.get("/connectors", headers=owner_headers)).json() == ["file_upload"]
                assert (await client.post("/connectors/google_drive/sync", headers=owner_headers)).status_code == 503
                other_token = issue_token(outsider.id, session.id, session.expires_at)
                assert (await client.get("/audit", headers={"Authorization": f"Bearer {other_token}"})).status_code == 403
        finally:
            await db.execute(delete(AuthSession).where(AuthSession.tenant_id == tenant.id))
            await db.execute(delete(user_roles).where(user_roles.c.user_id == user.id))
            await db.execute(delete(User).where(User.tenant_id == tenant.id))
            await db.execute(delete(Role).where(Role.tenant_id == tenant.id))
            await db.execute(delete(Tenant).where(Tenant.id == tenant.id))
            await db.commit()
