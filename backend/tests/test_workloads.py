import pytest

from app.workloads import (
    AVAILABLE_PATTERNS,
    generate_hot_key,
    generate_sequential,
    generate_uniform,
    generate_workload,
    generate_zipf,
    parse_custom_workload,
    summarize_workload,
)


# -- uniform -----------------------------------------------------------------


def test_uniform_reproducible_with_same_seed():
    w1 = generate_uniform(1000, 20, seed=42)
    w2 = generate_uniform(1000, 20, seed=42)
    assert w1.keys == w2.keys


def test_uniform_different_seeds_differ():
    w1 = generate_uniform(1000, 20, seed=1)
    w2 = generate_uniform(1000, 20, seed=2)
    assert w1.keys != w2.keys


def test_uniform_size_and_key_range():
    w = generate_uniform(500, 10, seed=0)
    assert w.size == 500
    assert set(w.keys) <= {f"key_{i}" for i in range(10)}


def test_uniform_rejects_bad_params():
    with pytest.raises(ValueError):
        generate_uniform(0, 10)
    with pytest.raises(ValueError):
        generate_uniform(10, 0)


# -- sequential ----------------------------------------------------------------


def test_sequential_exact_order_with_wraparound():
    w = generate_sequential(7, 3)
    assert w.keys == ["key_0", "key_1", "key_2", "key_0", "key_1", "key_2", "key_0"]


def test_sequential_no_wraparound_needed():
    w = generate_sequential(3, 5)
    assert w.keys == ["key_0", "key_1", "key_2"]


# -- hot key ---------------------------------------------------------------


def test_hot_key_reproducible_with_same_seed():
    w1 = generate_hot_key(2000, 50, seed=7)
    w2 = generate_hot_key(2000, 50, seed=7)
    assert w1.keys == w2.keys


def test_hot_key_concentrates_traffic_on_few_keys():
    w = generate_hot_key(
        10_000, 100, hot_key_fraction=0.1, hot_traffic_fraction=0.9, seed=3
    )
    summary = summarize_workload(w, top_n=10)
    top_10_share = sum(count for _, count in summary.most_frequent) / w.size
    assert top_10_share > 0.5  # a handful of keys should dominate


def test_hot_key_validates_fractions():
    with pytest.raises(ValueError):
        generate_hot_key(100, 10, hot_key_fraction=0)
    with pytest.raises(ValueError):
        generate_hot_key(100, 10, hot_key_fraction=1.5)
    with pytest.raises(ValueError):
        generate_hot_key(100, 10, hot_traffic_fraction=-0.1)


def test_hot_key_all_keys_hot_still_generates():
    w = generate_hot_key(500, 5, hot_key_fraction=1.0, hot_traffic_fraction=0.8, seed=1)
    assert w.size == 500
    assert set(w.keys) <= {f"key_{i}" for i in range(5)}


# -- zipf --------------------------------------------------------------------


def test_zipf_reproducible_with_same_seed():
    w1 = generate_zipf(2000, 50, skew=1.0, seed=9)
    w2 = generate_zipf(2000, 50, skew=1.0, seed=9)
    assert w1.keys == w2.keys


def test_zipf_frequency_decreases_with_rank():
    w = generate_zipf(20_000, 20, skew=1.5, seed=5)
    counter = {k: w.keys.count(k) for k in {"key_0", "key_1", "key_19"}}
    assert counter["key_0"] > counter["key_1"] > counter["key_19"]


def test_zipf_skew_zero_is_roughly_uniform():
    w = generate_zipf(20_000, 4, skew=0.0, seed=1)
    from collections import Counter

    counts = Counter(w.keys)
    values = list(counts.values())
    assert max(values) / min(values) < 1.3  # roughly balanced, not exact


def test_zipf_rejects_negative_skew():
    with pytest.raises(ValueError):
        generate_zipf(100, 10, skew=-1)


# -- custom parsing ------------------------------------------------------------


def test_parse_custom_comma_separated():
    w = parse_custom_workload("A,B,A,C,A,D,B,A")
    assert w.keys == ["A", "B", "A", "C", "A", "D", "B", "A"]
    assert w.pattern == "custom"


def test_parse_custom_one_per_line():
    w = parse_custom_workload("A\nB\nA\nC\n")
    assert w.keys == ["A", "B", "A", "C"]


def test_parse_custom_mixed_whitespace_and_commas():
    w = parse_custom_workload("A, B,\nC ,  D\n\nE")
    assert w.keys == ["A", "B", "C", "D", "E"]


def test_parse_custom_empty_raises():
    with pytest.raises(ValueError):
        parse_custom_workload("")
    with pytest.raises(ValueError):
        parse_custom_workload("   \n  \n")
    with pytest.raises(ValueError):
        parse_custom_workload(None)


# -- dispatch ------------------------------------------------------------------


@pytest.mark.parametrize("pattern", AVAILABLE_PATTERNS)
def test_generate_workload_dispatches_every_pattern(pattern):
    w = generate_workload(pattern, num_requests=100, num_keys=10, seed=1)
    assert w.size == 100
    assert w.pattern == pattern.replace("-", "_")


def test_generate_workload_case_and_hyphen_insensitive():
    w1 = generate_workload("HOT-KEY", num_requests=100, num_keys=10, seed=1)
    w2 = generate_workload("hot_key", num_requests=100, num_keys=10, seed=1)
    assert w1.keys == w2.keys


def test_generate_workload_unknown_pattern_raises():
    with pytest.raises(ValueError):
        generate_workload("not-a-pattern", num_requests=10, num_keys=5)
