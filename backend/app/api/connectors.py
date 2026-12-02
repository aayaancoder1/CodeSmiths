import uuid
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db_session
from app.dependencies.context import get_tenant_id
from app.schemas.job import ConnectorSyncResponse, ConnectorSyncRequest
from app.connectors import CONNECTOR_REGISTRY

router = APIRouter(prefix="/connectors", tags=["Connectors"])


@router.get(
    "",
    response_model=List[str],
    summary="List available connectors",
    description="Retrieve list of all registered connector integration source keys."
)
async def list_connectors(tenant_id: uuid.UUID = Depends(get_tenant_id)):
    """Returns registry keys for configured connectable systems (Google Drive, Notion, Slack, Jira)."""
    return list(CONNECTOR_REGISTRY.keys())


@router.post(
    "/{connector}/sync",
    response_model=ConnectorSyncResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Trigger connector sync",
    description="Queue a Celery task to synchronize external files incrementally into the ingestion pipeline."
)
async def sync_connector(
    connector: str,
    body: ConnectorSyncRequest,
    db: AsyncSession = Depends(get_db_session),
    tenant_id: uuid.UUID = Depends(get_tenant_id)
):
    """Keep connector execution closed until credentials and worker tenancy are secured."""
    raise HTTPException(status_code=503, detail="Connector sync is unavailable until credential storage and worker authorization are configured")

