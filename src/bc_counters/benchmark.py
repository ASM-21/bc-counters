"""Benchmark arithmetic: top-K overlap with wiki-recommended units (spec section 8).

benchmarks/known_stages.yml lists stages with the unit forms a wiki revision
recommends. For each stage, overlap is the share of recommended units that
appear among the tool's top K ranked forms. Units are compared by unit_id
only when the wiki entry gives no form, and by (unit_id, form) when it does.
This is a plain count, not a judgment of quality: the wiki's choice is also
an opinion. The tool reports it per stage and overall, and docs/ACCURACY.md
states whether a human has filled the benchmark.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class Overlap:
    matched: int
    recommended: int

    @property
    def share(self) -> float:
        return self.matched / self.recommended if self.recommended else 0.0


def overlap(ranked: Sequence[tuple[int, int]], recommended: Iterable[tuple[int, int | None]],
            top_k: int) -> Overlap:
    """How many recommended forms appear among the first top_k ranked (unit_id, form) pairs.

    A recommended form of None matches any form of that unit. Repeats count once.
    """
    if top_k < 1:
        raise ValueError("top_k must be at least 1")
    top = list(dict.fromkeys(ranked))[:top_k]
    top_units = {u for u, _ in top}
    wanted = list(dict.fromkeys(recommended))
    matched = sum(1 for u, f in wanted if (u in top_units if f is None else (u, f) in top))
    return Overlap(matched=matched, recommended=len(wanted))


def overall(results: Iterable[Overlap]) -> Overlap:
    """Pooled overlap over stages: total matched over total recommended."""
    items = list(results)
    return Overlap(sum(r.matched for r in items), sum(r.recommended for r in items))
