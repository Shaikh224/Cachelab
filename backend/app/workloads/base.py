"""Shared workload data model and validation.

A workload is just an ordered sequence of key accesses. Keeping it this
simple (a list of strings, not a list of request objects) is deliberate:
it's what the simulation engine needs, it's cheap to generate at 100k+
requests, and it's trivial to serialize.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List

# Hard backstop against pathological in-process generation (e.g. someone
# calling a generator directly with a huge count, bypassing the API). The
# API layer enforces its own — typically stricter and configurable — limit
# on top of this; see app/config.py.
MAX_SAFE_REQUESTS = 5_000_000
MAX_SAFE_KEYS = 5_000_000


@dataclass
class Workload:
    pattern: str
    keys: List[str]
    params: Dict[str, Any] = field(default_factory=dict)

    @property
    def size(self) -> int:
        return len(self.keys)

    def to_dict(self) -> dict:
        return {
            "pattern": self.pattern,
            "size": self.size,
            "params": self.params,
        }


def validate_request_params(num_requests: int, num_keys: int) -> None:
    if num_requests <= 0:
        raise ValueError("num_requests must be a positive integer")
    if num_keys <= 0:
        raise ValueError("num_keys must be a positive integer")
    if num_requests > MAX_SAFE_REQUESTS:
        raise ValueError(f"num_requests exceeds the hard safety limit of {MAX_SAFE_REQUESTS}")
    if num_keys > MAX_SAFE_KEYS:
        raise ValueError(f"num_keys exceeds the hard safety limit of {MAX_SAFE_KEYS}")


def make_key_pool(num_keys: int) -> List[str]:
    return [f"key_{i}" for i in range(num_keys)]
