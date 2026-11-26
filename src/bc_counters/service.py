"""Load profiles for one region and rank a stage: what the CLI runs.

Profiles come from site/data/<region>/ (built offline) or are computed on the
spot from a bc-dataset release with bc-calc (the same code that builds
site/data). Either way the ranking is bc_counters.model.rank.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from bc_counters import model
from bc_counters.contract import TYPICAL_RARITY_CODES
from bc_counters.errors import InputError, explain


@dataclass
class Bundle:
    header: dict[str, Any]
    stages: dict[str, dict[str, Any]]
    enemies: dict[int, dict[str, Any]]
    units: dict[tuple[int, int], dict[str, Any]]

    @property
    def region(self) -> str:
        return self.header["region"]


def _bundle(files: dict[str, Any], region: str) -> Bundle:
    index = files[f"{region}/stage_index.json"]
    header = {k: index[k] for k in ("region", "game_version", "inputs")}
    stages = {}
    for path, doc in files.items():
        if path.startswith(f"{region}/stages/"):
            for p in doc["profiles"]:
                stages[p["stage_id"]] = p
    enemies = {e["enemy_id"]: e for e in files[f"{region}/enemies.json"]["enemies"]}
    units = {(u["unit_id"], u["form"]): u for u in files[f"{region}/units.json"]["units"]}
    return Bundle(header, stages, enemies, units)


def from_site_data(folder: str | Path, region: str) -> Bundle:
    folder = Path(folder)
    base = folder / region
    if not (base / "stage_index.json").is_file():
        raise InputError(explain(f"{base} has no stage_index.json",
                                 "site data is built per region by tools/build_site_data.py",
                                 "pass --data site/data with a built region, or --dataset"))
    files: dict[str, Any] = {}
    for path in sorted(base.rglob("*.json")):
        files[path.relative_to(folder).as_posix()] = json.loads(path.read_text("utf-8"))
    return _bundle(files, region)


def from_dataset(path: str | Path) -> Bundle:
    from bc_calc.dataset import Dataset
    from bc_calc.errors import BcCalcError

    from bc_counters.build import region_files
    from bc_counters.stage_data import StageData

    data = StageData.open(path)
    try:
        calc = Dataset.open(path)
    except BcCalcError as exc:
        raise InputError(explain(f"bc-calc cannot open {path} ({exc})",
                                 "bc-calc reads the same bc-dataset release",
                                 "use a complete bc-dataset release zip or folder")) from None
    return _bundle(region_files(data, calc), data.region)


def all_forms(bundle: Bundle) -> list[dict[str, Any]]:
    """The "assume I own everything" owned list: every deployable form, at the default level.

    Summon-only units are left out (D-40), and so are forms with no name in the region's
    name file, which may not be available in that region (UNKNOWN; D-41). The
    not-modeled list says so on every result.
    """
    return [{"unit_id": u, "form": f} for (u, f) in sorted(bundle.units)
            if bundle.units[(u, f)]["deployable"]
            and bundle.units[(u, f)]["unit_name"] is not None]


def typical_forms(bundle: Bundle, codes: tuple[int, ...] = TYPICAL_RARITY_CODES
                  ) -> list[dict[str, Any]]:
    """The "typical collection" owned list (D-63): every form all_forms gives whose unit
    has a rarity code in TYPICAL_RARITY_CODES (Normal to Super Rare; no Uber or Legend
    Rare). An assumption about what players own, not a fact. The benchmark also passes
    other codes for its variants (D-75)."""
    return [o for o in all_forms(bundle)
            if bundle.units[(o["unit_id"], o["form"])]["rarity_code"] in codes]


def apply_level_overrides(bundle: Bundle, owned: list[dict[str, Any]],
                          overrides: dict[int, int]) -> list[dict[str, Any]]:
    """Set a total level per unit_id; above the unit's cap is an error (spec section 9)."""
    out = []
    for o in owned:
        level = overrides.get(o["unit_id"])
        if level is not None:
            unit = bundle.units.get((o["unit_id"], o["form"]))
            if unit is not None and level > unit["max_level"] + unit["max_plus_level"]:
                raise InputError(explain(
                    f"level {level} for unit {o['unit_id']} is above its cap of "
                    f"{unit['max_level']} plus {unit['max_plus_level']}",
                    "caps come from bc-dataset units.max_level and max_plus_level "
                    "(single-source)", "give a level within the cap"))
            o = {"unit_id": o["unit_id"], "form": o["form"], "level": level, "plus_level": 0}
        out.append(o)
    return out


def rank_stage(bundle: Bundle, stage_id: str, owned: list[dict[str, Any]],
               settings: dict[str, Any], weights: dict[str, float]) -> dict[str, Any]:
    stage = bundle.stages.get(stage_id)
    if stage is None:
        raise InputError(explain(f"stage {stage_id} is not in the {bundle.region} data",
                                 "stage IDs look like RS-000-00 (family, map, stage)",
                                 "check the ID; the site's stage search lists them"))
    header = dict(bundle.header, weights=dict(weights))
    return model.rank(stage, bundle.enemies, bundle.units, owned, settings, weights, header)
