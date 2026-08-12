from abc import ABC, abstractmethod

from python_rate_limit.result import RateLimitResult


class Limiter(ABC):
    @abstractmethod
    def allow(self, key: str) -> RateLimitResult: ...
