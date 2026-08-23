"""Uniform workload: every key is equally likely on every request."""
from __future__ import annotations

import random

from .base import Workload, make_key_pool, validate_request_params


def generate_uniform(num_requests: int, num_keys: int, seed: int = 0) -> Workload:
    validate_request_params(num_requests, num_keys)
    rng = random.Random(seed)
    keys = [f"key_{rng.randrange(num_keys)}" for _ in range(num_requests)]
    return Workload(
        pattern="uniform",
        keys=keys,
        params={"num_requests": num_requests, "num_keys": num_keys, "seed": seed},
    )
