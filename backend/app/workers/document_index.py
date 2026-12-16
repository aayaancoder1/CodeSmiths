"""Run committed document indexing jobs against local Qdrant."""

import asyncio
import logging
from datetime import datetime, timezone
from time import perf_counter
from uuid import uuid4
from uuid import UUID

from redis.asyncio import Redis

from app.db.session import async_session_maker
from app.config.config import settings
from app.services.job_queue import JobLeaseLost, claim_document_job, finish_document_job, renew_document_job_lease
from app.services.vector_index import delete_document_vectors, delete_stale_document_vectors, index_chunks, load_indexable_chunks, local_index_clients, local_qdrant_client
from app.graph.provenance import delete_job_graph, index_job_graph

logger = logging.getLogger(__name__)
HEARTBEAT_SECONDS = 60


async def publish_worker_heartbeat() -> None:
    key = f"codesmiths:worker:heartbeat:{uuid4().hex}"
    async with Redis.from_url(settings.REDIS_URL, socket_connect_timeout=2, socket_timeout=2) as redis:
        while True:
            try:
                await redis.set(key, "1", ex=30)
            except Exception:
                logger.warning("Worker heartbeat unavailable")
            await asyncio.sleep(10)


async def keep_job_lease(job_id: UUID, attempts: int) -> None:
    while True:
        await asyncio.sleep(HEARTBEAT_SECONDS)
        async with async_session_maker() as db:
            async with db.begin():
                if not await renew_document_job_lease(db, job_id, attempts):
                    raise JobLeaseLost(job_id)


def check_job_lease(heartbeat: asyncio.Task) -> None:
    if heartbeat.done():
        heartbeat.result()


async def run_once(tenant_id: UUID | None = None) -> bool:
    async with async_session_maker() as db:
        async with db.begin():
            job = await claim_document_job(db, tenant_id)
        if job is None:
            return False
        job_id = job.id
        attempts = job.attempts
        heartbeat = asyncio.create_task(keep_job_lease(job_id, attempts))
        started = perf_counter()
        queue_seconds = max(0.0, (datetime.now(timezone.utc) - job.created_at).total_seconds())
        try:
            if job.job_type == "document_delete":
                client = await asyncio.to_thread(local_qdrant_client)
                check_job_lease(heartbeat)
                await asyncio.to_thread(delete_document_vectors, client, job)
                check_job_lease(heartbeat)
                await asyncio.to_thread(delete_job_graph, job)
            else:
                chunks = await load_indexable_chunks(db, job)
                load_seconds = perf_counter() - started
                if not chunks:
                    raise ValueError("Document has no indexable chunks")
                client, embedder = await asyncio.to_thread(local_index_clients)
                client_seconds = perf_counter() - started - load_seconds
                check_job_lease(heartbeat)
                await asyncio.to_thread(index_chunks, client, embedder, chunks, job)
                vector_seconds = perf_counter() - started - load_seconds - client_seconds
                check_job_lease(heartbeat)
                await asyncio.to_thread(index_job_graph, job, chunks)
                graph_seconds = perf_counter() - started - load_seconds - client_seconds - vector_seconds
                check_job_lease(heartbeat)
                await asyncio.to_thread(delete_stale_document_vectors, client, job)
            check_job_lease(heartbeat)
            await finish_document_job(db, job_id, expected_attempts=attempts)
            await db.commit()
            if job.job_type == "document_index":
                logger.info("index_job job=%s queue_seconds=%.3f db_load_seconds=%.3f client_seconds=%.3f vector_seconds=%.3f graph_seconds=%.3f total_seconds=%.3f",
                            job_id, queue_seconds, load_seconds, client_seconds, vector_seconds, graph_seconds, perf_counter() - started)
        except JobLeaseLost:
            logger.warning("Document indexing job %s lease was lost", job_id)
            await db.rollback()
        except Exception as exc:
            logger.error("Document indexing job %s failed: %s", job_id, type(exc).__name__)
            await db.rollback()
            try:
                await finish_document_job(db, job_id, "Indexing failed; retry scheduled if attempts remain", expected_attempts=attempts)
                await db.commit()
            except JobLeaseLost:
                await db.rollback()
                logger.warning("Document indexing job %s was reclaimed before failure handling", job_id)
        finally:
            heartbeat.cancel()
            await asyncio.gather(heartbeat, return_exceptions=True)
        return True


async def run_forever() -> None:
    heartbeat = asyncio.create_task(publish_worker_heartbeat())
    try:
        while True:
            try:
                worked = await run_once()
            except Exception as exc:
                logger.error("Document worker could not claim or finish a job; retrying: %s", type(exc).__name__)
                await asyncio.sleep(2)
                continue
            if not worked:
                await asyncio.sleep(2)
    finally:
        heartbeat.cancel()
        await asyncio.gather(heartbeat, return_exceptions=True)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(run_forever())
