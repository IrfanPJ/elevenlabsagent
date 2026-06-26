"""Lightweight in-memory sliding-window rate limiting middleware.

Suitable for single-process deployments. For multi-instance production
deployments, back this with Redis (e.g. via `slowapi` + Redis storage).
"""
from __future__ import annotations

import time
from collections import defaultdict, deque

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import JSONResponse


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(
        self,
        app,
        *,
        requests_per_minute: int,
        webhook_requests_per_minute: int,
        webhook_path_prefix: str = "/api/v1/webhooks",
    ) -> None:
        super().__init__(app)
        self._limit = requests_per_minute
        self._webhook_limit = webhook_requests_per_minute
        self._webhook_prefix = webhook_path_prefix
        self._window_seconds = 60
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def _limit_for(self, path: str) -> int:
        return self._webhook_limit if path.startswith(self._webhook_prefix) else self._limit

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint):
        client_ip = request.client.host if request.client else "unknown"
        key = f"{client_ip}:{request.url.path}"
        limit = self._limit_for(request.url.path)

        now = time.monotonic()
        bucket = self._hits[key]
        while bucket and now - bucket[0] > self._window_seconds:
            bucket.popleft()

        if len(bucket) >= limit:
            return JSONResponse(
                status_code=429,
                content={"error": {"code": "rate_limit_exceeded", "message": "Too many requests"}},
                headers={"Retry-After": str(self._window_seconds)},
            )

        bucket.append(now)
        return await call_next(request)
