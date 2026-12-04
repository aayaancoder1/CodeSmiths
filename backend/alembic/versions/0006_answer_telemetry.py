"""Persist observable answer execution measurements.

Revision ID: 0006_answer_telemetry
Revises: 0005_conversations
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0006_answer_telemetry"
down_revision = "0005_conversations"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("conversation_messages", sa.Column(
        "telemetry", postgresql.JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")
    ))


def downgrade():
    op.drop_column("conversation_messages", "telemetry")
