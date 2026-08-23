"""Workload generation: pluggable access-pattern generators.

Every generator is a pure function ``(num_requests, num_keys, seed, ...) ->
Workload`` — reproducible given the same seed, independent of any cache or
web-framework code, and cheap enough to run at 100k+ requests without
freezing anything.
"""
from __future__ import annotations

from typing import Any, Dict

from .base import MAX_SAFE_KEYS, MAX_SAFE_REQUESTS, Workload, validate_request_params
from .custom import parse_custom_workload
from .hot_key import generate_hot_key
from .sequential import generate_sequential
from .stats import WorkloadSummary, key_frequencies, summarize_workload
from .uniform import generate_uniform
from .zipf import generate_zipf

AVAILABLE_PATTERNS = ["hot_key", "sequential", "uniform", "zipf"]

_PATTERN_ALIASES = {
    "hot_key": "hot_key",
    "hot-key": "hot_key",
    "hotkey": "hot_key",
    "sequential": "sequential",
    "uniform": "uniform",
    "zipf": "zipf",
}


def generate_workload(
    pattern: str,
    num_requests: int,
    num_keys: int,
    seed: int = 0,
    **params: Any,
) -> Workload:
    """Dispatch to the right generator by name (case/hyphen-insensitive).

    Unknown extra ``params`` are simply not accepted by the target
    generator's signature and will raise a ``TypeError`` — this keeps
    each generator's own parameter validation as the single source of
    truth instead of duplicating it here.
    """
    key = pattern.strip().lower()
    canonical = _PATTERN_ALIASES.get(key)
    if canonical is None:
        raise ValueError(f"unknown workload pattern {pattern!r}; choose one of {AVAILABLE_PATTERNS}")

    if canonical == "uniform":
        return generate_uniform(num_requests, num_keys, seed=seed)
    if canonical == "sequential":
        return generate_sequential(num_requests, num_keys, seed=seed)
    if canonical == "hot_key":
        return generate_hot_key(num_requests, num_keys, seed=seed, **params)
    if canonical == "zipf":
        return generate_zipf(num_requests, num_keys, seed=seed, **params)
    raise AssertionError("unreachable")  # pragma: no cover


__all__ = [
    "Workload",
    "WorkloadSummary",
    "AVAILABLE_PATTERNS",
    "MAX_SAFE_REQUESTS",
    "MAX_SAFE_KEYS",
    "validate_request_params",
    "generate_workload",
    "generate_uniform",
    "generate_sequential",
    "generate_hot_key",
    "generate_zipf",
    "parse_custom_workload",
    "summarize_workload",
    "key_frequencies",
]
