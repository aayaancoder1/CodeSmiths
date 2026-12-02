from uuid import uuid4

import pytest

from app.connectors.base import ConnectorDocument
from app.core.context import set_current_tenant_id
from app.db.session import async_session_maker
from app.models.auth import Tenant, User
from app.models.permission import Permission
from app.repositories.document import DocumentRepository
from app.services.evidence_search import search_evidence
from app.services.ingestion import IngestionService


@pytest.mark.asyncio
async def test_source_text_requires_document_acl_within_same_tenant(monkeypatch):
    async with async_session_maker() as db:
        try:
            async with db.begin():
                tenant = Tenant(name=f"evidence-{uuid4()}")
                db.add(tenant)
                await db.flush()
                set_current_tenant_id(tenant.id)
                owner = User(tenant_id=tenant.id, email=f"{uuid4()}@example.com", password_hash="unused")
                outsider = User(tenant_id=tenant.id, email=f"{uuid4()}@example.com", password_hash="unused")
                db.add_all([owner, outsider])
                await db.flush()
                doc = await IngestionService(db).ingest_connector_document(
                    ConnectorDocument(source_id="fixture", title="private.txt", content=b"Private source passage", mime_type="text/plain", file_extension=".txt"),
                    "upload",
                )
                version = await DocumentRepository(db).get_active_version(doc.id)
                chunk = (await DocumentRepository(db).get_chunks_for_version(version.id))[0]
                db.add(Permission(tenant_id=tenant.id, document_id=doc.id, user_id=owner.id, level="read"))
                await db.flush()
                monkeypatch.setattr("app.services.evidence_search._vector_candidates", lambda query, tenant_id: [(chunk.id, 0.9)])
                assert [item["chunk_id"] for item in await search_evidence(db, tenant.id, owner.id, "private")] == [chunk.id]
                assert await search_evidence(db, tenant.id, outsider.id, "private") == []
                doc.is_active = False
                await db.flush()
                assert await search_evidence(db, tenant.id, owner.id, "private") == []
                await db.rollback()
        finally:
            set_current_tenant_id(None)
