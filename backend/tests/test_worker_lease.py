from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest

from app.services.job_queue import JobLeaseLost
from app.workers.document_index import keep_job_lease


@pytest.mark.asyncio
async def test_worker_stops_when_heartbeat_loses_lease():
    db = AsyncMock()
    transaction = MagicMock()
    transaction.__aenter__ = AsyncMock(return_value=None)
    transaction.__aexit__ = AsyncMock(return_value=False)
    db.begin = MagicMock(return_value=transaction)
    session = MagicMock()
    session.__aenter__ = AsyncMock(return_value=db)
    session.__aexit__ = AsyncMock(return_value=False)
    job_id = uuid4()

    with patch("app.workers.document_index.async_session_maker", return_value=session), \
         patch("app.workers.document_index.asyncio.sleep", new_callable=AsyncMock), \
         patch("app.workers.document_index.renew_document_job_lease", new_callable=AsyncMock, return_value=False) as renew:
        with pytest.raises(JobLeaseLost):
            await keep_job_lease(job_id, 2)

    renew.assert_awaited_once_with(db, job_id, 2)
