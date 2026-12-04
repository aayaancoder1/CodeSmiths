import asyncio
from unittest.mock import AsyncMock, patch

import pytest

from app.workers.document_index import run_forever


@pytest.mark.asyncio
async def test_worker_recovers_after_claim_failure():
    run_once = AsyncMock(side_effect=[RuntimeError("temporary database outage"), True, asyncio.CancelledError()])
    sleep = AsyncMock()
    with patch("app.workers.document_index.run_once", run_once), patch("app.workers.document_index.asyncio.sleep", sleep):
        with pytest.raises(asyncio.CancelledError):
            await run_forever()

    assert run_once.await_count == 3
    sleep.assert_awaited_once_with(2)
