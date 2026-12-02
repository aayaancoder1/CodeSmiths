from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

from fastembed import TextEmbedding
from qdrant_client import QdrantClient, models

from app.config.config import settings
from app.services.vector_index import COLLECTION, MODEL, index_chunks


def test_real_local_embedding_reaches_tenant_filtered_qdrant():
    client = QdrantClient(url=settings.QDRANT_URL, timeout=30)
    embedder = TextEmbedding(model_name=MODEL, cache_dir=str(Path("audit/phase1/model-cache")))
    tenant_id, document_id, chunk_id = uuid4(), uuid4(), uuid4()
    chunk = SimpleNamespace(id=chunk_id, text="The isolated test handbook explains the lunar deployment process.")
    job = SimpleNamespace(tenant_id=tenant_id, document_id=document_id, version=1)
    try:
        index_chunks(client, embedder, [chunk], job)
        vector = list(embedder.embed(["lunar deployment handbook"]))[0].tolist()
        own = client.query_points(
            collection_name=COLLECTION, query=vector,
            query_filter=models.Filter(must=[models.FieldCondition(key="tenant_id", match=models.MatchValue(value=str(tenant_id)))]),
            limit=3, with_payload=True,
        ).points
        other = client.query_points(
            collection_name=COLLECTION, query=vector,
            query_filter=models.Filter(must=[models.FieldCondition(key="tenant_id", match=models.MatchValue(value=str(uuid4())))]),
            limit=3,
        ).points
        assert any(str(point.id) == str(chunk_id) and point.payload["document_id"] == str(document_id) for point in own)
        assert other == []
    finally:
        if client.collection_exists(COLLECTION):
            client.delete(collection_name=COLLECTION, points_selector=models.PointIdsList(points=[str(chunk_id)]), wait=True)
