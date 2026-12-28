# Architecture — `habitops-diff` (`v1.0.1`)

`habitops-diff` treats personal and team routines like **declarative infrastructure**: computing minimal corrective patches (`plan` / `diff` / `apply`), scoring behavioral stability via **Higuchi fractal dimension and normalized Shannon entropy**, and auditing actual time allocation against declared values (**Imago audit**) with loss-aversion stake math. It ships with **zero external Python runtime dependencies**, a **Pure Safe Rust (`#![forbid(unsafe_code)]`)** stdio worker (`habitops-diff-worker`), exact pure-Python fallback parity, a 9-subcommand CLI (`habitops-diff`), and a 7-tool stdio JSON-RPC 2.0 MCP `2026-07-28` server (`habitops-diff-mcp`).

## Declarative Routine & Stability Pipeline

```text
  Desired Routine / Actual Logs / Series [0/1...] / Declared Values
                                 |
                                 v
  +-------------------------------------------------------------------+
  |  src/habitops_diff/habitops_engine.py + models.py                 |
  |  1. plan_routine() / compute_habit_diff_raw() -> HabitPatch plan  |
  |  2. apply_habit_patches() / audit_life_bundle()                   |
  |  3. score_higuchi_fractal_raw() -> FD + normalized Shannon entropy|
  |  4. audit_imago_alignment_raw() -> target_share vs actual hours   |
  +---------------------------------+---------------------------------+
                                    |
                  +-----------------+-----------------+
                  |                                   |
                  v                                   v
  +-------------------------------+  +--------------------------------+
  |  rust/ (habitops-diff-worker) |  |  rust_core/ fallback           |
  |  Pure Safe Rust               |  |  1:1 exact deterministic parity|
  |  #![forbid(unsafe_code)]      |  |  (zero external Python deps)   |
  +-------------------------------+  +--------------------------------+
                                    |
                                    v
  +-------------------------------------------------------------------+
  |  cli.py (9 subcommands) | mcp_server.py (7 tools, MCP 2026-07-28) |
  +-------------------------------------------------------------------+
```

## Module Breakdown (`src/habitops_diff/` & `rust/`)

| Component | Path | Responsibility |
| :--- | :--- | :--- |
| Routine Engine | `src/habitops_diff/habitops_engine.py` | `plan_routine`, `compute_habit_diff_raw`, `apply_habit_patches`, `audit_life_bundle`, `score_higuchi_fractal_raw`, `audit_imago_alignment_raw` |
| Data Models | `src/habitops_diff/models.py` | Typed `HabitPatch` and routine state records |
| Rust Bridge & Worker | `src/habitops_diff/rust_core/`, `rust/` | `#![forbid(unsafe_code)]` stdio worker (`habitops-diff-worker`) with exact pure-Python fallback parity |
| CLI | `cli.py` | 9 subcommands: `apply`, `audit-life`, `benchmark`, `diff`, `higuchi-score`, `imago-audit`, `mcp`, `plan`, `verify-license` |
| MCP Server | `mcp_server.py` | 7 stdio JSON-RPC 2.0 MCP tools (`habitops-diff-mcp`, `protocolVersion: 2026-07-28`) |

## Exposed MCP Tools (`habitops-diff-mcp`)

1. `habitops_plan` — Generates minimal `HabitPatch` plans toward desired routine state.
2. `habitops_apply` — Applies `HabitPatch` transitions cleanly.
3. `habitops_diff` — Computes declarative routine diff between current and target states.
4. `habitops_higuchi_score` — Evaluates Higuchi fractal dimension and normalized Shannon entropy.
5. `habitops_imago_audit` — Compares declared `target_share` against actual logged `hours`.
6. `habitops_audit_life` — Runs combined routine, stability, and value-alignment audit.
7. `habitops_benchmark` — Benchmarks Rust worker vs. pure-Python fallback performance.

## Higuchi Fractal Stability Thresholds

| Fractal Dimension (`FD`) | Classification | Interpretation |
| :--- | :--- | :--- |
| `<= 1.35` | `stable` | Consistent, low-oscillation routine cadence |
| `1.35 < FD <= 1.65` | `moderate_drift` | Emerging irregularity; review triggers |
| `> 1.65` | `chaotic` | High week-to-week oscillation; apply minimal `HabitPatch` |
| `< 4` samples | `insufficient_data` | Too short for meaningful fractal estimation |

## Failure Modes & Effects Analysis (AIAG-VDA FMEA)

| ID | Failure Mode | Effect | S | O | D | AP | Mitigation |
| :--- | :--- | :--- | :-: | :-: | :-: | :-: | :--- |
| HD-01 | Time series has `< 4` samples | Invalid Higuchi fractal dimension | 6 | 5 | 2 | Med | Returns `insufficient_data` explicitly |
| HD-02 | `target_share` values do not sum to `1.0` | Skewed Imago drift percentage | 7 | 4 | 2 | Med | Validate/normalize shares inside `audit_imago_alignment_raw` |
| HD-03 | Rust worker binary missing at runtime | Native path unavailable | 5 | 4 | 2 | Low | Transparent 1:1 fallback via `rust_core/` |
| HD-04 | Expected mobile UI / push notifications | Missing reminders | 4 | 3 | 2 | Low | Document headless CLI/MCP scope in README |
| HD-05 | Zero total logged hours in Imago audit | Division by zero | 7 | 3 | 2 | Med | Guard zero-total hours explicitly |
| HD-06 | Rust vs Python floating-point drift | Divergent fractal scores | 7 | 2 | 2 | Low | Parity check via `habitops-diff benchmark` |

## Operational Runbook

```bash
# Install and optionally build Pure Safe Rust worker
pip install "git+https://github.com/skupriienko/habitops-diff.git"
cargo build --release --manifest-path rust/Cargo.toml

# Inspect CLI subcommands and run local benchmark
habitops-diff --help
habitops-diff verify-license
habitops-diff benchmark --iterations 50
```

## Explicit Architectural Non-Goals

- **Not a Mobile Habit-Streak App:** No GUI, push notifications, or cloud sync; headless library, CLI, and MCP server over JSON inputs.
- **Not a Stopwatch Time Tracker:** Does not run start/stop timers; pair with **`Timewarrior`** or **`ActivityWatch`** to capture raw hours before calling `imago-audit`.

## Packaging & Security Posture

- Python `3.10+`, **zero external runtime dependencies**, MIT licensed (`LICENSE`).
- Pure Safe Rust worker (`#![forbid(unsafe_code)]`) over stdio.
- Zero outbound network calls.

## Related Documentation

- [README](../README.md)
- [Specification](spec.md)
- [Competitive Research](COMPETITIVE_RESEARCH.md)
- [Quickstart Example](../examples/quickstart.py)
- [License](../LICENSE)

## Compatibility Notes

- Supports Linux and macOS cleanly in local terminals, CI pipelines, and stdio MCP hosts.
- Short series (`< 4` points per domain) degrade safely to `insufficient_data` rather than crashing.
- Exposes 9 CLI subcommands and 7 MCP tools (`protocolVersion: 2026-07-28`).
