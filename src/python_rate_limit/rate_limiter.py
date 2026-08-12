from python_rate_limit.factory import LimiterFactory
from python_rate_limit.limiter import Limiter
from python_rate_limit.result import RateLimitResult


class RateLimiter:
    def __init__(self, configs: list[dict], default_config: dict, now_ms=None) -> None:
        factory = LimiterFactory()
        self._limiters: dict[str, Limiter] = {}
        for config in configs:
            endpoint = config.get("endpoint")
            if endpoint is None:
                continue
            self._limiters[endpoint] = factory.create(config, now_ms)
        self._default_limiter = factory.create(default_config, now_ms)

    def allow(self, client_id: str, endpoint: str) -> RateLimitResult:
        limiter = self._limiters.get(endpoint, self._default_limiter)
        return limiter.allow(client_id)
