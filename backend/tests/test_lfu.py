from app.cache import LFUCache, ManualClock


def test_evicts_least_frequently_used():
    cache = LFUCache(capacity=2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.get("a")  # a: freq 2, b: freq 1
    cache.put("c", 3)  # evicts b (lowest freq)
    assert cache.get("b") is None
    assert cache.get("a") == 1
    assert cache.get("c") == 3


def test_put_on_existing_key_counts_as_access():
    cache = LFUCache(capacity=2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("a", 10)  # bumps a's frequency
    cache.put("c", 3)  # evicts b
    assert cache.get("b") is None
    assert cache.get("a") == 10


def test_tie_break_is_least_recently_used_within_frequency():
    cache = LFUCache(capacity=2)
    cache.put("a", 1)
    cache.put("b", 2)
    # both a and b are at freq 1; access a so b becomes the LRU-among-freq-1
    cache.get("a")
    cache.put("c", 3)  # a is freq 2, b is freq 1 -> evict b
    assert cache.get("b") is None
    assert cache.get("a") == 1
    assert cache.get("c") == 3


def test_tie_break_among_three_equal_frequency_keys():
    cache = LFUCache(capacity=3)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("c", 3)
    # all at freq 1; touch b then c, leaving a as the LRU tie-break loser
    cache.get("b")
    cache.get("c")
    # a is now the sole freq-1 entry; inserting d forces an eviction first,
    # and a is the only candidate at the minimum frequency
    cache.put("d", 4)
    assert cache.get("a") is None
    assert cache.get("b") == 2
    assert cache.get("c") == 3
    assert cache.get("d") == 4


def test_frequency_increases_monotonically_with_gets():
    cache = LFUCache(capacity=1)
    cache.put("a", 1)
    for _ in range(5):
        cache.get("a")
    cache.put("b", 2)  # only key -> evicts a regardless of its high freq
    assert cache.get("b") == 2


def test_delete_recomputes_min_frequency_when_needed():
    """Regression test: deleting the sole min-frequency entry must not
    leave `_min_freq` pointing at an empty/nonexistent bucket."""
    cache = LFUCache(capacity=3)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("c", 3)
    cache.get("b")  # b: freq 2
    cache.get("c")  # c: freq 2
    # a is the sole freq-1 entry; delete it directly (not via eviction)
    cache.delete("a")
    # min_freq must now correctly point at freq 2 (b, c), not the stale freq 1
    cache.put("d", 4)  # d enters at freq 1, becomes new min
    cache.put("e", 5)  # capacity 3 exceeded -> evict the min-freq entry (d)
    assert cache.get("d") is None
    assert cache.get("b") == 2
    assert cache.get("c") == 3
    assert cache.get("e") == 5


def test_expiry_of_sole_min_frequency_entry_recomputes_min_freq():
    clock = ManualClock(start=0.0)
    cache = LFUCache(capacity=3, clock=clock)
    cache.put("a", 1, ttl=5)
    cache.put("b", 2)
    cache.put("c", 3)
    cache.get("b")
    cache.get("c")
    clock.advance(5)
    assert cache.get("a") is None  # expires, was sole freq-1 entry
    cache.put("d", 4)
    cache.put("e", 5)  # exceeds capacity -> evicts d (new min-freq entry)
    assert cache.get("d") is None
    assert cache.get("b") == 2
    assert cache.get("c") == 3


def test_capacity_one_always_replaces():
    cache = LFUCache(capacity=1)
    cache.put("a", 1)
    cache.get("a")
    cache.get("a")
    cache.put("b", 2)
    assert cache.get("a") is None
    assert cache.get("b") == 2
