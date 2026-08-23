from app.workloads import parse_custom_workload, summarize_workload
from app.workloads.stats import key_frequencies


def test_summarize_workload_basic():
    w = parse_custom_workload("A,B,A,C,A,D,B,A")
    summary = summarize_workload(w)
    assert summary.total_requests == 8
    assert summary.unique_keys == 4
    assert summary.most_frequent[0] == ("A", 4)


def test_summarize_workload_unique_key_ratio():
    w = parse_custom_workload("A,B,C,D")
    summary = summarize_workload(w)
    assert summary.unique_key_ratio == 1.0


def test_summarize_workload_top_n_limit():
    w = parse_custom_workload(",".join(f"k{i}" for i in range(20)))
    summary = summarize_workload(w, top_n=5)
    assert len(summary.most_frequent) == 5


def test_key_frequencies_full_table():
    w = parse_custom_workload("A,B,A")
    freqs = key_frequencies(w)
    assert freqs["A"] == 2
    assert freqs["B"] == 1


def test_summary_to_dict_shape():
    w = parse_custom_workload("A,B,A")
    d = summarize_workload(w).to_dict()
    assert d["total_requests"] == 3
    assert d["unique_keys"] == 2
    assert isinstance(d["most_frequent"], list)
    assert d["most_frequent"][0]["key"] == "A"
    assert d["most_frequent"][0]["count"] == 2
