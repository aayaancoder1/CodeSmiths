import json

import pytest

from app.core.exceptions import BrainException, ConnectorError, EventPublishError, ParserError
from app.main import external_failure_exception_handler, generic_brain_exception_handler, server_side_brain_exception_handler


@pytest.mark.parametrize(
    "error,handler,expected_status",
    [
        (ParserError("PDF", "secret-token", {"original_error": "secret-token"}), external_failure_exception_handler, 400),
        (ConnectorError("remote", "secret-token", {"original_error": "secret-token"}), external_failure_exception_handler, 400),
        (EventPublishError("secret-token", {"original_error": "secret-token"}), server_side_brain_exception_handler, 500),
        (BrainException("secret-token", details={"original_error": "secret-token"}), generic_brain_exception_handler, 500),
    ],
)
@pytest.mark.asyncio
async def test_internal_error_text_is_not_returned(error, handler, expected_status, caplog):
    response = await handler(None, error)
    body = json.loads(response.body)

    assert response.status_code == expected_status
    assert body["code"] == error.code
    assert body["details"] == {}
    assert "secret-token" not in response.body.decode()
    assert "secret-token" not in caplog.text
