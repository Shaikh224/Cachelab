"""Parse a user-pasted workload: comma-separated or one key per line."""
from __future__ import annotations

import re

from .base import MAX_SAFE_REQUESTS, Workload

_SPLIT_RE = re.compile(r"[,\n]+")


def parse_custom_workload(text: str) -> Workload:
    if text is None or not text.strip():
        raise ValueError("workload text is empty")

    keys = [k.strip() for k in _SPLIT_RE.split(text) if k.strip()]
    if not keys:
        raise ValueError("no valid keys found in workload text")
    if len(keys) > MAX_SAFE_REQUESTS:
        raise ValueError(f"workload exceeds the hard safety limit of {MAX_SAFE_REQUESTS} requests")

    return Workload(
        pattern="custom",
        keys=keys,
        params={"num_requests": len(keys), "unique_keys": len(set(keys))},
    )
