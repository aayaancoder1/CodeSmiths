"""Exercise invitation replacement, revocation and one-use acceptance in isolated Postgres."""

from secrets import token_urlsafe
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import httpx
import pytest
from sqlalchemy import delete, select, update

from app.config.config import settings
from app.db.session import async_session_maker
from app.main import app
from app.models.auth import AuthSession, Role, Tenant, User, WorkspaceInvitation, user_roles


@pytest.mark.asyncio
async def test_invitation_replacement_and_revocation():
    assert settings.POSTGRES_HOST in {"127.0.0.1", "localhost"} and settings.POSTGRES_PORT == 15432
    suffix = uuid4().hex
    owner_email = f"invite-owner-{suffix}@example.com"
    member_email = f"invite-member-{suffix}@example.com"
    workspace = f"Invite lifecycle {suffix}"
    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test.local") as client:
            owner = await client.post("/auth/register", json={
                "email": owner_email, "password": token_urlsafe(24), "workspace_name": workspace,
            })
            assert owner.status_code == 201, owner.text
            headers = {"Authorization": f"Bearer {owner.json()['access_token']}"}

            async def issue():
                response = await client.post("/auth/invitations", headers=headers, json={"email": member_email})
                assert response.status_code == 201, response.text
                return response.json()

            first = await issue()
            second = await issue()
            assert first["id"] != second["id"]
            assert (await client.delete(f"/auth/invitations/{uuid4()}", headers=headers)).status_code == 404
            pending = (await client.get("/auth/invitations", headers=headers)).json()
            assert [item["id"] for item in pending] == [second["id"]]

            async def accept(code):
                return await client.post("/auth/accept-invitation", json={
                    "email": member_email, "password": token_urlsafe(24), "invitation_code": code,
                })

            assert (await accept(first["invitation_code"])).status_code == 400
            assert (await client.delete(f"/auth/invitations/{second['id']}", headers=headers)).status_code == 204
            assert (await accept(second["invitation_code"])).status_code == 400
            assert (await client.get("/auth/invitations", headers=headers)).json() == []

            third = await issue()
            accepted = await accept(third["invitation_code"])
            assert accepted.status_code == 201, accepted.text
            assert (await accept(third["invitation_code"])).status_code == 400
            assert (await client.get("/auth/invitations", headers=headers)).json() == []
            member_headers = {"Authorization": f"Bearer {accepted.json()['access_token']}"}
            assert (await client.get("/auth/invitations", headers=member_headers)).status_code == 403
            assert (await client.delete(f"/auth/invitations/{first['id']}", headers=member_headers)).status_code == 403

            expiring_email = f"expired-{suffix}@example.com"
            expired = await client.post("/auth/invitations", headers=headers, json={"email": expiring_email})
            assert expired.status_code == 201, expired.text
            async with async_session_maker() as db:
                await db.execute(update(WorkspaceInvitation).where(WorkspaceInvitation.id == expired.json()["id"])
                                 .values(expires_at=datetime.now(UTC) - timedelta(seconds=1)))
                await db.commit()
            invalid = await client.post("/auth/accept-invitation", json={
                "email": expiring_email, "password": token_urlsafe(24),
                "invitation_code": expired.json()["invitation_code"],
            })
            assert invalid.status_code == 400
    finally:
        async with async_session_maker() as db:
            tenant_id = (await db.execute(select(Tenant.id).where(Tenant.name == workspace))).scalar_one_or_none()
            if tenant_id:
                user_ids = list((await db.execute(select(User.id).where(User.tenant_id == tenant_id))).scalars())
                await db.execute(delete(WorkspaceInvitation).where(WorkspaceInvitation.tenant_id == tenant_id))
                await db.execute(delete(AuthSession).where(AuthSession.tenant_id == tenant_id))
                await db.execute(delete(user_roles).where(user_roles.c.user_id.in_(user_ids)))
                await db.execute(delete(Role).where(Role.tenant_id == tenant_id))
                await db.execute(delete(User).where(User.tenant_id == tenant_id))
                await db.execute(delete(Tenant).where(Tenant.id == tenant_id))
                await db.commit()
