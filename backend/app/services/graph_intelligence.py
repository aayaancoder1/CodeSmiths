"""Graph-assisted source lookup, with PostgreSQL as the authorization authority."""

import asyncio
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import PermissionDeniedError
from app.graph.provenance import extract_supported_relations, graph_driver, related_passages
from app.models.document import Chunk, Document, DocumentVersion
from app.permissions.engine import PermissionEngine
from app.repositories.permission import PermissionRepository


def _graph_candidates(tenant_id: UUID, query: str) -> list[dict]:
    with graph_driver() as driver:
        return related_passages(driver, tenant_id, query)


async def search_graph_evidence(db: AsyncSession, tenant_id: UUID, user_id: UUID, query: str, limit: int = 5) -> list[dict]:
    candidates = await asyncio.to_thread(_graph_candidates, tenant_id, query)
    engine = PermissionEngine(PermissionRepository(db))
    access: dict[UUID, bool] = {}
    found = []
    for candidate in candidates:
        try:
            chunk_id = UUID(candidate["chunk_id"])
            document_id = UUID(candidate["document_id"])
        except (KeyError, TypeError, ValueError):
            continue
        row = (await db.execute(
            select(Chunk, Document, DocumentVersion)
            .join(DocumentVersion, DocumentVersion.id == Chunk.version_id)
            .join(Document, Document.id == Chunk.document_id)
            .where(
                Chunk.id == chunk_id,
                Chunk.document_id == document_id,
                Chunk.tenant_id == tenant_id,
                DocumentVersion.tenant_id == tenant_id,
                DocumentVersion.is_active.is_(True),
                DocumentVersion.version_number == Document.current_version,
                Document.tenant_id == tenant_id,
                Document.is_active.is_(True),
            )
        )).one_or_none()
        if row is None:
            continue
        chunk, document, version = row
        if version.version_number != candidate.get("version"):
            continue
        # A graph edge is useful only if its claimed quote is still in the active passage.
        relation = next((relation for relation in extract_supported_relations(chunk.text)
                         if relation.quote == candidate.get("quote")
                         and relation.predicate == candidate.get("predicate")
                         and relation.source.casefold() == str(candidate.get("source", "")).casefold()
                         and relation.target.casefold() == str(candidate.get("target", "")).casefold()
                         and chunk.start_offset + relation.start_offset == candidate.get("start_offset")), None)
        if relation is None:
            continue
        if document.id not in access:
            try:
                access[document.id] = await engine.has_document_access(user_id, document.id, "read", db)
            except PermissionDeniedError:
                access[document.id] = False
        if not access[document.id]:
            continue
        found.append({
            "document_id": document.id,
            "document_title": document.title,
            "chunk_id": chunk.id,
            "text": chunk.text,
            "start_offset": chunk.start_offset,
            "end_offset": chunk.end_offset,
            "relationship": relation.predicate,
            "source_entity": relation.source,
            "related_entity": relation.target,
            "supporting_quote": relation.quote,
            "version": version.version_number,
        })
        if len(found) >= limit:
            break
    return found
