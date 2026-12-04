"""Compare synthetic local data before and after an isolated cold restore."""

import hashlib
import json
from pathlib import Path

import psycopg
from psycopg import sql
from neo4j import GraphDatabase
from qdrant_client import QdrantClient, models

from app.config.config import settings


def storage_fingerprint() -> tuple[int, str]:
    root = Path(settings.STORAGE_DIR)
    digest = hashlib.sha256()
    files = sorted(path for path in root.rglob("*") if path.is_file())
    for path in files:
        digest.update(str(path.relative_to(root)).encode())
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return len(files), digest.hexdigest()


with psycopg.connect(settings.SYNC_DATABASE_URL) as connection:
    with connection.cursor() as cursor:
        database = {}
        for table in ("tenants", "users", "documents", "document_versions", "chunks", "permissions"):
            cursor.execute(sql.SQL("SELECT count(*) FROM {}").format(sql.Identifier(table)))
            database[table] = cursor.fetchone()[0]
        cursor.execute("""
            SELECT c.id::text, c.document_id::text, c.tenant_id::text, v.version_number, c.text
            FROM chunks c JOIN document_versions v ON v.id = c.version_id
        """)
        chunks = {row[0]: row[1:] for row in cursor.fetchall()}
        cursor.execute("""
            SELECT count(*) FROM permissions p JOIN documents d ON d.id = p.document_id
            WHERE p.tenant_id <> d.tenant_id
        """)
        if cursor.fetchone()[0]:
            raise RuntimeError("A restored document permission has the wrong workspace")

qdrant = QdrantClient(url=settings.QDRANT_URL, timeout=10)
vectors = {
    collection.name: qdrant.count(collection.name, exact=True).count
    for collection in qdrant.get_collections().collections
}
search_checks = 0
for collection_name in vectors:
    points, offset = qdrant.scroll(collection_name, limit=256, with_payload=True, with_vectors=True)
    while True:
        for point in points:
            payload = point.payload or {}
            chunk = chunks.get(payload.get("chunk_id"))
            if not chunk or tuple(chunk[:3]) != (
                payload.get("document_id"), payload.get("tenant_id"), payload.get("version")
            ):
                raise RuntimeError("A restored vector has invalid document provenance")
        if points:
            sample = points[0]
            results = qdrant.query_points(
                collection_name, query=sample.vector,
                query_filter=models.Filter(must=[models.FieldCondition(
                    key="tenant_id", match=models.MatchValue(value=sample.payload["tenant_id"])
                )]), limit=5,
            ).points
            if not results or any(hit.payload["tenant_id"] != sample.payload["tenant_id"] for hit in results):
                raise RuntimeError("Restored vector search did not respect the workspace filter")
            search_checks += 1
        if offset is None:
            break
        points, offset = qdrant.scroll(collection_name, offset=offset, limit=256, with_payload=True, with_vectors=True)
with GraphDatabase.driver(settings.NEO4J_URI, auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)) as graph:
    with graph.session() as session:
        nodes = session.run("MATCH (n) RETURN count(n) AS total").single()["total"]
        relationships = session.run("MATCH ()-[r]->() RETURN count(r) AS total").single()["total"]
        for row in session.run("MATCH ()-[r:SUPPORTED_RELATION]->() RETURN r.document_id AS document_id, r.tenant_id AS tenant_id, r.chunk_id AS chunk_id, r.version AS version, r.quote AS quote"):
            chunk = chunks.get(row["chunk_id"])
            if not chunk or tuple(chunk[:3]) != (row["document_id"], row["tenant_id"], row["version"]) or row["quote"] not in chunk[3]:
                raise RuntimeError("A restored graph relationship lacks source passage provenance")

file_count, storage_sha256 = storage_fingerprint()
print(json.dumps({
    "database": database,
    "storage_files": file_count,
    "storage_sha256": storage_sha256,
    "vectors": vectors,
    "search_checks": search_checks,
    "graph_nodes": nodes,
    "graph_relationships": relationships,
}, sort_keys=True))
