import uuid
import logging
import re
import json
from time import perf_counter
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from fastapi import Request, Response
from app.core.context import tenant_id_ctx, request_id_ctx
from app.ops_metrics import API_LATENCY, API_REQUESTS

logger = logging.getLogger(__name__)


class RequestContextMiddleware(BaseHTTPMiddleware):
    """FastAPI Middleware managing Request Correlation ID and Multi-Tenant Context propagation."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        # 1. Correlation/Request ID extraction or generation
        supplied_id = request.headers.get("X-Request-ID", "")
        request_id = supplied_id if re.fullmatch(r"[A-Za-z0-9._-]{1,64}", supplied_id) else str(uuid.uuid4())

        # Tenant context is populated only after bearer-session validation.
        token_request_id = request_id_ctx.set(request_id)
        token_tenant_id = tenant_id_ctx.set(None)
        started = perf_counter()
        status_code = 500

        try:
            # Process the downstream pipeline
            response = await call_next(request)
            status_code = response.status_code
            
            # 4. Attach request correlation ID onto response headers
            response.headers["X-Request-ID"] = request_id
            return response
        finally:
            route = request.scope.get("route")
            route_name = route.path if route else "unmatched"
            duration = perf_counter() - started
            if route_name != "/internal/metrics":
                method = request.method if request.method in {"GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"} else "OTHER"
                API_REQUESTS.labels(method, route_name, f"{status_code // 100}xx").inc()
                API_LATENCY.labels(route_name).observe(duration)
            logger.info(json.dumps({
                "event": "http_request", "request_id": request_id,
                "method": request.method, "route": route_name,
                "status": status_code, "duration_ms": round(duration * 1000, 2),
            }, separators=(",", ":")))
            # 5. Clean up task context variables to prevent bleed across concurrent requests
            request_id_ctx.reset(token_request_id)
            tenant_id_ctx.reset(token_tenant_id)
