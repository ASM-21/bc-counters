"""SYNTHETIC test data: plumbing and known-answer tests only, never game data (CLAUDE.md A5).

write_release() writes a complete bc-dataset release folder (csv/ with a
_versions table whose row counts and hashes match) from a few hand-written rows,
so tests can build stages whose right answer is known by construction (spec
section 8) and load them through the same code as real data. Column headers are
taken from the real fixture, so a synthetic release always has bc-dataset's
current columns. Every name written starts with "SYNTHETIC", the game version
is 0.0.0, and the source fields say SYNTHETIC.

random_owned() is the seeded owned-set generator for property tests: the same
seed always gives the same owned.json.
"""

from __future__ import annotations

import csv
import hashlib
import io
import random
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
REAL_FIXTURE = ROOT / "fixtures" / "bc-dataset-en-15.6.1-subset" / "csv"
SYNTHETIC_VERSION = "0.0.0"
TABLES = ("stages", "stage_spawns", "enemies", "enemy_stats", "names", "units",
          "unit_forms", "unit_form_stats", "unit_form_abilities", "enemy_abilities",
          "stage_families", "stage_maps", "stage_restrictions", "unit_groups",
          "unit_group_members")
# Columns that are empty (null) unless a test sets them.
NULLABLE = {("stages", "enemy_base_enemy_id"), ("names", "unit_id"), ("names", "form"),
            ("names", "enemy_id"), ("names", "stage_id"),
            ("unit_form_abilities", "chance_pct"), ("unit_form_abilities", "duration_frames"),
            ("unit_form_abilities", "level"), ("unit_form_abilities", "value_pct"),
            ("unit_form_abilities", "threshold_pct"), ("unit_form_abilities", "distance_min"),
            ("unit_form_abilities", "distance_width")} | {
                ("enemy_abilities", c) for c in ("chance_pct", "duration_frames", "level",
                                                 "value_pct", "threshold_pct", "distance_min",
                                                 "distance_width", "distance_max", "distance",
                                                 "count", "hit_points")} | {
                ("stage_maps", f"star_{k}_magnification_pct") for k in (2, 3, 4)} | {
                ("stage_restrictions", c) for c in ("star_level", "rarity_mask",
                                                    "deploy_limit", "cost_min", "cost_max",
                                                    "unit_group_id")}


def _dtypes() -> dict[tuple[str, str], str]:
    with open(REAL_FIXTURE / "_columns.csv", newline="", encoding="utf-8") as f:
        return {(r["table"], r["name"]): r["dtype"] for r in csv.DictReader(f)}


def _header(table: str) -> list[str]:
    with open(REAL_FIXTURE / f"{table}.csv", newline="", encoding="utf-8") as f:
        return next(csv.reader(f))


def _cell(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def _default(table: str, column: str, dtype: str) -> Any:
    if (table, column) in NULLABLE:
        return None
    if table == "units" and column.startswith("growth_pct"):
        return 20  # bc-calc reads the level multiplier only when the first growth is 20
    return {"integer": 0, "boolean": False}.get(dtype, "")


def write_release(folder: Path, *, stages: list[dict[str, Any]],
                  spawns: list[dict[str, Any]], enemies: list[dict[str, Any]],
                  units: list[dict[str, Any]] | None = None,
                  forms: list[dict[str, Any]] | None = None,
                  abilities: list[dict[str, Any]] | None = None,
                  region: str = "en", extra_rows: dict[str, list[dict[str, Any]]] | None = None,
                  schema_version: str = "1.3.0", linked: bool = True,
                  restrictions: list[dict[str, Any]] | None = None,
                  groups: dict[int, tuple[str, list[int]]] | None = None) -> Path:
    """Write a SYNTHETIC release folder and return it.

    stages: dicts with stage_id and any stages columns; stage_family, map_index and
    stage_index are filled from stage_id. spawns: dicts with stage_id, enemy_id and
    any stage_spawns columns; line_index counts per stage. enemies: dicts with
    enemy_id, traits (a list) and any enemy_stats columns. units and forms: dicts
    for units and for unit_forms plus unit_form_stats. abilities: unit_form_abilities
    rows. Names are written as "SYNTHETIC stage <id>" and so on.
    """
    dtypes = _dtypes()
    rows: dict[str, list[dict[str, Any]]] = {t: [] for t in TABLES}
    for s in stages:
        family, map_index, stage_index = s["stage_id"].split("-")
        row = {"stage_family": family, "map_index": int(map_index),
               "stage_index": int(stage_index), "stage_width": 3000, "enemy_base_hp": 1000,
               "max_enemies": 10}
        row.update(s)
        rows["stages"].append(row)
        rows["names"].append({"lang": "en", "entity_type": "stage", "stage_id": s["stage_id"],
                              "name": f"SYNTHETIC stage {s['stage_id']}"})
    maps = sorted({(r["stage_family"], r["map_index"]) for r in rows["stages"]})
    for fam in sorted({f for f, _ in maps}):
        rows["stage_families"].append({"stage_family": fam, "label_en": f"SYNTHETIC {fam}",
                                       "label_ja": f"SYNTHETIC {fam}"})
    if linked:
        for fam, m in maps:
            star = next((s.get("star_count", 1) for s in stages
                         if s["stage_id"].startswith(f"{fam}-{m:03d}-")), 1)
            rows["stage_maps"].append({"stage_family": fam, "map_index": m, "star_count": star,
                                       "star_1_magnification_pct": 100})
    for n, r in enumerate(restrictions or []):
        rows["stage_restrictions"].append(dict({"rule_index": n, "star_level": 1}, **r))
    for gid, (kind, members) in sorted((groups or {}).items()):
        rows["unit_groups"].append({"unit_group_id": gid, "list_type": kind})
        rows["unit_group_members"].extend({"unit_group_id": gid, "unit_id": u}
                                          for u in members)
    for row in rows["stages"]:
        row.pop("star_count", None)
    line_index: dict[str, int] = {}
    for sp in spawns:
        n = line_index.get(sp["stage_id"], 0)
        line_index[sp["stage_id"]] = n + 1
        row = {"line_index": n, "spawn_count": 1, "base_hp_trigger": 100,
               "magnification_hp_pct": 100, "magnification_atk_pct": 100, "layer_back": 9}
        row.update(sp)
        rows["stage_spawns"].append(row)
    for e in enemies:
        traits = set(e.get("traits", []))
        rows["enemies"].append(dict({"enemy_id": e["enemy_id"],
                                     "star_code": e.get("star_code", 0)},
                                    **{f"trait_{t}": True for t in traits}))
        for ability in e.get("abilities", []):
            rows["enemy_abilities"].append({"enemy_id": e["enemy_id"], "ability": ability})
        stats = {k: v for k, v in e.items() if k not in ("traits", "abilities", "star_code")}
        rows["enemy_stats"].append(dict({"hp": 100, "speed": 10, "range": 100}, **stats))
        rows["names"].append({"lang": "en", "entity_type": "enemy", "enemy_id": e["enemy_id"],
                              "name": f"SYNTHETIC enemy {e['enemy_id']}"})
    for u in units or []:
        rows["units"].append(dict({"max_level": 50, "max_plus_level": 0}, **u))
    for f in forms or []:
        key = {"unit_id": f["unit_id"], "form": f["form"]}
        rows["unit_forms"].append(dict(key))
        nameless = f.get("nameless", False)  # a form with no name in the region (D-41)
        f = {k: v for k, v in f.items() if k not in ("abilities", "nameless")}
        rows["unit_form_stats"].append(dict({"hp": 100, "attack_1_damage": 10, "range": 140,
                                             "recharge_frames": 60, "cost_eoc1_raw": 100,
                                             "foreswing_frames": 8,
                                             "time_between_attacks_frames": 30},
                                            **f))
        if not nameless:
            rows["names"].append(dict(key, lang="en", entity_type="unit_form",
                                      name=f"SYNTHETIC cat {f['unit_id']}-{f['form']}"))
    have = {u["unit_id"] for u in rows["units"]}
    for f in forms or []:
        if f["unit_id"] not in have:
            rows["units"].append({"unit_id": f["unit_id"], "max_level": 50,
                                  "max_plus_level": 0})
            have.add(f["unit_id"])
    rows["unit_form_abilities"].extend(abilities or [])
    for table, extra in (extra_rows or {}).items():
        rows[table].extend(extra)

    csv_dir = folder / "csv"
    csv_dir.mkdir(parents=True, exist_ok=True)
    versions = []
    for table in TABLES:
        header = _header(table)
        unknown = {c for r in rows[table] for c in r} - set(header)
        if unknown:
            raise KeyError(f"{table}: unknown column(s) {sorted(unknown)}")
        buf = io.StringIO(newline="")
        writer = csv.writer(buf, lineterminator="\n")
        writer.writerow(header)
        for r in rows[table]:
            full = {"region": region, "game_version": SYNTHETIC_VERSION}
            full.update(r)
            writer.writerow([_cell(full[c]) if c in full else
                             _cell(_default(table, c, dtypes.get((table, c), "string")))
                             for c in header])
        data = buf.getvalue().encode("utf-8")
        (csv_dir / f"{table}.csv").write_bytes(data)
        versions.append({"table": table, "rows": len(rows[table]),
                         "csv_sha256": hashlib.sha256(data).hexdigest()})
    vbuf = io.StringIO(newline="")
    vheader = _header("_versions")
    writer = csv.writer(vbuf, lineterminator="\n")
    writer.writerow(vheader)
    for v in versions:
        full = {"region": region, "game_version": SYNTHETIC_VERSION,
                "source_name": "SYNTHETIC", "source_repo": "SYNTHETIC",
                "source_commit": "SYNTHETIC", "source_folder": "SYNTHETIC",
                "retrieved_utc": "2000-01-01T00:00:00Z", "builder_version": "SYNTHETIC",
                "schema_version": schema_version, **v}
        writer.writerow([_cell(full.get(c, "")) for c in vheader])
    (csv_dir / "_versions.csv").write_bytes(vbuf.getvalue().encode("utf-8"))
    return folder


def random_owned(seed: int, pool: list[tuple[int, int]], k: int,
                 region: str = "en") -> dict[str, Any]:
    """A SYNTHETIC owned.json document with k forms drawn from pool, the same for a seed."""
    rng = random.Random(seed)  # noqa: S311 (seeded test data, not security)
    chosen = sorted(rng.sample(sorted(set(pool)), k))
    return {"schema_version": "1.0.0", "region": region, "game_version": SYNTHETIC_VERSION,
            "units": [{"unit_id": u, "form": f} for u, f in chosen]}
