"""Unit tests for habitops-diff."""

from __future__ import annotations

from habitops_diff import (
    apply_habit_patches,
    audit_imago_alignment_raw,
    audit_life_bundle,
    compute_habit_diff_raw,
    ping_raw,
    plan_routine,
    score_higuchi_fractal_raw,
    using_rust_backend,
    verify_license_status,
)


def test_rust_parity_across_all_engines() -> None:
    assert using_rust_backend()
    assert ping_raw(backend="rust")["forbid_unsafe"] is True

    target = [
        {"habit": "deep_work", "target_count": 2, "min_minutes": 90, "domain": "craft"},
        {"habit": "walk", "target_count": 1, "min_minutes": 30, "domain": "health"},
    ]
    actual = [
        {"habit": "deep_work", "count": 1, "minutes": 45},
        {"habit": "walk", "count": 1, "minutes": 35},
    ]
    r_diff = compute_habit_diff_raw(target, actual, backend="rust")
    p_diff = compute_habit_diff_raw(target, actual, backend="python")
    assert r_diff == p_diff
    assert r_diff["shame_free"] is True
    assert r_diff["plan_summary"]["aligned"] == 1
    assert r_diff["plan_summary"]["needs_patch"] == 1

    series = {
        "craft": [1.0, 2.0, 1.5, 2.5, 2.0, 3.0, 2.5, 3.5],
        "health": [1.0, 1.0, 1.0, 1.0, 1.0],
    }
    assert score_higuchi_fractal_raw(series, k_max=3, backend="rust") == score_higuchi_fractal_raw(
        series, k_max=3, backend="python"
    )

    declared = [{"domain": "craft", "target_share": 0.6}, {"domain": "health", "target_share": 0.4}]
    time_log = [{"domain": "craft", "hours": 12.0}, {"domain": "health", "hours": 8.0}]
    assert audit_imago_alignment_raw(
        declared, time_log, backend="rust"
    ) == audit_imago_alignment_raw(declared, time_log, backend="python")


def test_plan_apply_life_and_license() -> None:
    target = [{"habit": "deep_work", "target_count": 1, "min_minutes": 60, "domain": "craft"}]
    actual = [{"habit": "deep_work", "count": 1, "minutes": 60}]
    assert plan_routine(target)["ok"] is True
    assert apply_habit_patches(target, actual)["applied_patch_count"] == 0

    bundle = audit_life_bundle(
        target_spec=target,
        actual_log=actual,
        series_by_domain={"craft": [1.0, 2.0, 3.0, 4.0, 5.0]},
        declared_values=[{"domain": "craft", "target_share": 1.0}],
        actual_time=[{"domain": "craft", "hours": 10.0}],
    )
    assert bundle["ok"] is True
    assert bundle["verdict"] == "ALIGNED"

    lic = verify_license_status()
    assert lic["valid"] is True
    assert lic["license"] == "MIT"
