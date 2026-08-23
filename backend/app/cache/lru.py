"""Least Recently Used eviction, implemented from scratch.

Structure: a hash map (key -> Node) plus a sentinel-headed doubly linked
list tracking recency order. The front of the list is the most recently
used entry; the back is the eviction victim. Every operation touches a
fixed number of pointers, so get/put/delete are all O(1) — no
``collections.OrderedDict`` involved.
"""
from __future__ import annotations

from typing import Any, Dict, Optional

from .base import Cache
from .clock import Clock
from .node import DoublyLinkedList, Node


class LRUCache(Cache):
    name = "LRU"

    def __init__(self, capacity: int, clock: Optional[Clock] = None) -> None:
        super().__init__(capacity, clock)
        self._map: Dict[Any, Node] = {}
        self._list = DoublyLinkedList()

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
        self._list.move_to_front(node)
        self._stats.hits += 1
        return node.value

    def put(self, key: Any, value: Any, ttl: Optional[float] = None) -> None:
        expires_at = self._expiry(ttl)
        node = self._map.get(key)
        if node is not None:
            node.value = value
            node.expires_at = expires_at
            self._list.move_to_front(node)
            return

        if len(self._map) >= self.capacity:
            evicted = self._list.pop_back()
            if evicted is not None:
                del self._map[evicted.key]
                self._stats.evictions += 1

        node = Node(key=key, value=value, expires_at=expires_at)
        self._map[key] = node
        self._list.push_front(node)

    def delete(self, key: Any) -> bool:
        node = self._map.get(key)
        if node is None:
            return False
        self._remove(node)
        return True

    def clear(self) -> None:
        self._map.clear()
        self._list = DoublyLinkedList()

    def _remove(self, node: Node) -> None:
        self._list.remove(node)
        del self._map[node.key]

    def __len__(self) -> int:
        return len(self._map)

    def __contains__(self, key: Any) -> bool:
        node = self._map.get(key)
        return node is not None and not self._is_expired(node)

    def key_order(self) -> list:
        return [node.key for node in self._list.iter_front_to_back()]
