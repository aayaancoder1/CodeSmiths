import json
import logging

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.middleware.tenant import RequestContextMiddleware


def test_request_log_uses_route_template_and_omits_untrusted_content(caplog):
    app = FastAPI()
    app.add_middleware(RequestContextMiddleware)

    @app.get("/documents/{document_id}")
    def document(document_id: str):
        return {"id": document_id}

    with caplog.at_level(logging.INFO, logger="app.middleware.tenant"):
        response = TestClient(app).get(
            "/documents/private-document-123?token=private-query-secret",
            headers={"X-Request-ID": "safe-request-123", "Authorization": "Bearer private-token"},
        )

    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == "safe-request-123"
    request_logs = [record.message for record in caplog.records if record.name == "app.middleware.tenant"]
    events = [json.loads(message) for message in request_logs]
    assert len(events) == 1
    assert events[0]["route"] == "/documents/{document_id}"
    assert events[0]["method"] == "GET"
    assert events[0]["status"] == 200
    assert events[0]["duration_ms"] >= 0
    assert all("private" not in message for message in request_logs)
