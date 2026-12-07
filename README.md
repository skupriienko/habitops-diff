# habitops-diff

[![CI](https://github.com/skupriienko/habitops-diff/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/habitops-diff/actions/workflows/ci.yml) ![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg) ![Safe Rust](https://img.shields.io/badge/rust-%23!%5Bforbid(unsafe__code)%5D-orange.svg) ![Zero Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-brightgreen.svg) ![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-purple.svg) ![License: MIT](https://img.shields.io/badge/license-MIT-green.svg) [![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-teal.svg)](https://skupriienko.github.io/#ai-lab)

Zero-dependency declarative routine diff (plan/apply/diff), Higuchi fractal stability & thermodynamic entropy scorer, and Imago value-vs-time alignment auditor.

## Why It Exists

Habit trackers count streaks without measuring structural stability or alignment with stated values. `habitops-diff` treats personal and team routines as declarative infrastructure—diffing desired vs. actual schedules.

## First-Principles Architecture

- **Declarative Routine Engine (`habitops_engine.py`, `rust_core`)**: Computes minimal `HabitPatch` plans (`plan_routine`, `compute_habit_diff_raw`) and applies state transitions (`apply_habit_patches`).
- **Higuchi Fractal Stability Scorer**: Measures routine regularity and thermodynamic entropy (`score_higuchi_fractal_raw`) across domains (`HiguchiDomainScore`).
- **Imago Value-vs-Time Auditor**: Audits whether actual time allocation matches declared principles (`audit_imago_alignment_raw`, `audit_life_bundle`).
- **Pure Safe Rust Core (`habitops_diff_core`)**: High-speed Rust worker with exact pure-Python fallback parity.

## Installation

```bash
pip install "git+https://github.com/skupriienko/habitops-diff.git"

# Optional: build the Pure Safe Rust acceleration worker
cargo build --release --manifest-path rust/Cargo.toml
```

## CLI Quickstart

Available subcommands: `apply`, `audit-life`, `benchmark`, `diff`, `higuchi-score`, `imago-audit`, `mcp`, `plan`, `verify-license`

```bash
habitops-diff --help
habitops-diff plan --help
```

## Python API Quickstart

```python
from habitops_diff import score_higuchi_fractal_raw

score = score_higuchi_fractal_raw({"series": [1.0, 1.0, 0.0, 1.0, 1.0, 1.0, 0.0]})
print(score)
```

## MCP Server Configuration

Expose this toolkit over stdio JSON-RPC 2.0 (`MCP 2026-07-28`) via `habitops-diff-mcp`.

Available MCP tools: `habitops_plan`, `habitops_apply`, `habitops_diff`, `habitops_higuchi_score`, `habitops_imago_audit`, `habitops_audit_life`, `habitops_benchmark`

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

## License

Licensed under the **MIT** License. See [LICENSE](LICENSE) for full details.
