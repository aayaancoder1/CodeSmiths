"""A member cannot inspect another member's document processing metadata."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import httpx
import pytest
from sqlalchemy import delete

from app.config.config import settings
from app.db.session import async_session_maker
from app.main import app
from app.models.auth import AuthSession, Tenant, User
from app.models.document import Document
from app.models.job import Job
from app.models.permission import Permission
from app.services.auth_tokens import issue_token


@pytest.mark.asyncio
async def test_job_metadata_requires_document_acl():
    assert settings.POSTGRES_HOST in {"127.0.0.1", "localhost"} and settings.POSTGRES_PORT == 15432
    async with async_session_maker() as db:
        tenant = Tenant(name=f"job-acl-{uuid4()}")
        db.add(tenant)
        await db.flush()
        users = [User(tenant_id=tenant.id, email=f"{uuid4()}@example.com", password_hash="unused") for _ in range(2)]
        db.add_all(users)
        await db.flush()
        sessions = [AuthSession(tenant_id=tenant.id, user_id=user.id, expires_at=datetime.now(UTC) + timedelta(minutes=10)) for user in users]
        db.add_all(sessions)
        doc = Document(tenant_id=tenant.id, title="private.txt", source="test")
        db.add(doc)
        await db.flush()
        job = Job(tenant_id=tenant.id, document_id=doc.id, version=1, job_type="document_index", status="pending")
        db.add_all([job, Permission(tenant_id=tenant.id, document_id=doc.id, user_id=users[0].id, level="write")])
        await db.commit()
        headers = [{"Authorization": "Bearer " + issue_token(user.id, session.id, session.expires_at)} for user, session in zip(users, sessions)]
        try:
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test.local") as client:
                own = await client.get(f"/jobs/{job.id}", headers=headers[0])
                assert own.status_code == 200, own.text
                assert any(item["id"] == str(job.id) for item in (await client.get("/jobs/status", headers=headers[0])).json())
                for params in ({"skip": -1}, {"limit": 0}, {"limit": 1000000}):
                    assert (await client.get("/jobs/status", headers=headers[0], params=params)).status_code == 422
                assert (await client.get(f"/jobs/{job.id}", headers=headers[1])).status_code == 404
                assert all(item["id"] != str(job.id) for item in (await client.get("/jobs/status", headers=headers[1])).json())
                job.status = "failed"
                job.attempts = 3
                job.error_message = "Synthetic worker failure"
                await db.commit()
                assert (await client.post(f"/jobs/{job.id}/retry", headers=headers[1])).status_code == 404
                retried = await client.post(f"/jobs/{job.id}/retry", headers=headers[0])
                assert retried.status_code == 200 and retried.json()["status"] == "pending" and retried.json()["attempts"] == 0, retried.text
                assert (await client.post(f"/jobs/{job.id}/retry", headers=headers[0])).status_code == 409
        finally:
            await db.execute(delete(Permission).where(Permission.document_id == doc.id))
            await db.execute(delete(Job).where(Job.id == job.id))
            await db.execute(delete(Document).where(Document.id == doc.id))
            await db.execute(delete(AuthSession).where(AuthSession.tenant_id == tenant.id))
            await db.execute(delete(User).where(User.tenant_id == tenant.id))
            await db.execute(delete(Tenant).where(Tenant.id == tenant.id))
            await db.commit()
