"""Least Frequently Used eviction, implemented from scratch.

This is the classic O(1)-amortized LFU structure (the same idea behind
LeetCode 460), *not* a naive "scan every entry for the minimum frequency
on every eviction" implementation:

  * ``_map``: key -> Node. ``node.freq`` holds the entry's current
    access frequency.
  * ``_freq_lists``: frequency -> DoublyLinkedList of nodes that share
    that frequency, ordered by recency. The front of a bucket is the
    most recently touched node at that frequency; the back is the least
    recently touched, i.e. the tie-break loser. This gives LRU-within-
    frequency tie-breaking for free.
  * ``_min_freq``: the smallest frequency bucket that currently has at
    least one entry. Eviction always pops the back of
    ``_freq_lists[_min_freq]`` — O(1), no scanning.

On a hit (get, or put on an existing key) the node is unlinked from its
current bucket and pushed to the front of the ``freq + 1`` bucket. If
that empties the old bucket and the old bucket was the minimum, the
minimum is bumped by one. New keys always enter at frequency 1, so
``_min_freq`` resets to 1 on every insert.

The one place this needs more than O(1): the public ``delete(key)``
method allows removing an arbitrary key (not just the natural LFU
victim). If that empties the *minimum* frequency bucket, there's no O(1)
way to know the next-smallest surviving frequency, so ``delete`` falls
back to an O(distinct frequencies) scan — bounded by cache capacity, and
off the hot get/put path.
"""
from __future__ import annotations

from typing import Any, Dict, Optional

from .base import Cache
from .clock import Clock
from .node import DoublyLinkedList, Node


class LFUCache(Cache):
    name = "LFU"

    def __init__(self, capacity: int, clock: Optional[Clock] = None) -> None:
        super().__init__(capacity, clock)
        self._map: Dict[Any, Node] = {}
        self._freq_lists: Dict[int, DoublyLinkedList] = {}
        self._min_freq = 0

    def get(self, key: Any) -> Optional[Any]:
        self._stats.requests += 1
        node = self._map.get(key)
        if node is None:
            self._stats.misses += 1
            return None
        if self._is_expired(node):
            self._remove_node(node)
            self._stats.misses += 1
            self._stats.expirations += 1
            return None
        self._bump(node)
        self._stats.hits += 1
        return node.value

    def put(self, key: Any, value: Any, ttl: Optional[float] = None) -> None:
        expires_at = self._expiry(ttl)
        node = self._map.get(key)
        if node is not None:
            node.value = value
            node.expires_at = expires_at
            self._bump(node)
            return

        if len(self._map) >= self.capacity:
            self._evict_lfu()

        node = Node(key=key, value=value, expires_at=expires_at)
        node.freq = 1
        self._map[key] = node
        self._bucket(1).push_front(node)
        self._min_freq = 1

    def delete(self, key: Any) -> bool:
        node = self._map.get(key)
        if node is None:
            return False
        self._remove_node(node)
        return True

    def clear(self) -> None:
        self._map.clear()
        self._freq_lists.clear()
        self._min_freq = 0

    # -- internals --------------------------------------------------------
    def _bucket(self, freq: int) -> DoublyLinkedList:
        bucket = self._freq_lists.get(freq)
        if bucket is None:
            bucket = DoublyLinkedList()
            self._freq_lists[freq] = bucket
        return bucket

    def _bump(self, node: Node) -> None:
        old_freq = node.freq
        old_bucket = self._freq_lists[old_freq]
        old_bucket.remove(node)
        if old_bucket.is_empty():
            del self._freq_lists[old_freq]
            if self._min_freq == old_freq:
                self._min_freq += 1

        node.freq += 1
        self._bucket(node.freq).push_front(node)

    def _evict_lfu(self) -> None:
        bucket = self._freq_lists.get(self._min_freq)
        if bucket is None or bucket.is_empty():
            return
        victim = bucket.pop_back()
        if bucket.is_empty():
            del self._freq_lists[self._min_freq]
        del self._map[victim.key]
        self._stats.evictions += 1

    def _remove_node(self, node: Node) -> None:
        """Unlink ``node`` for delete/expiry, keeping ``_min_freq`` valid."""
        freq = node.freq
        bucket = self._freq_lists[freq]
        bucket.remove(node)
        if bucket.is_empty():
            del self._freq_lists[freq]
            if freq == self._min_freq:
                self._min_freq = min(self._freq_lists) if self._freq_lists else 0
        del self._map[node.key]

    def __len__(self) -> int:
        return len(self._map)

    def __contains__(self, key: Any) -> bool:
        node = self._map.get(key)
        return node is not None and not self._is_expired(node)

    def key_order(self) -> list:
        """Highest-frequency bucket first; MRU-within-bucket first — the
        mirror image of eviction order (which pops low-freq/LRU first)."""
        order: list = []
        for freq in sorted(self._freq_lists.keys(), reverse=True):
            order.extend(node.key for node in self._freq_lists[freq].iter_front_to_back())
        return order
