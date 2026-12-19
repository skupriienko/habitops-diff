"""habitops-diff: Declarative routine diff, Higuchi fractal stability, and Imago value alignment."""

from __future__ import annotations

from .habitops_engine import apply_habit_patches, audit_life_bundle, plan_routine
from .license_guard import verify_license_status
from .models import HabitPatch, HiguchiDomainScore, ImagoAlignmentReport
from .rust_core import (
    audit_imago_alignment_raw,
    benchmark_backends,
    compute_habit_diff_raw,
    ping_raw,
    score_higuchi_fractal_raw,
    using_rust_backend,
)

__all__ = [
    "HabitPatch",
    "HiguchiDomainScore",
    "ImagoAlignmentReport",
    "apply_habit_patches",
    "audit_imago_alignment_raw",
    "audit_life_bundle",
    "benchmark_backends",
    "compute_habit_diff_raw",
    "ping_raw",
    "plan_routine",
    "score_higuchi_fractal_raw",
    "using_rust_backend",
    "verify_license_status",
]

__version__ = "1.0.2"
