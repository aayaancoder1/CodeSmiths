from uuid import uuid4

import pytest

from app.connectors.base import ConnectorDocument
from app.core.context import set_current_tenant_id
from app.db.session import async_session_maker
from app.models.auth import Tenant, User
from app.models.permission import Permission
from app.repositories.document import DocumentRepository
from app.services.graph_intelligence import search_graph_evidence
from app.services.ingestion import IngestionService


@pytest.mark.asyncio
async def test_graph_rechecks_quote_version_and_document_acl(monkeypatch):
    async with async_session_maker() as db:
        try:
            async with db.begin():
                tenant = Tenant(name=f"graph-{uuid4()}")
                db.add(tenant)
                await db.flush()
                set_current_tenant_id(tenant.id)
                owner = User(tenant_id=tenant.id, email=f"{uuid4()}@example.com", password_hash="unused")
                outsider = User(tenant_id=tenant.id, email=f"{uuid4()}@example.com", password_hash="unused")
                db.add_all([owner, outsider])
                await db.flush()
                doc = await IngestionService(db).ingest_connector_document(
                    ConnectorDocument(source_id="graph", title="graph.txt", content=b"Orion depends on Atlas.", mime_type="text/plain", file_extension=".txt"),
                    "upload",
                )
                version = await DocumentRepository(db).get_active_version(doc.id)
                chunk = (await DocumentRepository(db).get_chunks_for_version(version.id))[0]
                db.add(Permission(tenant_id=tenant.id, document_id=doc.id, user_id=owner.id, level="read"))
                await db.flush()
                candidate = {
                    "chunk_id": str(chunk.id), "document_id": str(doc.id), "version": 1,
                    "source": "Orion", "target": "Atlas", "predicate": "DEPENDS_ON",
                    "quote": "Orion depends on Atlas", "start_offset": chunk.start_offset,
                }
                monkeypatch.setattr("app.services.graph_intelligence._graph_candidates", lambda tenant_id, query: [candidate])
                assert [item["chunk_id"] for item in await search_graph_evidence(db, tenant.id, owner.id, "Orion")] == [chunk.id]
                assert await search_graph_evidence(db, tenant.id, outsider.id, "Orion") == []
                candidate["quote"] = "Orion owns Atlas"
                assert await search_graph_evidence(db, tenant.id, owner.id, "Orion") == []
                candidate["quote"] = "Orion depends on Atlas"
                doc.is_active = False
                await db.flush()
                assert await search_graph_evidence(db, tenant.id, owner.id, "Orion") == []
                await db.rollback()
        finally:
            set_current_tenant_id(None)
