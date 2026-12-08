"""Measure deterministic retrieval on a disposable local stack; never calls Gemini."""

import json
import statistics
import time
from pathlib import Path
from secrets import token_urlsafe
from uuid import uuid4

import httpx


CORPUS = json.loads(Path(__file__).with_name("retrieval_corpus.json").read_text(encoding="utf-8"))
BASE = "http://127.0.0.1:18002"


def percentile(values, fraction):
    ordered = sorted(values)
    return round(ordered[min(len(ordered) - 1, int((len(ordered) - 1) * fraction))] * 1000)


def wait_for_job(client, headers, job_id):
    deadline = time.monotonic() + 180
    while time.monotonic() < deadline:
        response = client.get(f"/jobs/{job_id}", headers=headers)
        assert response.status_code == 200, response.text
        status = response.json()["status"]
        if status == "completed":
            return
        assert status != "failed", response.text
        time.sleep(1)
    raise AssertionError(f"Indexing timed out for synthetic job {job_id}")


def register(client, label, suffix):
    response = client.post("/auth/register", json={
        "email": f"eval-{label}-{suffix}@example.com", "password": token_urlsafe(24),
        "workspace_name": f"Retrieval eval {label} {suffix}",
    })
    assert response.status_code == 201, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def search(client, headers, query):
    started = time.perf_counter()
    vector = client.post("/api/search", headers=headers, json={"query": query})
    vector_seconds = time.perf_counter() - started
    started = time.perf_counter()
    graph = client.get("/api/graph", headers=headers, params={"query": query})
    graph_seconds = time.perf_counter() - started
    assert vector.status_code == graph.status_code == 200, (vector.text, graph.text)
    vector_rows = vector.json()
    vector_ids = list(dict.fromkeys(item["document_id"] for item in vector_rows))
    graph_ids = list(dict.fromkeys(item["document_id"] for item in graph.json()["edges"]))
    combined = list(dict.fromkeys([*vector_ids[:2], *graph_ids, *vector_ids[2:]]))[:5]
    matches = [{"title": item["document_title"], "score": round(item["score"], 3)} for item in vector_rows]
    return vector_ids[:5], graph_ids, combined, vector_seconds, graph_seconds, matches


suffix = uuid4().hex
document_ids = {}
rows = []
vector_latencies, graph_latencies = [], []
with httpx.Client(base_url=BASE, timeout=45) as client:
    for attempt in range(30):
        try:
            ready = client.get("/ready")
            if ready.status_code == 200:
                break
        except httpx.TransportError:
            pass
        time.sleep(1)
    else:
        raise AssertionError("Isolated API did not become ready within 30 seconds")
    owner = register(client, "owner", suffix)
    try:
        for document in CORPUS["documents"]:
            name, content = document["name"], document["text"]
            initial = "Legacy retention is 14 days. Legacy marker Saffron-77." if name == "policy.txt" else content
            uploaded = client.post("/documents/upload", headers=owner,
                                   files={"file": (name, initial.encode(), "text/plain")})
            assert uploaded.status_code == 201, uploaded.text
            document_ids[name] = uploaded.json()["document_id"]
            wait_for_job(client, owner, uploaded.json()["indexing_job_id"])
            if name == "policy.txt":
                replacement = client.post(f"/documents/{document_ids[name]}/versions", headers=owner,
                                          files={"file": (name, content.encode(), "text/plain")})
                assert replacement.status_code == 201, replacement.text
                wait_for_job(client, owner, replacement.json()["indexing_job_id"])

        for split in ("calibration", "holdout"):
            cases = CORPUS["answerable" if split == "calibration" else "holdout_answerable"]
            for case in cases:
                vector, graph, combined, vector_s, graph_s, matches = search(client, owner, case["query"])
                expected = {document_ids[name] for name in case["expected"]}
                vector_latencies.append(vector_s)
                graph_latencies.append(graph_s)
                rows.append({
                    "split": split, "kind": case["kind"], "query": case["query"], "expected": case["expected"],
                    "vector_recall": round(len(expected.intersection(vector)) / len(expected), 3),
                    "combined_recall": round(len(expected.intersection(combined)) / len(expected), 3),
                    "vector_precision": round(len(expected.intersection(vector)) / len(vector), 3) if vector else 0,
                    "combined_precision": round(len(expected.intersection(combined)) / len(combined), 3) if combined else 0,
                    "graph_source_count": len(graph), "vector_matches": matches,
                })

        for split in ("calibration", "holdout"):
            cases = CORPUS["unanswerable" if split == "calibration" else "holdout_unanswerable"]
            for query in cases:
                vector, graph, combined, vector_s, graph_s, matches = search(client, owner, query)
                vector_latencies.append(vector_s)
                graph_latencies.append(graph_s)
                rows.append({"split": split, "kind": "unanswerable", "query": query,
                             "vector_sources": len(vector), "graph_sources": len(graph),
                             "combined_sources": len(combined), "vector_matches": matches})

        member_email = f"eval-member-{suffix}@example.com"
        invited = client.post("/auth/invitations", headers=owner, json={"email": member_email})
        assert invited.status_code == 201, invited.text
        accepted = client.post("/auth/accept-invitation", json={
            "email": member_email, "password": token_urlsafe(24),
            "invitation_code": invited.json()["invitation_code"],
        })
        assert accepted.status_code == 201, accepted.text
        member = {"Authorization": f"Bearer {accepted.json()['access_token']}"}
        outsider = register(client, "outsider", suffix)
        unauthorized = sum(len(search(client, headers, "Omega contingency code amber-784")[2])
                           for headers in (member, outsider))
        stale = client.post("/api/search", headers=owner, json={"query": "Saffron-77 legacy retention"})
        assert stale.status_code == 200, stale.text
        stale_sources = sum("Saffron-77" in item["text"] for item in stale.json())

        answerable = [row for row in rows if row["kind"] != "unanswerable"]
        unanswerable = [row for row in rows if row["kind"] == "unanswerable"]
        metrics = {
            "corpus_documents": len(CORPUS["documents"]), "answerable_questions": len(answerable),
            "unanswerable_questions": len(unanswerable),
            "vector_recall_at_5": round(statistics.mean(row["vector_recall"] for row in answerable), 3),
            "combined_recall_at_5": round(statistics.mean(row["combined_recall"] for row in answerable), 3),
            "vector_precision_at_5": round(statistics.mean(row["vector_precision"] for row in answerable), 3),
            "combined_precision_at_5": round(statistics.mean(row["combined_precision"] for row in answerable), 3),
            "unanswerable_empty_rate": round(statistics.mean(row["combined_sources"] == 0 for row in unanswerable), 3),
            "unauthorized_sources": unauthorized, "stale_version_sources": stale_sources,
            "vector_latency_ms_p50": percentile(vector_latencies, 0.5),
            "vector_latency_ms_p95": percentile(vector_latencies, 0.95),
            "graph_latency_ms_p50": percentile(graph_latencies, 0.5),
            "graph_latency_ms_p95": percentile(graph_latencies, 0.95),
        }
        metrics["holdout"] = {
            "answerable_recall_at_5": round(statistics.mean(row["combined_recall"] for row in answerable if row["split"] == "holdout"), 3),
            "answerable_precision_at_5": round(statistics.mean(row["combined_precision"] for row in answerable if row["split"] == "holdout"), 3),
            "unanswerable_empty_rate": round(statistics.mean(row["combined_sources"] == 0 for row in unanswerable if row["split"] == "holdout"), 3),
        }
        limits = CORPUS["thresholds"]
        metrics["thresholds_met"] = {
            key: metrics[{"answerable_recall_at_5": "combined_recall_at_5",
                          "answerable_precision_at_5": "combined_precision_at_5"}.get(key, key)] >= value
            if key not in {"unauthorized_sources", "stale_version_sources"}
            else metrics[key] == value
            for key, value in limits.items()
        }
        output = {"thresholds": limits, "metrics": metrics, "cases": rows}
        target = Path("audit/phase5/results/retrieval-evaluation.json")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(metrics, indent=2))
    finally:
        for document_id in document_ids.values():
            client.delete(f"/documents/{document_id}", headers=owner)
