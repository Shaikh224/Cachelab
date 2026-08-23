"""Sequential workload: key_0 -> key_1 -> ... -> key_{n-1}, wrapping around.

Deterministic by construction, so ``seed`` is accepted only for interface
symmetry with the other generators — it has no effect on the output.
"""
from __future__ import annotations

from .base import Workload, validate_request_params


def generate_sequential(num_requests: int, num_keys: int, seed: int = 0) -> Workload:
    validate_request_params(num_requests, num_keys)
    keys = [f"key_{i % num_keys}" for i in range(num_requests)]
    return Workload(
        pattern="sequential",
        keys=keys,
        params={"num_requests": num_requests, "num_keys": num_keys, "seed": seed},
    )
