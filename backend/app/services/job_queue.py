"""Durable claims for document indexing jobs."""

from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy import or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.job import Job

MAX_ATTEMPTS = 3
LEASE = timedelta(minutes=5)


class JobLeaseLost(Exception):
    """The job was reclaimed or its lease expired before completion."""


async def claim_document_job(db: AsyncSession, tenant_id: UUID | None = None) -> Job | None:
    now = datetime.now(timezone.utc)
    filters = [Job.job_type.in_(("document_index", "document_delete")), Job.attempts < MAX_ATTEMPTS]
    if tenant_id is not None:
        filters.append(Job.tenant_id == tenant_id)
    job = (await db.execute(
        select(Job)
        .where(
            *filters,
            or_(
                (Job.status == "pending") & or_(Job.run_after.is_(None), Job.run_after <= now),
                (Job.status == "running") & (Job.lease_until <= now),
            ),
        )
        .order_by(Job.created_at, Job.id)
        .with_for_update(skip_locked=True)
        .limit(1)
    )).scalar_one_or_none()
    if job is None:
        return None
    job.status = "running"
    job.attempts += 1
    job.lease_until = now + LEASE
    job.error_message = None
    await db.flush()
    return job


async def renew_document_job_lease(db: AsyncSession, job_id: UUID, attempts: int) -> bool:
    now = datetime.now(timezone.utc)
    result = await db.execute(
        update(Job)
        .where(Job.id == job_id, Job.status == "running", Job.attempts == attempts, Job.lease_until > now)
        .values(lease_until=now + LEASE)
    )
    return result.rowcount == 1


async def finish_document_job(
    db: AsyncSession, job_id: UUID, error: str | None = None, expected_attempts: int | None = None
) -> None:
    job = (await db.execute(select(Job).where(Job.id == job_id).with_for_update().execution_options(populate_existing=True))).scalar_one()
    if expected_attempts is not None and (
        job.status != "running" or job.attempts != expected_attempts
        or job.lease_until is None or job.lease_until <= datetime.now(timezone.utc)
    ):
        raise JobLeaseLost(job_id)
    job.lease_until = None
    if error is None:
        job.status = "completed"
        job.run_after = None
        job.error_message = None
    else:
        job.status = "failed" if job.attempts >= MAX_ATTEMPTS else "pending"
        job.run_after = None if job.status == "failed" else datetime.now(timezone.utc) + timedelta(seconds=30 * 2 ** (job.attempts - 1))
        job.error_message = error[:2000]
    await db.flush()
