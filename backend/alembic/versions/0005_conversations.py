"""Persist private conversations, messages, and server-side citation snapshots.

Revision ID: 0005_conversations
Revises: 0004_document_jobs
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0005_conversations"
down_revision = "0004_document_jobs"
branch_labels = None
depends_on = None


def timestamps():
    return [
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    ]


def upgrade():
    op.create_table(
        "conversations",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("owner_id", sa.UUID(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(160), nullable=False),
        sa.Column("next_sequence", sa.Integer(), nullable=False),
        *timestamps(),
        sa.UniqueConstraint("id", "tenant_id", name="uq_conversation_id_tenant"),
    )
    op.create_index("ix_conversations_tenant_id", "conversations", ["tenant_id"])
    op.create_index("ix_conversations_owner_updated", "conversations", ["tenant_id", "owner_id", "updated_at"])
    op.create_table(
        "conversation_messages",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("conversation_id", sa.UUID(), nullable=False),
        sa.Column("request_id", sa.UUID(), nullable=False),
        sa.Column("sequence", sa.Integer(), nullable=False),
        sa.Column("role", sa.String(16), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("citations", postgresql.JSONB(), nullable=False),
        sa.Column("answer_status", sa.String(64), nullable=True),
        *timestamps(),
        sa.ForeignKeyConstraint(["conversation_id", "tenant_id"], ["conversations.id", "conversations.tenant_id"], ondelete="CASCADE"),
        sa.UniqueConstraint("conversation_id", "sequence", name="uq_conversation_message_sequence"),
        sa.UniqueConstraint("conversation_id", "request_id", "role", name="uq_conversation_request_role"),
        sa.CheckConstraint("role IN ('user', 'assistant')", name="ck_conversation_message_role"),
        sa.CheckConstraint("sequence > 0", name="ck_conversation_message_sequence"),
    )
    op.create_index("ix_conversation_messages_tenant_id", "conversation_messages", ["tenant_id"])


def downgrade():
    op.drop_table("conversation_messages")
    op.drop_table("conversations")

