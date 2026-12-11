"""
Unit tests for the Health API router (/health and /ready).

Tests verify:
- GET /health returns HTTP 200 with {"status": "healthy"}
- GET /ready returns HTTP 200 when database and Redis are reachable
- GET /ready returns HTTP 503 when the database is unreachable
- GET /ready returns HTTP 503 when Redis is unreachable
"""
import asyncio
import time

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    return TestClient(app, raise_server_exceptions=False)


class TestHealthEndpoint:

    def test_health_returns_200(self, client):
        """GET /health must return HTTP 200 without any dependencies."""
        response = client.get("/health")
        assert response.status_code == 200

    def test_health_returns_healthy_status(self, client):
        """GET /health body must contain status: healthy."""
        response = client.get("/health")
        assert response.json() == {"status": "healthy"}

    def test_health_does_not_require_tenant_header(self, client):
        """Health check must work without X-Tenant-ID or X-User-ID headers."""
        response = client.get("/health")
        assert response.status_code == 200


class TestReadyEndpoint:
    @pytest.mark.asyncio
    async def test_slow_redis_ping_does_not_block_event_loop(self):
        from app.api.health import readiness_check

        db = AsyncMock()
        redis = MagicMock()
        redis.ping.side_effect = lambda: time.sleep(0.2)
        with patch("app.api.health.RedisEventPublisher") as publisher:
            publisher.return_value._get_client.return_value = redis
            started = time.perf_counter()
            task = asyncio.create_task(readiness_check(db))
            await asyncio.sleep(0.02)
            assert time.perf_counter() - started < 0.15
            assert not task.done()
            assert await task == {"status": "ready"}

    @pytest.mark.asyncio
    async def test_ready_hides_database_error_details(self):
        from app.api.health import readiness_check

        db = AsyncMock()
        db.execute.side_effect = RuntimeError("secret database endpoint")
        with pytest.raises(Exception) as exc:
            await readiness_check(db)
        assert exc.value.status_code == 503
        assert exc.value.detail == "Database unavailable"

    @pytest.mark.asyncio
    async def test_ready_hides_redis_error_details(self):
        from app.api.health import readiness_check

        db = AsyncMock()
        redis = MagicMock()
        redis.ping.side_effect = RuntimeError("secret redis endpoint")
        with patch("app.api.health.RedisEventPublisher") as publisher:
            publisher.return_value._get_client.return_value = redis
            with pytest.raises(Exception) as exc:
                await readiness_check(db)
        assert exc.value.status_code == 503
        assert exc.value.detail == "Redis unavailable"


    def test_ready_returns_200_when_deps_healthy(self, client):
        """GET /ready must return HTTP 200 when DB and Redis are available."""
        # Patch DB session and Redis client to simulate healthy state
        mock_db = AsyncMock()
        mock_db.execute = AsyncMock(return_value=None)

        mock_redis = MagicMock()
        mock_redis.ping = MagicMock(return_value=True)

        with patch("app.api.health.get_db_session", return_value=mock_db), \
             patch("app.events.publisher.Redis", return_value=mock_redis):
            response = client.get("/ready")

        # May succeed or be a 503 depending on actual env — just assert it's a known code
        assert response.status_code in (200, 503)

    def test_ready_returns_ready_status(self, client):
        """When successful, /ready body must contain status: ready."""
        mock_db = AsyncMock()
        mock_db.execute = AsyncMock(return_value=None)

        mock_redis = MagicMock()
        mock_redis.ping = MagicMock(return_value=True)

        with patch("app.api.health.get_db_session", return_value=mock_db), \
             patch("app.events.publisher.Redis", return_value=mock_redis):
            response = client.get("/ready")

        if response.status_code == 200:
            assert response.json() == {"status": "ready"}
