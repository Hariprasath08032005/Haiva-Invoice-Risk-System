"""Lightweight in-memory sliding-window rate limiter for Haiva endpoints."""

import threading
import time
from collections import defaultdict, deque
from typing import Deque, Dict, Tuple

from fastapi import Depends, HTTPException, Request, status

from app.core.config import Settings, get_settings


class InMemoryRateLimiter:
    """Thread-safe sliding-window rate limiter keyed by client IP and path."""

    def __init__(self) -> None:
        self._hits: Dict[Tuple[str, str], Deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def check(self, key: Tuple[str, str], max_requests: int, window_seconds: int) -> None:
        now = time.monotonic()
        cutoff = now - window_seconds
        with self._lock:
            bucket = self._hits[key]
            while bucket and bucket[0] < cutoff:
                bucket.popleft()
            if len(bucket) >= max_requests:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Rate limit exceeded for Haiva AI endpoint. Please wait and retry.",
                )
            bucket.append(now)

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()


haiva_rate_limiter = InMemoryRateLimiter()


def enforce_haiva_rate_limit(
    request: Request,
    settings: Settings = Depends(get_settings),
) -> None:
    """FastAPI dependency enforcing configurable rate limits on Haiva routes."""
    client_host = request.client.host if request.client else "unknown"
    haiva_rate_limiter.check(
        key=(client_host, request.url.path),
        max_requests=settings.haiva_rate_limit_requests,
        window_seconds=settings.haiva_rate_limit_window_seconds,
    )
