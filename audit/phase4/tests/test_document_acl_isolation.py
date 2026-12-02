from uuid import uuid4

import pytest

from app.core.context import set_current_tenant_id
from app.core.exceptions import PermissionDeniedError
from app.db.session import async_session_maker
from app.models.auth import Tenant, User
from app.models.document import Document
from app.models.permission import Permission
from app.permissions.engine import PermissionEngine
from app.repositories.permission import PermissionRepository
from app.services.document import DocumentService


@pytest.mark.asyncio
async def test_document_acl_does_not_cross_tenants_or_inactive_memberships():
    async with async_session_maker() as db:
        try:
            async with db.begin():
                left, right = Tenant(name=f"acl-left-{uuid4()}"), Tenant(name=f"acl-right-{uuid4()}")
                db.add_all([left, right])
                await db.flush()
                left_user = User(tenant_id=left.id, email=f"{uuid4()}@example.com", password_hash="unused")
                right_user = User(tenant_id=right.id, email=f"{uuid4()}@example.com", password_hash="unused")
                left_doc = Document(tenant_id=left.id, title="Left", source="test")
                right_doc = Document(tenant_id=right.id, title="Right", source="test")
                db.add_all([left_user, right_user, left_doc, right_doc])
                await db.flush()
                db.add_all([
                    Permission(tenant_id=left.id, document_id=left_doc.id, user_id=left_user.id, level="read"),
                    Permission(tenant_id=right.id, document_id=right_doc.id, user_id=right_user.id, level="read"),
                    Permission(tenant_id=right.id, document_id=right_doc.id, user_id=left_user.id, level="admin"),
                ])
                await db.flush()
                engine = PermissionEngine(PermissionRepository(db))
                documents = DocumentService(db)
                set_current_tenant_id(left.id)
                assert await engine.has_document_access(left_user.id, left_doc.id, "read", db)
                assert [doc.id for doc in await documents.list_documents(left_user.id)] == [left_doc.id]
                with pytest.raises(PermissionDeniedError):
                    await engine.has_document_access(left_user.id, right_doc.id, "read", db)
                set_current_tenant_id(right.id)
                assert await engine.has_document_access(right_user.id, right_doc.id, "read", db)
                assert [doc.id for doc in await documents.list_documents(right_user.id)] == [right_doc.id]
                with pytest.raises(PermissionDeniedError):
                    await engine.has_document_access(left_user.id, right_doc.id, "read", db)
                with pytest.raises(PermissionDeniedError):
                    await documents.list_documents(left_user.id)
                right_user.is_active = False
                await db.flush()
                with pytest.raises(PermissionDeniedError):
                    await engine.has_document_access(right_user.id, right_doc.id, "read", db)
                await db.rollback()
        finally:
            set_current_tenant_id(None)
