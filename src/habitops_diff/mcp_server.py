"""Zero-dependency Stdio JSON-RPC 2.0 MCP Server (protocolVersion 2026-07-28) for habitops-diff."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from .habitops_engine import apply_habit_patches, audit_life_bundle, plan_routine
from .license_guard import verify_license_status
from .rust_core import (
    audit_imago_alignment_raw,
    benchmark_backends,
    compute_habit_diff_raw,
    score_higuchi_fractal_raw,
)

SERVER_NAME = "habitops-diff-mcp"
SERVER_VERSION = "1.0.0"
PROTOCOL_VERSION = "2026-07-28"
MAX_STDIN_LINE_BYTES = 4_194_304

TOOLS: list[dict[str, Any]] = [
    {
        "name": "habitops_plan",
        "description": "Validate and summarize a declarative target routine specification.",
        "inputSchema": {
            "type": "object",
            "required": ["target_spec"],
            "properties": {"target_spec": {"type": "array"}},
        },
    },
    {
        "name": "habitops_diff",
        "description": "Compute streak-shame-free minimal patch sets between target routine and actual log.",
        "inputSchema": {
            "type": "object",
            "required": ["target_spec", "actual_log"],
            "properties": {"target_spec": {"type": "array"}, "actual_log": {"type": "array"}},
        },
    },
    {
        "name": "habitops_apply",
        "description": "Generate minimal corrective patch actions from habit diff.",
        "inputSchema": {
            "type": "object",
            "required": ["target_spec", "actual_log"],
            "properties": {"target_spec": {"type": "array"}, "actual_log": {"type": "array"}},
        },
    },
    {
        "name": "habitops_higuchi_score",
        "description": "Compute Higuchi fractal dimension and Shannon entropy across life/work domains.",
        "inputSchema": {
            "type": "object",
            "required": ["series_by_domain"],
            "properties": {"series_by_domain": {"type": "object"}, "k_max": {"type": "integer"}},
        },
    },
    {
        "name": "habitops_imago_audit",
        "description": "Diff declared top values against actual time allocation with loss-aversion stake math.",
        "inputSchema": {
            "type": "object",
            "required": ["declared_values", "actual_time"],
            "properties": {
                "declared_values": {"type": "array"},
                "actual_time": {"type": "array"},
                "stake_usd": {"type": "number"},
                "loss_aversion_lambda": {"type": "number"},
            },
        },
    },
    {
        "name": "habitops_audit_life",
        "description": "Run composite habitops diff, Higuchi fractal, and Imago alignment audit.",
        "inputSchema": {
            "type": "object",
            "required": [
                "target_spec",
                "actual_log",
                "series_by_domain",
                "declared_values",
                "actual_time",
            ],
            "properties": {
                "target_spec": {"type": "array"},
                "actual_log": {"type": "array"},
                "series_by_domain": {"type": "object"},
                "declared_values": {"type": "array"},
                "actual_time": {"type": "array"},
                "stake_usd": {"type": "number"},
            },
        },
    },
    {
        "name": "habitops_verify_license",
        "description": "Verify MIT OSS license status.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "habitops_benchmark",
        "description": "Benchmark Python fallback vs Pure Safe Rust worker.",
        "inputSchema": {"type": "object", "properties": {"iterations": {"type": "integer"}}},
    },
]


def _call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "habitops_plan":
        return plan_routine(args["target_spec"])
    if name == "habitops_diff":
        return compute_habit_diff_raw(args["target_spec"], args["actual_log"])
    if name == "habitops_apply":
        return apply_habit_patches(args["target_spec"], args["actual_log"])
    if name == "habitops_higuchi_score":
        return score_higuchi_fractal_raw(args["series_by_domain"], k_max=int(args.get("k_max", 4)))
    if name == "habitops_imago_audit":
        return audit_imago_alignment_raw(
            args["declared_values"],
            args["actual_time"],
            stake_usd=float(args.get("stake_usd", 50.0)),
            loss_aversion_lambda=float(args.get("loss_aversion_lambda", 2.25)),
        )
    if name == "habitops_audit_life":
        return audit_life_bundle(
            target_spec=args["target_spec"],
            actual_log=args["actual_log"],
            series_by_domain=args["series_by_domain"],
            declared_values=args["declared_values"],
            actual_time=args["actual_time"],
            stake_usd=float(args.get("stake_usd", 50.0)),
        )
    if name == "habitops_verify_license":
        return verify_license_status()
    if name == "habitops_benchmark":
        return benchmark_backends(int(args.get("iterations", 200)))
    raise KeyError(f"Unknown tool {name!r}")


def handle_rpc_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method")
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = req.get("params") or {}
        try:
            payload = _call_tool(str(params.get("name", "")), dict(params.get("arguments") or {}))
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload)}],
                    "isError": False,
                },
            }
        except (KeyError, TypeError, ValueError, OSError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps({"error": str(exc)})}],
                    "isError": True,
                },
            }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def run_stdio_server(stdin: TextIO | None = None, stdout: TextIO | None = None) -> None:
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    for line in in_stream:
        if len(line.encode("utf-8")) > MAX_STDIN_LINE_BYTES:
            resp: dict[str, Any] | None = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32600, "message": "Request line exceeds 4 MiB guard"},
            }
        else:
            raw = line.strip()
            if not raw:
                continue
            try:
                req = json.loads(raw)
                resp = handle_rpc_request(req)
            except json.JSONDecodeError as exc:
                resp = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": str(exc)},
                }
        if resp is not None:
            out_stream.write(json.dumps(resp) + "\n")
            out_stream.flush()


def main() -> None:
    run_stdio_server()


if __name__ == "__main__":
    main()
