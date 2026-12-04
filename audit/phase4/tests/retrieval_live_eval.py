"""Small, reproducible retrieval comparison on the disposable Phase 4 stack."""

import json
import time
from secrets import token_urlsafe
from uuid import uuid4

import httpx

BASE = "http://127.0.0.1:18002"
suffix = uuid4().hex
fixtures = {
    "operations.txt": "Orion depends on Atlas. Atlas uses Apollo. Orion recovery starts by checking the Atlas service and then the Apollo service.",
    "incident.txt": "Beacon owns Incident Register. Incident Register references Harbor. Beacon reviews incident evidence after each drill.",
    "release.txt": "The December release schedule requires a blue approval marker and two reviewers before deployment.",
}
questions = [
    ("What does Orion depend on?", "operations.txt", True),
    ("Which system does Atlas use?", "operations.txt", True),
    ("Who owns Incident Register?", "incident.txt", True),
    ("What does the release schedule require?", "release.txt", False),
    ("zzqxvbnm nonexistenttopic 739921", None, False),
]

with httpx.Client(base_url=BASE, timeout=30) as client:
    created = client.post("/auth/register", json={
        "email": f"eval-{suffix}@example.com", "password": token_urlsafe(24),
        "workspace_name": f"Retrieval evaluation {suffix}",
    })
    assert created.status_code == 201, created.text
    headers = {"Authorization": f"Bearer {created.json()['access_token']}"}
    ids = {}
    for name, content in fixtures.items():
        upload = client.post("/documents/upload", headers=headers, files={"file": (name, content.encode(), "text/plain")})
        assert upload.status_code == 201, upload.text
        ids[name] = upload.json()["document_id"]
        deadline = time.monotonic() + 180
        while time.monotonic() < deadline:
            job = client.get(f"/jobs/{upload.json()['indexing_job_id']}", headers=headers)
            assert job.status_code == 200, job.text
            if job.json()["status"] == "completed":
                break
            assert job.json()["status"] != "failed", job.text
            time.sleep(2)
        else:
            raise AssertionError(f"Indexing timed out: {name}")

    rows = []
    for question, expected, graph_expected in questions:
        vector = client.post("/api/search", headers=headers, json={"query": question})
        graph = client.get("/api/graph", headers=headers, params={"query": question})
        assert vector.status_code == graph.status_code == 200, (vector.text, graph.text)
        vector_rows, graph_rows = vector.json(), graph.json()["edges"]
        combined = list(dict.fromkeys([*(item["document_id"] for item in vector_rows[:2]), *(item["document_id"] for item in graph_rows), *(item["document_id"] for item in vector_rows[2:])]))
        expected_id = ids.get(expected)
        rows.append({
            "question": question, "expected": expected,
            "vector_top1": vector_rows[0]["document_title"] if vector_rows else None,
            "vector_top1_score": round(vector_rows[0]["score"], 3) if vector_rows else None,
            "vector_recall_at_5": expected_id in [item["document_id"] for item in vector_rows] if expected else None,
            "graph_recall_at_5": expected_id in [item["document_id"] for item in graph_rows] if expected else None,
            "graph_edges": len(graph_rows), "combined_recall_at_5": expected_id in combined[:5] if expected else None,
        })
        if graph_expected:
            assert any(edge["document_id"] == expected_id for edge in graph_rows), question
        if expected:
            assert expected_id in combined[:5], question
        else:
            assert vector_rows == [] and graph_rows == [], "Unrelated question should have no retrieved evidence"
            abstain = client.post("/api/ask", headers=headers, json={"query": question})
            assert abstain.status_code == 200 and abstain.json()["status"] == "insufficient_evidence", abstain.text
    print(json.dumps(rows, indent=2))
