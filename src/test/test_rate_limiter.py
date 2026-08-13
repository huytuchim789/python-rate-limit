import pytest

from python_rate_limit.rate_limiter import RateLimiter


def make_rate_limiter(clock, capacity=100, rate=10):
    configs = [
        {
            "endpoint": "/search",
            "algorithm": "TokenBucket",
            "algoConfig": {"capacity": capacity, "refillRatePerSecond": rate},
        }
    ]
    default = {
        "algorithm": "TokenBucket",
        "algoConfig": {"capacity": 5, "refillRatePerSecond": 1},
    }
    return RateLimiter(configs, default, clock.now)


def test_update_existing_endpoint_changes_config(clock):
    rl = make_rate_limiter(clock)
    rl.update_endpoint_config(
        "/search",
        {
            "algorithm": "TokenBucket",
            "algoConfig": {"capacity": 50, "refillRatePerSecond": 5},
        },
    )
    assert rl._limiters["/search"].capacity == 50
    assert rl._limiters["/search"].refill_rate_per_second == 5


def test_update_preserves_state_under_new_capacity(clock):
    rl = make_rate_limiter(clock)
    rl.allow("u1", "/search")
    rl.update_endpoint_config(
        "/search",
        {
            "algorithm": "TokenBucket",
            "algoConfig": {"capacity": 80, "refillRatePerSecond": 5},
        },
    )
    assert rl._limiters["/search"].buckets["u1"].tokens == 80


def test_update_keeps_tokens_when_below_new_capacity(clock):
    rl = make_rate_limiter(clock)
    rl.allow("u1", "/search")
    rl.allow("u1", "/search")
    rl.update_endpoint_config(
        "/search",
        {
            "algorithm": "TokenBucket",
            "algoConfig": {"capacity": 150, "refillRatePerSecond": 10},
        },
    )
    assert rl._limiters["/search"].buckets["u1"].tokens == 98


def test_update_creates_new_endpoint_limiter(clock):
    rl = make_rate_limiter(clock)
    rl.update_endpoint_config(
        "/new",
        {
            "algorithm": "SlidingWindowLog",
            "algoConfig": {"maxRequests": 3, "windowMs": 1000},
        },
    )
    assert "/new" in rl._limiters
    assert rl._limiters["/new"]._now_ms == clock.now
    assert rl.allow("u1", "/new").allowed is True


def test_allow_reflects_updated_limit(clock):
    rl = make_rate_limiter(clock)
    rl.update_endpoint_config(
        "/search",
        {
            "algorithm": "TokenBucket",
            "algoConfig": {"capacity": 1, "refillRatePerSecond": 0},
        },
    )
    assert rl.allow("u1", "/search").allowed is True
    assert rl.allow("u1", "/search").allowed is False
