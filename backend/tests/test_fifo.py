from app.cache import FIFOCache


def test_eviction_order_is_insertion_order():
    cache = FIFOCache(capacity=3)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("c", 3)
    cache.put("d", 4)  # evicts a, the oldest insert
    assert cache.get("a") is None
    assert cache.get("b") == 2
    assert cache.get("c") == 3
    assert cache.get("d") == 4


def test_get_does_not_protect_from_eviction():
    """The behaviour that distinguishes FIFO from LRU."""
    cache = FIFOCache(capacity=3)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("c", 3)
    # repeatedly "using" a would save it under LRU, but not under FIFO
    for _ in range(10):
        cache.get("a")
    cache.put("d", 4)  # still evicts a, the oldest insert
    assert cache.get("a") is None
    assert cache.get("b") == 2


def test_updating_value_does_not_change_position():
    cache = FIFOCache(capacity=2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("a", 100)  # update, not a fresh insert
    cache.put("c", 3)  # should still evict a (oldest slot), not b
    assert cache.get("a") is None
    assert cache.get("b") == 2
    assert cache.get("c") == 3


def test_multiple_evictions_preserve_fifo_order():
    cache = FIFOCache(capacity=2)
    order = ["a", "b", "c", "d", "e"]
    for key in order:
        cache.put(key, key)
    # only the last 2 inserted should remain: d, e
    assert cache.get("c") is None
    assert cache.get("d") == "d"
    assert cache.get("e") == "e"
    assert cache.stats().evictions == 3
