"""Authenticated, owner-private conversation persistence.

Clients submit questions only. Answers and citations come from the server's
grounded answer service, and citation access is rechecked on every history read.
"""

import logging
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import select
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import PermissionDeniedError
from app.db.session import get_db_session
from app.dependencies.auth import Identity, get_current_identity
from app.models.conversation import Conversation, ConversationMessage
from app.models.document import Chunk, Document, DocumentVersion
from app.permissions.engine import PermissionEngine
from app.repositories.permission import PermissionRepository

router = APIRouter(prefix="/api/conversations", tags=["Conversations"])
logger = logging.getLogger(__name__)


class ConversationInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(default="New conversation", min_length=1, max_length=160)

    @field_validator("title")
    @classmethod
    def nonblank_title(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Title cannot be blank")
        return value.strip()


class MessageInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    query: str = Field(min_length=1, max_length=2000)
    request_id: UUID

    @field_validator("query")
    @classmethod
    def nonblank_query(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Question cannot be blank")
        return value.strip()


class ConversationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    title: str
    created_at: datetime
    updated_at: datetime


class MessageResponse(BaseModel):
    id: UUID
    request_id: UUID
    sequence: int
    role: str
    content: str
    citations: list[dict[str, Any]]
    status: str | None
    telemetry: dict[str, Any]
    created_at: datetime


async def owned_conversation(db: AsyncSession, identity: Identity, conversation_id: UUID, *, lock=False) -> Conversation:
    statement = select(Conversation).where(
        Conversation.id == conversation_id,
        Conversation.tenant_id == identity.tenant.id,
        Conversation.owner_id == identity.user.id,
    )
    if lock:
        statement = statement.with_for_update(nowait=True)
    try:
        conversation = (await db.execute(statement)).scalar_one_or_none()
    except DBAPIError as error:
        # PostgreSQL lock_not_available: concurrent sends must not interleave.
        if getattr(error.orig, "sqlstate", None) == "55P03":
            await db.rollback()
            raise HTTPException(409, "This conversation is processing another question. Retry shortly.") from None
        raise
    if conversation is None:
        raise HTTPException(404, "Conversation not found")
    return conversation


async def citations_accessible(db: AsyncSession, identity: Identity, citations: list[dict]) -> bool:
    """Stored answers cannot bypass a later ACL revocation or document deletion."""
    engine = PermissionEngine(PermissionRepository(db))
    permissions: dict[UUID, bool] = {}
    for citation in citations:
        try:
            document_id = UUID(str(citation["document_id"]))
            chunk_id = UUID(str(citation["chunk_id"]))
        except (KeyError, ValueError, TypeError):
            return False
        exists = (await db.execute(
            select(Chunk.id)
            .join(DocumentVersion, DocumentVersion.id == Chunk.version_id)
            .join(Document, Document.id == Chunk.document_id)
            .where(
                Chunk.id == chunk_id, Chunk.document_id == document_id,
                Chunk.tenant_id == identity.tenant.id,
                Document.tenant_id == identity.tenant.id, Document.is_active.is_(True),
                DocumentVersion.tenant_id == identity.tenant.id,
                DocumentVersion.document_id == Document.id,
                DocumentVersion.is_active.is_(True),
                DocumentVersion.version_number == Document.current_version,
            )
        )).scalar_one_or_none()
        if exists is None:
            return False
        if document_id not in permissions:
            try:
                permissions[document_id] = await engine.has_document_access(identity.user.id, document_id, "read", db)
            except PermissionDeniedError:
                permissions[document_id] = False
        if not permissions[document_id]:
            return False
    return True


async def present_message(db: AsyncSession, identity: Identity, message: ConversationMessage) -> MessageResponse:
    hidden = message.role == "assistant" and not await citations_accessible(db, identity, message.citations)
    return MessageResponse(
        id=message.id, request_id=message.request_id, sequence=message.sequence,
        role=message.role,
        content="This answer is unavailable because its source access or document version changed." if hidden else message.content,
        citations=[] if hidden else message.citations,
        status="source_unavailable" if hidden else message.answer_status,
        telemetry={} if hidden else message.telemetry,
        created_at=message.created_at,
    )


@router.post("", response_model=ConversationResponse, status_code=201)
async def create_conversation(body: ConversationInput, identity: Identity = Depends(get_current_identity), db: AsyncSession = Depends(get_db_session)):
    conversation = Conversation(tenant_id=identity.tenant.id, owner_id=identity.user.id, title=body.title)
    db.add(conversation)
    await db.commit()
    await db.refresh(conversation)
    return conversation


@router.get("", response_model=list[ConversationResponse])
async def list_conversations(limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0, le=10000), identity: Identity = Depends(get_current_identity), db: AsyncSession = Depends(get_db_session)):
    return (await db.execute(
        select(Conversation).where(Conversation.tenant_id == identity.tenant.id, Conversation.owner_id == identity.user.id)
        .order_by(Conversation.updated_at.desc(), Conversation.id).offset(offset).limit(limit)
    )).scalars().all()


@router.get("/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(conversation_id: UUID, identity: Identity = Depends(get_current_identity), db: AsyncSession = Depends(get_db_session)):
    return await owned_conversation(db, identity, conversation_id)


@router.patch("/{conversation_id}", response_model=ConversationResponse)
async def rename_conversation(conversation_id: UUID, body: ConversationInput, identity: Identity = Depends(get_current_identity), db: AsyncSession = Depends(get_db_session)):
    conversation = await owned_conversation(db, identity, conversation_id, lock=True)
    conversation.title = body.title
    conversation.updated_at = datetime.now(UTC)
    await db.commit()
    await db.refresh(conversation)
    return conversation


@router.delete("/{conversation_id}", status_code=204)
async def delete_conversation(conversation_id: UUID, identity: Identity = Depends(get_current_identity), db: AsyncSession = Depends(get_db_session)):
    conversation = await owned_conversation(db, identity, conversation_id, lock=True)
    await db.delete(conversation)
    await db.commit()
    return Response(status_code=204)


@router.get("/{conversation_id}/messages", response_model=list[MessageResponse])
async def get_messages(conversation_id: UUID, after_sequence: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=200), identity: Identity = Depends(get_current_identity), db: AsyncSession = Depends(get_db_session)):
    await owned_conversation(db, identity, conversation_id)
    messages = (await db.execute(
        select(ConversationMessage).where(
            ConversationMessage.conversation_id == conversation_id,
            ConversationMessage.tenant_id == identity.tenant.id,
            ConversationMessage.sequence > after_sequence,
        ).order_by(ConversationMessage.sequence).limit(limit)
    )).scalars().all()
    return [await present_message(db, identity, message) for message in messages]


@router.post("/{conversation_id}/messages", response_model=list[MessageResponse])
async def send_message(conversation_id: UUID, body: MessageInput, identity: Identity = Depends(get_current_identity), db: AsyncSession = Depends(get_db_session)):
    from app.services.grounded_answer import answer_question

    conversation = await owned_conversation(db, identity, conversation_id, lock=True)
    existing = (await db.execute(select(ConversationMessage).where(
        ConversationMessage.conversation_id == conversation_id,
        ConversationMessage.tenant_id == identity.tenant.id,
        ConversationMessage.request_id == body.request_id,
    ).order_by(ConversationMessage.sequence))).scalars().all()
    if existing:
        if existing[0].role != "user" or existing[0].content != body.query:
            raise HTTPException(409, "Request ID has already been used for a different question")
        return [await present_message(db, identity, message) for message in existing]
    try:
        result = await answer_question(db, identity.tenant.id, identity.user.id, body.query)
        citations = jsonable_encoder(result.get("citations", []))
        if not await citations_accessible(db, identity, citations):
            raise HTTPException(409, "Source access changed while answering. Retry the question.")
        messages = [
            ConversationMessage(tenant_id=identity.tenant.id, conversation_id=conversation_id,
                                request_id=body.request_id, sequence=conversation.next_sequence,
                                role="user", content=body.query, citations=[]),
            ConversationMessage(tenant_id=identity.tenant.id, conversation_id=conversation_id,
                                request_id=body.request_id, sequence=conversation.next_sequence + 1,
                                role="assistant", content=result["answer"], citations=citations,
                                answer_status=result["status"], telemetry=jsonable_encoder(result.get("telemetry", {}))),
        ]
        db.add_all(messages)
        conversation.next_sequence += 2
        conversation.updated_at = datetime.now(UTC)
        await db.flush()
        # Materialize response before commit, so serialization failures cannot
        # report a failed request after successfully persisting the answer.
        response = [await present_message(db, identity, message) for message in messages]
        await db.commit()
        return response
    except HTTPException:
        await db.rollback()
        raise
    except Exception as exc:
        await db.rollback()
        logger.error("Conversation answer failed: %s", type(exc).__name__)
        raise HTTPException(503, "The answer could not be saved. Retry with the same request ID.") from None

