from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi import HTTPException

from app.api import ask as route
from app.services.grounded_answer import ModelUnavailable


@pytest.mark.asyncio
async def test_ask_uses_verified_identity_and_server_evidence(monkeypatch):
    tenant_id, user_id = uuid4(), uuid4()
    identity = SimpleNamespace(tenant=SimpleNamespace(id=tenant_id), user=SimpleNamespace(id=user_id))
    async def answer(db, tenant, user, query):
        assert db is None and tenant == tenant_id and user == user_id and query == "Who approved it?"
        return {"answer": "The source says two reviewers approved it.", "citations": [], "status": "answered", "telemetry": {}}
    monkeypatch.setattr(route, "answer_question", answer)
    result = await route.ask(route.SecureAskRequest(query="Who approved it?"), identity, None)
    assert result["status"] == "answered"


@pytest.mark.asyncio
async def test_ask_reports_unavailable_model_without_fake_answer(monkeypatch):
    async def unavailable(*args):
        raise ModelUnavailable("secret internal detail")
    monkeypatch.setattr(route, "answer_question", unavailable)
    identity = SimpleNamespace(tenant=SimpleNamespace(id=uuid4()), user=SimpleNamespace(id=uuid4()))
    with pytest.raises(HTTPException) as error:
        await route.ask(route.SecureAskRequest(query="What happened?"), identity, None)
    assert error.value.status_code == 503 and "secret" not in error.value.detail
