"""Injectable time sources.

Every cache accepts a ``clock`` callable (``() -> float``, seconds) instead
of calling ``time.time()`` directly. That keeps TTL logic testable and lets
the simulation engine advance "time" deterministically without sleeping.
"""
from __future__ import annotations

import time
from typing import Callable

Clock = Callable[[], float]


def wall_clock() -> float:
    return time.time()


class ManualClock:
    """A fake clock that only advances when told to.

    Used by TTL tests and by the simulator, which maps each processed
    request to a synthetic timestamp rather than real wall-clock time.
    """

    def __init__(self, start: float = 0.0) -> None:
        self._now = start

    def __call__(self) -> float:
        return self._now

    def advance(self, seconds: float) -> None:
        if seconds < 0:
            raise ValueError("cannot move a clock backwards")
        self._now += seconds

    def set(self, timestamp: float) -> None:
        self._now = timestamp
