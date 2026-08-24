import pytest

from app.analysis import analyze_workload
from app.workloads import generate_sequential, generate_workload


def test_analyze_returns_ranked_results_with_recommended_at_top():
    workload = generate_workload(
        "hot_key", num_requests=2000, num_keys=50, seed=3, hot_key_fraction=0.1, hot_traffic_fraction=0.9
    )
    rec = analyze_workload(workload, capacity=10, seed=3)

    assert rec.ranked[0].algorithm == rec.recommended_algorithm
    assert rec.ranked[0].hit_rate == rec.hit_rate
    hit_rates = [r.hit_rate for r in rec.ranked]
    assert hit_rates == sorted(hit_rates, reverse=True)
    assert {r.algorithm for r in rec.ranked} == {"LRU", "LFU", "FIFO", "Random"}


def test_analyze_reasons_reference_measured_numbers():
    workload = generate_workload(
        "hot_key", num_requests=2000, num_keys=50, seed=3, hot_key_fraction=0.1, hot_traffic_fraction=0.9
    )
    rec = analyze_workload(workload, capacity=10, seed=3)

    assert len(rec.reasons) >= 3
    best_hit_rate_pct = f"{rec.hit_rate * 100:.1f}%"
    assert any(best_hit_rate_pct in reason for reason in rec.reasons)


def test_analyze_signals_shape():
    workload = generate_workload("uniform", num_requests=500, num_keys=25, seed=1)
    rec = analyze_workload(workload, capacity=5, seed=1)

    assert set(rec.workload_signals) == {"unique_key_ratio", "top_key_concentration", "capacity_coverage"}
    for value in rec.workload_signals.values():
        assert 0.0 <= value <= 1.0


def test_analyze_high_unique_ratio_reasoning():
    workload = generate_sequential(num_requests=200, num_keys=200, seed=0)
    rec = analyze_workload(workload, capacity=20, seed=0)

    assert rec.workload_signals["unique_key_ratio"] == 1.0
    assert any("unique" in reason for reason in rec.reasons)


def test_analyze_is_deterministic_given_same_seed():
    workload = generate_workload("zipf", num_requests=3000, num_keys=100, seed=7, skew=1.3)
    rec1 = analyze_workload(workload, capacity=15, seed=7)
    rec2 = analyze_workload(workload, capacity=15, seed=7)

    assert rec1.recommended_algorithm == rec2.recommended_algorithm
    assert rec1.hit_rate == rec2.hit_rate
    assert rec1.reasons == rec2.reasons


def test_analyze_rejects_invalid_capacity():
    workload = generate_workload("uniform", num_requests=10, num_keys=5, seed=0)
    with pytest.raises(ValueError):
        analyze_workload(workload, capacity=0)
