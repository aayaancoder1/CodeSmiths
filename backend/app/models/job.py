from datetime import datetime
from uuid import UUID
from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base_class import Base, PrimaryKeyUUIDMixin, TenantIsolationMixin, TimestampAuditMixin


class Job(Base, PrimaryKeyUUIDMixin, TenantIsolationMixin, TimestampAuditMixin):
    """Job representing an execution instance of a background task."""
    __tablename__ = "jobs"
    __table_args__ = (UniqueConstraint("document_id", "version", "job_type", name="uq_jobs_document_version_type"),)

    job_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)  # e.g., 'connector_sync', 'reindex'
    # Job statuses: 'pending', 'running', 'completed', 'failed'
    status: Mapped[str] = mapped_column(String(50), default="pending", nullable=False, index=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    document_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), ForeignKey("documents.id", ondelete="CASCADE"), nullable=True, index=True)
    version: Mapped[int | None] = mapped_column(Integer, nullable=True)
    attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    run_after: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    lease_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class ConnectorSync(Base, PrimaryKeyUUIDMixin, TenantIsolationMixin, TimestampAuditMixin):
    """ConnectorSync representing sync history and metrics for document integrations."""
    __tablename__ = "connector_syncs"

    connector_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)  # e.g., 'google_drive', 'notion'
    last_sync_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    # Sync status: 'idle', 'syncing', 'completed', 'failed'
    status: Mapped[str] = mapped_column(String(50), default="idle", nullable=False)
