"""Deterministic mutation tests for habitops-diff."""

from __future__ import annotations

from habitops_diff import audit_imago_alignment_raw, compute_habit_diff_raw


def test_mutation_missing_habit_triggers_patch() -> None:
    target = [{"habit": "meditate", "target_count": 1, "min_minutes": 10}]
    aligned = compute_habit_diff_raw(target, [{"habit": "meditate", "count": 1, "minutes": 10}])
    missed = compute_habit_diff_raw(target, [])
    assert aligned["plan_summary"]["needs_patch"] == 0
    assert missed["plan_summary"]["needs_patch"] == 1
    assert missed["patches"][0]["action"] == "adjust_target_down"


def test_mutation_imago_drift_triggers_stake() -> None:
    declared = [{"domain": "craft", "target_share": 0.8}, {"domain": "admin", "target_share": 0.2}]
    aligned_time = [{"domain": "craft", "hours": 8.0}, {"domain": "admin", "hours": 2.0}]
    drifted_time = [{"domain": "craft", "hours": 1.0}, {"domain": "admin", "hours": 9.0}]
    assert audit_imago_alignment_raw(declared, aligned_time)["recommended_action"] == "aligned"
    assert (
        audit_imago_alignment_raw(declared, drifted_time)["recommended_action"] == "stake_triggered"
    )
