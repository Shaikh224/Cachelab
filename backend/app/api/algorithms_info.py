"""Static, human-readable metadata about each policy for GET /api/algorithms.

Deliberately separate from the cache engine itself — the engine shouldn't
know or care about API-facing descriptions.
"""
from app.cache import available_policies

ALGORITHM_METADATA = {
    "LRU": {
        "name": "Least Recently Used",
        "description": (
            "Evicts the entry that hasn't been accessed for the longest "
            "time. Backed by a hash map plus a doubly linked list, giving "
            "O(1) get/put/eviction without relying on OrderedDict."
        ),
        "complexity": {"get": "O(1)", "put": "O(1)", "eviction": "O(1)"},
    },
    "LFU": {
        "name": "Least Frequently Used",
        "description": (
            "Evicts the entry with the lowest access frequency, breaking "
            "ties by recency. Backed by frequency-bucketed doubly linked "
            "lists with a tracked minimum frequency, giving O(1)-amortized "
            "operations instead of a full scan."
        ),
        "complexity": {"get": "O(1) avg", "put": "O(1) avg", "eviction": "O(1) avg"},
    },
    "FIFO": {
        "name": "First In, First Out",
        "description": (
            "Evicts the oldest inserted entry regardless of access "
            "pattern — a cache hit never changes eviction order."
        ),
        "complexity": {"get": "O(1)", "put": "O(1)", "eviction": "O(1)"},
    },
    "Random": {
        "name": "Random Eviction",
        "description": (
            "Evicts a uniformly random entry. A cheap baseline that makes "
            "no assumptions about access patterns — useful for judging "
            "how much a smarter policy is actually buying you."
        ),
        "complexity": {"get": "O(1)", "put": "O(1)", "eviction": "O(1)"},
    },
}

assert set(ALGORITHM_METADATA) == set(available_policies()), (
    "ALGORITHM_METADATA must describe exactly the registered cache policies"
)
