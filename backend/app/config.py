"""Central place for the "don't let a request eat all the RAM" limits.

These are deliberately generous defaults for a local dev tool, but they
exist and are enforced (via Pydantic field constraints in app/api) so an
API caller can't accidentally request e.g. 50 million synthetic requests.
"""

API_VERSION = "0.1.0"

MAX_SIMULATION_REQUESTS = 200_000
MAX_UNIQUE_KEYS = 200_000
MAX_CACHE_CAPACITY = 200_000
MAX_CUSTOM_WORKLOAD_CHARS = 2_000_000
MAX_TRACE_LIMIT = 10_000
DEFAULT_TRACE_LIMIT = 2_000
MAX_BENCHMARK_CAPACITIES = 8
