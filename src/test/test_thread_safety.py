

from concurrent.futures import ThreadPoolExecutor

from python_rate_limit.token_bucket import TokenBucketLimiter


def test_no_double_spend_with_same_client(clock):
    limiter = TokenBucketLimiter(capacity=1, refill_rate_per_second=0, now_ms=clock.now)

    with ThreadPoolExecutor(max_workers=20) as pool:
        results = list(pool.map(lambda _: limiter.allow("u"), range(100)))

    allowed_count = sum(1 for r in results if r.allowed)
    assert allowed_count == 1


def test_different_clients_not_blocked(clock):
    limiter = TokenBucketLimiter(capacity=5, refill_rate_per_second=0, now_ms=clock.now)
    with ThreadPoolExecutor(max_workers=20) as pool:
        results_a = list(pool.map(lambda _: limiter.allow("a"), range(100)))
        results_b = list(pool.map(lambda _: limiter.allow("b"), range(100)))
    assert sum(r.allowed for r in results_a) == 5
    assert sum(r.allowed for r in results_b) == 5
