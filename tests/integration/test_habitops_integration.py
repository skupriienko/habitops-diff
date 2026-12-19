"""Integration tests for habitops-diff CLI, MCP server, and 0-Cyrillic purity."""

from __future__ import annotations

import io
import json
import re
from pathlib import Path

from habitops_diff.cli import main as cli_main
from habitops_diff.mcp_server import PROTOCOL_VERSION, TOOLS, run_stdio_server


def test_cli_and_mcp_roundtrip(tmp_path: Path) -> None:
    target = [{"habit": "deep_work", "target_count": 1, "min_minutes": 60, "domain": "craft"}]
    actual = [{"habit": "deep_work", "count": 1, "minutes": 60}]
    series = {"craft": [1.0, 2.0, 3.0, 4.0, 5.0]}
    values = [{"domain": "craft", "target_share": 1.0}]
    time_log = [{"domain": "craft", "hours": 10.0}]

    t_f = tmp_path / "target.json"
    a_f = tmp_path / "actual.json"
    s_f = tmp_path / "series.json"
    v_f = tmp_path / "values.json"
    tm_f = tmp_path / "time.json"
    b_f = tmp_path / "bundle.json"

    t_f.write_text(json.dumps(target), encoding="utf-8")
    a_f.write_text(json.dumps(actual), encoding="utf-8")
    s_f.write_text(json.dumps(series), encoding="utf-8")
    v_f.write_text(json.dumps(values), encoding="utf-8")
    tm_f.write_text(json.dumps(time_log), encoding="utf-8")
    b_f.write_text(
        json.dumps(
            {
                "target_spec": target,
                "actual_log": actual,
                "series_by_domain": series,
                "declared_values": values,
                "actual_time": time_log,
            }
        ),
        encoding="utf-8",
    )

    assert cli_main(["plan", str(t_f)]) == 0
    assert cli_main(["diff", str(t_f), str(a_f)]) == 0
    assert cli_main(["apply", str(t_f), str(a_f)]) == 0
    assert cli_main(["higuchi-score", str(s_f)]) == 0
    assert cli_main(["imago-audit", str(v_f), str(tm_f)]) == 0
    assert cli_main(["audit-life", str(b_f)]) == 0
    assert cli_main(["verify-license"]) == 0
    assert cli_main(["benchmark", "--iterations", "10"]) == 0

    reqs = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "habitops_verify_license", "arguments": {}},
        },
    ]
    stdin = io.StringIO("\n".join(json.dumps(r) for r in reqs) + "\n")
    stdout = io.StringIO()
    run_stdio_server(stdin, stdout)
    resps = [json.loads(line) for line in stdout.getvalue().strip().splitlines()]
    assert len(resps) == 3
    assert resps[0]["result"]["protocolVersion"] == PROTOCOL_VERSION
    assert len(resps[1]["result"]["tools"]) == len(TOOLS) == 8
    assert resps[2]["result"]["isError"] is False


def test_zero_cyrillic_and_no_forbidden_substring_in_repo() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    cyrillic = re.compile(r"[\u0400-\u04FF]")
    for p in repo_root.rglob("*"):
        if not p.is_file() or ".git" in p.parts or "target" in p.parts or "__pycache__" in p.parts:
            continue
        if p.suffix in {".py", ".rs", ".md", ".toml"}:
            text = p.read_text(encoding="utf-8")
            assert not cyrillic.search(text), f"Cyrillic found in {p}"
            if p.suffix == ".py":
                assert ("shell" + "=") not in text, f"Forbidden substring found in {p}"
