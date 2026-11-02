"""Build the site's data files from checked inputs (spec section 4).

Milestone M1 writes the files empty but valid: the headers and the input
provenance are real, and the profile lists are empty until M2 computes them
with bc-calc. tools/build_site_data.py writes what build() returns.
"""

from __future__ import annotations

import hashlib
from typing import Any

from bc_counters import __version__
from bc_counters.contract import SCHEMA_VERSION
from bc_counters.stage_data import StageData

GENERATED_BY = {"tool": "bc-counters", "version": __version__}


def inputs(data: StageData) -> dict[str, Any]:
    """The inputs block: bc-dataset provenance; bc-calc is null until M2 uses it."""
    return {"bc_dataset": data.inputs_block(), "bc_calc": None}


def threat_profiles(data: StageData) -> dict[str, Any]:
    return {"schema_version": SCHEMA_VERSION, "region": data.region,
            "game_version": data.game_version, "generated_by": dict(GENERATED_BY),
            "inputs": inputs(data), "labels": [], "profiles": []}


def unit_profiles(data: StageData) -> dict[str, Any]:
    return {"schema_version": SCHEMA_VERSION, "region": data.region,
            "game_version": data.game_version, "generated_by": dict(GENERATED_BY),
            "inputs": inputs(data), "level_tiers": [], "labels": [], "profiles": []}


def build(datasets: list[StageData], dumps) -> dict[str, str]:
    """Path under site/data/ to file text, including PROVENANCE.json.

    dumps is the canonical JSON writer (tools/stable_json.dumps), passed in so the
    package does not import the repo's tools/ folder.
    """
    regions = [d.region for d in datasets]
    if len(set(regions)) != len(regions):
        raise ValueError("one dataset per region")
    files: dict[str, str] = {}
    for data in sorted(datasets, key=lambda d: d.region):
        files[f"{data.region}/threat_profiles.json"] = dumps(threat_profiles(data))
        files[f"{data.region}/unit_profiles.json"] = dumps(unit_profiles(data))
    notes = ["Profiles are empty until milestone M2 computes them."]
    if any(d.partial for d in datasets):
        notes.append("Built from a partial fixture subset, not a published bc-dataset "
                     "release. Rebuild from a published release before launch "
                     "(docs/LAUNCH_CHECKLIST.md).")
    provenance = {
        "schema_version": SCHEMA_VERSION, "generated_by": dict(GENERATED_BY),
        "regions": {d.region: inputs(d) for d in datasets},
        "files_sha256": {path: hashlib.sha256(text.encode("utf-8")).hexdigest()
                         for path, text in sorted(files.items())},
        "notes": notes,
    }
    files["PROVENANCE.json"] = dumps(provenance)
    return files
