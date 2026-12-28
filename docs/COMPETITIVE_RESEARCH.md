# Competitive Research — `habitops-diff` (`v1.0.1`)

## Executive Summary

Most habit trackers count binary streaks while ignoring **structural oscillation** and **value-versus-time drift**. `habitops-diff` reframes routines as **declarative infrastructure** (`plan` / `diff` / `apply`), quantifies routine stability using **Higuchi fractal dimension + normalized Shannon entropy**, and audits actual logged hours against declared `target_share` values (**Imago audit**) using zero external runtime dependencies and a Pure Safe Rust (`#![forbid(unsafe_code)]`) worker. Adjacent open-source tools target different workflows: **`Taskwarrior`** manages CLI todo lists with recurring tasks; **`Timewarrior`** records stopwatch time spans; and **`Habitica`** runs a cloud-hosted gamified RPG.

## Key Research Findings

1. **`Taskwarrior` Excels at CLI GTD Tasks, Not Fractal Stability:** Written in C++ with a Rust-backed `Taskchampion` sync engine in v3 (`https://github.com/GothenburgBitFactory/taskwarrior`), `Taskwarrior` handles recurring tasks (`recur:daily`), powerful filtering, and tagging. Using a task engine for habits treats completion as closing tickets rather than measuring oscillation (`FD`) or value-share drift.
2. **`Timewarrior` Captures Raw Durations Needed for Imago Audits:** `Timewarrior` (`https://github.com/GothenburgBitFactory/timewarrior`) tracks human-readable time blocks (`timew start coding`, `timew stop`) in local plain-text files. It tracks *hours spent* rather than boolean daily completion or declarative `HabitPatch` diffs.
3. **`Habitica` Optimizes Gamification Over Local-First Ownership:** Habitica (`https://github.com/HabitRPG/habitica`) turns habits into an 8-bit RPG with parties, quests, and HP penalties. It is strictly cloud-centric (despite open-source web code), making it incompatible with offline, git-backed, zero-egress CLI/MCP workflows.
4. **Higuchi Fractal Dimension (1988) Detects Chaotic Routine Oscillation:** Unlike fragile binary streaks (which reset abruptly to `0` on a single missed day), Higuchi's fractal dimension distinguishes steady rhythms (`FD <= 1.35`), moderate drift (`<= 1.65`), and chaotic week-to-week oscillation (`> 1.65`) directly from short discrete series (`>= 4` samples).
5. **Declarative `plan`/`diff`/`apply` Eliminates Manual Spreadsheet Audits:** Borrowed from Infrastructure-as-Code, separating desired routine state from current logs produces minimal, reviewable `HabitPatch` plans rather than ad-hoc willpower resets.
6. **Zero-Dependency Stdio MCP Integrates Routine Audits into Agent Loops:** Exposing 7 tools via `habitops-diff-mcp` (`2026-07-28`) enables personal-assistant agents to compute `higuchi-score` and `imago-audit` deterministically with zero cloud APIs or external databases.

## Competitor Profiles

### 1. `Taskwarrior` (`GothenburgBitFactory/taskwarrior`)
- **URL:** `https://github.com/GothenburgBitFactory/taskwarrior`
- **Strengths:** Mature CLI task manager with powerful filtering, tagging, hooks, recurring rules, and v3 encrypted `Taskchampion` sync.
- **Limitations vs `habitops-diff`:** Task-centric rather than routine-diff centric; lacks Higuchi fractal stability, Imago value-vs-time audits, and stdio MCP integration.

### 2. `Timewarrior` (`GothenburgBitFactory/timewarrior`)
- **URL:** `https://github.com/GothenburgBitFactory/timewarrior`
- **Strengths:** Lightweight local plain-text interval tracking (`start`/`stop`), strong reporting extensions, great upstream data source for `hours`.
- **Limitations vs `habitops-diff`:** Records durations only; no declarative `plan`/`diff`/`apply`, Higuchi fractal dimension, or value-share drift math.

### 3. `Habitica` (`HabitRPG/habitica`)
- **URL:** `https://github.com/HabitRPG/habitica`
- **Strengths:** Unmatched extrinsic gamification (RPG avatars, quests, social accountability, mobile apps).
- **Limitations vs `habitops-diff`:** Cloud-centric web/mobile platform; incompatible with headless offline JSON/CLI/MCP workflows and offers no fractal stability or declarative patching.

### 4. `ActivityWatch` (`ActivityWatch/activitywatch`)
- **URL:** `https://github.com/ActivityWatch/activitywatch`
- **Strengths:** Open-source, privacy-first automatic time tracker capturing window/editor activity locally.
- **Limitations vs `habitops-diff`:** Telemetry collector rather than declarative routine patcher, fractal stability scorer, or Imago value auditor.

## Multi-Dimensional Comparison Matrix

| Dimension | `habitops-diff` | `Taskwarrior` | `Timewarrior` | `Habitica` | `ActivityWatch` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Zero External Runtime Deps** | Yes (`stdlib` + Rust) | C++ / Rust v3 | C++ | Node / Cloud | Python/Qt |
| **Declarative `plan`/`diff`/`apply`** | Yes (`HabitPatch`) | No | No | No | No |
| **Higuchi Fractal Stability (`FD`)** | Yes | No | No | Streak only | No |
| **Imago Value-vs-Time Audit** | Yes | No | Duration sums | No | Category totals |
| **Pure Safe Rust Worker (`0 unsafe`)** | Yes | v3 sync engine | No | No | Rust server |
| **Built-In Stdio MCP Server** | Yes (7 tools) | No | No | No | No |
| **Interactive Stopwatch / Auto-Track** | No | No | Yes | No | Yes |
| **Gamified Mobile App & Reminders** | No | No | No | Yes | Desktop UI |
| **Offline / Local-First JSON** | Yes | Yes | Yes | No (Cloud) | Yes |

## When Competitors Are Strictly Superior

- **Choose `Taskwarrior`** when managing a full command-line GTD task backlog with priorities, dependencies, tags, and encrypted v3 sync.
- **Choose `Timewarrior` or `ActivityWatch`** when you need to **capture raw hours** automatically or via stopwatch timers (then feed the resulting category hours into `habitops-diff imago-audit`).
- **Choose `Habitica`** when you want **mobile push notifications, visual RPG gamification, and social party accountability** rather than a headless CLI/MCP analyzer.

## Recommended Local-First Stack

1. **`Timewarrior` / `ActivityWatch`** — Capture real local hours spent per domain without cloud tracking.
2. **`habitops-diff higuchi-score`** — Score binary routine series (`>= 4` samples) for stability vs. chaotic oscillation.
3. **`habitops-diff imago-audit`** — Compare actual logged hours against declared `target_share` values.
4. **`habitops-diff plan` / `diff` / `apply`** — Compute and apply minimal corrective `HabitPatch` adjustments.

## Frequently Asked Questions

- **Does `habitops-diff` provide a mobile UI or push notifications?** No. It is a headless library, CLI, and MCP server operating on JSON inputs.
- **Why does `higuchi-score` require at least 4 samples?** Fewer than 4 points cannot yield a meaningful fractal dimension; shorter series return `insufficient_data` cleanly.
- **Can I combine `habitops-diff` with `Timewarrior`?** Yes. Export domain hour totals from `Timewarrior` into JSON and feed them directly into `audit_imago_alignment_raw()`.

## Primary Sources

- `GothenburgBitFactory/taskwarrior`: https://github.com/GothenburgBitFactory/taskwarrior
- `GothenburgBitFactory/timewarrior`: https://github.com/GothenburgBitFactory/timewarrior
- `HabitRPG/habitica`: https://github.com/HabitRPG/habitica
- `ActivityWatch/activitywatch`: https://github.com/ActivityWatch/activitywatch

## Research Methodology

- Open-source habit, task, and time-tracking tool comparisons were verified via targeted web searches.
- All `habitops-diff` modules (`habitops_engine.py`, `models.py`, `rust_core/`, `rust/`), symbols (`HabitPatch`, `plan_routine`, `compute_habit_diff_raw`, `apply_habit_patches`, `audit_life_bundle`, `score_higuchi_fractal_raw`, `audit_imago_alignment_raw`), and 7 MCP tools reflect the repository's `README.md`.
- Zero unverified benchmark figures or synthetic speedups are claimed in this document.

## Layer-by-Layer Positioning

| Layer | `habitops-diff` Role | Complementary Tool |
| :--- | :--- | :--- |
| Raw Time Capture | Out of scope | `Timewarrior`, `ActivityWatch` |
| Task Backlog / GTD | Out of scope | `Taskwarrior` |
| Gamified Mobile Streaks | Out of scope | `Habitica` |
| Declarative Routine Diff & Fractal Audit | Core strength | `habitops-diff-mcp` |

## Related Documentation

- [README](../README.md)
- [Architecture](ARCHITECTURE.md)
- [Specification](spec.md)
- [Quickstart Example](../examples/quickstart.py)
- [License](../LICENSE)

## Maintenance & Re-Audit Cadence

- Re-check `Taskwarrior`, `Timewarrior`, `Habitica`, and `ActivityWatch` releases annually.
- Confirm `habitops-diff-worker` (`#![forbid(unsafe_code)]`) maintains exact 1:1 parity with Python fallback.
- Verify `habitops-diff benchmark --iterations 50` and `examples/quickstart.py` before tagging any release.

## Glossary of Routine & Fractal Stability Terms

- **Declarative Routine Diff (`plan`/`diff`/`apply`):** Infrastructure-as-Code pattern separating target routine state from observed completion logs to produce minimal `HabitPatch` transitions.
- **Higuchi Fractal Dimension (`FD`):** Non-linear time-series complexity measure quantifying routine regularity (`<= 1.35` stable, `<= 1.65` moderate drift, `> 1.65` chaotic).
- **Normalized Shannon Entropy:** Information-theoretic measure of completion unpredictability across a routine window.
- **Imago Audit (`audit_imago_alignment_raw`):** Quantitative diff comparing declared value `target_share` against actual logged `hours`.
- **Taskchampion:** Rust-backed encrypted synchronization engine introduced in `Taskwarrior` v3.

## Adoption Checklist

1. Capture real domain hours locally using `Timewarrior` or `ActivityWatch`.
2. Verify short series contain at least `4` samples before interpreting `FD` (otherwise `insufficient_data`).
3. Run `habitops-diff imago-audit` monthly to spot drift between declared values and actual time allocation.
4. Keep `habitops-diff-mcp` registered for headless local assistant reviews without cloud sync.

## Summary Comparison by Workflow

| Workflow | Recommended Tool | Key Benefit |
| :--- | :--- | :--- |
| Headless routine diff + fractal stability + value audit | `habitops-diff` | Zero deps, Safe Rust worker, 7 MCP tools |
| CLI GTD task backlog & recurring reminders | `Taskwarrior` | Rich filters, tags, v3 sync |
| Stopwatch or automatic window time tracking | `Timewarrior` / `ActivityWatch` | Accurate raw domain hours |
| Gamified mobile habit streaks & quests | `Habitica` | Social RPG accountability |

## Related Links

- [Taskwarrior](https://github.com/GothenburgBitFactory/taskwarrior) · [Timewarrior](https://github.com/GothenburgBitFactory/timewarrior) · [Habitica](https://github.com/HabitRPG/habitica) · [ActivityWatch](https://github.com/ActivityWatch/activitywatch)
