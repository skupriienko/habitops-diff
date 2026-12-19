"""Rust-first dispatch layer with exact pure-Python fallback parity."""

from __future__ import annotations

import time
from collections.abc import Mapping, Sequence
from typing import Any

from . import fallback
from .worker import call_worker, find_worker_binary


def using_rust_backend() -> bool:
    return find_worker_binary() is not None


def _dispatch(op: str, payload: dict[str, Any], backend: str) -> dict[str, Any] | None:
    if backend == "python":
        return None
    if backend in ("auto", "rust"):
        res = call_worker(op, payload)
        if res is not None:
            return res
        if backend == "rust":
            raise RuntimeError("Rust worker binary 'habitops-diff-worker' is unavailable")
        return None
    raise ValueError(f"Unknown backend {backend!r}")


def ping_raw(*, backend: str = "auto") -> dict[str, Any]:
    res = _dispatch("ping", {}, backend)
    return res if res is not None else fallback.ping()


def compute_habit_diff_raw(
    target_spec: Sequence[Mapping[str, Any]],
    actual_log: Sequence[Mapping[str, Any]],
    *,
    backend: str = "auto",
) -> dict[str, Any]:
    norm_t = [dict(t) for t in target_spec]
    norm_a = [dict(a) for a in actual_log]
    res = _dispatch("compute_habit_diff", {"target_spec": norm_t, "actual_log": norm_a}, backend)
    return res if res is not None else fallback.compute_habit_diff(norm_t, norm_a)


def score_higuchi_fractal_raw(
    series_by_domain: Mapping[str, Sequence[float]],
    *,
    k_max: int = 4,
    backend: str = "auto",
) -> dict[str, Any]:
    norm = {str(k): [float(x) for x in v] for k, v in series_by_domain.items()}
    res = _dispatch("score_higuchi_fractal", {"series_by_domain": norm, "k_max": k_max}, backend)
    return res if res is not None else fallback.score_higuchi_fractal(norm, k_max=k_max)


def audit_imago_alignment_raw(
    declared_values: Sequence[Mapping[str, Any]],
    actual_time: Sequence[Mapping[str, Any]],
    *,
    stake_usd: float = 50.0,
    loss_aversion_lambda: float = 2.25,
    backend: str = "auto",
) -> dict[str, Any]:
    norm_d = [dict(d) for d in declared_values]
    norm_a = [dict(a) for a in actual_time]
    res = _dispatch(
        "audit_imago_alignment",
        {
            "declared_values": norm_d,
            "actual_time": norm_a,
            "stake_usd": stake_usd,
            "loss_aversion_lambda": loss_aversion_lambda,
        },
        backend,
    )
    return (
        res
        if res is not None
        else fallback.audit_imago_alignment(
            norm_d,
            norm_a,
            stake_usd=stake_usd,
            loss_aversion_lambda=loss_aversion_lambda,
        )
    )


def benchmark_backends(iterations: int = 200) -> dict[str, Any]:
    iters = max(1, min(int(iterations), 5000))
    target = [{"habit": "deep_work", "target_count": 2, "min_minutes": 90, "domain": "craft"}]
    actual = [{"habit": "deep_work", "count": 1, "minutes": 45}]
    series = {"craft": [1.0, 2.0, 1.5, 2.5, 2.0, 3.0]}
    declared = [{"domain": "craft", "target_share": 0.7}, {"domain": "health", "target_share": 0.3}]
    time_log = [{"domain": "craft", "hours": 14.0}, {"domain": "health", "hours": 6.0}]

    t0 = time.perf_counter()
    for _ in range(iters):
        fallback.compute_habit_diff(target, actual)
        fallback.score_higuchi_fractal(series, k_max=3)
        fallback.audit_imago_alignment(declared, time_log)
    py_us = ((time.perf_counter() - t0) / iters) * 1_000_000.0

    rust_avail = using_rust_backend()
    rust_us: float | None = None
    if rust_avail:
        r_iters = min(iters, 100)
        t1 = time.perf_counter()
        for _ in range(r_iters):
            compute_habit_diff_raw(target, actual, backend="rust")
            score_higuchi_fractal_raw(series, k_max=3, backend="rust")
            audit_imago_alignment_raw(declared, time_log, backend="rust")
        rust_us = ((time.perf_counter() - t1) / r_iters) * 1_000_000.0

    speedup = round(py_us / rust_us, 2) if (rust_us is not None and rust_us > 0) else None
    return {
        "ok": True,
        "iterations": iters,
        "rust_available": rust_avail,
        "rust_forbid_unsafe": True,
        "backend_active": "rust" if rust_avail else "python",
        "python_us_per_call": round(py_us, 2),
        "rust_us_per_call": round(rust_us, 2) if rust_us is not None else None,
        "speedup": speedup,
    }
