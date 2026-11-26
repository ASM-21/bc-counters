"""Build the site's data files from checked inputs (spec section 4).

Per region, under site/data/<region>/:
  stage_index.json        every stage with its name, family and whether it is ranked
  enemies.json            the enemies the stages refer to (base data from bc-dataset)
  stages/<FAMILY>.json    threat profiles of one stage family
  units.json              unit profiles (bc-calc numbers at the level tiers)
and site/data/weights.json (config/weights.yml as JSON) and site/data/PROVENANCE.json.
tools/build_site_data.py writes what build() returns. Profiles come from
bc_counters.profiles; nothing here computes a game number.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

from bc_calc.dataset import Dataset

from bc_counters import __version__, profiles
from bc_counters.contract import (
    BLOCKING_WARNINGS,
    DATA_CREDIT,
    DISCLAIMER,
    FRAMES_PER_SECOND,
    LINEUP_ROWS,
    LINEUP_SLOTS_PER_ROW,
    OVER_ROLE_LIMIT_TEXT,
    OWNED_MODE_TEXTS,
    RELEASE_LABEL,
    SCHEMA_VERSION,
    TRAITS,
    TYPICAL_RARITY_CODES,
    UNMODELED_BLOCK_PCT,
    UNMODELED_TRAITS,
    WARNING_MESSAGES,
)
from bc_counters.errors import DatasetError, explain
from bc_counters.stage_data import StageData

GENERATED_BY = {"tool": "bc-counters", "version": __version__}
BC_CALC = {"version": "0.1.0", "tag": "v0.1.0"}
VENDORED_BC_CALC = Path(__file__).resolve().parents[2] / "vendor" / "bc-calc" / "PROVENANCE.json"


def bc_calc_note() -> str | None:
    """Where the bc-calc numbers come from while bc-calc is vendored (D-24, D-65)."""
    if not VENDORED_BC_CALC.is_file():
        return None
    prov = json.loads(VENDORED_BC_CALC.read_text(encoding="utf-8"))
    return (f"bc-calc {BC_CALC['version']} is the vendored wheel vendor/bc-calc/{prov['file']} "
            f"(sha256 {prov['sha256'][:12]}...), built from bc-calc's local tag {prov['tag']} at "
            f"{prov['source_commit'][:7]}; it was not rebuilt with this data. It is rebuilt from "
            "bc-calc's final tag at launch (docs/LAUNCH_CHECKLIST.md; docs/DECISIONS.md D-65).")


def inputs(data: StageData) -> dict[str, Any]:
    return {"bc_dataset": data.inputs_block(), "bc_calc": dict(BC_CALC)}


def header(data: StageData) -> dict[str, Any]:
    return {"schema_version": SCHEMA_VERSION, "region": data.region,
            "game_version": data.game_version, "generated_by": dict(GENERATED_BY),
            "inputs": inputs(data)}


def _label(field: str, status: str, basis: str, source: str) -> dict[str, Any]:
    star = status.endswith("*")
    return {"field": field, "status": status.rstrip("*"), "independence_unproven": star,
            "basis": basis, "source": source}


THREAT_LABELS = [
    _label("profiles[].spawns[]", "single-source", "source",
           "bc-dataset stage_spawns (counts, magnification, boss, triggers)"),
    _label("profiles[].spawns[].hp_magnified", "single-source", "derived",
           "bc-calc enemy_hp; null where bc-calc refuses"),
    _label("profiles[].restrictions", "single-source", "derived",
           "bc-dataset stage_restrictions combined at the first crown level; the map link "
           "rests on battlecatsinfo alone (bc-dataset D-44)"),
    _label("profiles[].star_count", "single-source", "source",
           "bc-dataset stage_maps; the map link rests on battlecatsinfo alone"),
    _label("profiles[].warnings", "single-source", "derived",
           "rules in src/bc_counters/profiles.py from the fields above"),
]


def unit_labels(seen: dict[str, list[str]]) -> list[dict[str, Any]]:
    for kind, statuses in seen.items():
        if len(statuses) > 1:
            raise DatasetError(explain(
                f"bc-calc returned {kind} results with more than one status ({statuses})",
                "units.json labels each field with one status",
                "label the field per entry before publishing"))
    hp = seen["hp"][0] if seen["hp"] else "single-source"
    dmg = seen["damage"][0] if seen["damage"] else "single-source"
    return [
        _label("units[].tiers.*.hp", hp, "derived", "bc-calc cat_hp, treasures at 300"),
        _label("units[].tiers.*.damage_base", dmg, "derived",
               "bc-calc burst against a trait-less hypothetical enemy"),
        _label("units[].tiers.*.damage_by_trait", dmg, "derived",
               "bc-calc burst against a hypothetical enemy with that one trait"),
        _label("units[].cost_eoc1_raw", "single-source", "source", "bc-dataset"),
        _label("units[].range", "single-source", "source", "bc-dataset"),
        _label("units[].attack_cycle_lower_bound_frames", "single-source", "modeled",
               "bc-calc attack_interval with no backswing (a lower bound)"),
    ]


def region_files(data: StageData, calc: Dataset) -> dict[str, Any]:
    head = header(data)
    region = data.region
    threats = profiles.threat_profiles(data)
    families: dict[str, list[dict[str, Any]]] = {}
    for p in threats:
        families.setdefault(p["stage_family"], []).append(p)
    files: dict[str, Any] = {}
    for fam, items in sorted(families.items()):
        label = data.families.get(fam, (None, None))
        files[f"{region}/stages/{fam}.json"] = dict(head, stage_family=fam,
                                                    label_en=label[0], label_ja=label[1],
                                                    labels=THREAT_LABELS, profiles=items)
    # rankable in the index also applies the unmodeled-trait rule (A-5) at the default
    # weights; the site and CLI apply it again at the weights in use.
    from bc_counters import model, weights

    defaults, _, _ = weights.load()
    enemy_rows = profiles.enemy_table(data)
    enemies = {e["enemy_id"]: e for e in enemy_rows}

    def ranked_by_default(p: dict[str, Any]) -> bool:
        return p["rankable"] and not model.blocked_by_unmodeled(
            p, enemies, model.threat_shares(p, enemies, defaults))

    files[f"{region}/stage_index.json"] = dict(head, families=[
        {"stage_family": fam, "label_en": data.families.get(fam, (None, None))[0],
         "label_ja": data.families.get(fam, (None, None))[1],
         "linked": any(p["link"] for p in items), "stage_count": len(items)}
        for fam, items in sorted(families.items())], stages=[
        {"stage_id": p["stage_id"], "stage_name": p["stage_name"],
         "stage_family": p["stage_family"], "rankable": ranked_by_default(p)} for p in threats])
    files[f"{region}/enemies.json"] = dict(head, enemies=enemy_rows)
    units, seen = profiles.unit_profiles(data, calc)
    files[f"{region}/units.json"] = dict(
        head, level_tiers=[{"tier_id": profiles.tier_id(level), "level": level}
                           for level in profiles.LEVEL_TIERS],
        treasures=dict(profiles.TREASURES), labels=unit_labels(seen), units=units)
    return files


def messages() -> dict[str, Any]:
    """site/data/messages.json: the contract constants the browser model reads."""
    from bc_counters.model import GLOBAL_NOT_MODELED

    return {"schema_version": SCHEMA_VERSION, "tool_version": __version__,
            "disclaimer": DISCLAIMER, "release_label": RELEASE_LABEL,
            "warning_messages": dict(WARNING_MESSAGES),
            "blocking_warnings": sorted(BLOCKING_WARNINGS),
            "global_not_modeled": list(GLOBAL_NOT_MODELED),
            "frames_per_second": FRAMES_PER_SECOND, "lineup_rows": LINEUP_ROWS.value,
            "lineup_slots_per_row": LINEUP_SLOTS_PER_ROW.value, "traits": list(TRAITS),
            "unmodeled_traits": list(UNMODELED_TRAITS),
            "unmodeled_block_pct": UNMODELED_BLOCK_PCT,
            "typical_rarity_codes": list(TYPICAL_RARITY_CODES),
            "owned_mode_texts": dict(OWNED_MODE_TEXTS),
            "over_role_limit_text": OVER_ROLE_LIMIT_TEXT, "data_credit": DATA_CREDIT}


def build(paths: list[Any], dumps: Callable[[Any], str],
          weights_doc: dict[str, Any],
          known: Callable[[Any], dict[str, Any]] | None = None) -> dict[str, str]:
    """Path under site/data/ to file text, including weights.json and PROVENANCE.json.

    dumps is the canonical JSON writer (tools/stable_json.dumps), passed in so the
    package does not import the repo's tools/ folder.
    """
    datasets = [(StageData.open(p), Dataset.open(p)) for p in paths]
    for (data, _), path in zip(datasets, paths, strict=True):
        if known is not None:  # provenance the caller knows, such as the commit of a zip
            for key, value in known(path).items():
                data.provenance.setdefault(key, value)
    regions = [d.region for d, _ in datasets]
    if len(set(regions)) != len(regions):
        raise ValueError("one dataset per region")
    objects: dict[str, Any] = {}
    for data, calc in sorted(datasets, key=lambda x: x[0].region):
        objects.update(region_files(data, calc))
    objects["weights.json"] = weights_doc
    objects["messages.json"] = messages()
    files = {path: dumps(obj) for path, obj in sorted(objects.items())}
    notes = []
    if any(d.partial for d, _ in datasets):
        notes.append("Built from a partial fixture subset, not a published bc-dataset "
                     "release. Rebuild from a published release before launch "
                     "(docs/LAUNCH_CHECKLIST.md).")
    if any(d.provenance.get("dataset_tag") is None for d, _ in datasets):  # unpublished
        notes.append("bc-dataset has no published release yet; the inputs are an unpublished "
                     "snapshot (docs/DECISIONS.md D-7).")
    calc_note = bc_calc_note()
    if calc_note:
        notes.append(calc_note)
    notes.append(f"Data credit: {DATA_CREDIT}.")
    provenance = {
        "schema_version": SCHEMA_VERSION, "generated_by": dict(GENERATED_BY),
        "regions": {d.region: inputs(d) for d, _ in datasets},
        "files_sha256": {path: hashlib.sha256(text.encode("utf-8")).hexdigest()
                         for path, text in sorted(files.items())},
        "notes": notes,
    }
    files["PROVENANCE.json"] = dumps(provenance)
    return files
