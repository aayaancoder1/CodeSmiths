"""Offline contract/authorization checks; DB lifecycle is tested separately."""

from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy.dialects import postgresql

from app.api.conversations import ConversationInput, MessageInput, owned_conversation, citations_accessible


def test_client_cannot_supply_tenant_owner_answer_or_citations():
    for extra in ({"tenant_id": str(uuid4())}, {"owner_id": str(uuid4())}):
        with pytest.raises(ValidationError):
            ConversationInput(title="Private", **extra)
    for extra in ({"role": "assistant"}, {"content": "forged"}, {"citations": []}, {"tenant_id": str(uuid4())}):
        with pytest.raises(ValidationError):
            MessageInput(query="Question", request_id=uuid4(), **extra)


def test_input_bounds_and_required_retry_key():
    for query in ("", "  \n ", "x" * 2001):
        with pytest.raises(ValidationError):
            MessageInput(query=query, request_id=uuid4())
    with pytest.raises(ValidationError):
        MessageInput(query="Question")
    with pytest.raises(ValidationError):
        ConversationInput(title="   ")
    assert MessageInput(query="  question  ", request_id=uuid4()).query == "question"


@pytest.mark.asyncio
async def test_owner_query_requires_both_tenant_and_user():
    identity = SimpleNamespace(tenant=SimpleNamespace(id=uuid4()), user=SimpleNamespace(id=uuid4()))
    result = MagicMock()
    result.scalar_one_or_none.return_value = None
    db = SimpleNamespace(execute=AsyncMock(return_value=result))
    with pytest.raises(HTTPException) as error:
        await owned_conversation(db, identity, uuid4(), lock=True)
    assert error.value.status_code == 404
    statement = db.execute.call_args.args[0].compile(dialect=postgresql.dialect())
    assert "conversations.tenant_id =" in str(statement)
    assert "conversations.owner_id =" in str(statement)
    assert "FOR UPDATE NOWAIT" in str(statement)
    assert identity.tenant.id in statement.params.values()
    assert identity.user.id in statement.params.values()


@pytest.mark.asyncio
async def test_invalid_or_missing_source_fails_closed():
    identity = SimpleNamespace(tenant=SimpleNamespace(id=uuid4()), user=SimpleNamespace(id=uuid4()))
    db = SimpleNamespace(execute=AsyncMock())
    assert not await citations_accessible(db, identity, [{"document_id": "bad", "chunk_id": "bad"}])
    db.execute.assert_not_called()
    result = MagicMock()
    result.scalar_one_or_none.return_value = None
    db.execute.return_value = result
    assert not await citations_accessible(db, identity, [{"document_id": str(uuid4()), "chunk_id": str(uuid4())}])
    statement = str(db.execute.call_args.args[0].compile(dialect=postgresql.dialect()))
    assert "document_versions.version_number = documents.current_version" in statement
    assert "document_versions.document_id = documents.id" in statement
    for model in ("documents", "chunks", "document_versions"):
        assert f"{model}.tenant_id =" in statement

