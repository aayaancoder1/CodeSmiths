from uuid import uuid4

import pytest
from app.db.session import async_session_maker
from app.models.auth import Tenant
from app.models.job import Job
from app.services.job_queue import claim_document_job, finish_document_job


@pytest.mark.asyncio
async def test_claim_retry_and_terminal_failure():
    async with async_session_maker() as db:
        async with db.begin():
            tenant = Tenant(name=f"queue-{uuid4()}")
            db.add(tenant)
            await db.flush()
            job = Job(tenant_id=tenant.id, job_type="document_index", status="pending")
            db.add(job)
            await db.flush()
            claimed = await claim_document_job(db, tenant.id)
            assert claimed.id == job.id and claimed.attempts == 1 and claimed.lease_until
            assert await claim_document_job(db, tenant.id) is None
            await finish_document_job(db, job.id, "temporary error")
            assert job.status == "pending" and job.run_after and job.lease_until is None
            job.run_after = None
            await db.flush()
            await claim_document_job(db, tenant.id)
            await finish_document_job(db, job.id, "temporary error")
            job.run_after = None
            await db.flush()
            await claim_document_job(db, tenant.id)
            await finish_document_job(db, job.id, "permanent error")
            assert job.status == "failed" and job.attempts == 3
            assert await claim_document_job(db, tenant.id) is None
            job.status = "pending"
            job.attempts = 0
            await db.flush()
            await claim_document_job(db, tenant.id)
            await finish_document_job(db, job.id)
            assert job.status == "completed" and await claim_document_job(db, tenant.id) is None
            await db.rollback()
