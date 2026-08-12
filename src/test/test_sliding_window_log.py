from python_rate_limit.sliding_window_log import SlidingWindowLogLimiter


def make_limiter(clock, max_requests=3, window_ms=1000):
    return SlidingWindowLogLimiter(max_requests, window_ms, clock.now)


def test_allows_below_limit(clock):
    limiter = make_limiter(clock)
    r1 = limiter.allow("u")
    r2 = limiter.allow("u")
    r3 = limiter.allow("u")
    assert r1.allowed and r2.allowed and r3.allowed
    assert (r1.remaining, r2.remaining, r3.remaining) == (2, 1, 0)


def test_denies_at_limit(clock):
    limiter = make_limiter(clock, max_requests=3)
    for _ in range(3):
        limiter.allow("u")
    result = limiter.allow("u")
    assert result.allowed is False
    assert result.remaining == 0


def test_retry_after_uses_oldest(clock):
    limiter = make_limiter(clock, max_requests=3, window_ms=1000)
    for _ in range(3):
        limiter.allow("u")
    clock.advance(200)
    result = limiter.allow("u")
    assert result.retry_after_ms == 800


def test_old_timestamps_expire(clock):
    limiter = make_limiter(clock, max_requests=3, window_ms=1000)
    for _ in range(3):
        limiter.allow("u")
    clock.advance(1002)
    result = limiter.allow("u")
    assert result.allowed is True


def test_clients_are_independent(clock):
    limiter = make_limiter(clock, max_requests=1)
    assert limiter.allow("a").allowed is True
    assert limiter.allow("b").allowed is True
    assert limiter.allow("a").allowed is False


def test_mixed_prune_and_fill(clock):
    limiter = make_limiter(clock, max_requests=3, window_ms=1000)
    limiter.allow("u")
    clock.advance(1500)
    limiter.allow("u")
    limiter.allow("u")
    limiter.allow("u")
    result = limiter.allow("u")
    assert result.allowed is False
