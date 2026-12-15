"""Summon-only units (config/summon_units.yml; docs/DECISIONS.md D-40).

A unit another cat summons in battle is not deployed from the lineup. The list is
derived by tools/summon_units.py from BCU's rule (stat index 110, DataUnit.java
line 200 at 8920447e) applied to BCData's unit files, checked against
battlecatsinfo's cat.tsv. bc-dataset does not publish it.
"""

from __future__ import annotations

from importlib import resources
from pathlib import Path
from typing import Any

import yaml

from bc_counters.errors import DatasetError, explain

REPO_FILE = Path(__file__).resolve().parents[2] / "config" / "summon_units.yml"


def load() -> dict[str, Any]:
    if REPO_FILE.is_file():
        text = REPO_FILE.read_text(encoding="utf-8")
    else:
        text = resources.files("bc_counters").joinpath("summon_units.yml").read_text("utf-8")
    return yaml.safe_load(text)


def for_data(region: str, game_version: str, form_costs: dict[tuple[int, int], int]
             ) -> tuple[dict[int, list[list[int]]], dict[str, Any] | None]:
    """Summon-only unit -> its summoners, for this region and version; fails closed.

    Gate: every form with a stored cost of 0 must belong to a listed unit, and every
    listed unit present in the data must have cost 0 (on every region at bc-dataset
    5b30c99, b584f08 and f48d1eb the two sets are equal). A mismatch, or cost-0 forms
    with no list for this version, stops the build so a person rechecks the list.
    """
    doc = load()
    entry = doc["regions"].get(region)
    if entry is not None and entry["game_version"] != game_version:
        # An earlier version's list, kept when the list moved on (D-82).
        entry = doc.get("history", {}).get(region, {}).get(game_version)
    listed = {int(k): v for k, v in (entry or {}).get("summoned_by", {}).items()}
    cost0 = {u for (u, _), cost in form_costs.items() if cost == 0}
    present = {u for (u, _) in form_costs}
    wrong = sorted((cost0 - set(listed)) | {u for u in set(listed) & present
                                            if any(c != 0 for (x, _), c in form_costs.items()
                                                   if x == u)})
    if wrong:
        raise DatasetError(explain(
            f"the summon-only list for {region} {game_version} does not fit the data "
            f"(units {wrong[:10]})", "a cost-0 form must be a listed summon and a listed "
            "summon must cost 0", "rerun tools/summon_units.py for this version "
            "(docs/MAINTAINING.md)"))
    return listed, entry
