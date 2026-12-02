from uuid import uuid4

import pytest
from sqlalchemy import select

from app.connectors.base import ConnectorDocument
from app.core.context import set_current_tenant_id
from app.db.session import async_session_maker
from app.models.auth import Tenant
from app.models.job import Job
from app.services.ingestion import IngestionService
from app.services.vector_index import load_indexable_chunks


@pytest.mark.asyncio
async def test_indexing_rejects_cross_tenant_and_inactive_versions():
    async with async_session_maker() as db:
        try:
            async with db.begin():
                tenant = Tenant(name=f"vector-{uuid4()}")
                db.add(tenant)
                await db.flush()
                set_current_tenant_id(tenant.id)
                doc = await IngestionService(db).ingest_connector_document(
                    ConnectorDocument(source_id="fixture", title="fixture.txt", content=b"A unique isolated document", mime_type="text/plain", file_extension=".txt"),
                    "upload",
                )
                job = (await db.execute(select(Job).where(Job.document_id == doc.id))).scalar_one()
                chunks = await load_indexable_chunks(db, job)
                assert chunks and all(chunk.tenant_id == tenant.id and chunk.document_id == doc.id for chunk in chunks)
                job.tenant_id = uuid4()
                await db.flush()
                with pytest.raises(ValueError):
                    await load_indexable_chunks(db, job)
                job.tenant_id = tenant.id
                doc.is_active = False
                await db.flush()
                with pytest.raises(ValueError):
                    await load_indexable_chunks(db, job)
                await db.rollback()
        finally:
            set_current_tenant_id(None)
