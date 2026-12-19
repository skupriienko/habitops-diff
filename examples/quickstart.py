"""Runnable quickstart example for habitops-diff."""

from __future__ import annotations

import json

from habitops_diff import (
    audit_imago_alignment_raw,
    plan_routine,
    score_higuchi_fractal_raw,
)


def main() -> None:
    target = [
        {"id": "deep_work", "target_minutes": 90, "category": "craft", "priority": 1},
        {"id": "walk", "target_minutes": 30, "category": "health", "priority": 2},
    ]
    plan = plan_routine(target)
    higuchi = score_higuchi_fractal_raw({"deep_work": [1.0, 1.0, 0.0, 1.0, 1.0, 1.0, 0.0, 1.0]})
    imago = audit_imago_alignment_raw(
        [{"domain": "craft", "target_share": 0.6}, {"domain": "health", "target_share": 0.4}],
        [{"domain": "craft", "hours": 90.0}, {"domain": "health", "hours": 30.0}],
    )

    print(
        json.dumps(
            {
                "plan": plan,
                "higuchi": higuchi,
                "imago": imago,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
