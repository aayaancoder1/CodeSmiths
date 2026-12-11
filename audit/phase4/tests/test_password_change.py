"""Changing a known password invalidates every existing session."""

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
async def test_password_change_revokes_all_sessions():
    assert settings.POSTGRES_HOST in {"127.0.0.1", "localhost"} and settings.POSTGRES_PORT == 15432
    suffix = uuid4().hex
    workspace = f"Password change {suffix}"
    email = f"password-{suffix}@example.com"
    old_password, new_password = token_urlsafe(24), token_urlsafe(24)
    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test.local") as client:
            registered = await client.post("/auth/register", json={
                "email": email, "password": old_password, "workspace_name": workspace,
            })
            assert registered.status_code == 201, registered.text
            first = registered.json()["access_token"]
            second_login = await client.post("/auth/login", json={"email": email, "password": old_password})
            assert second_login.status_code == 200, second_login.text
            second = second_login.json()["access_token"]
            headers = {"Authorization": f"Bearer {first}"}
            assert (await client.post("/auth/change-password", headers=headers, json={
                "current_password": "wrong", "new_password": new_password,
            })).status_code == 401
            assert (await client.get("/auth/me", headers=headers)).status_code == 200
            changed = await client.post("/auth/change-password", headers=headers, json={
                "current_password": old_password, "new_password": new_password,
            })
            assert changed.status_code == 204, changed.text
            assert (await client.get("/auth/me", headers=headers)).status_code == 401
            assert (await client.get("/auth/me", headers={"Authorization": f"Bearer {second}"})).status_code == 401
            assert (await client.post("/auth/login", json={"email": email, "password": old_password})).status_code == 401
            assert (await client.post("/auth/login", json={"email": email, "password": new_password})).status_code == 200
    finally:
        async with async_session_maker() as db:
            tenant_id = (await db.execute(select(Tenant.id).where(Tenant.name == workspace))).scalar_one_or_none()
            if tenant_id:
                user_ids = list((await db.execute(select(User.id).where(User.tenant_id == tenant_id))).scalars())
                await db.execute(delete(AuthSession).where(AuthSession.tenant_id == tenant_id))
                await db.execute(delete(user_roles).where(user_roles.c.user_id.in_(user_ids)))
                await db.execute(delete(Role).where(Role.tenant_id == tenant_id))
                await db.execute(delete(User).where(User.tenant_id == tenant_id))
                await db.execute(delete(Tenant).where(Tenant.id == tenant_id))
                await db.commit()
