"""Declarative habitops plan/apply/audit engine combining diff, Higuchi fractal, and Imago alignment."""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from .rust_core import (
    audit_imago_alignment_raw,
    compute_habit_diff_raw,
    score_higuchi_fractal_raw,
)


def plan_routine(target_spec: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Validate and summarize a declarative target routine specification."""
    habits = [str(item.get("habit") or "").strip() for item in target_spec]
    valid_habits = [h for h in habits if h]
    total_target_minutes = sum(max(0, int(item.get("min_minutes", 0))) for item in target_spec)
    return {
        "ok": len(valid_habits) > 0,
        "habit_count": len(valid_habits),
        "habits": valid_habits,
        "total_target_minutes": total_target_minutes,
    }


def apply_habit_patches(
    target_spec: Sequence[Mapping[str, Any]],
    actual_log: Sequence[Mapping[str, Any]],
    *,
    backend: str = "auto",
) -> dict[str, Any]:
    """Generate a shame-free minimal patch plan from habit diff."""
    diff = compute_habit_diff_raw(target_spec, actual_log, backend=backend)
    actions = [
        p
        for p in diff["patches"]
        if isinstance(p, dict) and p.get("status") == "needs_patch"
    ]
    return {
        "shame_free": True,
        "applied_patch_count": len(actions),
        "actions": actions,
        "plan_summary": diff["plan_summary"],
    }


def audit_life_bundle(
    *,
    target_spec: Sequence[Mapping[str, Any]],
    actual_log: Sequence[Mapping[str, Any]],
    series_by_domain: Mapping[str, Sequence[float]],
    declared_values: Sequence[Mapping[str, Any]],
    actual_time: Sequence[Mapping[str, Any]],
    stake_usd: float = 50.0,
    backend: str = "auto",
) -> dict[str, Any]:
    """Run composite habit diff, Higuchi fractal stability, and Imago value alignment."""
    diff = compute_habit_diff_raw(target_spec, actual_log, backend=backend)
    higuchi = score_higuchi_fractal_raw(series_by_domain, backend=backend)
    imago = audit_imago_alignment_raw(
        declared_values,
        actual_time,
        stake_usd=stake_usd,
        backend=backend,
    )
    ok = (
        float(diff["plan_summary"]["alignment_rate"]) >= 0.5
        and float(imago["imago_alignment"]) >= 0.65
    )
    return {
        "ok": ok,
        "verdict": "ALIGNED" if ok else "REBALANCE",
        "habit_diff": diff,
        "higuchi_fractal": higuchi,
        "imago_alignment": imago,
    }
