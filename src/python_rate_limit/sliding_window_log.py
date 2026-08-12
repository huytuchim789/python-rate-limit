from collections import deque

from python_rate_limit.result import RateLimitResult
from python_rate_limit.time import default_now_ms

from .limiter import Limiter


class RequestLog:
    def __init__(self) -> None:
        self.timestamps: deque[int] = deque()


class SlidingWindowLogLimiter(Limiter):
    def __init__(
        self, max_requests: int, window_ms: int, now_ms=default_now_ms
    ) -> None:
        self.max_requests = max_requests
        self.window_ms = window_ms
        self.logs: dict[str, RequestLog] = {}
        self._now_ms = now_ms

    def allow(self, key: str) -> RateLimitResult:
        pass
