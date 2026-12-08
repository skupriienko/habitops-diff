# habitops-diff Technical Specification

## Overview
`habitops-diff` (v1.0.1) models personal and team routines as declarative infrastructure with `plan`/`diff`/`apply` semantics, Higuchi fractal stability & Shannon entropy scoring, and Imago value-vs-time alignment auditing.

## Architecture
- `src/habitops_diff/habitops_engine.py` & `models.py`: Declarative routine engine (`plan_routine`, `apply_habit_patches`, `audit_life_bundle`, `HabitPatch`, `HiguchiDomainScore`, `ImagoAlignmentReport`).
- `src/habitops_diff/rust_core/`: Subprocess stdio JSON worker bridge (`worker.py`) with exact pure-Python fallback (`fallback.py`).
- `rust/src/`: Pure Safe Rust (`#![forbid(unsafe_code)]`) crate `habitops_diff_core` (`lib.rs`, `main.rs`, binary `habitops-diff-worker`).
- `src/habitops_diff/cli.py`: 9 subcommands (`plan`, `diff`, `apply`, `higuchi-score`, `imago-audit`, `audit-life`, `verify-license`, `benchmark`, `mcp`).
- `src/habitops_diff/mcp_server.py`: Stdio JSON-RPC 2.0 MCP server (`protocolVersion: 2026-07-28`).

## Core Mechanics
1. **Declarative Diff & Apply**: Compares target routine specs against actual logs to emit minimal `HabitPatch` corrective actions without streak-shaming.
2. **Higuchi Fractal Dimension & Entropy**: Computes Higuchi fractal dimension (`<= 1.35` stable, `<= 1.65` moderate drift, `> 1.65` chaotic) and normalized Shannon entropy per domain.
3. **Imago Value-vs-Time Audit**: Diffs declared `target_share` per domain against actual `hours` logged, applying loss-aversion stake math (`lambda = 2.25`).
