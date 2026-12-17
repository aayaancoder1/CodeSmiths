"""Operator-only scrape endpoint for the isolated and future private network."""

from datetime import datetime, timezone
from hmac import compare_digest
import os
from pathlib import Path

from fastapi import APIRouter, Depends, Header, HTTPException
from fastapi.responses import Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from redis.asyncio import Redis
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.config import settings
from app.db.session import get_db_session
from app.models.job import Job
from app.ops_metrics import JOBS, OLDEST_PENDING, REGISTRY, WORKERS

router = APIRouter()


def require_metrics_token(x_ops_token: str | None = Header(default=None)) -> None:
    secret = os.getenv("OPS_METRICS_TOKEN", "")
    secret_file = Path("/run/secrets/OPS_METRICS_TOKEN")
    if not secret and secret_file.is_file():
        secret = secret_file.read_text().strip()
    if len(secret) < 32:
        raise HTTPException(status_code=404, detail="Not found")
    if x_ops_token is None or not compare_digest(x_ops_token, secret):
        raise HTTPException(status_code=403, detail="Forbidden")


@router.get("/internal/metrics", include_in_schema=False, dependencies=[Depends(require_metrics_token)])
async def metrics(db: AsyncSession = Depends(get_db_session)) -> Response:
    try:
        rows = await db.execute(select(Job.status, func.count()).group_by(Job.status))
        counts = dict(rows.all())
        oldest = (await db.execute(select(func.min(Job.created_at)).where(Job.status == "pending"))).scalar_one()
        worker_count = 0
        async with Redis.from_url(settings.REDIS_URL, socket_connect_timeout=2, socket_timeout=2) as redis:
            async for _ in redis.scan_iter(match="codesmiths:worker:heartbeat:*", count=10):
                worker_count += 1
                if worker_count >= 100:
                    break
    except Exception:
        raise HTTPException(status_code=503, detail="Operational metrics unavailable") from None
    for state in ("pending", "running", "completed", "failed"):
        JOBS.labels(state).set(counts.get(state, 0))
    age = max(0.0, (datetime.now(timezone.utc) - oldest).total_seconds()) if oldest else 0.0
    OLDEST_PENDING.set(age)
    WORKERS.set(worker_count)
    return Response(generate_latest(REGISTRY), media_type=CONTENT_TYPE_LATEST,
                    headers={"Cache-Control": "no-store"})
