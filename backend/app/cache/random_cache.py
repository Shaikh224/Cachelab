"""Random eviction, implemented from scratch.

Structure: a hash map (key -> Node) plus a dynamic array of keys with a
parallel key -> index map, the classic "RandomizedSet" trick. Eviction
picks a uniformly random index in O(1) and removes that key by swapping it
with the last element before popping, so removal never has to shift the
array. The RNG is injectable so tests (and reproducible simulations) can
supply a seeded ``random.Random`` instead of relying on global state.
"""
from __future__ import annotations

import random
from typing import Any, Dict, List, Optional

from .base import Cache
from .clock import Clock
from .node import Node


class RandomCache(Cache):
    name = "Random"

    def __init__(
        self,
        capacity: int,
        clock: Optional[Clock] = None,
        rng: Optional[random.Random] = None,
        seed: Optional[int] = None,
    ) -> None:
        super().__init__(capacity, clock)
        self._map: Dict[Any, Node] = {}
        self._keys: List[Any] = []
        self._index: Dict[Any, int] = {}
        self._rng = rng if rng is not None else random.Random(seed)

    def get(self, key: Any) -> Optional[Any]:
        self._stats.requests += 1
        node = self._map.get(key)
        if node is None:
            self._stats.misses += 1
            return None
        if self._is_expired(node):
            self._remove(key)
            self._stats.misses += 1
            self._stats.expirations += 1
            return None
        self._stats.hits += 1
        return node.value

    def put(self, key: Any, value: Any, ttl: Optional[float] = None) -> None:
        expires_at = self._expiry(ttl)
        node = self._map.get(key)
        if node is not None:
            node.value = value
            node.expires_at = expires_at
            return

        if len(self._map) >= self.capacity:
            self._evict_random()

        node = Node(key=key, value=value, expires_at=expires_at)
        self._map[key] = node
        self._index[key] = len(self._keys)
        self._keys.append(key)

    def delete(self, key: Any) -> bool:
        if key not in self._map:
            return False
        self._remove(key)
        return True

    def clear(self) -> None:
        self._map.clear()
        self._keys.clear()
        self._index.clear()

    def _evict_random(self) -> None:
        if not self._keys:
            return
        idx = self._rng.randrange(len(self._keys))
        victim_key = self._keys[idx]
        self._remove(victim_key)
        self._stats.evictions += 1

    def _remove(self, key: Any) -> None:
        self._map.pop(key, None)
        idx = self._index.pop(key)
        last_idx = len(self._keys) - 1
        last_key = self._keys[last_idx]
        self._keys[idx] = last_key
        self._index[last_key] = idx
        self._keys.pop()

    def __len__(self) -> int:
        return len(self._map)

    def __contains__(self, key: Any) -> bool:
        node = self._map.get(key)
        return node is not None and not self._is_expired(node)

    def key_order(self) -> list:
        """Insertion order — Random eviction has no structural ordering,
        so this is display-only and carries no eviction guarantee."""
        return list(self._keys)
