# CacheLab

**Understand how your cache behaves.**

CacheLab is an interactive cache algorithm simulator and workload analyzer. Generate or paste a workload, run it against LRU, LFU, FIFO, and Random side by side, and see exactly why one policy wins: hit rate, evictions, cache utilization, and a step-through visualization of the cache itself.

Every number on screen comes from a real simulation run against a hand-rolled cache engine. There is no LLM in the analysis path: the algorithms, the workload generators, and the Cache Advisor's recommendation engine are all deterministic, inspectable code.

<p align="center">
  <img src="docs/screenshots/landing.png" alt="CacheLab landing page" width="820">
</p>

<p align="center">
  <img src="docs/screenshots/simulator-results.png" alt="Simulator: algorithm comparison, hit rate and key frequency charts" width="820">
  <br><br>
  <img src="docs/screenshots/simulator-visualizer.png" alt="Simulator: cumulative hits/misses, evictions over time, and the step-through cache visualizer" width="820">
  <br><br>
  <img src="docs/screenshots/benchmark-sweep.png" alt="Benchmark: hit rate vs. cache capacity swept server-side across every policy" width="820">
  <br><br>
  <img src="docs/screenshots/benchmark-advisor.png" alt="Benchmark: capacity × algorithm results table and the Cache Advisor's recommendation with reasoning" width="820">
</p>

---

## Contents

- [Why](#why)
- [Supported algorithms](#supported-algorithms)
- [Architecture](#architecture)
- [How workloads work](#how-workloads-work)
- [Running locally](#running-locally)
- [API](#api)
- [Project structure](#project-structure)
- [Testing](#testing)
- [Design system](#design-system)
- [Roadmap](#roadmap)

---

## Why

Most cache-algorithm explainers are either a textbook diagram or a toy visualizer that steps through five requests and stops. CacheLab is built to answer a more concrete question: **given a workload that actually looks like yours, which eviction policy (and which capacity) actually wins, and by how much?**

That means:

- **The exact same request sequence** runs against every algorithm you select. No algorithm gets an easier or harder workload than another.
- **Every chart is backed by a real simulation run**, not a canned number, including the one on the landing page, which calls the live API on load.
- **The cache engine is implemented from scratch.** No `functools.lru_cache`, no `collections.OrderedDict` standing in for LRU's linked list, no Redis. If you want to know how LRU or LFU actually achieve O(1) eviction, the answer is in `backend/app/cache/`, not hidden behind a library call.
- **The Cache Advisor's recommendation cites its own numbers.** Every sentence it produces (for example, "LFU beat the Random baseline by 5.5 points" or "the top 20% of keys account for 87% of traffic") is built from a value also returned in the API response. Nothing is invented prose; see `backend/app/analysis/advisor.py`.

## Supported algorithms

| Algorithm | Get | Put | Eviction | Eviction rule |
|---|---|---|---|---|
| **LRU** (Least Recently Used) | O(1) | O(1) | O(1) | Evicts the entry that hasn't been accessed for the longest time |
| **LFU** (Least Frequently Used) | O(1) avg | O(1) avg | O(1) avg | Evicts the lowest-frequency entry; ties broken by recency |
| **FIFO** (First In, First Out) | O(1) | O(1) | O(1) | Evicts the oldest inserted entry, regardless of access pattern |
| **Random** | O(1) | O(1) | O(1) | Evicts a uniformly random entry (seedable for reproducible runs) |

### Why LRU uses a HashMap + Doubly Linked List

LRU needs two things fast: **look up a key** and **know what to evict next**. A hash map alone gives you O(1) lookup but no ordering. A plain array or list gives you ordering but O(n) removal from the middle. The combination (a `key → Node` hash map plus a doubly linked list threading those same nodes together by recency) gives you both:

- **`get(key)`**: hash map finds the node in O(1); unlinking it and relinking it at the front of the list (both O(1) pointer operations) marks it as most-recently-used.
- **`put(key, value)`**: same O(1) lookup/insert, and eviction is just "unlink the node at the tail," an O(1) operation with no scanning.

`collections.OrderedDict` gives you this same structure internally, but using it would mean importing the answer instead of building it. The entire point of `backend/app/cache/lru.py` is the explicit `Node` and `DoublyLinkedList` classes in `backend/app/cache/node.py`, with sentinel head/tail nodes so every insert/remove is branch-free.

**LFU** uses the same idea one level deeper: instead of one linked list, it keeps a `frequency → DoublyLinkedList` map (nodes at the same frequency are ordered by recency, so ties break LRU-style) plus a tracked `min_freq` pointer, so eviction is "pop the tail of the list at `min_freq`," an O(1) average operation, never a full scan for the minimum. See the module docstring in `backend/app/cache/lfu.py` for the exact invariant bookkeeping (including how `_min_freq` stays correct when an out-of-band `delete()` empties the minimum bucket).

**FIFO** reuses the same `DoublyLinkedList`, but deliberately never reorders on `get()`: that's the one line that keeps it from silently becoming LRU. **Random** swaps the linked list for a `RandomizedSet`-style array + index map, so eviction is "pick a random index, O(1) swap-remove."

## Architecture

The cache engine, workload generators, and simulation engine are plain Python with zero dependency on FastAPI: they're a standalone library that happens to be served over HTTP. The frontend never runs a simulation itself; it always asks the backend, so a 100,000-request run never touches the browser's event loop.

```mermaid
flowchart LR
    subgraph Frontend["frontend/ (React + TS)"]
        UI[Simulator / Benchmark / Landing]
        API_CLIENT[lib/api.ts]
        UI --> API_CLIENT
    end

    subgraph Backend["backend/ (FastAPI)"]
        ROUTES[api/routes.py]
        SIM[simulation/engine.py]
        ADVISOR[analysis/advisor.py]
        WORK[workloads/*]
        CACHE["cache/* (LRU · LFU · FIFO · Random)"]

        ROUTES --> SIM
        ROUTES --> ADVISOR
        ROUTES --> WORK
        SIM --> CACHE
        SIM --> WORK
        ADVISOR --> SIM
        ADVISOR --> WORK
    end

    API_CLIENT -- "HTTP / JSON" --> ROUTES
```

**Why this split matters:** `run_algorithms()` in `backend/app/simulation/engine.py` generates (or parses) a workload **once**, then replays the identical `keys` list into a fresh cache instance per algorithm. No algorithm ever sees a re-shuffled or regenerated workload: comparisons are apples-to-apples by construction, not by convention.

## How workloads work

A workload is just an ordered list of key accesses (`["key_7", "key_2", "key_7", ...]`). Every generator is a pure function of `(num_requests, num_keys, seed, ...params)`: same seed in, same sequence out, every time.

| Pattern | Shape | Key parameters |
|---|---|---|
| **Uniform** | Every key equally likely | `num_requests`, `num_keys`, `seed` |
| **Hot Key** | A small share of keys gets most of the traffic, with geometric decay inside the hot set (so it's "A=70%, B=10%, C=5%...", not a flat plateau) | `hot_key_fraction`, `hot_traffic_fraction` |
| **Sequential** | `key_0 → key_1 → ... → key_{n-1}`, wrapping | `num_requests`, `num_keys` |
| **Zipf** | Rank-`r` key gets weight `∝ 1/r^skew` | `skew` (higher = more concentrated) |
| **Custom** | Paste your own: `A,B,A,C,A,D,B,A` or one key per line | `custom_data` |

Every workload generation and simulation request is capped (`MAX_SIMULATION_REQUESTS`, `MAX_UNIQUE_KEYS`, `MAX_CACHE_CAPACITY` in `backend/app/config.py`) so a typo can't try to allocate a workload that eats all available memory.

## Running locally

No Docker required. Two terminals: one for the API, one for the frontend.

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS/Linux

pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

The API is now at `http://127.0.0.1:8000`; interactive docs at `http://127.0.0.1:8000/docs`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. The dev server proxies API calls to `http://127.0.0.1:8000` by default (see `.env.example`, copy to `.env` to point at a different backend URL). The backend's CORS policy allows any `localhost`/`127.0.0.1` port, so it doesn't matter if Vite falls back to `5174` because `5173` was busy.

## API

All endpoints are namespaced under `/api` and validated with Pydantic. Full interactive schema at `/docs`.

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/api/health` | Liveness check |
| `GET` | `/api/algorithms` | Metadata (name, description, Big-O) for every registered policy |
| `POST` | `/api/workloads/generate` | Generate or parse a workload and return summary stats, without running a simulation |
| `POST` | `/api/simulate` | Run one workload against one or more algorithms at a given capacity |
| `POST` | `/api/benchmark` | Run one workload against one or more algorithms across a list of capacities (capped at `MAX_BENCHMARK_CAPACITIES`), in a single request |
| `POST` | `/api/analyze` | The Cache Advisor: run every algorithm at one capacity, rank by hit rate, and return a recommendation with reasoning built from the measured numbers |

<details>
<summary><strong>Example: <code>POST /api/simulate</code></strong></summary>

Request:

```json
{
  "workload": { "pattern": "zipf", "num_requests": 20000, "num_keys": 500, "skew": 1.1, "seed": 7 },
  "capacity": 100,
  "algorithms": ["LRU", "LFU", "FIFO", "Random"],
  "capture_trace": false
}
```

Response (truncated to one result):

```json
{
  "workload_summary": {
    "total_requests": 20000,
    "unique_keys": 498,
    "unique_key_ratio": 0.0249,
    "most_frequent": [{ "key": "key_0", "count": 3879 }]
  },
  "results": [
    {
      "algorithm": "LRU",
      "capacity": 100,
      "requests": 20000,
      "hits": 14840,
      "misses": 5160,
      "evictions": 5060,
      "expirations": 0,
      "hit_rate": 0.742,
      "miss_rate": 0.258,
      "utilization": 1.0,
      "simulation_execution_time_seconds": 0.026,
      "trace": null
    }
  ]
}
```

`simulation_execution_time_seconds` measures how long the Python simulation loop took **on this machine**: it is explicitly not a stand-in for real cache/database latency in production. `capture_trace: true` (with a `trace_limit`) additionally returns a bounded, per-request `hit`/`miss`/`evicted_key`/`cache_state` trace, used by the simulator's step-through visualizer; large simulations don't pay for it unless you ask.

</details>

<details>
<summary><strong>Example: <code>POST /api/analyze</code> (Cache Advisor)</strong></summary>

Request:

```json
{
  "workload": { "pattern": "zipf", "num_requests": 20000, "num_keys": 500, "skew": 1.1, "seed": 7 },
  "capacity": 100,
  "seed": 7
}
```

Response (`ranked` truncated to two entries):

```json
{
  "workload_summary": {
    "total_requests": 20000,
    "unique_keys": 499,
    "unique_key_ratio": 0.025,
    "most_frequent": [{ "key": "key_0", "count": 3836 }]
  },
  "recommendation": {
    "recommended_algorithm": "LFU",
    "hit_rate": 0.7895,
    "reasons": [
      "LFU produced the highest hit rate in simulation (79.0%), ahead of LRU at 74.1%.",
      "The top 100 keys (20% of unique keys) account for 82% of all requests, a skewed access pattern that rewards policies tracking recency or frequency over ones that don't.",
      "LFU beat the Random-eviction baseline by 9.6 percentage points (79.0% vs 69.3%), confirming the advantage comes from the eviction strategy, not cache size alone.",
      "Cache capacity (100) covers 20% of the 499 unique keys in this workload."
    ],
    "workload_signals": {
      "unique_key_ratio": 0.025,
      "top_key_concentration": 0.8237,
      "capacity_coverage": 0.2004
    },
    "ranked": [
      { "algorithm": "LFU", "hit_rate": 0.7895, "evictions": 4110, "...": "..." },
      { "algorithm": "LRU", "hit_rate": 0.7412, "evictions": 5076, "...": "..." }
    ]
  }
}
```

Every entry in `reasons` is generated from a value also present in `workload_signals` or `ranked`: none of it is fabricated commentary. `/api/benchmark` takes the same `workload` shape plus a `capacities: number[]` list and `algorithms`, and returns one `SimulationResult` set per capacity. It's what powers the Benchmark page's sweep chart server-side, replacing the earlier stopgap of calling `/api/simulate` in a loop from the browser.

</details>

## Project structure

```
CacheLab/
├── backend/
│   ├── app/
│   │   ├── cache/          LRU, LFU, FIFO, Random: the engine, zero web deps
│   │   ├── workloads/      uniform, hot_key, sequential, zipf, custom parser
│   │   ├── simulation/     runs a workload against one or many policies
│   │   ├── analysis/       advisor.py: deterministic Cache Advisor recommendation
│   │   ├── api/            FastAPI routes, Pydantic schemas, algorithm metadata
│   │   ├── config.py       request/capacity safety limits
│   │   └── main.py         FastAPI app + CORS
│   └── tests/               194 pytest tests
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ui/          Button, Card, Field, EmptyState: design-system primitives
│   │   │   ├── layout/      Header, Footer, API status badge
│   │   │   ├── simulator/   workload form, comparison table, cache visualizer, charts
│   │   │   ├── benchmark/   capacity-range form, results table, Cache Advisor card
│   │   │   ├── charts/      capacity-sweep chart, shared between Simulator and Benchmark
│   │   │   └── landing/     the live (real API-backed) hero chart
│   │   ├── pages/            Landing, Simulator, Benchmark, NotFound
│   │   ├── hooks/            useSimulation, useBenchmark, useWorkloadPreview, useApiHealth
│   │   ├── lib/               typed API client, chart theme, form/query helpers
│   │   └── types/api.ts      hand-kept mirror of the backend's Pydantic schemas
│   └── (25 Vitest tests)
│
└── docs/screenshots/
```

## Testing

```bash
# backend, 194 tests: cache engine, workloads, simulation, TTL, API, Cache Advisor
cd backend && pytest -v
pytest --cov=app --cov-report=term-missing

# frontend, 25 tests: components, API client, simulator + benchmark interaction
cd frontend && npm run test
npx tsc -b --noEmit    # typecheck
```

Backend coverage highlights: every policy is tested against a shared contract suite (empty cache, capacity edge cases, TTL expiry with an injectable clock, stats correctness) *and* policy-specific behavior (LRU recency ordering, FIFO's "a hit doesn't save you," LFU frequency + LRU-tie-break, Random's seeded determinism), plus a regression test for an LFU `min_freq`-invariant bug caught during development (deleting the sole minimum-frequency entry).

## Design system

The frontend follows **Ventriloc**, a light, editorial design system: warm paper canvas, PolySans-style headings substituted with Inter Tight at a single weight (never bold), and a single orange accent rationed to links, highlights, and chart marks rather than spread across the UI. The one deliberate departure is the 4-way algorithm comparison chart, whose colors were chosen and validated (not eyeballed) against colorblind-simulation and contrast checks. See the comment at the top of `frontend/src/lib/chartTheme.ts` for the reasoning.

## Roadmap

- [x] Cache engine (LRU, LFU, FIFO, Random): hand-rolled, TTL-aware, fully tested
- [x] Workload generators: uniform, hot-key, sequential, Zipf, custom paste
- [x] Simulation engine: same workload replayed identically across algorithms
- [x] FastAPI layer: health, algorithms, workload generation, simulate
- [x] Frontend foundation: design system, routing, typed API client
- [x] Simulator UI: config sidebar, comparison table, 5 charts, step-through cache visualizer
- [x] **Benchmark mode**: a dedicated capacity × algorithm sweep page, backed by a real `/api/benchmark` endpoint that runs the sweep server-side
- [x] **Cache Advisor**: a deterministic recommendation engine (frequency concentration, unique-key ratio, margin over the Random baseline, capacity coverage → algorithm recommendation, reasoning shown, backed by actual simulation numbers, never fabricated)
- [x] Landing page polish + this README's final pass
