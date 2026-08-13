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
        log = self._get_or_create_log(key)
        now = self._now_ms()
        cutoff = now - self.window_ms
        while log.timestamps and log.timestamps[0] < cutoff:
            log.timestamps.popleft()
        if len(log.timestamps) < self.max_requests:
            log.timestamps.append(now)
            return RateLimitResult(True, self.max_requests - len(log.timestamps), None)
        else:
            oldest = log.timestamps[0]
            retry_after_ms = (oldest + self.window_ms) - now
            return RateLimitResult(False, 0, retry_after_ms)

    def _get_or_create_log(self, key: str) -> RequestLog:
        if key not in self.logs:
            self.logs[key] = RequestLog()
        return self.logs[key]

    def update_config(self, algo_config: dict) -> None:
        self.max_requests = algo_config["maxRequests"]
        self.window_ms = algo_config["windowMs"]
