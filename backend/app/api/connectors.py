import uuid
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from app.dependencies.context import get_tenant_id

router = APIRouter(prefix="/connectors", tags=["Connectors"])


@router.get(
    "",
    response_model=List[str],
    summary="List available connectors",
    description="Retrieve list of all registered connector integration source keys."
)
async def list_connectors(tenant_id: uuid.UUID = Depends(get_tenant_id)):
    """Only manual upload is available until external connector auth is secured."""
    return ["file_upload"]


@router.post(
    "/{connector}/sync",
    status_code=status.HTTP_202_ACCEPTED,
    summary="Trigger connector sync",
    description="Queue a Celery task to synchronize external files incrementally into the ingestion pipeline."
)
async def sync_connector(
    connector: str,
    tenant_id: uuid.UUID = Depends(get_tenant_id)
):
    """Keep connector execution closed until credentials and worker tenancy are secured."""
    raise HTTPException(status_code=503, detail="Connector sync is unavailable until credential storage and worker authorization are configured")
