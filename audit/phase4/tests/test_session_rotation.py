"""Rotate a live session without leaving the old credential valid."""

import asyncio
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
async def test_session_rotation_revokes_old_token_and_cookie():
    assert settings.POSTGRES_HOST in {"127.0.0.1", "localhost"} and settings.POSTGRES_PORT == 15432
    suffix = uuid4().hex
    workspace = f"Rotation {suffix}"
    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test.local") as client:
            registered = await client.post("/auth/register", json={
                "email": f"rotate-{suffix}@example.com", "password": token_urlsafe(24), "workspace_name": workspace,
            })
            assert registered.status_code == 201, registered.text
            old_token = registered.json()["access_token"]
            old_cookie = client.cookies["codesmiths_session"]
            rotated = await client.post("/auth/rotate", headers={"Origin": settings.FRONTEND_ORIGIN})
            assert rotated.status_code == 200, rotated.text
            new_token = rotated.json()["access_token"]
            assert new_token != old_token
            assert client.cookies["codesmiths_session"] == new_token != old_cookie
            assert (await client.get("/auth/me", headers={"Authorization": f"Bearer {old_token}"})).status_code == 401
            assert (await client.post("/auth/rotate", headers={"Authorization": f"Bearer {old_token}"})).status_code == 401
            assert (await client.get("/auth/me", headers={"Authorization": f"Bearer {new_token}"})).status_code == 200
            attempts = await asyncio.gather(*(
                client.post("/auth/rotate", headers={"Authorization": f"Bearer {new_token}"}) for _ in range(2)
            ))
            assert sorted(response.status_code for response in attempts) == [200, 401]
            new_token = next(response.json()["access_token"] for response in attempts if response.status_code == 200)
            assert (await client.post("/auth/logout", headers={"Authorization": f"Bearer {new_token}"})).status_code == 204
            assert (await client.get("/auth/me", headers={"Authorization": f"Bearer {new_token}"})).status_code == 401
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
