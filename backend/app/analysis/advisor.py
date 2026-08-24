"""Recommend a cache policy for a workload, with reasoning traceable to
real numbers.

The approach is deliberately unglamorous: run every registered policy
against the same workload/capacity (via app.simulation.run_algorithms,
which already guarantees identical replay across policies), rank by hit
rate, and describe the winner using signals computed from the workload
itself (unique_key_ratio, frequency concentration) and from the
simulation results (margin over the Random baseline). Every sentence in
``reasons`` is built from a number also present in ``workload_signals``
or ``ranked`` — nothing here is invented prose.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional

from app.cache import available_policies
from app.simulation import SimulationResult, run_algorithms
from app.workloads.base import Workload
from app.workloads.stats import key_frequencies, summarize_workload

# Fraction of unique keys treated as the "hot" slice when describing
# concentration, e.g. "the top 20% of keys account for X% of traffic".
CONCENTRATION_KEY_FRACTION = 0.2

# unique_key_ratio at/above this is "essentially every request is a
# first-touch" — eviction policy has little to work with.
HIGH_UNIQUE_RATIO_THRESHOLD = 0.9

# Minimum hit-rate margin (in absolute hit-rate units, not percentage
# points) over the Random baseline to call the win "meaningful".
MEANINGFUL_MARGIN_THRESHOLD = 0.02


@dataclass
class Recommendation:
    recommended_algorithm: str
    hit_rate: float
    reasons: List[str]
    workload_signals: Dict[str, float]
    ranked: List[SimulationResult]


def analyze_workload(
    workload: Workload,
    capacity: int,
    ttl: Optional[float] = None,
    seed: Optional[int] = None,
) -> Recommendation:
    results = run_algorithms(available_policies(), capacity, workload, ttl=ttl, seed=seed)
    ranked = sorted(results, key=lambda r: (-r.hit_rate, r.evictions, r.algorithm))
    best = ranked[0]
    runner_up = ranked[1] if len(ranked) > 1 else None
    random_result = next((r for r in results if r.algorithm == "Random"), None)

    summary = summarize_workload(workload)
    total = summary.total_requests
    unique = summary.unique_keys
    unique_key_ratio = summary.unique_key_ratio

    top_n = max(1, round(unique * CONCENTRATION_KEY_FRACTION)) if unique else 0
    if total and top_n:
        freqs = key_frequencies(workload)
        top_key_concentration = sum(count for _, count in freqs.most_common(top_n)) / total
    else:
        top_key_concentration = 0.0

    capacity_coverage = min(1.0, capacity / unique) if unique else 1.0

    reasons = _build_reasons(
        best=best,
        runner_up=runner_up,
        random_result=random_result,
        unique_key_ratio=unique_key_ratio,
        top_n=top_n,
        unique=unique,
        top_key_concentration=top_key_concentration,
        capacity=capacity,
        capacity_coverage=capacity_coverage,
    )

    return Recommendation(
        recommended_algorithm=best.algorithm,
        hit_rate=best.hit_rate,
        reasons=reasons,
        workload_signals={
            "unique_key_ratio": unique_key_ratio,
            "top_key_concentration": top_key_concentration,
            "capacity_coverage": capacity_coverage,
        },
        ranked=ranked,
    )


def _build_reasons(
    *,
    best: SimulationResult,
    runner_up: Optional[SimulationResult],
    random_result: Optional[SimulationResult],
    unique_key_ratio: float,
    top_n: int,
    unique: int,
    top_key_concentration: float,
    capacity: int,
    capacity_coverage: float,
) -> List[str]:
    reasons: List[str] = []

    if runner_up is not None:
        reasons.append(
            f"{best.algorithm} produced the highest hit rate in simulation "
            f"({best.hit_rate * 100:.1f}%), ahead of {runner_up.algorithm} "
            f"at {runner_up.hit_rate * 100:.1f}%."
        )
    else:
        reasons.append(
            f"{best.algorithm} was the only policy simulated, with a hit rate "
            f"of {best.hit_rate * 100:.1f}%."
        )

    if unique_key_ratio >= HIGH_UNIQUE_RATIO_THRESHOLD:
        reasons.append(
            f"{unique_key_ratio * 100:.0f}% of requested keys are unique, so eviction "
            "policy has limited room to help: most misses are unavoidable "
            "first-touches, not eviction mistakes."
        )
    elif unique and top_n:
        reasons.append(
            f"The top {top_n} keys ({top_n / unique * 100:.0f}% of unique keys) account "
            f"for {top_key_concentration * 100:.0f}% of all requests, a skewed access "
            "pattern that rewards policies tracking recency or frequency over ones "
            "that don't."
        )

    if random_result is not None and best.algorithm != "Random":
        margin = best.hit_rate - random_result.hit_rate
        if margin >= MEANINGFUL_MARGIN_THRESHOLD:
            reasons.append(
                f"{best.algorithm} beat the Random-eviction baseline by "
                f"{margin * 100:.1f} percentage points ({best.hit_rate * 100:.1f}% vs "
                f"{random_result.hit_rate * 100:.1f}%), confirming the advantage comes "
                "from the eviction strategy, not cache size alone."
            )
        else:
            reasons.append(
                f"{best.algorithm}'s hit rate ({best.hit_rate * 100:.1f}%) is close to "
                f"the Random-eviction baseline ({random_result.hit_rate * 100:.1f}%): "
                "this workload doesn't have strong temporal locality or frequency skew "
                "for a smarter policy to exploit at this capacity."
            )

    if unique:
        reasons.append(
            f"Cache capacity ({capacity}) covers {capacity_coverage * 100:.0f}% of the "
            f"{unique} unique keys in this workload."
        )

    return reasons
