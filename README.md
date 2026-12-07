# habitops-diff

Zero-dependency declarative routine diff (`plan`/`apply`/`diff`), multi-scale Higuchi fractal stability & thermodynamic entropy scorer, and Imago value-vs-time alignment auditor with loss-aversion commitment stake math.

Built with a Pure Safe Rust worker (`habitops-diff-worker`, `#![forbid(unsafe_code)]`, zero external crates), exact pure-Python fallback parity, a 9-command CLI, and an 8-tool MCP server (`protocolVersion 2026-07-28`).

## Features

1. **Declarative Routine Diff (`compute_habit_diff`)**: Compares declarative target routine specs against actual daily logs and outputs streak-shame-free minimal patch sets.
2. **Higuchi Fractal & Entropy Scorer (`score_higuchi_fractal`)**: Computes Higuchi fractal dimension (`[1.0, 2.0]`) and normalized Shannon entropy (`[0.0, 1.0]`) across life/work domains.
3. **Imago Value Alignment Auditor (`audit_imago_alignment`)**: Diffs declared top values against actual time allocation with Kahneman-Tversky loss-aversion commitment stake math.

## CLI Commands (9)

- `habitops-diff plan <target_json>`
- `habitops-diff diff <target_json> <actual_json>`
- `habitops-diff apply <target_json> <actual_json>`
- `habitops-diff higuchi-score <series_json> [--k-max 4]`
- `habitops-diff imago-audit <values_json> <time_json> [--stake-usd 50.0]`
- `habitops-diff audit-life <bundle_json>`
- `habitops-diff verify-license`
- `habitops-diff benchmark [--iterations 200]`
- `habitops-diff mcp`

## MCP Server (8 Tools)

Protocol version `2026-07-28` over stdio JSON-RPC 2.0 with a 4 MiB line guard:
`habitops_plan`, `habitops_diff`, `habitops_apply`, `habitops_higuchi_score`, `habitops_imago_audit`, `habitops_audit_life`, `habitops_verify_license`, `habitops_benchmark`.

## License

MIT License. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
