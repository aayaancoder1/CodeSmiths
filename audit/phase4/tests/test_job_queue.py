from uuid import uuid4
from datetime import datetime, timedelta, timezone

import pytest
from app.db.session import async_session_maker
from app.models.auth import Tenant
from app.models.job import Job
from app.services.job_queue import JobLeaseLost, claim_document_job, finish_document_job, renew_document_job_lease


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


@pytest.mark.asyncio
async def test_expired_worker_lease_is_reclaimed():
    async with async_session_maker() as db:
        async with db.begin():
            tenant = Tenant(name=f"lease-{uuid4()}")
            db.add(tenant)
            await db.flush()
            job = Job(tenant_id=tenant.id, job_type="document_index", status="pending")
            db.add(job)
            await db.flush()
            await claim_document_job(db, tenant.id)
            job.lease_until = datetime.now(timezone.utc) - timedelta(seconds=1)
            await db.flush()
            reclaimed = await claim_document_job(db, tenant.id)
            assert reclaimed.id == job.id and reclaimed.attempts == 2 and reclaimed.status == "running"
            await finish_document_job(db, job.id)
            assert job.status == "completed" and job.lease_until is None
            await db.rollback()


@pytest.mark.asyncio
async def test_stale_worker_cannot_renew_or_finish_reclaimed_job():
    async with async_session_maker() as db:
        async with db.begin():
            tenant = Tenant(name=f"fenced-lease-{uuid4()}")
            db.add(tenant)
            await db.flush()
            job = Job(tenant_id=tenant.id, job_type="document_index", status="pending")
            db.add(job)
            await db.flush()

            await claim_document_job(db, tenant.id)
            assert await renew_document_job_lease(db, job.id, 1)
            job.lease_until = datetime.now(timezone.utc) - timedelta(seconds=1)
            await db.flush()
            assert not await renew_document_job_lease(db, job.id, 1)
            await claim_document_job(db, tenant.id)
            assert job.attempts == 2
            assert not await renew_document_job_lease(db, job.id, 1)
            with pytest.raises(JobLeaseLost):
                await finish_document_job(db, job.id, expected_attempts=1)
            await finish_document_job(db, job.id, expected_attempts=2)
            assert job.status == "completed"
            await db.rollback()
