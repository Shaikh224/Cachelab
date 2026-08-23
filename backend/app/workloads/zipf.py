"""Zipf(-like) workload: rank-r key gets weight proportional to 1/r^skew.

``key_0`` is rank 1 (most frequent), ``key_1`` is rank 2, and so on.
Higher ``skew`` concentrates more traffic on the lowest-ranked keys —
``skew=0`` degenerates to uniform, ``skew=1`` is the classic Zipf law,
and real-world cache workloads are often modeled well somewhere around
0.8-1.5.
"""
from __future__ import annotations

import random

from .base import Workload, make_key_pool, validate_request_params

DEFAULT_SKEW = 1.2


def generate_zipf(
    num_requests: int,
    num_keys: int,
    skew: float = DEFAULT_SKEW,
    seed: int = 0,
) -> Workload:
    validate_request_params(num_requests, num_keys)
    if skew < 0:
        raise ValueError("skew must be non-negative")

    rng = random.Random(seed)
    weights = [1.0 / (rank**skew) for rank in range(1, num_keys + 1)]
    keys_pool = make_key_pool(num_keys)
    keys = rng.choices(keys_pool, weights=weights, k=num_requests)

    return Workload(
        pattern="zipf",
        keys=keys,
        params={
            "num_requests": num_requests,
            "num_keys": num_keys,
            "skew": skew,
            "seed": seed,
        },
    )
