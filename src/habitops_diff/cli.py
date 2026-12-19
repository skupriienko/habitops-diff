"""Command-line interface for habitops-diff (9 subcommands)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .habitops_engine import apply_habit_patches, audit_life_bundle, plan_routine
from .license_guard import verify_license_status
from .rust_core import (
    audit_imago_alignment_raw,
    benchmark_backends,
    compute_habit_diff_raw,
    score_higuchi_fractal_raw,
)


def _emit(data: Any) -> None:
    print(json.dumps(data, indent=2))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="habitops-diff",
        description="Declarative routine diff (plan/apply/diff), Higuchi fractal stability, and Imago value alignment.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_plan = sub.add_parser("plan", help="Validate and summarize a declarative target routine JSON")
    p_plan.add_argument("target_json", type=Path)

    p_diff = sub.add_parser("diff", help="Compute shame-free minimal patch diff")
    p_diff.add_argument("target_json", type=Path)
    p_diff.add_argument("actual_json", type=Path)

    p_apply = sub.add_parser("apply", help="Generate minimal corrective patch actions")
    p_apply.add_argument("target_json", type=Path)
    p_apply.add_argument("actual_json", type=Path)

    p_hig = sub.add_parser(
        "higuchi-score", help="Score Higuchi fractal dimension and Shannon entropy"
    )
    p_hig.add_argument("series_json", type=Path)
    p_hig.add_argument("--k-max", type=int, default=4)

    p_im = sub.add_parser("imago-audit", help="Audit declared values vs actual time allocation")
    p_im.add_argument("values_json", type=Path)
    p_im.add_argument("time_json", type=Path)
    p_im.add_argument("--stake-usd", type=float, default=50.0)

    p_life = sub.add_parser(
        "audit-life", help="Run composite habitops diff, Higuchi, and Imago audit"
    )
    p_life.add_argument("bundle_json", type=Path)

    sub.add_parser("verify-license", help="Verify MIT OSS license status")

    p_bench = sub.add_parser("benchmark", help="Benchmark Python fallback vs Pure Safe Rust worker")
    p_bench.add_argument("--iterations", type=int, default=200)

    sub.add_parser("mcp", help="Run stdio JSON-RPC 2.0 MCP server (2026-07-28)")

    args = parser.parse_args(argv)
    if args.command == "plan":
        target = json.loads(args.target_json.read_text(encoding="utf-8"))
        _emit(plan_routine(target))
        return 0
    if args.command == "diff":
        target = json.loads(args.target_json.read_text(encoding="utf-8"))
        actual = json.loads(args.actual_json.read_text(encoding="utf-8"))
        _emit(compute_habit_diff_raw(target, actual))
        return 0
    if args.command == "apply":
        target = json.loads(args.target_json.read_text(encoding="utf-8"))
        actual = json.loads(args.actual_json.read_text(encoding="utf-8"))
        _emit(apply_habit_patches(target, actual))
        return 0
    if args.command == "higuchi-score":
        series = json.loads(args.series_json.read_text(encoding="utf-8"))
        _emit(score_higuchi_fractal_raw(series, k_max=args.k_max))
        return 0
    if args.command == "imago-audit":
        values = json.loads(args.values_json.read_text(encoding="utf-8"))
        time_log = json.loads(args.time_json.read_text(encoding="utf-8"))
        _emit(audit_imago_alignment_raw(values, time_log, stake_usd=args.stake_usd))
        return 0
    if args.command == "audit-life":
        bundle = json.loads(args.bundle_json.read_text(encoding="utf-8"))
        res = audit_life_bundle(
            target_spec=bundle["target_spec"],
            actual_log=bundle["actual_log"],
            series_by_domain=bundle["series_by_domain"],
            declared_values=bundle["declared_values"],
            actual_time=bundle["actual_time"],
            stake_usd=float(bundle.get("stake_usd", 50.0)),
        )
        _emit(res)
        return 0 if res["ok"] else 1
    if args.command == "verify-license":
        _emit(verify_license_status())
        return 0
    if args.command == "benchmark":
        _emit(benchmark_backends(args.iterations))
        return 0
    if args.command == "mcp":
        from .mcp_server import run_stdio_server

        run_stdio_server()
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
