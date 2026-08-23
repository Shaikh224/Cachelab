"""Turns a validated WorkloadConfig into an actual Workload.

Kept separate from routes.py so it's independently testable without
spinning up FastAPI's TestClient.
"""
from app.workloads import generate_workload, parse_custom_workload
from app.workloads.base import Workload

from .schemas import WorkloadConfig, WorkloadPattern


def build_workload(config: WorkloadConfig) -> Workload:
    if config.pattern == WorkloadPattern.custom:
        return parse_custom_workload(config.custom_data)

    kwargs = {}
    if config.pattern == WorkloadPattern.hot_key:
        if config.hot_key_fraction is not None:
            kwargs["hot_key_fraction"] = config.hot_key_fraction
        if config.hot_traffic_fraction is not None:
            kwargs["hot_traffic_fraction"] = config.hot_traffic_fraction
    elif config.pattern == WorkloadPattern.zipf:
        if config.skew is not None:
            kwargs["skew"] = config.skew

    return generate_workload(
        config.pattern.value,
        config.num_requests,
        config.num_keys,
        seed=config.seed,
        **kwargs,
    )
