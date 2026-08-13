from python_rate_limit.time import default_now_ms

from .limiter import Limiter
from .sliding_window_log import SlidingWindowLogLimiter
from .token_bucket import TokenBucketLimiter


class LimiterFactory:
    def create(self, config: dict, now_ms=None) -> Limiter:
        algorithm = config["algorithm"]
        algo_config = config["algoConfig"]
        if now_ms is None:
            now_ms = default_now_ms
        if algorithm == "TokenBucket":
            return TokenBucketLimiter(
                algo_config["capacity"],
                algo_config["refillRatePerSecond"],
                now_ms,
            )
        elif algorithm == "SlidingWindowLog":
            return SlidingWindowLogLimiter(
                algo_config["maxRequests"],
                algo_config["windowMs"],
                now_ms,
            )
        raise ValueError(f"Unknown algorithm: {algorithm}")
