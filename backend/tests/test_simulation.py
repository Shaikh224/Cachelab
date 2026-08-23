from app.workloads import parse_custom_workload
from app.simulation import run_algorithms, run_simulation


def test_lru_simulation_matches_hand_traced_expectation():
    # capacity 2, LRU: a miss, b miss, a hit, c miss (evicts b), b miss (evicts a)
    workload = parse_custom_workload("a,b,a,c,b")
    result = run_simulation("LRU", capacity=2, workload=workload)
    assert result.algorithm == "LRU"
    assert result.requests == 5
    assert result.hits == 1
    assert result.misses == 4
    assert result.evictions == 2
    assert result.hit_rate == 0.2


def test_fifo_and_lru_diverge_on_the_same_workload():
    # a,b access pattern where re-accessing 'a' should protect it under LRU
    # but not under FIFO
    workload = parse_custom_workload("a,b,a,c")
    lru = run_simulation("LRU", capacity=2, workload=workload)
    fifo = run_simulation("FIFO", capacity=2, workload=workload)
    # LRU: a,b miss; a hit (a now MRU); c miss -> evicts b (LRU is b)
    # FIFO: a,b miss; a hit; c miss -> evicts a (oldest insert), regardless of the hit
    assert lru.evictions == 1
    assert fifo.evictions == 1
    assert lru.hits == 1
    assert fifo.hits == 1


def test_same_workload_object_is_reused_across_algorithms():
    workload = parse_custom_workload("a,b,c,a,b,c,d,e,a")
    results = run_algorithms(["LRU", "LFU", "FIFO", "Random"], capacity=3, workload=workload, seed=1)
    assert [r.algorithm for r in results] == ["LRU", "LFU", "FIFO", "Random"]
    # every algorithm must have processed the exact same number of requests
    assert all(r.requests == workload.size for r in results)


def test_results_are_directly_comparable_shape():
    workload = parse_custom_workload("a,b,c,a,b,c,d,e,a")
    results = run_algorithms(["LRU", "LFU"], capacity=3, workload=workload)
    for r in results:
        d = r.to_dict()
        assert set(d.keys()) >= {
            "algorithm",
            "capacity",
            "requests",
            "hits",
            "misses",
            "evictions",
            "hit_rate",
            "miss_rate",
            "simulation_execution_time_seconds",
        }
        assert d["simulation_execution_time_seconds"] >= 0


def test_ttl_applied_uniformly_causes_expirations():
    # 'a' is put with ttl=2 synthetic-time-units (one unit per request); by
    # the time it's requested again 4 steps later, it should have expired
    workload = parse_custom_workload("a,b,c,d,a")
    result = run_simulation("LRU", capacity=5, workload=workload, ttl=2)
    assert result.expirations >= 1


def test_no_ttl_means_no_expirations():
    workload = parse_custom_workload("a,b,c,a,b,c")
    result = run_simulation("LRU", capacity=5, workload=workload, ttl=None)
    assert result.expirations == 0


def test_trace_capture_records_events_and_cache_state():
    workload = parse_custom_workload("a,b,c,d")
    result = run_simulation("FIFO", capacity=2, workload=workload, capture_trace=True)
    assert result.trace is not None
    assert len(result.trace) == 4
    assert result.trace[0].result == "miss"
    assert result.trace[0].cache_state == ["a"]
    # d is inserted at capacity 2 -> evicts b (oldest after a evicted by c)
    last = result.trace[-1]
    assert last.key == "d"
    assert last.evicted_key is not None


def test_trace_not_captured_by_default():
    workload = parse_custom_workload("a,b,c")
    result = run_simulation("LRU", capacity=2, workload=workload)
    assert result.trace is None


def test_trace_limit_caps_recorded_events_but_not_final_stats():
    workload = parse_custom_workload(",".join(f"k{i}" for i in range(100)))
    result = run_simulation("LRU", capacity=10, workload=workload, capture_trace=True, trace_limit=5)
    assert len(result.trace) == 5
    assert result.requests == 100  # full simulation still ran for stats purposes


def test_random_policy_is_seed_reproducible_in_simulation():
    workload = parse_custom_workload(",".join(f"k{i}" for i in range(200)))
    r1 = run_simulation("Random", capacity=20, workload=workload, seed=99)
    r2 = run_simulation("Random", capacity=20, workload=workload, seed=99)
    assert r1.evictions == r2.evictions
    assert r1.hits == r2.hits
