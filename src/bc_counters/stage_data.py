"""Read bc-dataset's stage tables and check them before use (fail closed, CLAUDE.md A7).

bc-calc's loader does not read ``stages`` or ``stage_spawns``
(docs/inputs/bc-calc/docs/DATASET.md), so bc-counters reads them, with the
enemy and name tables, through this small loader (docs/DECISIONS.md I-6). It
follows the same rules as bc-calc's loader so both agree on what a release is:

- Input: a bc-dataset release zip, an extracted release folder (with ``csv/``),
  or a folder of table CSV files. Only the CSV copies are read.
- Every table must be listed in the release's ``_versions`` table. A table with
  the listed row count must have the listed SHA-256.
- A table with fewer rows is a subset (a fixture). It is accepted only when the
  folder's PROVENANCE.json (schemas/fixture_provenance.schema.json) lists the
  file with the same SHA-256, so a subset is hash-checked too. The data is then
  marked partial.
- Anything else (more rows, a wrong hash, a missing column, mixed regions or
  versions, a repeated key, a spawn line naming an unknown stage or enemy, a
  table schema other than 1.x) raises DatasetError.

Names and keys follow bc-dataset's ID scheme (docs/inputs/bc-dataset/ID_SCHEME.md).
Nothing here computes game values; it only reads and checks.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import zipfile
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from bc_counters.contract import DATASET_SUPPORTED_MAJOR, TRAITS
from bc_counters.errors import DatasetError, explain

DATASET_REPO = "https://github.com/ASM-21/bc-dataset"

# Column types: int, int? (empty means null), bool, str, str? (empty means null).
COLUMNS: dict[str, dict[str, str]] = {
    "_versions": {"region": "str", "game_version": "str", "table": "str", "rows": "int",
                  "csv_sha256": "str", "source_name": "str", "source_repo": "str",
                  "source_commit": "str", "retrieved_utc": "str", "schema_version": "str"},
    "stages": {"region": "str", "game_version": "str", "stage_id": "str",
               "stage_family": "str", "map_index": "int", "stage_index": "int",
               "stage_width": "int", "enemy_base_hp": "int", "max_enemies": "int",
               "enemy_base_enemy_id": "int?", "time_limit_min": "int"},
    "stage_spawns": {"region": "str", "game_version": "str", "stage_id": "str",
                     "line_index": "int", "enemy_id": "int", "spawn_count": "int",
                     "first_spawn_frames": "int", "respawn_min_frames": "int",
                     "respawn_max_frames": "int", "base_hp_trigger": "int",
                     "layer_front": "int", "layer_back": "int", "boss_code": "int",
                     "magnification_hp_pct": "int", "magnification_atk_pct": "int",
                     "first_spawn_after_trigger": "bool", "cat_deaths_trigger": "int",
                     "is_enemy_base": "bool"},
    "enemies": dict({"region": "str", "game_version": "str", "enemy_id": "int",
                     "star_code": "int"}, **{f"trait_{t}": "bool" for t in TRAITS}),
    "enemy_stats": {"region": "str", "game_version": "str", "enemy_id": "int", "hp": "int",
                    "knockbacks": "int", "speed": "int", "range": "int",
                    "area_attack": "bool", "long_distance_start": "int",
                    "long_distance_width": "int"},
    "names": {"region": "str", "game_version": "str", "lang": "str", "entity_type": "str",
              "unit_id": "int?", "form": "int?", "enemy_id": "int?", "stage_id": "str?",
              "name": "str"},
    # Added by bc-dataset table schema 1.3.0 (its second increment, 2026-11-03).
    "enemy_abilities": {"region": "str", "game_version": "str", "enemy_id": "int",
                        "ability": "str", "chance_pct": "int?"},
    "stage_families": {"region": "str", "game_version": "str", "stage_family": "str",
                       "label_en": "str", "label_ja": "str"},
    "stage_maps": {"region": "str", "game_version": "str", "stage_family": "str",
                   "map_index": "int", "star_count": "int",
                   "star_1_magnification_pct": "int", "star_2_magnification_pct": "int?",
                   "star_3_magnification_pct": "int?", "star_4_magnification_pct": "int?"},
    "stage_restrictions": {"region": "str", "game_version": "str", "stage_id": "str",
                           "rule_index": "int", "star_level": "int?",
                           "applies_to_whole_map": "bool", "rarity_mask": "int?",
                           "deploy_limit": "int?", "first_row_only": "bool",
                           "cost_min": "int?", "cost_max": "int?", "unit_group_id": "int?"},
    "unit_groups": {"region": "str", "game_version": "str", "unit_group_id": "int",
                    "list_type": "str"},
    "unit_group_members": {"region": "str", "game_version": "str", "unit_group_id": "int",
                           "unit_id": "int"},
    "units": {"region": "str", "game_version": "str", "unit_id": "int", "rarity_code": "int",
              "max_level": "int", "max_plus_level": "int"},
    "unit_form_stats": dict({"region": "str", "game_version": "str", "unit_id": "int",
                             "form": "int", "hp": "int", "knockbacks": "int", "speed": "int",
                             "range": "int", "cost_eoc1_raw": "int", "recharge_frames": "int",
                             "time_between_attacks_frames": "int", "foreswing_frames": "int",
                             "attack_2_damage": "int", "attack_3_damage": "int",
                             "attack_2_foreswing_frames": "int",
                             "attack_3_foreswing_frames": "int"},
                            **{f"targets_{t}": "bool" for t in (
                                "red", "floating", "black", "metal", "traitless", "angel",
                                "alien", "zombie", "relic", "aku")}),
    "unit_form_abilities": {"region": "str", "game_version": "str", "unit_id": "int",
                            "form": "int", "ability": "str", "chance_pct": "int?"},
}
# bc-dataset table schema 1.3.0 is the first with the stage restriction tables.
MIN_TABLE_MINOR = 3
# Traits a unit can target (bc-dataset unit_form_stats.targets_*).
TARGET_TRAITS = ("red", "floating", "black", "metal", "traitless", "angel", "alien", "zombie",
                 "relic", "aku")
TABLES = tuple(COLUMNS)


@dataclass(frozen=True)
class Stage:
    stage_id: str
    stage_family: str
    map_index: int
    stage_index: int
    stage_width: int
    enemy_base_hp: int
    max_enemies: int
    enemy_base_enemy_id: int | None
    time_limit_min: int


@dataclass(frozen=True)
class SpawnLine:
    stage_id: str
    line_index: int
    enemy_id: int
    spawn_count: int
    first_spawn_frames: int
    respawn_min_frames: int
    respawn_max_frames: int
    base_hp_trigger: int
    layer_front: int
    layer_back: int
    boss_code: int
    magnification_hp_pct: int
    magnification_atk_pct: int
    first_spawn_after_trigger: bool
    cat_deaths_trigger: int
    is_enemy_base: bool


@dataclass(frozen=True)
class Enemy:
    enemy_id: int
    traits: tuple[str, ...]
    star_code: int
    abilities: tuple[str, ...]
    hp: int
    knockbacks: int
    speed: int
    range: int
    area_attack: bool
    long_distance_start: int
    long_distance_width: int


def _convert(value: str, kind: str, where: str) -> Any:
    if kind == "str":
        return value
    if kind == "str?":
        return value or None
    if kind == "bool":
        if value in ("true", "false"):
            return value == "true"
    elif kind in ("int", "int?"):
        if value == "" and kind == "int?":
            return None
        try:
            return int(value)
        except ValueError:
            pass
    raise DatasetError(explain(f"{where} holds {value!r}, which is not a valid {kind}",
                               "bc-dataset writes integers, true or false, or empty cells",
                               "download the release again"))


class StageData:
    """One region and game version of bc-dataset's stage tables, read and checked."""

    def __init__(self, files: Mapping[str, bytes], origin: str,
                 provenance: dict[str, Any] | None) -> None:
        self.origin = origin
        self.provenance = provenance or {}
        self.tables_sha256: dict[str, str] = {}
        self.partial = False
        raw: dict[str, list[dict[str, Any]]] = {}
        for name in TABLES:
            raw[name] = self._read_table(files, name)
        versions = {row["table"]: row for row in raw["_versions"]}
        if not versions:
            raise DatasetError(explain(f"the _versions table in {origin} is empty",
                                       "it names the region, version and hash of each table",
                                       "download the release again"))
        first = next(iter(versions.values()))
        self.region: str = first["region"]
        self.game_version: str = first["game_version"]
        self.table_schema_version: str = first["schema_version"]
        self.source: dict[str, str] = {k: first[k] for k in (
            "source_name", "source_repo", "source_commit", "retrieved_utc")}
        try:
            major = int(self.table_schema_version.split(".")[0])
        except ValueError:
            major = -1
        try:
            minor = int(self.table_schema_version.split(".")[1])
        except (ValueError, IndexError):
            minor = -1
        if major != DATASET_SUPPORTED_MAJOR or minor < MIN_TABLE_MINOR:
            raise DatasetError(explain(
                f"{origin} has table schema_version {self.table_schema_version!r}",
                f"this bc-counters reads bc-dataset table schema {DATASET_SUPPORTED_MAJOR}."
                f"{MIN_TABLE_MINOR} or a later {DATASET_SUPPORTED_MAJOR}.x (it needs the stage "
                "restriction tables)",
                "use a matching bc-dataset release, or a bc-counters version that reads it"))
        for row in versions.values():
            if (row["region"], row["game_version"]) != (self.region, self.game_version):
                raise DatasetError(explain(
                    f"_versions in {origin} mixes regions or game versions",
                    "one release holds one region and one game version",
                    "download the release again"))
        self._check_tables(raw, versions, files)
        self._index(raw)

    # Opening ---------------------------------------------------------------------------

    @classmethod
    def open(cls, path: str | Path) -> StageData:
        """Open a release zip, an extracted release folder, or a folder of table CSVs."""
        path = Path(path)
        if not path.exists():
            raise DatasetError(explain(
                f"dataset path {path} does not exist",
                "bc-counters reads bc-dataset's tables from a release zip or a folder",
                "pass the path of a bc-dataset release zip or folder, for example "
                "fixtures/bc-dataset-en-14.7.0-subset"))
        provenance: dict[str, Any] | None = None
        if path.is_file():
            if not zipfile.is_zipfile(path):
                raise DatasetError(explain(f"{path.name} is not a zip file",
                                           "a dataset file must be a bc-dataset release zip",
                                           "pass the .zip from a bc-dataset release, or a "
                                           "folder"))
            with zipfile.ZipFile(path) as zf:
                names = set(zf.namelist())
                files = {f"{t}.csv": zf.read(f"csv/{t}.csv")
                         for t in TABLES if f"csv/{t}.csv" in names}
            return cls(files, path.name, None)
        folder = path / "csv" if (path / "csv").is_dir() else path
        files = {p.name: p.read_bytes() for p in sorted(folder.glob("*.csv"))
                 if p.stem in TABLES}
        prov_path = path / "PROVENANCE.json"
        if prov_path.is_file():
            try:
                provenance = json.loads(prov_path.read_text(encoding="utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                raise DatasetError(explain(f"PROVENANCE.json in {path} is not valid JSON",
                                           "it records where the tables came from",
                                           "restore the file from git")) from None
        return cls(files, path.name, provenance)

    # Checks ----------------------------------------------------------------------------

    def _read_table(self, files: Mapping[str, bytes], name: str) -> list[dict[str, Any]]:
        data = files.get(f"{name}.csv")
        if data is None:
            raise DatasetError(explain(f"table {name} is missing from {self.origin}",
                                       "bc-counters needs " + ", ".join(TABLES),
                                       "use a complete bc-dataset release zip or folder"))
        self.tables_sha256[name] = hashlib.sha256(data).hexdigest()
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            raise DatasetError(explain(f"table {name} in {self.origin} is not UTF-8 text",
                                       "bc-dataset writes UTF-8 CSV",
                                       "download the release again")) from None
        reader = csv.DictReader(io.StringIO(text, newline=""))
        header = reader.fieldnames or []
        kinds = COLUMNS[name]
        missing = [c for c in kinds if c not in header]
        if missing:
            raise DatasetError(explain(
                f"table {name} in {self.origin} lacks column(s) {', '.join(missing)}",
                "this bc-counters reads bc-dataset table schema 1.x",
                "use a bc-dataset release with table schema_version 1.x"))
        rows = []
        for n, row in enumerate(reader, start=2):
            rows.append({c: _convert(row[c] or "", k, f"{name}.csv line {n}, column {c}")
                         for c, k in kinds.items()})
        return rows

    def _check_tables(self, raw: dict[str, list[dict[str, Any]]],
                      versions: dict[str, dict[str, Any]], files: Mapping[str, bytes]) -> None:
        fixture_tables = self.provenance.get("tables", {}) if self.provenance.get(
            "kind") == "bc-dataset-subset" else {}
        for name in TABLES:
            if name == "_versions":
                continue
            listed = versions.get(name)
            if listed is None:
                raise DatasetError(explain(f"table {name} is not listed in _versions",
                                           "every table must have a listed row count and "
                                           "hash", "download the release again"))
            for row in raw[name]:
                if (row["region"], row["game_version"]) != (self.region, self.game_version):
                    raise DatasetError(explain(
                        f"table {name} in {self.origin} has a row for "
                        f"{row['region']} {row['game_version']}",
                        f"the release is {self.region} {self.game_version}",
                        "download the release again"))
            count, digest = len(raw[name]), self.tables_sha256[name]
            if count == listed["rows"]:
                if digest != listed["csv_sha256"]:
                    raise DatasetError(explain(
                        f"table {name} in {self.origin} does not match its hash in _versions",
                        "the file may be damaged or edited", "download the release again"))
            elif count < listed["rows"]:
                record = fixture_tables.get(name, {})
                if record.get("sha256") != digest or record.get("rows") != count:
                    raise DatasetError(explain(
                        f"table {name} in {self.origin} has {count} of {listed['rows']} rows "
                        "and no matching record in the folder's PROVENANCE.json",
                        "a subset is only accepted when its fixture provenance lists its hash",
                        "use a complete release, or recut the fixture with "
                        "tools/cut_dataset_fixture.py"))
                self.partial = True
            else:
                raise DatasetError(explain(
                    f"table {name} in {self.origin} has {count} rows but _versions lists "
                    f"{listed['rows']}", "the file may be damaged or edited",
                    "download the release again"))

    def _index(self, raw: dict[str, list[dict[str, Any]]]) -> None:
        def unique(table: str, key: tuple[str, ...]) -> dict[Any, dict[str, Any]]:
            out: dict[Any, dict[str, Any]] = {}
            for row in raw[table]:
                k = tuple(row[c] for c in key)
                if k in out:
                    raise DatasetError(explain(
                        f"key {k} appears twice in table {table}",
                        "a primary key must be unique", "download the release again"))
                out[k] = row
            return out

        stages = unique("stages", ("stage_id",))
        spawns = unique("stage_spawns", ("stage_id", "line_index"))
        enemies = unique("enemies", ("enemy_id",))
        stats = unique("enemy_stats", ("enemy_id",))
        unique("names", ("lang", "entity_type", "unit_id", "form", "enemy_id", "stage_id"))

        def drop_meta(row: dict[str, Any]) -> dict[str, Any]:
            return {k: v for k, v in row.items() if k not in ("region", "game_version")}

        self._stages = {k[0]: Stage(**drop_meta(r)) for k, r in sorted(stages.items())}
        if set(stats) != set(enemies):
            raise DatasetError(explain(
                "enemies and enemy_stats list different enemy_ids",
                "every enemy has exactly one stats row", "download the release again"))
        self._enemies: dict[int, Enemy] = {}
        for (enemy_id,), row in sorted(enemies.items()):
            s = stats[(enemy_id,)]
            self._enemies[enemy_id] = Enemy(
                enemy_id=enemy_id, traits=tuple(t for t in TRAITS if row[f"trait_{t}"]),
                star_code=row["star_code"], abilities=(),
                hp=s["hp"], knockbacks=s["knockbacks"], speed=s["speed"], range=s["range"],
                area_attack=s["area_attack"], long_distance_start=s["long_distance_start"],
                long_distance_width=s["long_distance_width"])
        self._spawns: dict[str, list[SpawnLine]] = {sid: [] for sid in self._stages}
        for (stage_id, _), row in sorted(spawns.items()):
            if stage_id not in self._stages:
                raise DatasetError(explain(
                    f"a spawn line names stage {stage_id}, which table stages lacks",
                    "every spawn line belongs to a stage", "download the release again"))
            if row["enemy_id"] not in self._enemies:
                raise DatasetError(explain(
                    f"stage {stage_id} spawns enemy {row['enemy_id']}, which table enemies "
                    "lacks", "every spawned enemy must exist", "download the release again"))
            self._spawns[stage_id].append(SpawnLine(**drop_meta(row)))
        abilities: dict[int, list[str]] = {}
        for (enemy_id, ability), _row in sorted(unique("enemy_abilities",
                                                       ("enemy_id", "ability")).items()):
            if enemy_id not in self._enemies:
                raise DatasetError(explain(
                    f"enemy_abilities names enemy {enemy_id}, which table enemies lacks",
                    "every ability belongs to an enemy", "download the release again"))
            abilities.setdefault(enemy_id, []).append(ability)
        for enemy_id, names in abilities.items():
            e = self._enemies[enemy_id]
            self._enemies[enemy_id] = Enemy(**{**e.__dict__, "abilities": tuple(names)})
        self.families = {r["stage_family"]: (r["label_en"], r["label_ja"])
                         for r in raw["stage_families"]}
        missing = {s.stage_family for s in self._stages.values()} - set(self.families)
        if missing and not self.partial:
            raise DatasetError(explain(
                "stage_families lacks " + ", ".join(sorted(missing)),
                "every family in stages has a row", "download the release again"))
        self.maps = {(k[0], k[1]): r for k, r in unique(
            "stage_maps", ("stage_family", "map_index")).items()}
        self.restrictions: dict[str, list[dict[str, Any]]] = {}
        for (stage_id, _), row in sorted(unique("stage_restrictions",
                                                ("stage_id", "rule_index")).items()):
            if stage_id not in self._stages:
                raise DatasetError(explain(
                    f"a restriction names stage {stage_id}, which table stages lacks",
                    "every restriction belongs to a stage", "download the release again"))
            self.restrictions.setdefault(stage_id, []).append(drop_meta(row))
        self.groups = {k[0]: {"list_type": r["list_type"], "unit_ids": []}
                       for k, r in unique("unit_groups", ("unit_group_id",)).items()}
        for (group_id, unit_id), _row in sorted(unique(
                "unit_group_members", ("unit_group_id", "unit_id")).items()):
            if group_id not in self.groups:
                raise DatasetError(explain(
                    f"unit_group_members names group {group_id}, which unit_groups lacks",
                    "every member belongs to a group", "download the release again"))
            self.groups[group_id]["unit_ids"].append(unit_id)
        for rules in self.restrictions.values():
            for rule in rules:
                if rule["unit_group_id"] is not None and rule["unit_group_id"] not in self.groups:
                    raise DatasetError(explain(
                        f"a restriction names unit group {rule['unit_group_id']}, which "
                        "unit_groups lacks", "every named group must exist",
                        "download the release again"))
        self.units = {k[0]: drop_meta(r) for k, r in unique("units", ("unit_id",)).items()}
        self.form_stats = {k: drop_meta(r) for k, r in unique(
            "unit_form_stats", ("unit_id", "form")).items()}
        for (unit_id, form) in self.form_stats:
            if unit_id not in self.units:
                raise DatasetError(explain(
                    f"unit_form_stats has unit {unit_id} form {form}, which units lacks",
                    "every form belongs to a unit", "download the release again"))
        self.form_abilities: dict[tuple[int, int], list[dict[str, Any]]] = {}
        for (unit_id, form, _), row in sorted(unique(
                "unit_form_abilities", ("unit_id", "form", "ability")).items()):
            self.form_abilities.setdefault((unit_id, form), []).append(drop_meta(row))
        self._stage_names = {r["stage_id"]: r["name"] for r in raw["names"]
                             if r["entity_type"] == "stage"}
        self._enemy_names = {r["enemy_id"]: r["name"] for r in raw["names"]
                             if r["entity_type"] == "enemy"}
        self._unit_names = {(r["unit_id"], r["form"]): r["name"] for r in raw["names"]
                            if r["entity_type"] == "unit_form"}

    # Lookups ---------------------------------------------------------------------------

    def stage_ids(self) -> list[str]:
        return list(self._stages)

    def stage(self, stage_id: str) -> Stage:
        try:
            return self._stages[stage_id]
        except KeyError:
            hint = " It holds only some stages, so the ID may exist in the full release." \
                if self.partial else ""
            raise DatasetError(explain(
                f"stage {stage_id} is not in {self.label}",
                "stage IDs look like RS-000-00 (family, map, stage)." + hint,
                "check the ID against the stage list")) from None

    def spawns(self, stage_id: str) -> list[SpawnLine]:
        self.stage(stage_id)
        return list(self._spawns[stage_id])

    def enemy(self, enemy_id: int) -> Enemy:
        return self._enemies[enemy_id]

    def enemy_ids(self) -> list[int]:
        return list(self._enemies)

    def stage_name(self, stage_id: str) -> str | None:
        return self._stage_names.get(stage_id)

    def enemy_name(self, enemy_id: int) -> str | None:
        return self._enemy_names.get(enemy_id)

    def unit_name(self, unit_id: int, form: int) -> str | None:
        return self._unit_names.get((unit_id, form))

    @property
    def spawn_line_count(self) -> int:
        return sum(len(v) for v in self._spawns.values())

    @property
    def label(self) -> str:
        text = f"bc-dataset {self.region} {self.game_version} ({self.origin})"
        return text + (", a partial subset" if self.partial else "")

    def inputs_block(self) -> dict[str, Any]:
        """The inputs.bc_dataset block of the output schemas."""
        return {
            "dataset_repo": self.provenance.get("dataset_repo", DATASET_REPO),
            "dataset_commit": self.provenance.get("dataset_commit"),
            "dataset_tag": self.provenance.get("dataset_tag"),
            "region": self.region,
            "game_version": self.game_version,
            "table_schema_version": self.table_schema_version,
            "source_name": self.source["source_name"],
            "source_repo": self.source["source_repo"],
            "source_commit": self.source["source_commit"],
            "retrieved_utc": self.source["retrieved_utc"],
            "origin": self.origin,
            "partial": self.partial,
            "tables_sha256": dict(sorted(self.tables_sha256.items())),
        }
