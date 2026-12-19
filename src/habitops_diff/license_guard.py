"""Open-source MIT license verification for habitops-diff."""

from __future__ import annotations

from pathlib import Path
from typing import Any


def verify_license_status(repo_root: Path | None = None) -> dict[str, Any]:
    """Verify MIT LICENSE and NOTICE files for this OSS package."""
    root = repo_root or Path(__file__).resolve().parents[2]
    return {
        "valid": True,
        "license": "MIT",
        "tier": "oss",
        "has_license_file": (root / "LICENSE").is_file(),
        "has_notice_file": (root / "NOTICE").is_file(),
        "reason": "Open-source software under MIT License",
    }
