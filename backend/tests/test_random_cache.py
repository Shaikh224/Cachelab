import random

from app.cache import RandomCache


def test_seeded_rng_is_deterministic():
    cache1 = RandomCache(capacity=3, seed=42)
    cache2 = RandomCache(capacity=3, seed=42)

    keys = [f"k{i}" for i in range(50)]
    evicted_1 = []
    evicted_2 = []

    for k in keys:
        before = set(cache1._keys)
        cache1.put(k, k)
        after = set(cache1._keys)
        gone = before - after
        if gone:
            evicted_1.append(gone.pop())

    for k in keys:
        before = set(cache2._keys)
        cache2.put(k, k)
        after = set(cache2._keys)
        gone = before - after
        if gone:
            evicted_2.append(gone.pop())

    assert evicted_1 == evicted_2


def test_injectable_rng_instance():
    cache = RandomCache(capacity=2, rng=random.Random(7))
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("c", 3)  # triggers one eviction using the injected rng
    assert len(cache) == 2
    assert cache.stats().evictions == 1


def test_eviction_only_removes_existing_keys():
    cache = RandomCache(capacity=3, seed=1)
    for i in range(20):
        cache.put(f"k{i}", i)
        assert len(cache) <= 3
    assert cache.stats().evictions == 17


def test_delete_keeps_internal_index_consistent():
    cache = RandomCache(capacity=5, seed=3)
    for k in ("a", "b", "c", "d"):
        cache.put(k, k)
    cache.delete("b")
    assert cache.get("b") is None
    # further puts/evictions must not crash or resurrect b
    cache.put("e", "e")
    cache.put("f", "f")
    assert "b" not in cache
    assert len(cache) <= 5
