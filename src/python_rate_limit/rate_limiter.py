from python_rate_limit import factory
from python_rate_limit.factory import LimiterFactory
from python_rate_limit.limiter import Limiter
from python_rate_limit.result import RateLimitResult


class RateLimiter:
    def __init__(self, configs: list[dict], default_config: dict, now_ms=None) -> None:
        self._factory = LimiterFactory()
        self._limiters: dict[str, Limiter] = {}
        self._now_ms = now_ms
        for config in configs:
            endpoint = config.get("endpoint")
            if endpoint is None:
                continue
            self._limiters[endpoint] = self._factory.create(config, now_ms)
        self._default_limiter = self._factory.create(default_config, now_ms)

    def allow(self, client_id: str, endpoint: str) -> RateLimitResult:
        limiter = self._limiters.get(endpoint, self._default_limiter)
        return limiter.allow(client_id)

    def update_endpoint_config(self, endpoint: str, config: dict) -> None:
        limiter = self._limiters.get(endpoint)
        if limiter is not None:
            limiter.update_config(config["algoConfig"])
        else:
            self._limiters[endpoint] = self._factory.create(config, self._now_ms)
