from fastapi.testclient import TestClient
from uuid import uuid4

import pytest

from app.api import ops_metrics
from app.db.session import get_db_session
from app.main import app
from app.ops_metrics import REGISTRY
from app.services import grounded_answer, graph_intelligence


def test_metrics_require_separate_operator_token(monkeypatch):
    client = TestClient(app)
    monkeypatch.delenv("OPS_METRICS_TOKEN", raising=False)
    assert client.get("/internal/metrics").status_code == 404
    monkeypatch.setenv("OPS_METRICS_TOKEN", "x" * 32)
    assert client.get("/internal/metrics").status_code == 403
    assert client.get("/internal/metrics", headers={"X-Ops-Token": "wrong"}).status_code == 403


def test_metrics_export_bounded_operational_signals(monkeypatch):
    class Result:
        def all(self):
            return [("pending", 2), ("failed", 1)]

        def scalar_one(self):
            return None

    class DB:
        async def execute(self, statement):
            return Result()

    class Redis:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            pass

        async def scan_iter(self, **kwargs):
            yield b"codesmiths:worker:heartbeat:synthetic"

    async def db_session():
        yield DB()

    app.dependency_overrides[get_db_session] = db_session
    monkeypatch.setattr(ops_metrics.Redis, "from_url", lambda *args, **kwargs: Redis())
    monkeypatch.setenv("OPS_METRICS_TOKEN", "x" * 32)
    try:
        client = TestClient(app)
        client.get("/health")
        response = client.get("/internal/metrics", headers={"X-Ops-Token": "x" * 32})
        assert response.status_code == 200
        assert response.headers["cache-control"] == "no-store"
        assert 'codesmiths_jobs{status="pending"} 2.0' in response.text
        assert "codesmiths_workers_recent 1.0" in response.text
        assert 'codesmiths_api_requests_total{method="GET",route="/health",status_class="2xx"}' in response.text
        assert "synthetic" not in response.text
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_model_metrics_count_success_and_failure(monkeypatch):
    passage = {"chunk_id": uuid4(), "document_id": uuid4(), "document_title": "Synthetic",
               "text": "The synthetic release color is amber.", "start_offset": 0, "end_offset": 37}

    async def evidence(*args, **kwargs):
        return [passage]

    async def graph(*args, **kwargs):
        return []

    monkeypatch.setenv("GEMINI_API_KEY", "isolated-test-key")
    monkeypatch.setattr(grounded_answer, "search_evidence", evidence)
    monkeypatch.setattr(graph_intelligence, "search_graph_evidence", graph)
    before_success = REGISTRY.get_sample_value("codesmiths_model_requests_total", {"outcome": "success"}) or 0
    before_failure = REGISTRY.get_sample_value("codesmiths_model_requests_total", {"outcome": "failure"}) or 0

    monkeypatch.setattr(grounded_answer, "_call_gemini", lambda *args: {
        "answer": "Amber.", "abstain": False,
        "citations": [{"source_id": "S1", "quote": "The synthetic release color is amber."}],
    })
    result = await grounded_answer.answer_question(None, uuid4(), uuid4(), "What color?")
    assert result["status"] == "answered"

    def fail(*args):
        raise grounded_answer.ModelUnavailable("synthetic outage")

    monkeypatch.setattr(grounded_answer, "_call_gemini", fail)
    with pytest.raises(grounded_answer.ModelUnavailable):
        await grounded_answer.answer_question(None, uuid4(), uuid4(), "What color?")
    assert REGISTRY.get_sample_value("codesmiths_model_requests_total", {"outcome": "success"}) == before_success + 1
    assert REGISTRY.get_sample_value("codesmiths_model_requests_total", {"outcome": "failure"}) == before_failure + 1
