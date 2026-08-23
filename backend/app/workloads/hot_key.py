"""Hot-key workload: a small fraction of keys receive most of the traffic.

``hot_key_fraction`` of the keyspace is "hot" and receives
``hot_traffic_fraction`` of all requests; the remainder ("cold" keys)
split the rest uniformly. Traffic *within* the hot set decays
geometrically (each hot key gets half the share of the previous one), so
the shape matches the classic informal example of "A=70%, B=10%, C=5%,
...": one or two keys dominate rather than the hot set being flat.
"""
from __future__ import annotations

import random

from .base import Workload, make_key_pool, validate_request_params

DEFAULT_HOT_KEY_FRACTION = 0.2
DEFAULT_HOT_TRAFFIC_FRACTION = 0.8
DECAY = 0.5


def generate_hot_key(
    num_requests: int,
    num_keys: int,
    hot_key_fraction: float = DEFAULT_HOT_KEY_FRACTION,
    hot_traffic_fraction: float = DEFAULT_HOT_TRAFFIC_FRACTION,
    seed: int = 0,
) -> Workload:
    validate_request_params(num_requests, num_keys)
    if not 0 < hot_key_fraction <= 1:
        raise ValueError("hot_key_fraction must be in (0, 1]")
    if not 0 <= hot_traffic_fraction <= 1:
        raise ValueError("hot_traffic_fraction must be in [0, 1]")

    rng = random.Random(seed)
    num_hot = max(1, min(num_keys, round(num_keys * hot_key_fraction)))
    num_cold = num_keys - num_hot

    hot_raw = [DECAY**i for i in range(num_hot)]
    hot_raw_sum = sum(hot_raw)

    cold_traffic_fraction = 1.0 - hot_traffic_fraction
    if num_cold == 0:
        # nowhere for "cold" traffic to go — the hot set absorbs everything
        hot_weights = [w / hot_raw_sum for w in hot_raw]
        cold_weights = []
    else:
        hot_weights = [w / hot_raw_sum * hot_traffic_fraction for w in hot_raw]
        cold_weights = [cold_traffic_fraction / num_cold] * num_cold

    keys_pool = make_key_pool(num_keys)
    weights = hot_weights + cold_weights
    keys = rng.choices(keys_pool, weights=weights, k=num_requests)

    return Workload(
        pattern="hot_key",
        keys=keys,
        params={
            "num_requests": num_requests,
            "num_keys": num_keys,
            "hot_key_fraction": hot_key_fraction,
            "hot_traffic_fraction": hot_traffic_fraction,
            "seed": seed,
        },
    )
