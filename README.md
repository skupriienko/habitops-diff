# habitops-diff

[![CI](https://github.com/skupriienko/habitops-diff/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/habitops-diff/actions/workflows/ci.yml)
![Version 1.0.1](https://img.shields.io/badge/version-1.0.1-blue.svg)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)
![Safe Rust](https://img.shields.io/badge/rust-forbid(unsafe__code)-orange.svg)
![Zero Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-brightgreen.svg)
![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-purple.svg)
![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)
[![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-teal.svg)](https://skupriienko.github.io/#ai-lab)

> Measure whether your routines match your stated values: declarative routine diff (`plan`/`apply`/`diff`), Higuchi fractal stability scorer, and Imago value-vs-time auditor with a Pure Safe Rust core.

## The Problem
Habit trackers count streaks while ignoring two real failure modes: routines that oscillate chaotically week to week, and schedules where actual hours drift away from stated priorities. `habitops-diff` treats routines like declarative infrastructure—computing minimal corrective patches (`plan`/`diff`/`apply`), scoring structural stability via Higuchi fractal dimension and Shannon entropy, and auditing time allocation against declared values.

```
Routine State -> [plan / diff / apply] -> [Higuchi Fractal Stability] -> [Imago Value Audit]
```

## Installation

```bash
pip install "git+https://github.com/skupriienko/habitops-diff.git"

# Optional: build the Pure Safe Rust acceleration worker
cargo build --release --manifest-path rust/Cargo.toml
```

## Quickstart

Deterministic `habitops-diff` workflows and examples for **Quickstart** are documented below.

### CLI Quickstart

Available subcommands: `apply`, `audit-life`, `benchmark`, `diff`, `higuchi-score`, `imago-audit`, `mcp`, `plan`, `verify-license`.

```bash
habitops-diff --help
habitops-diff verify-license
habitops-diff benchmark --iterations 50
```

## Python API Quickstart

```python
from habitops_diff import audit_imago_alignment_raw, score_higuchi_fractal_raw

score = score_higuchi_fractal_raw({"deep_work": [1.0, 1.0, 0.0, 1.0, 1.0, 1.0, 0.0, 1.0]})
imago = audit_imago_alignment_raw(
    [{"domain": "craft", "target_share": 0.6}, {"domain": "health", "target_share": 0.4}],
    [{"domain": "craft", "hours": 90.0}, {"domain": "health", "hours": 30.0}],
)
```

See [`examples/quickstart.py`](examples/quickstart.py) for a runnable end-to-end script.

## MCP Server Configuration

Expose this toolkit over stdio JSON-RPC 2.0 (`MCP 2026-07-28`) via `habitops-diff-mcp`.

Available MCP tools: `habitops_plan`, `habitops_apply`, `habitops_diff`, `habitops_higuchi_score`, `habitops_imago_audit`, `habitops_audit_life`, `habitops_benchmark`.

```json
{
  "mcpServers": {
    "habitops-diff": {
      "command": "habitops-diff-mcp",
      "args": []
    }
  }
}
```

## Technical Architecture & Specialist Reference

- **Declarative Routine Engine (`src/habitops_diff/habitops_engine.py`, `models.py`)**: Computes minimal `HabitPatch` plans (`plan_routine`, `compute_habit_diff_raw`) and applies state transitions (`apply_habit_patches`, `audit_life_bundle`).
- **Higuchi Fractal Stability Scorer**: Computes Higuchi fractal dimension (`<= 1.35` stable, `<= 1.65` moderate drift, `> 1.65` chaotic) and normalized Shannon entropy (`score_higuchi_fractal_raw`).
- **Imago Value-vs-Time Auditor**: Diffs declared `target_share` against actual `hours` with loss-aversion stake math (`audit_imago_alignment_raw`).
- **Pure Safe Rust Core (`src/habitops_diff/rust_core/`, `rust/`)**: `#![forbid(unsafe_code)]` stdio worker (`habitops-diff-worker`) with exact pure-Python fallback parity.
- Full specification: [`docs/spec.md`](docs/spec.md).

## Competitive Comparison Matrix

| Capability | `habitops-diff` | Habitica / Streaks | Spreadsheets | Time Trackers (Toggl) |
| :--- | :--- | :--- | :--- | :--- |
| Declarative `plan`/`diff`/`apply` | Built-in | None | Manual | None |
| Higuchi fractal stability | Built-in | Streak-only | Formula hack | None |
| Imago value-vs-time audit | Built-in | None | Manual pivot | Category totals |
| Pure Safe Rust + MCP stdio | Yes (`#![forbid(unsafe_code)]`) | Mobile/Cloud | Local file | Cloud SaaS |

See [`docs/COMPETITIVE_RESEARCH.md`](docs/COMPETITIVE_RESEARCH.md) and [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for details.

## When NOT to Use

- Do not use `habitops-diff` if you want a mobile habit-streak UI, push notifications, or cloud sync—it is a headless library, CLI, and MCP server over JSON inputs.
- Higuchi fractal dimension requires at least 4 samples per domain; shorter series return `insufficient_data`.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/

## License

Licensed under the **MIT** License. See [`LICENSE`](LICENSE) for full details.
