import uuid
from datetime import datetime
from typing import List
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import get_db_session
from app.dependencies.context import get_tenant_id, get_user_id
from app.schemas.document import DocumentResponse, DocumentUploadResponse
from app.services.document import DocumentService
from app.services.ingestion import IngestionService
from app.connectors.base import ConnectorDocument
from app.repositories.permission import PermissionRepository
from app.core.exceptions import BrainException, EntityNotFoundError, PermissionDeniedError
from app.services.upload_validation import read_valid_upload
from app.services.file_storage import store_original
from app.models.job import Job
from app.models.document import DocumentVersion
from pydantic import BaseModel
from app.permissions.engine import PermissionEngine
from app.repositories.document import DocumentRepository

router = APIRouter(prefix="/documents", tags=["Documents"])


class VersionSummary(BaseModel):
    version: int
    word_count: int
    created_at: datetime
    is_active: bool


class PreviewResponse(BaseModel):
    text: str
    truncated: bool


@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload and ingest a document",
    description="Manually upload a document. It will be parsed, chunked, and stored, and the uploading user will be granted administrator access."
)
async def upload_document(
    file: UploadFile = File(...),
    title: str = Form(None),
    db: AsyncSession = Depends(get_db_session),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
    user_id: uuid.UUID = Depends(get_user_id)
):
    """Processes manual file uploads via FastAPI multi-part form data."""
    filename, content, mime_type, file_extension = await read_valid_upload(file)
    document_title = (title or filename).strip()
    if not document_title or len(document_title) > 512:
        raise HTTPException(status_code=422, detail="Document title must be 1–512 characters")
    stored_path = None
    try:
        stored_path = store_original(tenant_id, content)
        # Instantiate FileUploadConnector via registry to conform to connector architecture
        from app.connectors import get_connector_class
        conn_cls = get_connector_class("file_upload")
        connector = conn_cls(config={})

        # Map details through the connector
        conn_doc = connector.convert_to_connector_document(
            filename=filename,
            content=content,
            mime_type=mime_type,
            file_extension=file_extension,
            title=document_title
        )
        conn_doc.metadata["storage_path"] = str(stored_path)

        ingestion_service = IngestionService(db)
        doc = await ingestion_service.ingest_connector_document(conn_doc, "upload")

        # Ensure the creator has administrative permission over this uploaded document
        perm_repo = PermissionRepository(db)
        existing_perms = await perm_repo.get_acl_for_document(doc.id)
        if not any(p.user_id == user_id for p in existing_perms):
            await perm_repo.create({
                "document_id": doc.id,
                "user_id": user_id,
                "level": "admin"
            })

        # Fetch active version to get correct chunk count
        chunks_count = 0
        if doc.id:
            from app.repositories.document import DocumentRepository
            doc_repo = DocumentRepository(db)
            active_ver = await doc_repo.get_active_version(doc.id)
            if active_ver:
                chunks = await doc_repo.get_chunks_for_version(active_ver.id)
                chunks_count = len(chunks)

        job = (await db.execute(select(Job).where(
            Job.tenant_id == tenant_id,
            Job.document_id == doc.id,
            Job.version == doc.current_version,
            Job.job_type == "document_index",
        ))).scalar_one()
        response = DocumentUploadResponse(
            document_id=doc.id,
            indexing_job_id=job.id,
            title=doc.title,
            version=doc.current_version,
            chunks_count=chunks_count
        )
        await db.commit()
        return response

    except BrainException as e:
        await db.rollback()
        if stored_path:
            stored_path.unlink(missing_ok=True)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except Exception:
        await db.rollback()
        if stored_path:
            stored_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Document upload failed"
        )


@router.post("/{document_id}/versions", response_model=DocumentUploadResponse, status_code=201)
async def replace_document(
    document_id: uuid.UUID,
    file: UploadFile = File(...),
    title: str = Form(None),
    db: AsyncSession = Depends(get_db_session),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
    user_id: uuid.UUID = Depends(get_user_id),
):
    """Create a new version only for an upload the member can edit."""
    try:
        await PermissionEngine(PermissionRepository(db)).has_document_access(user_id, document_id, "write", db)
    except PermissionDeniedError:
        raise HTTPException(status_code=404, detail="Document not found") from None
    doc = await DocumentRepository(db).get(document_id)
    if not doc or not doc.is_active or doc.source != "upload":
        raise HTTPException(status_code=404, detail="Upload document not found")
    filename, content, mime_type, extension = await read_valid_upload(file)
    document_title = (title or doc.title).strip()
    if not document_title or len(document_title) > 512:
        raise HTTPException(status_code=422, detail="Document title must be 1–512 characters")
    stored_path = store_original(tenant_id, content)
    try:
        from app.connectors import get_connector_class
        connector = get_connector_class("file_upload")(config={})
        source = connector.convert_to_connector_document(
            filename=filename, content=content, mime_type=mime_type,
            file_extension=extension, title=document_title,
        )
        source.metadata["storage_path"] = str(stored_path)
        updated = await IngestionService(db).ingest_connector_document(source, "upload", existing_document_id=document_id)
        job = (await db.execute(select(Job).where(
            Job.tenant_id == tenant_id, Job.document_id == document_id,
            Job.version == updated.current_version, Job.job_type == "document_index",
        ))).scalar_one()
        active = await DocumentRepository(db).get_active_version(document_id)
        chunks_count = len(await DocumentRepository(db).get_chunks_for_version(active.id))
        await db.commit()
        return DocumentUploadResponse(
            document_id=document_id, indexing_job_id=job.id,
            title=updated.title, version=updated.current_version,
            chunks_count=chunks_count,
        )
    except BrainException as exc:
        await db.rollback()
        stored_path.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail=exc.message) from None
    except Exception:
        await db.rollback()
        stored_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail="Document replacement failed") from None


@router.get("/{document_id}/versions", response_model=list[VersionSummary])
async def list_document_versions(
    document_id: uuid.UUID,
    db: AsyncSession = Depends(get_db_session),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
    user_id: uuid.UUID = Depends(get_user_id),
):
    try:
        await PermissionEngine(PermissionRepository(db)).has_document_access(user_id, document_id, "read", db)
    except PermissionDeniedError:
        raise HTTPException(status_code=404, detail="Document not found") from None
    versions = (await db.execute(select(DocumentVersion).where(
        DocumentVersion.tenant_id == tenant_id,
        DocumentVersion.document_id == document_id,
    ).order_by(DocumentVersion.version_number.desc()))).scalars().all()
    return [VersionSummary(version=item.version_number, word_count=item.word_count,
                           created_at=item.created_at, is_active=item.is_active) for item in versions]


@router.get("/{document_id}/preview", response_model=PreviewResponse)
async def preview_document(
    document_id: uuid.UUID,
    db: AsyncSession = Depends(get_db_session),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
    user_id: uuid.UUID = Depends(get_user_id),
):
    try:
        text = await DocumentService(db).get_document_raw_text(document_id, user_id)
    except (PermissionDeniedError, EntityNotFoundError):
        raise HTTPException(status_code=404, detail="Document not found") from None
    return PreviewResponse(text=text[:20000], truncated=len(text) > 20000)


@router.get(
    "",
    response_model=List[DocumentResponse],
    summary="List all tenant documents",
    description="Retrieve all active documents scoped to the authenticated tenant."
)
async def list_documents(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    db: AsyncSession = Depends(get_db_session),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
    user_id: uuid.UUID = Depends(get_user_id)
):
    doc_service = DocumentService(db)
    docs = await doc_service.list_documents(user_id=user_id, skip=skip, limit=limit)
    return docs


@router.get(
    "/{document_id}",
    response_model=DocumentResponse,
    summary="Retrieve document metadata",
    description="Get metadata for a single document. Enforces read ACL permissions."
)
async def get_document(
    document_id: uuid.UUID,
    db: AsyncSession = Depends(get_db_session),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
    user_id: uuid.UUID = Depends(get_user_id)
):
    doc_service = DocumentService(db)
    try:
        doc = await doc_service.get_document(document_id, user_id=user_id)
        return doc
    except EntityNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)
    except PermissionDeniedError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=e.message)


@router.delete(
    "/{document_id}",
    response_model=DocumentResponse,
    summary="Delete a document",
    description="Soft-delete a document container, marking it inactive. Enforces admin/write ACL permissions."
)
async def delete_document(
    document_id: uuid.UUID,
    db: AsyncSession = Depends(get_db_session),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
    user_id: uuid.UUID = Depends(get_user_id)
):
    doc_service = DocumentService(db)
    try:
        doc = await doc_service.delete_document(document_id, user_id=user_id)
        await db.commit()
        await db.refresh(doc)
        return doc
    except EntityNotFoundError as e:
        await db.rollback()
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)
    except PermissionDeniedError as e:
        await db.rollback()
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=e.message)
    except Exception:
        await db.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Document deletion failed") from None
