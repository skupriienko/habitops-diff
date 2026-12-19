"""Pure-Python fallback with exact algorithmic parity to Pure Safe Rust habitops_diff_core."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import Any


def _round4(val: float) -> float:
    return math.floor(val * 10000.0 + 0.5) / 10000.0


def _round4_signed(val: float) -> float:
    return math.copysign(math.floor(abs(val) * 10000.0 + 0.5) / 10000.0, val) if val != 0.0 else 0.0


def ping() -> dict[str, Any]:
    return {"worker": "python-fallback", "version": "1.0.0", "forbid_unsafe": True}


def compute_habit_diff(
    target_spec: Sequence[Mapping[str, Any]],
    actual_log: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """Compare declarative target routine spec vs actual daily log without streak-shame."""
    actual_counts: dict[str, int] = {}
    actual_mins: dict[str, int] = {}
    target_names: set[str] = set()

    for entry in actual_log:
        habit = str(entry.get("habit") or "").strip()
        if not habit:
            continue
        count = max(0, int(entry.get("count", 1)))
        mins = max(0, int(entry.get("minutes", 0)))
        actual_counts[habit] = actual_counts.get(habit, 0) + count
        actual_mins[habit] = actual_mins.get(habit, 0) + mins

    targets: dict[str, tuple[int, int, str]] = {}
    for spec in target_spec:
        habit = str(spec.get("habit") or "").strip()
        if not habit:
            continue
        t_count = max(1, int(spec.get("target_count", 1)))
        min_mins = max(0, int(spec.get("min_minutes", 0)))
        domain = str(spec.get("domain") or "general")
        target_names.add(habit)
        targets[habit] = (t_count, min_mins, domain)

    patches: list[dict[str, Any]] = []
    aligned_count = 0
    needs_patch_count = 0
    deficit_sum = 0.0

    for habit in sorted(targets):
        t_count, min_mins, domain = targets[habit]
        a_count = actual_counts.get(habit, 0)
        a_mins = actual_mins.get(habit, 0)
        delta_count = max(0, t_count - a_count)
        delta_minutes = max(0, min_mins - a_mins)
        if delta_count == 0 and delta_minutes == 0:
            aligned_count += 1
            action, status = "aligned", "ok"
        elif a_count == 0:
            needs_patch_count += 1
            action, status = "adjust_target_down", "needs_patch"
        else:
            needs_patch_count += 1
            action, status = "add_micro_session", "needs_patch"
        deficit_sum += min(1.0, delta_count / float(t_count))
        patches.append(
            {
                "habit": habit,
                "domain": domain,
                "action": action,
                "status": status,
                "target_count": t_count,
                "actual_count": a_count,
                "delta_count": delta_count,
                "delta_minutes": delta_minutes,
            }
        )

    unplanned_logged = sum(1 for k in actual_counts if k not in target_names)
    total_habits = len(targets)
    alignment_rate = 1.0 if total_habits == 0 else _round4(aligned_count / float(total_habits))
    drift_score = 0.0 if total_habits == 0 else _round4(deficit_sum / float(total_habits))

    return {
        "shame_free": True,
        "plan_summary": {
            "total_habits": total_habits,
            "aligned": aligned_count,
            "needs_patch": needs_patch_count,
            "unplanned_logged": unplanned_logged,
            "alignment_rate": alignment_rate,
            "drift_score": drift_score,
        },
        "patches": patches,
    }


def _higuchi_dimension(values: list[float], k_max: int) -> float:
    n = len(values)
    max_k = max(1, min(k_max, n // 2))
    if n < 4 or max_k < 2:
        return 1.0
    xs: list[float] = []
    ys: list[float] = []
    for k in range(1, max_k + 1):
        lm_sum = 0.0
        lm_count = 0
        for m in range(k):
            max_i = (n - 1 - m) // k
            if max_i == 0:
                continue
            diff_sum = 0.0
            for i in range(1, max_i + 1):
                diff_sum += abs(values[m + i * k] - values[m + (i - 1) * k])
            norm = (n - 1) / float(max_i * k)
            lm_sum += (diff_sum * norm) / float(k)
            lm_count += 1
        lk = lm_sum / float(lm_count) if lm_count > 0 else 0.0
        if lk > 1e-12:
            xs.append(math.log(1.0 / float(k)))
            ys.append(math.log(lk))
    if len(xs) < 2:
        return 1.0
    mean_x = sum(xs) / float(len(xs))
    mean_y = sum(ys) / float(len(ys))
    num = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
    den = sum((x - mean_x) * (x - mean_x) for x in xs)
    if abs(den) < 1e-12:
        return 1.0
    return max(1.0, min(2.0, num / den))


def _normalized_shannon_entropy(values: list[float]) -> float:
    if len(values) < 2:
        return 0.0
    min_v = min(values)
    max_v = max(values)
    span = max_v - min_v
    if span <= 1e-12:
        return 0.0
    bins = [0, 0, 0, 0]
    for v in values:
        idx = min(3, math.floor(((v - min_v) / span) * 4.0))
        bins[idx] += 1
    n = float(len(values))
    h = 0.0
    for c in bins:
        if c > 0:
            p = c / n
            h -= p * math.log(p)
    return max(0.0, min(1.0, h / math.log(4.0)))


def score_higuchi_fractal(
    series_by_domain: Mapping[str, Sequence[float]],
    *,
    k_max: int = 4,
) -> dict[str, Any]:
    """Compute Higuchi fractal dimension and normalized Shannon entropy per domain."""
    k_clamped = max(2, min(16, int(k_max)))
    domains: list[dict[str, Any]] = []
    dim_sum = 0.0
    ent_sum = 0.0

    for domain in sorted(series_by_domain):
        raw_seq = series_by_domain[domain]
        vals = [float(v) for v in raw_seq if math.isfinite(float(v))]
        if len(vals) < 4:
            dim, ent, stability = 1.0, 0.0, "insufficient_data"
        else:
            dim = _round4(_higuchi_dimension(vals, k_clamped))
            ent = _round4(_normalized_shannon_entropy(vals))
            if dim <= 1.35:
                stability = "stable"
            elif dim <= 1.65:
                stability = "moderate_drift"
            else:
                stability = "chaotic"
        dim_sum += dim
        ent_sum += ent
        domains.append(
            {
                "domain": domain,
                "samples": len(vals),
                "fractal_dimension": dim,
                "shannon_entropy": ent,
                "stability": stability,
            }
        )

    count = len(domains)
    mean_dim = 1.0 if count == 0 else _round4(dim_sum / float(count))
    mean_ent = 0.0 if count == 0 else _round4(ent_sum / float(count))
    return {
        "domain_count": count,
        "mean_fractal_dimension": mean_dim,
        "mean_entropy": mean_ent,
        "domains": domains,
    }


def audit_imago_alignment(
    declared_values: Sequence[Mapping[str, Any]],
    actual_time: Sequence[Mapping[str, Any]],
    *,
    stake_usd: float = 50.0,
    loss_aversion_lambda: float = 2.25,
) -> dict[str, Any]:
    """Diff declared top values against actual time allocation with loss-aversion stake math."""
    target_raw: dict[str, float] = {}
    for item in declared_values:
        dom = str(item.get("domain") or "").strip()
        if not dom:
            continue
        share = max(0.0, float(item.get("target_share", 0.0)))
        target_raw[dom] = target_raw.get(dom, 0.0) + share

    actual_raw: dict[str, float] = {}
    for item in actual_time:
        dom = str(item.get("domain") or "").strip()
        if not dom:
            continue
        hours = max(0.0, float(item.get("hours", 0.0)))
        actual_raw[dom] = actual_raw.get(dom, 0.0) + hours

    all_domains = sorted(set(target_raw) | set(actual_raw))
    t_total = sum(target_raw.values())
    a_total = sum(actual_raw.values())

    l1_sum = 0.0
    domain_diffs: list[dict[str, Any]] = []
    for dom in all_domains:
        t_share = target_raw.get(dom, 0.0) / t_total if t_total > 0.0 else 0.0
        a_share = actual_raw.get(dom, 0.0) / a_total if a_total > 0.0 else 0.0
        delta = a_share - t_share
        l1_sum += abs(delta)
        domain_diffs.append(
            {
                "domain": dom,
                "target_share": _round4(t_share),
                "actual_share": _round4(a_share),
                "delta_share": _round4_signed(delta),
            }
        )

    imago_drift = 0.0 if not all_domains else _round4(max(0.0, min(1.0, l1_sum / 2.0)))
    imago_alignment = _round4(1.0 - imago_drift)
    safe_stake = max(0.0, float(stake_usd))
    safe_lambda = max(1.0, float(loss_aversion_lambda))
    effective_psychological_stake = _round4(safe_stake * safe_lambda)
    at_risk_stake_usd = _round4(safe_stake * imago_drift)
    if imago_drift <= 0.15:
        recommended_action = "aligned"
    elif imago_drift <= 0.35:
        recommended_action = "rebalance_soft"
    else:
        recommended_action = "stake_triggered"

    return {
        "imago_alignment": imago_alignment,
        "imago_drift": imago_drift,
        "stake_usd": _round4(safe_stake),
        "loss_aversion_lambda": _round4(safe_lambda),
        "effective_psychological_stake": effective_psychological_stake,
        "at_risk_stake_usd": at_risk_stake_usd,
        "recommended_action": recommended_action,
        "domain_diffs": domain_diffs,
    }
