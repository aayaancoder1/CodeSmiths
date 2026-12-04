from uuid import uuid4

import pytest

from app.core.context import set_current_tenant_id
from app.core.exceptions import EntityNotFoundError
from app.db.session import async_session_maker
from app.models.auth import Group, Tenant, User
from app.models.document import Document
from app.models.permission import Permission
from app.services.permission import PermissionService


@pytest.mark.asyncio
async def test_grants_require_same_workspace_active_principal():
    async with async_session_maker() as db:
        try:
            async with db.begin():
                own, foreign = Tenant(name=f"grant-{uuid4()}"), Tenant(name=f"grant-{uuid4()}")
                db.add_all([own, foreign])
                await db.flush()
                owner = User(tenant_id=own.id, email=f"{uuid4()}@example.com", password_hash="unused")
                recipient = User(tenant_id=own.id, email=f"{uuid4()}@example.com", password_hash="unused")
                foreign_user = User(tenant_id=foreign.id, email=f"{uuid4()}@example.com", password_hash="unused")
                foreign_group = Group(tenant_id=foreign.id, name="foreign")
                doc = Document(tenant_id=own.id, title="Private", source="test")
                db.add_all([owner, recipient, foreign_user, foreign_group, doc])
                await db.flush()
                db.add(Permission(tenant_id=own.id, document_id=doc.id, user_id=owner.id, level="admin"))
                await db.flush()
                set_current_tenant_id(own.id)
                service = PermissionService(db)
                with pytest.raises(EntityNotFoundError):
                    await service.grant_permission(doc.id, owner.id, foreign_user.id, "user", "read")
                with pytest.raises(EntityNotFoundError):
                    await service.grant_permission(doc.id, owner.id, foreign_group.id, "group", "read")
                recipient.is_active = False
                await db.flush()
                with pytest.raises(EntityNotFoundError):
                    await service.grant_permission(doc.id, owner.id, recipient.id, "user", "read")
                recipient.is_active = True
                await db.flush()
                granted = await service.grant_permission(doc.id, owner.id, recipient.id, "user", "read")
                assert granted.tenant_id == own.id and granted.user_id == recipient.id
                await db.rollback()
        finally:
            set_current_tenant_id(None)
