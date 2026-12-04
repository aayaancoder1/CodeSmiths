import uuid
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi import HTTPException

from app.api.documents import delete_document
from app.api.permissions import grant_permission, revoke_permission


@pytest.mark.asyncio
@pytest.mark.parametrize("operation", ["grant", "revoke", "delete"])
async def test_internal_errors_do_not_reach_clients(operation):
    db = AsyncMock()
    user_id = uuid.uuid4()
    document_id = uuid.uuid4()
    secret = "internal database address"

    if operation == "grant":
        body = MagicMock(principal_id=uuid.uuid4(), principal_type="user", level="read")
        with patch("app.api.permissions.PermissionService") as service:
            service.return_value.grant_permission = AsyncMock(side_effect=RuntimeError(secret))
            action = grant_permission(body, document_id, db, uuid.uuid4(), user_id)
            with pytest.raises(HTTPException) as exc:
                await action
    elif operation == "revoke":
        with patch("app.api.permissions.PermissionService") as service:
            service.return_value.revoke_permission = AsyncMock(side_effect=RuntimeError(secret))
            with pytest.raises(HTTPException) as exc:
                await revoke_permission(uuid.uuid4(), db, uuid.uuid4(), user_id)
    else:
        with patch("app.api.documents.DocumentService") as service:
            service.return_value.delete_document = AsyncMock(side_effect=RuntimeError(secret))
            with pytest.raises(HTTPException) as exc:
                await delete_document(document_id, db, uuid.uuid4(), user_id)

    assert exc.value.status_code == 500
    assert secret not in exc.value.detail
    db.rollback.assert_awaited_once()
