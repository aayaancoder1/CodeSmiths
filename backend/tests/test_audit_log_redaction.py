from unittest.mock import AsyncMock

import pytest

from app.audit.service import AuditService


@pytest.mark.asyncio
async def test_audit_details_are_persisted_without_reaching_stdout(caplog):
    repository = AsyncMock()
    repository.log_event.return_value = object()

    with caplog.at_level("INFO", logger="audit_log"):
        await AuditService(repository).log_action(
            operation="test.failure",
            status="failure",
            details={"error": "secret-token"},
        )

    assert repository.log_event.await_args.kwargs["details"] == {"error": "secret-token"}
    assert "secret-token" not in caplog.text
