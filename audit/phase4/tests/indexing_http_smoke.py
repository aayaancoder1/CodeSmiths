"""Run against the disposable local API and isolated PostgreSQL/Qdrant services."""

import asyncio
import os
from pathlib import Path
from secrets import token_urlsafe
from uuid import UUID, uuid4

import httpx
from qdrant_client import QdrantClient, models

os.environ.setdefault("EMBEDDING_CACHE_DIR", str(Path("audit/phase1/model-cache").resolve()))

from app.config.config import settings
from app.services.vector_index import COLLECTION, MODEL
from app.workers.document_index import run_once
from fastembed import TextEmbedding

base = os.getenv("P4_API_BASE_URL", "http://127.0.0.1:18002")
suffix = uuid4().hex
with asyncio.Runner() as runner, httpx.Client(base_url=base, timeout=60) as http:
    registration = http.post("/auth/register", json={
        "email": f"index-{suffix}@example.com",
        "password": token_urlsafe(24),
        "workspace_name": f"Index fixture {suffix}",
    })
    assert registration.status_code == 201, registration.text
    token = registration.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    tenant_id = UUID(http.get("/auth/me", headers=headers).json()["workspace_id"])
    upload = http.post("/documents/upload", headers=headers, files={
        "file": ("handbook.txt", b"The lunar deployment handbook requires a blue release marker.", "text/plain"),
    })
    assert upload.status_code == 201, upload.text
    job_id = upload.json()["indexing_job_id"]
    assert upload.json()["indexing_status"] == "pending"
    assert runner.run(run_once(tenant_id)) is True
    status = http.get(f"/jobs/{job_id}", headers=headers)
    assert status.status_code == 200 and status.json()["status"] == "completed", status.text
    vector = list(TextEmbedding(model_name=MODEL, cache_dir=settings.EMBEDDING_CACHE_DIR).embed(["blue release marker"]))[0].tolist()
    qdrant = QdrantClient(url=settings.QDRANT_URL)
    points = qdrant.query_points(
        collection_name=COLLECTION, query=vector,
        query_filter=models.Filter(must=[models.FieldCondition(key="tenant_id", match=models.MatchValue(value=str(tenant_id)))]),
        limit=3, with_payload=True,
    ).points
    assert any(point.payload["document_id"] == upload.json()["document_id"] for point in points)
    own = http.post("/api/search", json={"query": "What is the blue release marker?"}, headers=headers)
    assert own.status_code == 200 and any(item["document_id"] == upload.json()["document_id"] for item in own.json()), own.text
    assert http.post("/api/search", json={"query": "blue release marker"}).status_code == 401
    other = http.post("/auth/register", json={
        "email": f"other-index-{suffix}@example.com",
        "password": token_urlsafe(24),
        "workspace_name": f"Other index fixture {suffix}",
    })
    assert other.status_code == 201, other.text
    other_headers = {"Authorization": f"Bearer {other.json()['access_token']}"}
    assert http.post("/api/search", json={"query": "blue release marker"}, headers=other_headers).json() == []
    deleted = http.delete(f"/documents/{upload.json()['document_id']}", headers=headers)
    assert deleted.status_code == 200, deleted.text
    assert http.post("/api/search", json={"query": "blue release marker"}, headers=headers).json() == []
    jobs = http.get("/jobs/status", headers=headers).json()
    cleanup = next(job for job in jobs if job["job_type"] == "document_delete" and job["document_id"] == upload.json()["document_id"])
    assert cleanup["status"] == "pending"
    assert runner.run(run_once(tenant_id)) is True
    assert http.get(f"/jobs/{cleanup['id']}", headers=headers).json()["status"] == "completed"
    remaining = qdrant.scroll(collection_name=COLLECTION, scroll_filter=models.Filter(must=[
        models.FieldCondition(key="tenant_id", match=models.MatchValue(value=str(tenant_id))),
        models.FieldCondition(key="document_id", match=models.MatchValue(value=upload.json()["document_id"])),
    ]), limit=10)[0]
    assert remaining == []
    print("Upload, index, ACL-safe search, immediate delete hiding, and durable vector cleanup passed.")
