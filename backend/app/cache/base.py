"""Abstract cache interface shared by every eviction policy.

This module is intentionally free of any FastAPI/Pydantic/HTTP concerns —
the cache engine has to work as a plain library so it can be unit tested,
benchmarked, and reused from the simulation engine without ever touching
the web layer.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Optional

from .clock import Clock, wall_clock
from .node import Node


@dataclass
class CacheStats:
    """Point-in-time metrics for a cache instance.

    ``hit_rate`` / ``miss_rate`` are derived, not stored, so they can never
    drift out of sync with the underlying counters.
    """

    capacity: int
    requests: int = 0
    hits: int = 0
    misses: int = 0
    evictions: int = 0
    expirations: int = 0
    current_size: int = 0

    @property
    def hit_rate(self) -> float:
        return self.hits / self.requests if self.requests else 0.0

    @property
    def miss_rate(self) -> float:
        return self.misses / self.requests if self.requests else 0.0

    @property
    def utilization(self) -> float:
        return self.current_size / self.capacity if self.capacity else 0.0

    def to_dict(self) -> dict:
        return {
            "capacity": self.capacity,
            "requests": self.requests,
            "hits": self.hits,
            "misses": self.misses,
            "evictions": self.evictions,
            "expirations": self.expirations,
            "current_size": self.current_size,
            "hit_rate": self.hit_rate,
            "miss_rate": self.miss_rate,
            "utilization": self.utilization,
        }


class Cache(ABC):
    """Common contract for every cache eviction policy.

    Notes on the contract:

    * ``get`` returns ``None`` on a miss (including an expired entry).
      Values stored via ``put`` are therefore expected to never be
      ``None`` themselves — this is a simulator whose payloads are
      synthetic, so the simplification is safe and documented rather
      than hidden.
    * ``ttl`` is expressed in seconds and is relative to the cache's
      injected clock, not real wall-clock time, so tests and the
      simulation engine can control it deterministically.
    * Expiration is checked lazily (on access) rather than via a
      background sweep — see the TTL section of the README for the
      reasoning.
    """

    name: str = "base"

    def __init__(self, capacity: int, clock: Optional[Clock] = None) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be a positive integer")
        self.capacity = capacity
        self._clock: Clock = clock or wall_clock
        self._stats = CacheStats(capacity=capacity)

    # -- required policy behaviour -----------------------------------
    @abstractmethod
    def get(self, key: Any) -> Optional[Any]:
        """Return the cached value, or ``None`` on a miss/expiry."""

    @abstractmethod
    def put(self, key: Any, value: Any, ttl: Optional[float] = None) -> None:
        """Insert or update ``key``. ``ttl`` is seconds until expiry."""

    @abstractmethod
    def delete(self, key: Any) -> bool:
        """Remove ``key`` if present. Returns whether it was present."""

    @abstractmethod
    def clear(self) -> None:
        """Drop all entries. Stats are left untouched — see reset_stats."""

    @abstractmethod
    def __len__(self) -> int: ...

    @abstractmethod
    def __contains__(self, key: Any) -> bool: ...

    @abstractmethod
    def key_order(self) -> list:
        """Currently cached keys, ordered "most protected" -> "next evicted".

        This is metadata for tracing/visualization (e.g. the step-through
        cache diagram), not part of the hot get/put path — callers should
        not invoke it inside a tight simulation loop over large workloads.
        """

    # -- metrics --------------------------------------------------------
    def stats(self) -> CacheStats:
        self._stats.current_size = len(self)
        return self._stats

    def reset_stats(self) -> None:
        self._stats = CacheStats(capacity=self.capacity)

    # -- TTL helpers shared by every subclass ----------------------------
    def _expiry(self, ttl: Optional[float]) -> Optional[float]:
        if ttl is None:
            return None
        if ttl <= 0:
            raise ValueError("ttl must be positive when provided")
        return self._clock() + ttl

    def _is_expired(self, node: Node) -> bool:
        return node.expires_at is not None and self._clock() >= node.expires_at
