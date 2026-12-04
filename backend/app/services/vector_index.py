"""Index committed document chunks with local embeddings."""

from pathlib import Path

from fastembed import TextEmbedding
from qdrant_client import QdrantClient, models
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.config import settings
from app.models.document import Chunk, Document, DocumentVersion
from app.models.job import Job

COLLECTION = "codesmiths_chunks_v1"
MODEL = "BAAI/bge-small-en-v1.5"
DIMENSIONS = 384


def index_chunks(client: QdrantClient, embedder: TextEmbedding, chunks: list[Chunk], job: Job) -> None:
    if not chunks:
        return
    if not client.collection_exists(COLLECTION):
        client.create_collection(COLLECTION, vectors_config=models.VectorParams(size=DIMENSIONS, distance=models.Distance.COSINE))
    vectors = list(embedder.embed([chunk.text for chunk in chunks]))
    if len(vectors) != len(chunks) or any(len(vector) != DIMENSIONS for vector in vectors):
        raise ValueError("Embedding model returned an unexpected number or size of vectors")
    client.upsert(
        collection_name=COLLECTION,
        wait=True,
        points=[models.PointStruct(
            id=str(chunk.id), vector=vector.tolist(),
            payload={
                "tenant_id": str(job.tenant_id),
                "document_id": str(job.document_id),
                "version": job.version,
                "chunk_id": str(chunk.id),
            },
        ) for chunk, vector in zip(chunks, vectors)],
    )


def delete_document_vectors(client: QdrantClient, job: Job) -> None:
    if not client.collection_exists(COLLECTION):
        return
    client.delete(
        collection_name=COLLECTION,
        points_selector=models.FilterSelector(filter=models.Filter(must=[
            models.FieldCondition(key="tenant_id", match=models.MatchValue(value=str(job.tenant_id))),
            models.FieldCondition(key="document_id", match=models.MatchValue(value=str(job.document_id))),
        ])),
        wait=True,
    )


def delete_stale_document_vectors(client: QdrantClient, job: Job) -> None:
    """Retire prior version points after the replacement version was indexed."""
    if job.version <= 1 or not client.collection_exists(COLLECTION):
        return
    client.delete(
        collection_name=COLLECTION,
        points_selector=models.FilterSelector(filter=models.Filter(
            must=[
                models.FieldCondition(key="tenant_id", match=models.MatchValue(value=str(job.tenant_id))),
                models.FieldCondition(key="document_id", match=models.MatchValue(value=str(job.document_id))),
            ],
            must_not=[models.FieldCondition(key="version", match=models.MatchValue(value=job.version))],
        )),
        wait=True,
    )


async def load_indexable_chunks(db: AsyncSession, job: Job) -> list[Chunk]:
    """Reject a stale or cross-tenant job before any vector write."""
    row = (await db.execute(
        select(DocumentVersion.id)
        .join(Document, Document.id == DocumentVersion.document_id)
        .where(
            Document.id == job.document_id,
            Document.tenant_id == job.tenant_id,
            Document.is_active.is_(True),
            Document.current_version == job.version,
            DocumentVersion.tenant_id == job.tenant_id,
            DocumentVersion.version_number == job.version,
            DocumentVersion.is_active.is_(True),
        )
    )).scalar_one_or_none()
    if row is None:
        raise ValueError("Document version is absent, inactive, or outside the job tenant")
    return list((await db.execute(
        select(Chunk).where(
            Chunk.tenant_id == job.tenant_id,
            Chunk.document_id == job.document_id,
            Chunk.version_id == row,
        ).order_by(Chunk.chunk_number)
    )).scalars())


def local_index_clients() -> tuple[QdrantClient, TextEmbedding]:
    cache = Path(settings.EMBEDDING_CACHE_DIR) if settings.EMBEDDING_CACHE_DIR else Path(settings.STORAGE_DIR) / "model-cache"
    cache.mkdir(parents=True, exist_ok=True)
    return local_qdrant_client(), TextEmbedding(model_name=MODEL, cache_dir=str(cache))


def local_qdrant_client() -> QdrantClient:
    return QdrantClient(url=settings.QDRANT_URL, timeout=30)
