"""Run only against the disposable Phase 4 local PostgreSQL after migration 0005.

Uses real HTTP routing/auth and PostgreSQL, but a deterministic answer collaborator
instead of a paid model. All synthetic fixture rows are removed in finally.
"""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import httpx
import pytest
from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.config.config import settings
from app.db.session import get_db_session
from app.main import app
from app.models.auth import AuthSession, Tenant, User
from app.models.conversation import Conversation, ConversationMessage
from app.models.document import Chunk, Document, DocumentVersion
from app.models.permission import Permission
from app.services.auth_tokens import issue_token


@pytest.mark.asyncio
async def test_conversation_persistence_authorization_retries_and_source_revocation(monkeypatch):
    # Do not accidentally run this data-writing suite against another environment.
    assert settings.POSTGRES_HOST in ("127.0.0.1", "localhost") and settings.POSTGRES_PORT == 15432
    engine = create_async_engine(settings.DATABASE_URL, poolclass=NullPool)
    sessions = async_sessionmaker(engine, expire_on_commit=False)
    tenant_ids, user_ids, doc_id = [], [], None
    async def request_db():
        async with sessions() as db:
            yield db
    app.dependency_overrides[get_db_session] = request_db
    try:
        async with sessions() as db:
            tenants = [Tenant(name=f"conversation-test-{uuid4()}") for _ in range(2)]
            db.add_all(tenants)
            await db.flush()
            tenant_ids = [t.id for t in tenants]
            users = [User(tenant_id=tenants[i].id, email=f"{uuid4()}@example.com", password_hash="synthetic-unused") for i in (0, 0, 1)]
            db.add_all(users)
            await db.flush()
            user_ids = [u.id for u in users]
            auth_sessions = [AuthSession(user_id=u.id, tenant_id=u.tenant_id, expires_at=datetime.now(UTC) + timedelta(minutes=10)) for u in users]
            db.add_all(auth_sessions)
            await db.flush()
            headers = [{"Authorization": "Bearer " + issue_token(u.id, s.id, s.expires_at)} for u, s in zip(users, auth_sessions)]
            doc = Document(tenant_id=tenant_ids[0], title="Synthetic confidential note", source="test")
            db.add(doc)
            await db.flush()
            doc_id = doc.id
            version = DocumentVersion(tenant_id=tenant_ids[0], document_id=doc.id, version_number=1, raw_text="Synthetic exact passage")
            db.add(version)
            await db.flush()
            chunk = Chunk(tenant_id=tenant_ids[0], document_id=doc.id, version_id=version.id, chunk_number=0, text=version.raw_text, start_offset=0, end_offset=len(version.raw_text), character_count=len(version.raw_text))
            db.add(chunk)
            permission = Permission(tenant_id=tenant_ids[0], document_id=doc.id, user_id=users[0].id, level="read")
            db.add(permission)
            await db.flush()
            citation = {"document_id": str(doc.id), "chunk_id": str(chunk.id), "document_title": doc.title, "excerpt": chunk.text}
            await db.commit()

        generated = []
        async def answer(db, tenant, user, query):
            generated.append(query)
            return {"answer": "Synthetic exact passage [1]", "citations": [citation], "status": "answered", "telemetry": {"retrieval_ms": 7, "source_count": 1, "model": "synthetic-test"}}
        monkeypatch.setattr("app.services.grounded_answer.answer_question", answer)
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://local.test") as client:
            assert (await client.get("/api/conversations")).status_code == 401
            created = await client.post("/api/conversations", headers=headers[0], json={"title": "Private incident"})
            assert created.status_code == 201, created.text
            conversation_id = created.json()["id"]
            url = f"/api/conversations/{conversation_id}"
            assert (await client.post("/api/conversations", headers=headers[0], json={"tenant_id": str(tenant_ids[1])})).status_code == 422
            request = {"query": "What happened?", "request_id": str(uuid4())}
            sent = await client.post(url + "/messages", headers=headers[0], json=request)
            assert sent.status_code == 200, sent.text
            assert [m["sequence"] for m in sent.json()] == [1, 2]
            assert sent.json()[1]["citations"] == [citation]
            assert sent.json()[1]["telemetry"] == {"retrieval_ms": 7, "source_count": 1, "model": "synthetic-test"}
            again = await client.post(url + "/messages", headers=headers[0], json=request)
            assert again.json() == sent.json() and len(generated) == 1
            conflict = await client.post(url + "/messages", headers=headers[0], json={**request, "query": "Different"})
            assert conflict.status_code == 409
            for other in headers[1:]:
                assert (await client.get("/api/conversations", headers=other)).json() == []
                assert (await client.get(url, headers=other)).status_code == 404
                assert (await client.get(url + "/messages", headers=other)).status_code == 404
                assert (await client.post(url + "/messages", headers=other, json=request)).status_code == 404
                assert (await client.delete(url, headers=other)).status_code == 404
            assert len(generated) == 1
            forged_headers = {**headers[2], "X-Tenant-ID": str(tenant_ids[0]), "X-User-ID": str(user_ids[0])}
            assert (await client.get(url, headers=forged_headers)).status_code == 404
            renamed = await client.patch(url, headers=headers[0], json={"title": "Saved investigation"})
            assert renamed.json()["title"] == "Saved investigation"

        # New HTTP client and new DB connections prove data is not process-local state.
        async with httpx.AsyncClient(transport=transport, base_url="http://local.test") as client:
            history = await client.get(url + "/messages", headers=headers[0])
            assert history.json() == sent.json()
            page = await client.get(url + "/messages?after_sequence=1&limit=1", headers=headers[0])
            assert len(page.json()) == 1 and page.json()[0]["role"] == "assistant"
            async with sessions() as db:
                await db.execute(delete(Permission).where(Permission.id == permission.id))
                await db.commit()
            hidden = (await client.get(url + "/messages", headers=headers[0])).json()[1]
            assert hidden["status"] == "source_unavailable" and hidden["citations"] == [] and hidden["telemetry"] == {}
            assert "Synthetic exact passage" not in hidden["content"]
            async with sessions() as db:
                db.add(Permission(tenant_id=tenant_ids[0], document_id=doc_id, user_id=user_ids[0], level="read"))
                saved_doc = await db.get(Document, doc_id)
                saved_doc.current_version = 2
                await db.commit()
            hidden = (await client.get(url + "/messages", headers=headers[0])).json()[1]
            assert hidden["status"] == "source_unavailable"
            async with sessions() as db:
                saved_doc = await db.get(Document, doc_id)
                saved_doc.current_version = 1
                await db.commit()
            async def failed_answer(*args):
                raise RuntimeError("Synthetic model outage")
            monkeypatch.setattr("app.services.grounded_answer.answer_question", failed_answer)
            failure = await client.post(url + "/messages", headers=headers[0], json={"query": "Retry me", "request_id": str(uuid4())})
            assert failure.status_code == 503 and "Synthetic model outage" not in failure.text
            assert len((await client.get(url + "/messages", headers=headers[0])).json()) == 2
            async with sessions() as lock_db:
                await lock_db.execute(select(Conversation).where(Conversation.id == conversation_id).with_for_update())
                busy = await client.post(url + "/messages", headers=headers[0], json={"query": "Concurrent", "request_id": str(uuid4())})
                assert busy.status_code == 409, busy.text
                await lock_db.rollback()
            assert (await client.delete(url, headers=headers[0])).status_code == 204
            assert (await client.get(url, headers=headers[0])).status_code == 404
            async with sessions() as db:
                assert (await db.scalar(select(func.count()).select_from(ConversationMessage).where(ConversationMessage.conversation_id == conversation_id))) == 0
    finally:
        app.dependency_overrides.pop(get_db_session, None)
        async with sessions() as db:
            if tenant_ids:
                await db.execute(delete(Conversation).where(Conversation.tenant_id.in_(tenant_ids)))
            if doc_id:
                await db.execute(delete(Document).where(Document.id == doc_id))
            if user_ids:
                await db.execute(delete(User).where(User.id.in_(user_ids)))
            if tenant_ids:
                await db.execute(delete(Tenant).where(Tenant.id.in_(tenant_ids)))
            await db.commit()
        await engine.dispose()

