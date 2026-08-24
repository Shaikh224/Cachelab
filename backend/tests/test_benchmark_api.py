from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


# -- /api/benchmark -----------------------------------------------------------


def test_benchmark_runs_sweep_across_capacities():
    resp = client.post(
        "/api/benchmark",
        json={
            "workload": {"pattern": "uniform", "num_requests": 500, "num_keys": 20, "seed": 1},
            "capacities": [5, 10, 20],
            "algorithms": ["LRU", "FIFO"],
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert [p["capacity"] for p in body["points"]] == [5, 10, 20]
    for point in body["points"]:
        algos = {r["algorithm"] for r in point["results"]}
        assert algos == {"LRU", "FIFO"}
    assert body["workload_summary"]["total_requests"] == 500


def test_benchmark_deduplicates_and_sorts_capacities():
    resp = client.post(
        "/api/benchmark",
        json={
            "workload": {"pattern": "uniform", "num_requests": 200, "num_keys": 10, "seed": 1},
            "capacities": [20, 5, 5, 10],
            "algorithms": ["LRU"],
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert [p["capacity"] for p in body["points"]] == [5, 10, 20]


def test_benchmark_rejects_too_many_capacities():
    resp = client.post(
        "/api/benchmark",
        json={
            "workload": {"pattern": "uniform", "num_requests": 100, "num_keys": 10, "seed": 1},
            "capacities": list(range(1, 12)),
            "algorithms": ["LRU"],
        },
    )
    assert resp.status_code == 422


def test_benchmark_rejects_empty_algorithms():
    resp = client.post(
        "/api/benchmark",
        json={
            "workload": {"pattern": "uniform", "num_requests": 100, "num_keys": 10, "seed": 1},
            "capacities": [5],
            "algorithms": [],
        },
    )
    assert resp.status_code == 422


def test_benchmark_rejects_invalid_capacity():
    resp = client.post(
        "/api/benchmark",
        json={
            "workload": {"pattern": "uniform", "num_requests": 100, "num_keys": 10, "seed": 1},
            "capacities": [0],
            "algorithms": ["LRU"],
        },
    )
    assert resp.status_code == 422


# -- /api/analyze ---------------------------------------------------------------


def test_analyze_returns_recommendation_with_reasons_and_ranking():
    resp = client.post(
        "/api/analyze",
        json={
            "workload": {
                "pattern": "hot_key",
                "num_requests": 2000,
                "num_keys": 50,
                "seed": 3,
                "hot_key_fraction": 0.1,
                "hot_traffic_fraction": 0.9,
            },
            "capacity": 10,
            "seed": 3,
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    rec = body["recommendation"]
    assert rec["recommended_algorithm"] in {"LRU", "LFU", "FIFO", "Random"}
    assert len(rec["reasons"]) >= 3
    assert len(rec["ranked"]) == 4
    hit_rates = [r["hit_rate"] for r in rec["ranked"]]
    assert hit_rates == sorted(hit_rates, reverse=True)
    assert rec["ranked"][0]["algorithm"] == rec["recommended_algorithm"]
    assert set(rec["workload_signals"]) == {"unique_key_ratio", "top_key_concentration", "capacity_coverage"}


def test_analyze_rejects_zero_capacity():
    resp = client.post(
        "/api/analyze",
        json={
            "workload": {"pattern": "uniform", "num_requests": 100, "num_keys": 10, "seed": 1},
            "capacity": 0,
        },
    )
    assert resp.status_code == 422
