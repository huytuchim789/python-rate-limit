import pytest

from python_rate_limit.token_bucket import TokenBucketLimiter


def make_limiter(clock, capacity=10, rate=1):
    return TokenBucketLimiter(capacity, rate, clock.now)


def test_first_request_gets_full_burst(clock):
    limiter = make_limiter(clock)
    result = limiter.allow("user1")
    assert result.allowed is True
    assert result.remaining == 9
    assert result.retry_after_ms is None


def test_refills_partial_tokens(clock):
    limiter = make_limiter(clock, capacity=10, rate=1)
    limiter.allow("user1")
    clock.advance(500)
    result = limiter.allow("user1")
    assert result.allowed is True
    assert result.remaining == 8


def test_denies_when_bucket_empty(clock):
    limiter = make_limiter(clock, capacity=3, rate=1)
    for _ in range(3):
        limiter.allow("user1")
    clock.advance(100)
    result = limiter.allow("user1")
    assert result.allowed is False
    assert result.remaining == 0
    assert result.retry_after_ms == 900


def test_refill_capped_by_capacity(clock):
    limiter = make_limiter(clock, capacity=5, rate=1)
    limiter.allow("user1")
    clock.advance(60000)
    result = limiter.allow("user1")
    assert result.allowed is True
    assert result.remaining == 4


def test_clients_are_independent(clock):
    limiter = make_limiter(clock, capacity=1, rate=0)
    assert limiter.allow("a").allowed is True
    assert limiter.allow("b").allowed is True
    assert limiter.allow("a").allowed is False
