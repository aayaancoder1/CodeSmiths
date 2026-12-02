from uuid import uuid4

import pytest
from sqlalchemy import select

from app.connectors.base import ConnectorDocument
from app.core.context import set_current_tenant_id
from app.db.session import async_session_maker
from app.models.auth import Tenant
from app.models.job import Job
from app.services.ingestion import IngestionService


@pytest.mark.asyncio
async def test_manual_uploads_with_same_title_create_separate_documents():
    async with async_session_maker() as db:
        try:
            async with db.begin():
                tenant = Tenant(name=f"same-title-{uuid4()}")
                db.add(tenant)
                await db.flush()
                set_current_tenant_id(tenant.id)
                service = IngestionService(db)
                first = ConnectorDocument(source_id="first.txt", title="notes.txt", content=b"First unique note", mime_type="text/plain", file_extension=".txt")
                second = ConnectorDocument(source_id="second.txt", title="notes.txt", content=b"Second unique note", mime_type="text/plain", file_extension=".txt")
                one = await service.ingest_connector_document(first, "upload")
                two = await service.ingest_connector_document(second, "upload")
                assert one.id != two.id
                assert one.current_version == two.current_version == 1
                jobs = list((await db.execute(select(Job).where(Job.tenant_id == tenant.id))).scalars())
                assert len(jobs) == 2 and all(job.status == "pending" for job in jobs)
                await db.rollback()
        finally:
            set_current_tenant_id(None)
