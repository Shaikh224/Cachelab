"""key_order() is visualization metadata, not a hot-path operation, so it
gets its own focused tests rather than living in the shared contract suite
(the expected order is policy-specific)."""
from app.cache import FIFOCache, LFUCache, LRUCache, RandomCache


def test_lru_key_order_is_mru_to_lru():
    cache = LRUCache(capacity=3)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("c", 3)
    cache.get("a")  # a becomes MRU
    assert cache.key_order() == ["a", "c", "b"]


def test_fifo_key_order_is_newest_to_oldest():
    cache = FIFOCache(capacity=3)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("c", 3)
    cache.get("a")  # must NOT change order for FIFO
    assert cache.key_order() == ["c", "b", "a"]


def test_lfu_key_order_is_highest_freq_first():
    cache = LFUCache(capacity=3)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("c", 3)
    cache.get("a")
    cache.get("a")  # a: freq 3
    cache.get("b")  # b: freq 2
    # c stays at freq 1
    assert cache.key_order() == ["a", "b", "c"]


def test_random_key_order_contains_all_keys():
    cache = RandomCache(capacity=3, seed=1)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("c", 3)
    assert set(cache.key_order()) == {"a", "b", "c"}
    assert len(cache.key_order()) == 3


def test_key_order_empty_cache(cache_class):
    cache = cache_class(capacity=3)
    assert cache.key_order() == []
