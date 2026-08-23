"""First-In-First-Out eviction, implemented from scratch.

Structure: a hash map (key -> Node) plus a sentinel-headed doubly linked
list in strict insertion order. Crucially, ``get`` never touches the
list — a cache hit does not change eviction order, which is exactly what
distinguishes FIFO from LRU. Re-``put``-ing an existing key updates its
value in place but does *not* move it back to the front, so it keeps its
original insertion slot (a "true" FIFO, not a promote-on-write variant).
"""
from __future__ import annotations

from typing import Any, Dict, Optional

from .base import Cache
from .clock import Clock
from .node import DoublyLinkedList, Node


class FIFOCache(Cache):
    name = "FIFO"

    def __init__(self, capacity: int, clock: Optional[Clock] = None) -> None:
        super().__init__(capacity, clock)
        self._map: Dict[Any, Node] = {}
        self._queue = DoublyLinkedList()  # front = newest insert, back = oldest

    def get(self, key: Any) -> Optional[Any]:
        self._stats.requests += 1
        node = self._map.get(key)
        if node is None:
            self._stats.misses += 1
            return None
        if self._is_expired(node):
            self._remove(node)
            self._stats.misses += 1
            self._stats.expirations += 1
            return None
        self._stats.hits += 1
        return node.value  # no reordering — this is what makes it FIFO

    def put(self, key: Any, value: Any, ttl: Optional[float] = None) -> None:
        expires_at = self._expiry(ttl)
        node = self._map.get(key)
        if node is not None:
            node.value = value
            node.expires_at = expires_at
            return  # position in the queue is unchanged

        if len(self._map) >= self.capacity:
            evicted = self._queue.pop_back()
            if evicted is not None:
                del self._map[evicted.key]
                self._stats.evictions += 1

        node = Node(key=key, value=value, expires_at=expires_at)
        self._map[key] = node
        self._queue.push_front(node)

    def delete(self, key: Any) -> bool:
        node = self._map.get(key)
        if node is None:
            return False
        self._remove(node)
        return True

    def clear(self) -> None:
        self._map.clear()
        self._queue = DoublyLinkedList()

    def _remove(self, node: Node) -> None:
        self._queue.remove(node)
        del self._map[node.key]

    def __len__(self) -> int:
        return len(self._map)

    def __contains__(self, key: Any) -> bool:
        node = self._map.get(key)
        return node is not None and not self._is_expired(node)

    def key_order(self) -> list:
        return [node.key for node in self._queue.iter_front_to_back()]
