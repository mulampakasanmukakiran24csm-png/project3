import pytest

from backend.ratelimit import RateLimiter


def test_blocks_after_limit_and_isolates_keys():
    limiter = RateLimiter(limit=2, window=60)
    assert limiter.allow("a") and limiter.allow("a")
    assert not limiter.allow("a")
    assert limiter.allow("b")


def test_window_expiry(monkeypatch):
    now = [1000.0]
    monkeypatch.setattr("backend.ratelimit.time.monotonic", lambda: now[0])
    limiter = RateLimiter(limit=1, window=10)
    assert limiter.allow("a")
    assert not limiter.allow("a")
    now[0] += 11
    assert limiter.allow("a")


def test_invalid_configuration_rejected():
    with pytest.raises(ValueError):
        RateLimiter(limit=0, window=60)
