"""Add durable, version-specific document indexing job fields.

Revision ID: 0004_document_jobs
Revises: 0003_auth_sessions
"""
from alembic import op
import sqlalchemy as sa

revision = "0004_document_jobs"
down_revision = "0003_auth_sessions"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("jobs", sa.Column("document_id", sa.UUID(), nullable=True))
    op.add_column("jobs", sa.Column("version", sa.Integer(), nullable=True))
    op.add_column("jobs", sa.Column("attempts", sa.Integer(), server_default="0", nullable=False))
    op.add_column("jobs", sa.Column("run_after", sa.DateTime(timezone=True), nullable=True))
    op.add_column("jobs", sa.Column("lease_until", sa.DateTime(timezone=True), nullable=True))
    op.create_foreign_key("fk_jobs_document_id", "jobs", "documents", ["document_id"], ["id"], ondelete="CASCADE")
    op.create_index("ix_jobs_document_id", "jobs", ["document_id"])
    op.create_unique_constraint("uq_jobs_document_version_type", "jobs", ["document_id", "version", "job_type"])


def downgrade():
    op.drop_constraint("uq_jobs_document_version_type", "jobs")
    op.drop_index("ix_jobs_document_id", table_name="jobs")
    op.drop_constraint("fk_jobs_document_id", "jobs", type_="foreignkey")
    for column in ("lease_until", "run_after", "attempts", "version", "document_id"):
        op.drop_column("jobs", column)
