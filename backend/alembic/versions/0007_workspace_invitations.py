"""One-use workspace invitations and unique login emails.

Revision ID: 0007_workspace_invitations
Revises: 0006_answer_telemetry
"""

from alembic import op
import sqlalchemy as sa

revision = "0007_workspace_invitations"
down_revision = "0006_answer_telemetry"
branch_labels = None
depends_on = None


def upgrade():
    op.create_index("uq_users_email_lower", "users", [sa.text("lower(email)")], unique=True)
    op.create_table(
        "workspace_invitations",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("tenant_id", sa.UUID(), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("token_hash", sa.String(64), nullable=False, unique=True),
        sa.Column("created_by", sa.UUID(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("used_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_workspace_invitations_tenant_id", "workspace_invitations", ["tenant_id"])


def downgrade():
    op.drop_table("workspace_invitations")
    op.drop_index("uq_users_email_lower", table_name="users")
