"""Clock-skew-safe Server-Timing header helpers per ADR-008."""

from __future__ import annotations

import time
from dataclasses import dataclass


@dataclass
class StageTimer:
    """Monotonic timer for measuring backend and upstream provider latency."""

    started_at: float = 0.0
    elapsed_ms: float = 0.0

    def __enter__(self) -> "StageTimer":
        self.started_at = time.perf_counter()
        return self

    def __exit__(self, *_: object) -> None:
        self.elapsed_ms = round((time.perf_counter() - self.started_at) * 1000.0, 2)


def build_server_timing_header(stages: dict[str, float]) -> str:
    """Format RFC 7231 / W3C Server-Timing header from non-negative stage durations."""
    parts: list[str] = []
    for name, dur_ms in stages.items():
        safe_dur = max(0.0, round(float(dur_ms), 2))
        parts.append(f"{name};dur={safe_dur:.2f}")
    return ", ".join(parts)
