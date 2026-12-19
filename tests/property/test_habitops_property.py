"""Hypothesis property tests for habitops-diff."""

from __future__ import annotations

from hypothesis import given
from hypothesis import strategies as st

from habitops_diff import (
    audit_imago_alignment_raw,
    compute_habit_diff_raw,
    score_higuchi_fractal_raw,
)


@given(
    st.lists(
        st.floats(min_value=-100.0, max_value=100.0, allow_nan=False, allow_infinity=False),
        min_size=4,
        max_size=24,
    )
)
def test_higuchi_bounds_valid(values: list[float]) -> None:
    res = score_higuchi_fractal_raw({"domain_a": values}, k_max=4, backend="python")
    dom = res["domains"][0]
    assert 1.0 <= dom["fractal_dimension"] <= 2.0
    assert 0.0 <= dom["shannon_entropy"] <= 1.0


@given(st.integers(min_value=1, max_value=10), st.integers(min_value=0, max_value=10))
def test_habit_diff_alignment_rate_bounds(target_count: int, actual_count: int) -> None:
    res = compute_habit_diff_raw(
        [{"habit": "read", "target_count": target_count, "min_minutes": 0}],
        [{"habit": "read", "count": actual_count, "minutes": 0}],
        backend="python",
    )
    assert 0.0 <= res["plan_summary"]["alignment_rate"] <= 1.0
    assert 0.0 <= res["plan_summary"]["drift_score"] <= 1.0


@given(st.floats(min_value=0.0, max_value=100.0, allow_nan=False, allow_infinity=False))
def test_imago_alignment_bounds(hours_b: float) -> None:
    res = audit_imago_alignment_raw(
        [{"domain": "a", "target_share": 0.5}, {"domain": "b", "target_share": 0.5}],
        [{"domain": "a", "hours": 10.0}, {"domain": "b", "hours": hours_b}],
        backend="python",
    )
    assert 0.0 <= res["imago_alignment"] <= 1.0
    assert 0.0 <= res["imago_drift"] <= 1.0
