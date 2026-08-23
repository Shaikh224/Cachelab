"""Cache engine: pluggable eviction policies behind one common interface.

Adding a new policy means writing a class that implements :class:`Cache`
and registering it in ``_REGISTRY`` below — nothing else in the codebase
(simulator, benchmark engine, API) needs to change.
"""
from __future__ import annotations

from typing import Dict, Optional, Type

from .base import Cache, CacheStats
from .clock import Clock, ManualClock, wall_clock
from .fifo import FIFOCache
from .lfu import LFUCache
from .lru import LRUCache
from .node import DoublyLinkedList, Node
from .random_cache import RandomCache

_POLICIES: Dict[str, Type[Cache]] = {
    LRUCache.name: LRUCache,
    LFUCache.name: LFUCache,
    FIFOCache.name: FIFOCache,
    RandomCache.name: RandomCache,
}
_REGISTRY: Dict[str, Type[Cache]] = {name.upper(): cls for name, cls in _POLICIES.items()}


def available_policies() -> list[str]:
    return sorted(_POLICIES.keys())


def create_cache(
    policy: str,
    capacity: int,
    clock: Optional[Clock] = None,
    seed: Optional[int] = None,
) -> Cache:
    """Instantiate a cache by policy name (case-insensitive).

    ``seed`` is only meaningful for the Random policy; it's ignored
    otherwise so callers can pass it unconditionally.
    """
    key = policy.strip().upper()
    try:
        cls = _REGISTRY[key]
    except KeyError as exc:
        raise ValueError(
            f"unknown cache policy {policy!r}; choose one of {available_policies()}"
        ) from exc

    if cls is RandomCache:
        return RandomCache(capacity, clock=clock, seed=seed)
    return cls(capacity, clock=clock)


__all__ = [
    "Cache",
    "CacheStats",
    "Clock",
    "ManualClock",
    "wall_clock",
    "Node",
    "DoublyLinkedList",
    "LRUCache",
    "LFUCache",
    "FIFOCache",
    "RandomCache",
    "available_policies",
    "create_cache",
]
