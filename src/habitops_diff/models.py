"""Typed data models for habitops-diff."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class HabitPatch:
    """Minimal shame-free corrective patch for a single routine habit."""

    habit: str
    domain: str
    action: str
    status: str
    target_count: int
    actual_count: int
    delta_count: int
    delta_minutes: int


@dataclass(frozen=True)
class HiguchiDomainScore:
    """Higuchi fractal dimension and normalized Shannon entropy for one domain."""

    domain: str
    samples: int
    fractal_dimension: float
    shannon_entropy: float
    stability: str


@dataclass(frozen=True)
class ImagoAlignmentReport:
    """Value-vs-time alignment and loss-aversion commitment stake report."""

    imago_alignment: float
    imago_drift: float
    stake_usd: float
    loss_aversion_lambda: float
    effective_psychological_stake: float
    at_risk_stake_usd: float
    recommended_action: str
    domain_diffs: list[dict[str, float | str]] = field(default_factory=list)
