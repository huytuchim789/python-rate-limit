from collections.abc import Callable
from math import ceil
from threading import Lock

from python_rate_limit.time import default_now_ms

from .limiter import Limiter
from .result import RateLimitResult


class TokenBucket:
    def __init__(self, initial_tokens: float, time_ms: int) -> None:
        self.tokens = initial_tokens
        self.last_refill_time = time_ms
        self.lock = Lock()


class TokenBucketLimiter(Limiter):
    def __init__(
        self,
        capacity: int,
        refill_rate_per_second: int,
        now_ms: Callable[[], int] = default_now_ms,
    ):
        self.capacity = capacity
        self.refill_rate_per_second = refill_rate_per_second
        self.buckets: dict[str, TokenBucket] = {}
        self._buckets_lock = Lock()
        self._now_ms = now_ms

    def allow(self, key: str) -> RateLimitResult:
        with self._buckets_lock:
            bucket = self._get_or_create_bucket(key)
        with bucket.lock:
            now = self._now_ms()
            elapsed = now - bucket.last_refill_time
            to_add = elapsed * self.refill_rate_per_second / 1000
            bucket.tokens = round(min(self.capacity, bucket.tokens + to_add), 6)
            bucket.last_refill_time = now
            if bucket.tokens >= 1:
                bucket.tokens -= 1
                allowed = True
                remaining = int(bucket.tokens)
                retry_after_ms = None
            else:
                tokens_needed = 1 - bucket.tokens
                if self.refill_rate_per_second > 0:
                    retry_after_ms = ceil(
                        tokens_needed * 1000 / self.refill_rate_per_second
                    )
                else:
                    retry_after_ms = None
                allowed = False
                remaining = 0
        return RateLimitResult(allowed, remaining, retry_after_ms)

    def _get_or_create_bucket(self, key: str) -> TokenBucket:
        if key not in self.buckets:
            self.buckets[key] = TokenBucket(self.capacity, self._now_ms())
        return self.buckets[key]

    def update_config(self, algo_config: dict) -> None:
        self.capacity = algo_config["capacity"]
        self.refill_rate_per_second = algo_config["refillRatePerSecond"]
        for bucket in self.buckets.values():
            bucket.tokens = min(bucket.tokens, self.capacity)
