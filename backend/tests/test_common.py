"""Contract tests that must hold for every eviction policy."""
import pytest

from app.cache import ManualClock


def test_empty_cache_get_is_miss(cache_class):
    cache = cache_class(capacity=3)
    assert cache.get("missing") is None
    stats = cache.stats()
    assert stats.requests == 1
    assert stats.misses == 1
    assert stats.hits == 0


def test_capacity_must_be_positive(cache_class):
    with pytest.raises(ValueError):
        cache_class(capacity=0)
    with pytest.raises(ValueError):
        cache_class(capacity=-1)


def test_capacity_one(cache_class):
    cache = cache_class(capacity=1)
    cache.put("a", 1)
    assert cache.get("a") == 1
    cache.put("b", 2)
    assert cache.get("b") == 2
    assert len(cache) == 1


def test_put_and_get_multiple_keys(cache_class):
    cache = cache_class(capacity=5)
    for key in ("a", "b", "c"):
        cache.put(key, key.upper())
    assert cache.get("a") == "A"
    assert cache.get("b") == "B"
    assert cache.get("c") == "C"
    assert len(cache) == 3


def test_missing_key_returns_none(cache_class):
    cache = cache_class(capacity=3)
    cache.put("a", 1)
    assert cache.get("z") is None


def test_repeated_get_is_stable(cache_class):
    cache = cache_class(capacity=3)
    cache.put("a", 1)
    for _ in range(5):
        assert cache.get("a") == 1
    stats = cache.stats()
    assert stats.hits == 5
    assert stats.misses == 0


def test_updating_existing_key_does_not_grow_size(cache_class):
    cache = cache_class(capacity=3)
    cache.put("a", 1)
    cache.put("a", 2)
    assert len(cache) == 1
    assert cache.get("a") == 2


def test_eviction_happens_at_capacity(cache_class):
    cache = cache_class(capacity=2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("c", 3)
    assert len(cache) == 2
    assert cache.stats().evictions == 1


def test_delete_existing_key(cache_class):
    cache = cache_class(capacity=3)
    cache.put("a", 1)
    assert cache.delete("a") is True
    assert cache.get("a") is None
    assert len(cache) == 0


def test_delete_missing_key_returns_false(cache_class):
    cache = cache_class(capacity=3)
    assert cache.delete("nope") is False


def test_clear_empties_cache(cache_class):
    cache = cache_class(capacity=3)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.clear()
    assert len(cache) == 0
    assert cache.get("a") is None
    assert cache.get("b") is None


def test_contains(cache_class):
    cache = cache_class(capacity=3)
    cache.put("a", 1)
    assert "a" in cache
    assert "z" not in cache


def test_reset_stats(cache_class):
    cache = cache_class(capacity=3)
    cache.put("a", 1)
    cache.get("a")
    cache.get("missing")
    cache.reset_stats()
    stats = cache.stats()
    assert stats.requests == 0
    assert stats.hits == 0
    assert stats.misses == 0
    assert stats.evictions == 0
    # reset_stats must not touch the actual cache contents
    assert len(cache) == 1


def test_hit_and_miss_rate(cache_class):
    cache = cache_class(capacity=3)
    cache.put("a", 1)
    cache.get("a")  # hit
    cache.get("a")  # hit
    cache.get("z")  # miss
    stats = cache.stats()
    assert stats.requests == 3
    assert stats.hit_rate == pytest.approx(2 / 3)
    assert stats.miss_rate == pytest.approx(1 / 3)


def test_zero_requests_rates_are_zero(cache_class):
    cache = cache_class(capacity=3)
    stats = cache.stats()
    assert stats.hit_rate == 0.0
    assert stats.miss_rate == 0.0


# -- TTL: shared across every policy ---------------------------------------


def test_ttl_disabled_never_expires(cache_class, clock):
    cache = cache_class(capacity=3, clock=clock)
    cache.put("a", 1)  # no ttl
    clock.advance(10_000)
    assert cache.get("a") == 1


def test_ttl_expires_entry(cache_class, clock):
    cache = cache_class(capacity=3, clock=clock)
    cache.put("a", 1, ttl=10)
    assert cache.get("a") == 1  # still fresh
    clock.advance(10)
    assert cache.get("a") is None  # expired -> treated as miss
    assert len(cache) == 0
    assert cache.stats().expirations == 1


def test_ttl_not_yet_expired(cache_class, clock):
    cache = cache_class(capacity=3, clock=clock)
    cache.put("a", 1, ttl=10)
    clock.advance(9.999)
    assert cache.get("a") == 1


def test_ttl_rejects_non_positive_values(cache_class, clock):
    cache = cache_class(capacity=3, clock=clock)
    with pytest.raises(ValueError):
        cache.put("a", 1, ttl=0)
    with pytest.raises(ValueError):
        cache.put("a", 1, ttl=-5)


def test_ttl_expired_key_can_be_reinserted(cache_class, clock):
    cache = cache_class(capacity=3, clock=clock)
    cache.put("a", 1, ttl=5)
    clock.advance(5)
    assert cache.get("a") is None
    cache.put("a", 2)
    assert cache.get("a") == 2
