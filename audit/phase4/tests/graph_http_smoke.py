"""Exercise the disposable Linux API, worker, PostgreSQL, Qdrant, and Neo4j."""

import time
from secrets import token_urlsafe
from uuid import uuid4

import httpx

base = "http://127.0.0.1:18002"
suffix = uuid4().hex


def wait_job(client, headers, job_id):
    deadline = time.monotonic() + 180
    while time.monotonic() < deadline:
        response = client.get(f"/jobs/{job_id}", headers=headers)
        assert response.status_code == 200, response.text
        status = response.json()["status"]
        if status == "completed":
            return
        if status == "failed":
            raise AssertionError(f"Worker job failed: {response.json().get('error_message')}")
        time.sleep(2)
    raise AssertionError("Worker job did not complete within three minutes")


with httpx.Client(base_url=base, timeout=30) as client:
    account = client.post("/auth/register", json={
        "email": f"graph-{suffix}@example.com", "password": token_urlsafe(24),
        "workspace_name": f"Graph fixture {suffix}",
    })
    assert account.status_code == 201, account.text
    headers = {"Authorization": f"Bearer {account.json()['access_token']}"}
    uploaded = client.post("/documents/upload", headers=headers, files={
        "file": ("relations.txt", b"Orion depends on Atlas. Atlas uses Apollo.", "text/plain"),
    })
    assert uploaded.status_code == 201, uploaded.text
    document_id = uploaded.json()["document_id"]
    wait_job(client, headers, uploaded.json()["indexing_job_id"])
    graph = client.get("/api/graph", headers=headers, params={"query": "Orion"})
    assert graph.status_code == 200, graph.text
    assert any(edge["relationship"] == "DEPENDS_ON" and edge["document_id"] == document_id and edge["quote"] == "Orion depends on Atlas" for edge in graph.json()["edges"])
    assert client.get("/api/graph", params={"query": "Orion"}).status_code == 401
    other = client.post("/auth/register", json={
        "email": f"other-graph-{suffix}@example.com", "password": token_urlsafe(24),
        "workspace_name": f"Other graph fixture {suffix}",
    })
    assert other.status_code == 201, other.text
    other_headers = {"Authorization": f"Bearer {other.json()['access_token']}"}
    assert client.get("/api/graph", headers=other_headers, params={"query": "Orion"}).json()["edges"] == []
    assert client.delete(f"/documents/{document_id}", headers=headers).status_code == 200
    assert client.get("/api/graph", headers=headers, params={"query": "Orion"}).json()["edges"] == []
    print("Graph upload, provenance, tenant isolation, and immediate delete hiding passed.")
