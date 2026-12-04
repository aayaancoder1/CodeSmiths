"""Verify authorized replacement, history, preview, and stale search removal."""

import time
from secrets import token_urlsafe
from uuid import uuid4

import httpx

suffix = uuid4().hex


def wait(client, headers, job_id):
    deadline = time.monotonic() + 180
    while time.monotonic() < deadline:
        response = client.get(f"/jobs/{job_id}", headers=headers)
        assert response.status_code == 200, response.text
        if response.json()["status"] == "completed":
            return
        assert response.json()["status"] != "failed", response.text
        time.sleep(2)
    raise AssertionError("Indexing did not finish")


with httpx.Client(base_url="http://127.0.0.1:18002", timeout=30) as client:
    account = client.post("/auth/register", json={
        "email": f"version-{suffix}@example.com", "password": token_urlsafe(24),
        "workspace_name": f"Version fixture {suffix}",
    })
    assert account.status_code == 201, account.text
    headers = {"Authorization": f"Bearer {account.json()['access_token']}"}
    first = client.post("/documents/upload", headers=headers, files={
        "file": ("runbook.txt", b"Orion uses Atlas. Atlas hosts the amber recovery marker.", "text/plain"),
    })
    assert first.status_code == 201, first.text
    document_id = first.json()["document_id"]
    wait(client, headers, first.json()["indexing_job_id"])
    path = f"/documents/{document_id}"
    assert "Atlas" in client.get(path + "/preview", headers=headers).json()["text"]
    assert client.get(path + "/versions", headers=headers).json()[0]["version"] == 1

    outsider = client.post("/auth/register", json={
        "email": f"version-other-{suffix}@example.com", "password": token_urlsafe(24),
        "workspace_name": f"Other version fixture {suffix}",
    })
    assert outsider.status_code == 201, outsider.text
    other_headers = {"Authorization": f"Bearer {outsider.json()['access_token']}"}
    assert client.get(path + "/preview", headers=other_headers).status_code == 404
    assert client.get(path + "/versions", headers=other_headers).status_code == 404
    assert client.post(path + "/versions", headers=other_headers, files={"file": ("runbook.txt", b"Unauthorized change", "text/plain")}).status_code == 404

    second = client.post(path + "/versions", headers=headers, files={
        "file": ("runbook.txt", b"Orion uses Apollo. Apollo hosts the green recovery marker.", "text/plain"),
    })
    assert second.status_code == 201 and second.json()["version"] == 2, second.text
    assert "Apollo" in client.get(path + "/preview", headers=headers).json()["text"]
    versions = client.get(path + "/versions", headers=headers).json()
    assert [(item["version"], item["is_active"]) for item in versions] == [(2, True), (1, False)]
    wait(client, headers, second.json()["indexing_job_id"])
    tenant_id = client.get("/auth/me", headers=headers).json()["workspace_id"]
    points = httpx.post("http://127.0.0.1:16333/collections/codesmiths_chunks_v1/points/scroll", json={
        "filter": {"must": [
            {"key": "tenant_id", "match": {"value": tenant_id}},
            {"key": "document_id", "match": {"value": document_id}},
        ]}, "limit": 100, "with_payload": True,
    }, timeout=30)
    assert points.status_code == 200, points.text
    assert {point["payload"]["version"] for point in points.json()["result"]["points"]} == {2}
    graph = client.get("/api/graph", headers=headers, params={"query": "Orion"}).json()["edges"]
    assert len(graph) == 1 and graph[0]["quote"] == "Orion uses Apollo" and graph[0]["version"] == 2, graph
    source = client.post("/api/search", headers=headers, json={"query": "Orion Apollo green recovery marker"}).json()
    assert any(item["document_id"] == document_id and "Apollo" in item["text"] for item in source), source
    assert all("Atlas" not in item["text"] for item in source), source
    print("PASS: replacement version, authorized history and preview, tenant denial, fresh vector and graph evidence")
