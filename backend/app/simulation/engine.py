"""Runs a workload against one or more cache policies.

The one rule that matters here: when comparing algorithms, every policy
must see the *exact same* request sequence. That's why ``run_algorithms``
generates/accepts a single ``Workload`` up front and replays its
``.keys`` list unchanged into a fresh cache instance per policy — nothing
here regenerates or reshuffles the workload per algorithm.
"""
from __future__ import annotations

import time as time_module
from dataclasses import dataclass, field
from typing import List, Optional

from app.cache import create_cache
from app.cache.clock import ManualClock
from app.workloads.base import Workload

DEFAULT_TRACE_LIMIT = 2000


@dataclass
class RequestEvent:
    """One step of a traced simulation, for the step-through visualizer."""

    index: int
    key: str
    result: str  # "hit" | "miss"
    evicted_key: Optional[str]
    cache_state: List[str]

    def to_dict(self) -> dict:
        return {
            "index": self.index,
            "key": self.key,
            "result": self.result,
            "evicted_key": self.evicted_key,
            "cache_state": self.cache_state,
        }


@dataclass
class SimulationResult:
    algorithm: str
    capacity: int
    requests: int
    hits: int
    misses: int
    evictions: int
    expirations: int
    hit_rate: float
    miss_rate: float
    utilization: float
    execution_time_seconds: float
    trace: Optional[List[RequestEvent]] = field(default=None)

    def to_dict(self, include_trace: bool = False) -> dict:
        d = {
            "algorithm": self.algorithm,
            "capacity": self.capacity,
            "requests": self.requests,
            "hits": self.hits,
            "misses": self.misses,
            "evictions": self.evictions,
            "expirations": self.expirations,
            "hit_rate": self.hit_rate,
            "miss_rate": self.miss_rate,
            "utilization": self.utilization,
            # This measures how long the Python simulation loop took to run
            # on this machine. It is NOT an estimate of real cache/database
            # latency in a production system — see README for why.
            "simulation_execution_time_seconds": self.execution_time_seconds,
        }
        if include_trace and self.trace is not None:
            d["trace"] = [event.to_dict() for event in self.trace]
        return d


def run_simulation(
    policy: str,
    capacity: int,
    workload: Workload,
    ttl: Optional[float] = None,
    seed: Optional[int] = None,
    capture_trace: bool = False,
    trace_limit: int = DEFAULT_TRACE_LIMIT,
) -> SimulationResult:
    """Replay ``workload.keys`` against a single fresh cache instance.

    ``ttl`` (if given) is applied uniformly to every ``put`` — this is
    the "fixed TTL" mode described in the product spec. The simulator
    uses a synthetic clock (one unit per processed request) rather than
    real time, so runs are deterministic and don't require sleeping.
    """
    clock = ManualClock(start=0.0)
    cache = create_cache(policy, capacity, clock=clock, seed=seed)

    trace: Optional[List[RequestEvent]] = [] if capture_trace else None

    start = time_module.perf_counter()
    for i, key in enumerate(workload.keys):
        clock.set(float(i))
        capturing = capture_trace and len(trace) < trace_limit

        before_keys = cache.key_order() if capturing else None
        value = cache.get(key)
        hit = value is not None
        evicted_key = None

        if not hit:
            cache.put(key, key, ttl=ttl)
            if capturing:
                after_keys = set(cache.key_order())
                gone = set(before_keys) - after_keys - {key}
                evicted_key = next(iter(gone), None)

        if capturing:
            trace.append(
                RequestEvent(
                    index=i,
                    key=key,
                    result="hit" if hit else "miss",
                    evicted_key=evicted_key,
                    cache_state=cache.key_order(),
                )
            )

    elapsed = time_module.perf_counter() - start
    stats = cache.stats()

    return SimulationResult(
        algorithm=cache.name,
        capacity=capacity,
        requests=stats.requests,
        hits=stats.hits,
        misses=stats.misses,
        evictions=stats.evictions,
        expirations=stats.expirations,
        hit_rate=stats.hit_rate,
        miss_rate=stats.miss_rate,
        utilization=stats.utilization,
        execution_time_seconds=elapsed,
        trace=trace,
    )


def run_algorithms(
    policies: List[str],
    capacity: int,
    workload: Workload,
    ttl: Optional[float] = None,
    seed: Optional[int] = None,
    capture_trace: bool = False,
    trace_limit: int = DEFAULT_TRACE_LIMIT,
) -> List[SimulationResult]:
    """Run every policy in ``policies`` against the same workload/capacity/ttl."""
    return [
        run_simulation(
            policy,
            capacity,
            workload,
            ttl=ttl,
            seed=seed,
            capture_trace=capture_trace,
            trace_limit=trace_limit,
        )
        for policy in policies
    ]
