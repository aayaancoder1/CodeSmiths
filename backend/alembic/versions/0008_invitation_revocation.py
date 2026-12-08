"""Track explicit invitation revocation.

Revision ID: 0008_invitation_revocation
Revises: 0007_workspace_invitations
"""
from alembic import op
import sqlalchemy as sa

revision = "0008_invitation_revocation"
down_revision = "0007_workspace_invitations"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("workspace_invitations", sa.Column("revoked_at", sa.DateTime(timezone=True)))


def downgrade():
    op.drop_column("workspace_invitations", "revoked_at")
