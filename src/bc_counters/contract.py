"""Fixed contract values: schema versions, labels, and the lineup size.

Every game fact here carries its source and verification status (CLAUDE.md A1
and A3). Tests compare the schema versions with the schemas' defaults.
"""

from __future__ import annotations

from dataclasses import dataclass

# Version of bc-counters' own schemas (tools/gen_schemas.py). 0.x while in beta.
SCHEMA_VERSION = "0.1.0"
# bc-checklist's owned.json: readers accept any 1.x.y (its DATA_MODEL.md).
OWNED_SUPPORTED_MAJOR = 1
# bc-dataset's table schema: this version reads 1.x.y.
DATASET_SUPPORTED_MAJOR = 1

DISCLAIMER = "Suggestions, not guarantees. This does not simulate the battle."
RELEASE_LABEL = "beta"
RESULT_BASIS = "modeled"
RESULT_STATUS = "heuristic"

REGIONS = ("en", "jp", "kr", "tw")
# The fifteen enemy trait flags bc-dataset publishes (enemies.trait_*).
TRAITS = ("red", "floating", "black", "metal", "traitless", "angel", "alien", "zombie",
          "relic", "aku", "witch", "eva", "colossus", "behemoth", "sage")
# Traits whose counters (killers and slayers) bc-calc does not model
# (docs/DECISIONS.md I-7; docs/inputs/bc-calc/docs/LIMITATIONS.md).
UNMODELED_TRAITS = ("witch", "eva", "colossus", "behemoth", "sage")


@dataclass(frozen=True)
class SourcedFact:
    """A game fact with where it comes from and how well it is verified."""

    value: int
    status: str
    independence_unproven: bool
    basis: str
    sources: tuple[str, ...]
    note: str


LINEUP_ROWS = SourcedFact(
    value=2, status="single-source", independence_unproven=False, basis="source",
    sources=("Battle Cats Ultimate, BCU_java_util_common at 8920447e, battle/LineUp.java "
             "line 27: the lineup is declared as Form[2][5]",),
    note="Andrew's decision 4d of 2026-11-02: 2 rows of 5, single-source until the wiki "
         "check (docs/OPEN_QUESTIONS.md OQ-1).",
)
LINEUP_SLOTS_PER_ROW = SourcedFact(
    value=5, status="single-source", independence_unproven=False, basis="source",
    sources=LINEUP_ROWS.sources, note=LINEUP_ROWS.note,
)


def lineup_slots() -> int:
    """Total lineup slots: rows times slots per row (derived from two single-source facts)."""
    return LINEUP_ROWS.value * LINEUP_SLOTS_PER_ROW.value


def version_tuple(version: str) -> tuple[int, ...]:
    """Compare game versions as integer tuples (suite contract, CLAUDE.md section 8)."""
    return tuple(int(part) for part in version.split("."))
