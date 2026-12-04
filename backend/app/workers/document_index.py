"""Run committed document indexing jobs against local Qdrant."""

import asyncio
import logging
from uuid import UUID

from app.db.session import async_session_maker
from app.services.job_queue import claim_document_job, finish_document_job
from app.services.vector_index import delete_document_vectors, delete_stale_document_vectors, index_chunks, load_indexable_chunks, local_index_clients, local_qdrant_client
from app.graph.provenance import delete_job_graph, index_job_graph

logger = logging.getLogger(__name__)


async def run_once(tenant_id: UUID | None = None) -> bool:
    async with async_session_maker() as db:
        async with db.begin():
            job = await claim_document_job(db, tenant_id)
        if job is None:
            return False
        job_id = job.id
        try:
            if job.job_type == "document_delete":
                client = await asyncio.to_thread(local_qdrant_client)
                await asyncio.to_thread(delete_document_vectors, client, job)
                await asyncio.to_thread(delete_job_graph, job)
            else:
                chunks = await load_indexable_chunks(db, job)
                if not chunks:
                    raise ValueError("Document has no indexable chunks")
                client, embedder = await asyncio.to_thread(local_index_clients)
                await asyncio.to_thread(index_chunks, client, embedder, chunks, job)
                await asyncio.to_thread(index_job_graph, job, chunks)
                await asyncio.to_thread(delete_stale_document_vectors, client, job)
            await finish_document_job(db, job_id)
            await db.commit()
        except Exception:
            logger.exception("Document indexing job %s failed", job_id)
            await db.rollback()
            await finish_document_job(db, job_id, "Indexing failed; retry scheduled if attempts remain")
            await db.commit()
        return True


async def run_forever() -> None:
    while True:
        try:
            worked = await run_once()
        except Exception:
            logger.exception("Document worker could not claim or finish a job; retrying")
            await asyncio.sleep(2)
            continue
        if not worked:
            await asyncio.sleep(2)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(run_forever())
