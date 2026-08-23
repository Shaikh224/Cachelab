import pytest

from app.cache import CacheStats, available_policies, create_cache
from app.cache.fifo import FIFOCache
from app.cache.lfu import LFUCache
from app.cache.lru import LRUCache
from app.cache.random_cache import RandomCache


def test_cache_stats_to_dict_shape():
    stats = CacheStats(capacity=10, requests=4, hits=3, misses=1, evictions=0)
    d = stats.to_dict()
    assert d["capacity"] == 10
    assert d["requests"] == 4
    assert d["hits"] == 3
    assert d["misses"] == 1
    assert d["hit_rate"] == pytest.approx(0.75)
    assert d["miss_rate"] == pytest.approx(0.25)
    assert "utilization" in d


def test_available_policies():
    assert available_policies() == ["FIFO", "LFU", "LRU", "Random"]


@pytest.mark.parametrize(
    "name,expected_cls",
    [
        ("LRU", LRUCache),
        ("lru", LRUCache),
        ("LFU", LFUCache),
        ("FIFO", FIFOCache),
        ("Random", RandomCache),
        ("random", RandomCache),
    ],
)
def test_create_cache_factory(name, expected_cls):
    cache = create_cache(name, capacity=10)
    assert isinstance(cache, expected_cls)
    assert cache.capacity == 10


def test_create_cache_unknown_policy_raises():
    with pytest.raises(ValueError):
        create_cache("not-a-policy", capacity=10)


def test_create_cache_random_uses_seed_for_determinism():
    c1 = create_cache("Random", capacity=2, seed=123)
    c2 = create_cache("Random", capacity=2, seed=123)
    for k in ("a", "b", "c", "d"):
        c1.put(k, k)
        c2.put(k, k)
    assert list(c1._keys) == list(c2._keys)
