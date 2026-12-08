"""Retrieve source chunks only after tenant, version, and ACL checks."""

import asyncio
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import PermissionDeniedError
from app.models.document import Chunk, Document, DocumentVersion
from app.permissions.engine import PermissionEngine
from app.repositories.permission import PermissionRepository


# The 14-document synthetic calibration separated observed answerable matches
# (>= 0.672) from four unrelated matches (<= 0.613). This is not a confidence score.
MIN_RETRIEVAL_SCORE = 0.65


def _vector_candidates(query: str, tenant_id: UUID) -> list[tuple[UUID, float]]:
    from qdrant_client import models
    from app.services.vector_index import COLLECTION, local_index_clients
    client, embedder = local_index_clients()
    if not client.collection_exists(COLLECTION):
        return []
    vector = list(embedder.embed([query]))[0].tolist()
    points = client.query_points(
        collection_name=COLLECTION,
        query=vector,
        query_filter=models.Filter(must=[models.FieldCondition(
            key="tenant_id", match=models.MatchValue(value=str(tenant_id)),
        )]),
        limit=30,
        with_payload=True,
    ).points
    candidates = []
    for point in points:
        try:
            if point.score < MIN_RETRIEVAL_SCORE:
                continue
            payload = point.payload or {}
            if payload.get("tenant_id") != str(tenant_id):
                continue
            chunk_id = UUID(str(payload.get("chunk_id")))
            if str(point.id) != str(chunk_id):
                continue
            candidates.append((chunk_id, point.score))
        except (TypeError, ValueError):
            continue
    return candidates


async def search_evidence(db: AsyncSession, tenant_id: UUID, user_id: UUID, query: str, limit: int = 5) -> list[dict]:
    candidates = await asyncio.to_thread(_vector_candidates, query, tenant_id)
    if not candidates:
        return []
    engine = PermissionEngine(PermissionRepository(db))
    access: dict[UUID, bool] = {}
    found = []
    for chunk_id, score in candidates:
        row = (await db.execute(
            select(Chunk, Document)
            .join(DocumentVersion, DocumentVersion.id == Chunk.version_id)
            .join(Document, Document.id == Chunk.document_id)
            .where(
                Chunk.id == chunk_id,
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
        chunk, doc = row
        if doc.id not in access:
            try:
                access[doc.id] = await engine.has_document_access(user_id, doc.id, "read", db)
            except PermissionDeniedError:
                access[doc.id] = False
        if not access[doc.id]:
            continue
        found.append({
            "document_id": doc.id,
            "document_title": doc.title,
            "chunk_id": chunk.id,
            "text": chunk.text,
            "start_offset": chunk.start_offset,
            "end_offset": chunk.end_offset,
            "score": score,
        })
        if len(found) >= limit:
            break
    return found
