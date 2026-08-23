"""Descriptive statistics for a workload — used by both the workload
generation endpoint (to show the user what they just generated/pasted)
and, later, the Cache Advisor's signal extraction.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import List, Tuple

from .base import Workload


@dataclass
class WorkloadSummary:
    total_requests: int
    unique_keys: int
    most_frequent: List[Tuple[str, int]]

    @property
    def unique_key_ratio(self) -> float:
        return self.unique_keys / self.total_requests if self.total_requests else 0.0

    def to_dict(self) -> dict:
        return {
            "total_requests": self.total_requests,
            "unique_keys": self.unique_keys,
            "unique_key_ratio": self.unique_key_ratio,
            "most_frequent": [{"key": k, "count": c} for k, c in self.most_frequent],
        }


def summarize_workload(workload: Workload, top_n: int = 10) -> WorkloadSummary:
    counter = Counter(workload.keys)
    return WorkloadSummary(
        total_requests=len(workload.keys),
        unique_keys=len(counter),
        most_frequent=counter.most_common(top_n),
    )


def key_frequencies(workload: Workload) -> Counter:
    """Full frequency table — for internal analysis (e.g. the advisor's
    skew calculation), not for direct API serialization at scale."""
    return Counter(workload.keys)
