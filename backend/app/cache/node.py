"""Explicit doubly linked list primitives shared by the LRU and LFU caches.

These are hand-rolled on purpose: the assignment is to *implement* O(1)
cache eviction structures, not to reach for ``collections.OrderedDict``
(which already does this internally) or ``functools.lru_cache``.
"""
from __future__ import annotations

from typing import Any, Optional


class Node:
    """A single cache entry and its position in a doubly linked list.

    ``freq`` is only meaningful for :class:`~app.cache.lfu.LFUCache`; other
    policies leave it at its default. ``expires_at`` is ``None`` when the
    entry has no TTL.
    """

    __slots__ = ("key", "value", "prev", "next", "freq", "expires_at")

    def __init__(
        self,
        key: Any = None,
        value: Any = None,
        expires_at: Optional[float] = None,
    ) -> None:
        self.key = key
        self.value = value
        self.expires_at = expires_at
        self.freq = 1
        self.prev: Optional["Node"] = None
        self.next: Optional["Node"] = None


class DoublyLinkedList:
    """Sentinel-headed doubly linked list.

    ``push_front`` / ``remove`` / ``pop_back`` are all O(1). The front of
    the list is the "most recently used/added" end; the back is the
    "least recently used" end and is where eviction victims come from.
    """

    __slots__ = ("head", "tail", "_size")

    def __init__(self) -> None:
        self.head = Node()
        self.tail = Node()
        self.head.next = self.tail
        self.tail.prev = self.head
        self._size = 0

    def __len__(self) -> int:
        return self._size

    def is_empty(self) -> bool:
        return self._size == 0

    def push_front(self, node: Node) -> None:
        node.prev = self.head
        node.next = self.head.next
        self.head.next.prev = node
        self.head.next = node
        self._size += 1

    def remove(self, node: Node) -> None:
        node.prev.next = node.next
        node.next.prev = node.prev
        node.prev = None
        node.next = None
        self._size -= 1

    def pop_back(self) -> Optional[Node]:
        if self.is_empty():
            return None
        node = self.tail.prev
        self.remove(node)
        return node

    def move_to_front(self, node: Node) -> None:
        self.remove(node)
        self.push_front(node)

    def iter_front_to_back(self):
        node = self.head.next
        while node is not self.tail:
            yield node
            node = node.next
