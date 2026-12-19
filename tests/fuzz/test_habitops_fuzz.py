"""Fuzz tests for habitops-diff."""

from __future__ import annotations

import io

from habitops_diff import (
    audit_imago_alignment_raw,
    compute_habit_diff_raw,
    score_higuchi_fractal_raw,
)
from habitops_diff.mcp_server import MAX_STDIN_LINE_BYTES, run_stdio_server


def test_fuzz_empty_inputs() -> None:
    assert compute_habit_diff_raw([], [])["plan_summary"]["total_habits"] == 0
    assert score_higuchi_fractal_raw({})["domain_count"] == 0
    assert (
        score_higuchi_fractal_raw({"x": [1.0, 2.0]})["domains"][0]["stability"]
        == "insufficient_data"
    )
    assert audit_imago_alignment_raw([], [])["imago_alignment"] == 1.0


def test_fuzz_mcp_4mib_guard() -> None:
    oversized = "y" * (MAX_STDIN_LINE_BYTES + 10) + "\n"
    stdin = io.StringIO(oversized + "{broken\n")
    stdout = io.StringIO()
    run_stdio_server(stdin, stdout)
    lines = stdout.getvalue().strip().splitlines()
    assert len(lines) == 2
    assert "4 MiB" in lines[0]
    assert "-32700" in lines[1]
