import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


# -- health / algorithms -----------------------------------------------------


def test_cors_allows_any_localhost_port():
    # Vite falls back to 5174/5175/... when 5173 is busy — the dev CORS
    # policy must not hardcode one port. See app/main.py.
    resp = client.get("/api/health", headers={"Origin": "http://localhost:5174"})
    assert resp.headers["access-control-allow-origin"] == "http://localhost:5174"


def test_cors_rejects_non_localhost_origin():
    resp = client.get("/api/health", headers={"Origin": "http://evil.example.com"})
    assert "access-control-allow-origin" not in resp.headers


def test_health():
    resp = client.get("/api/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert "version" in body


def test_list_algorithms():
    resp = client.get("/api/algorithms")
    assert resp.status_code == 200
    body = resp.json()
    ids = {a["id"] for a in body["algorithms"]}
    assert ids == {"LRU", "LFU", "FIFO", "Random"}
    for algo in body["algorithms"]:
        assert algo["complexity"]["get"]
        assert algo["description"]


# -- workloads/generate --------------------------------------------------------


def test_generate_uniform_workload():
    resp = client.post(
        "/api/workloads/generate",
        json={"pattern": "uniform", "num_requests": 500, "num_keys": 20, "seed": 1},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["workload"]["size"] == 500
    assert body["summary"]["total_requests"] == 500
    assert body["summary"]["unique_keys"] <= 20


def test_generate_zipf_workload_with_skew():
    resp = client.post(
        "/api/workloads/generate",
        json={"pattern": "zipf", "num_requests": 1000, "num_keys": 10, "skew": 1.5, "seed": 2},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["summary"]["most_frequent"][0]["key"] == "key_0"


def test_generate_custom_workload():
    resp = client.post(
        "/api/workloads/generate",
        json={"pattern": "custom", "custom_data": "A,B,A,C,A,D,B,A"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["workload"]["size"] == 8
    assert body["summary"]["most_frequent"][0] == {"key": "A", "count": 4}


def test_generate_custom_workload_missing_data_returns_422():
    resp = client.post("/api/workloads/generate", json={"pattern": "custom"})
    assert resp.status_code == 422


def test_generate_workload_rejects_zero_requests():
    resp = client.post(
        "/api/workloads/generate",
        json={"pattern": "uniform", "num_requests": 0, "num_keys": 10},
    )
    assert resp.status_code == 422


def test_generate_workload_rejects_excessive_requests():
    resp = client.post(
        "/api/workloads/generate",
        json={"pattern": "uniform", "num_requests": 10_000_000, "num_keys": 10},
    )
    assert resp.status_code == 422


def test_generate_hot_key_rejects_bad_fraction():
    resp = client.post(
        "/api/workloads/generate",
        json={"pattern": "hot_key", "num_requests": 100, "num_keys": 10, "hot_key_fraction": 1.5},
    )
    assert resp.status_code == 422


# -- simulate ------------------------------------------------------------------


def test_simulate_single_algorithm():
    resp = client.post(
        "/api/simulate",
        json={
            "workload": {"pattern": "uniform", "num_requests": 2000, "num_keys": 50, "seed": 1},
            "capacity": 20,
            "algorithms": ["LRU"],
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["results"]) == 1
    result = body["results"][0]
    assert result["algorithm"] == "LRU"
    assert result["requests"] == 2000
    assert result["hits"] + result["misses"] == 2000
    assert 0.0 <= result["hit_rate"] <= 1.0


def test_simulate_same_workload_across_all_algorithms():
    resp = client.post(
        "/api/simulate",
        json={
            "workload": {"pattern": "zipf", "num_requests": 5000, "num_keys": 200, "skew": 1.2, "seed": 7},
            "capacity": 50,
            "algorithms": ["LRU", "LFU", "FIFO", "Random"],
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    algos = [r["algorithm"] for r in body["results"]]
    assert algos == ["LRU", "LFU", "FIFO", "Random"]
    assert all(r["requests"] == 5000 for r in body["results"])
    assert body["workload_summary"]["total_requests"] == 5000


def test_simulate_with_custom_workload():
    resp = client.post(
        "/api/simulate",
        json={
            "workload": {"pattern": "custom", "custom_data": "a,b,a,c,b,a"},
            "capacity": 2,
            "algorithms": ["LRU"],
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["results"][0]["requests"] == 6


def test_simulate_with_ttl():
    resp = client.post(
        "/api/simulate",
        json={
            "workload": {"pattern": "custom", "custom_data": "a,b,c,d,a"},
            "capacity": 5,
            "algorithms": ["LRU"],
            "ttl": 2,
        },
    )
    assert resp.status_code == 200
    result = resp.json()["results"][0]
    assert result["expirations"] >= 1


def test_simulate_with_trace_capture():
    resp = client.post(
        "/api/simulate",
        json={
            "workload": {"pattern": "custom", "custom_data": "a,b,c,d"},
            "capacity": 2,
            "algorithms": ["FIFO"],
            "capture_trace": True,
        },
    )
    assert resp.status_code == 200
    result = resp.json()["results"][0]
    assert result["trace"] is not None
    assert len(result["trace"]) == 4


def test_simulate_without_trace_capture_omits_trace():
    resp = client.post(
        "/api/simulate",
        json={
            "workload": {"pattern": "custom", "custom_data": "a,b,c,d"},
            "capacity": 2,
            "algorithms": ["FIFO"],
        },
    )
    result = resp.json()["results"][0]
    assert result["trace"] is None


def test_simulate_rejects_empty_algorithm_list():
    resp = client.post(
        "/api/simulate",
        json={
            "workload": {"pattern": "uniform", "num_requests": 100, "num_keys": 10},
            "capacity": 5,
            "algorithms": [],
        },
    )
    assert resp.status_code == 422


def test_simulate_rejects_invalid_algorithm_name():
    resp = client.post(
        "/api/simulate",
        json={
            "workload": {"pattern": "uniform", "num_requests": 100, "num_keys": 10},
            "capacity": 5,
            "algorithms": ["NotAnAlgorithm"],
        },
    )
    assert resp.status_code == 422


def test_simulate_rejects_zero_capacity():
    resp = client.post(
        "/api/simulate",
        json={
            "workload": {"pattern": "uniform", "num_requests": 100, "num_keys": 10},
            "capacity": 0,
            "algorithms": ["LRU"],
        },
    )
    assert resp.status_code == 422


def test_simulate_rejects_excessive_capacity():
    resp = client.post(
        "/api/simulate",
        json={
            "workload": {"pattern": "uniform", "num_requests": 100, "num_keys": 10},
            "capacity": 10_000_000,
            "algorithms": ["LRU"],
        },
    )
    assert resp.status_code == 422


def test_simulate_with_custom_workload_missing_data():
    resp = client.post(
        "/api/simulate",
        json={
            "workload": {"pattern": "custom"},
            "capacity": 5,
            "algorithms": ["LRU"],
        },
    )
    assert resp.status_code == 422


def test_openapi_schema_loads():
    resp = client.get("/openapi.json")
    assert resp.status_code == 200
