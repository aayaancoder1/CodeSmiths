"""Private conversations and immutable, server-authored answer snapshots."""

import uuid
from typing import Any

from sqlalchemy import CheckConstraint, ForeignKey, ForeignKeyConstraint, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base_class import Base, PrimaryKeyUUIDMixin, TenantIsolationMixin, TimestampAuditMixin


class Conversation(Base, PrimaryKeyUUIDMixin, TenantIsolationMixin, TimestampAuditMixin):
    __tablename__ = "conversations"
    __table_args__ = (
        UniqueConstraint("id", "tenant_id", name="uq_conversation_id_tenant"),
        Index("ix_conversations_owner_updated", "tenant_id", "owner_id", "updated_at"),
    )

    owner_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(160), nullable=False, default="New conversation")
    next_sequence: Mapped[int] = mapped_column(Integer, nullable=False, default=1)


class ConversationMessage(Base, PrimaryKeyUUIDMixin, TenantIsolationMixin, TimestampAuditMixin):
    __tablename__ = "conversation_messages"
    __table_args__ = (
        ForeignKeyConstraint(["conversation_id", "tenant_id"], ["conversations.id", "conversations.tenant_id"], ondelete="CASCADE"),
        UniqueConstraint("conversation_id", "sequence", name="uq_conversation_message_sequence"),
        UniqueConstraint("conversation_id", "request_id", "role", name="uq_conversation_request_role"),
        CheckConstraint("role IN ('user', 'assistant')", name="ck_conversation_message_role"),
        CheckConstraint("sequence > 0", name="ck_conversation_message_sequence"),
    )

    conversation_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    request_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    sequence: Mapped[int] = mapped_column(Integer, nullable=False)
    role: Mapped[str] = mapped_column(String(16), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    citations: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, nullable=False, default=list)
    answer_status: Mapped[str | None] = mapped_column(String(64), nullable=True)
    telemetry: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)

