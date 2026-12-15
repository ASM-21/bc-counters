"""Write bc-counters' own JSON Schemas (schemas/*.schema.json) from one place.

The schemas share blocks (the input provenance, warnings, unit references), so
they are built here from Python and written in canonical JSON. Edit this file,
then run it; a test fails when a committed schema differs from what this file
writes. schemas/owned.schema.json is not written here: it is bc-checklist's
schema, vendored byte for byte (docs/DECISIONS.md D-14).

Examples:
  python tools/gen_schemas.py            write every schema
  python tools/gen_schemas.py --check    fail if a committed schema is stale

Exit codes: 0 ok, 1 a committed schema differs (with --check).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from bc_counters.contract import (  # noqa: E402
    DATA_CREDIT,
    DISCLAIMER,
    OVER_ROLE_LIMIT_TEXT,
    OWNED_MODE_TEXTS,
    WARNING_MESSAGES,
)
from tools.stable_json import dumps  # noqa: E402

SCHEMA_DIR = ROOT / "schemas"
DRAFT = "https://json-schema.org/draft/2020-12/schema"
ID_BASE = "https://github.com/ASM-21/bc-counters/schemas/"

# Current version of every schema written here. 0.x while the tool is in beta:
# fields may still change before 1.0.0 (docs/DECISIONS.md D-13).
VERSION = "0.5.0"

REGIONS = ["en", "jp", "kr", "tw"]
# The fifteen trait flags bc-dataset publishes in its enemies table
# (docs/inputs/bc-dataset/DATA_DICTIONARY.md, "Table: Enemies").
TRAITS = ["red", "floating", "black", "metal", "traitless", "angel", "alien", "zombie",
          "relic", "aku", "witch", "eva", "colossus", "behemoth", "sage"]
STATUSES = ["verified-in-game", "cross-checked", "single-source", "unverified"]
BASES = ["source", "derived", "modeled"]
STAGE_ID_PATTERN = "^[A-Z]+-[0-9]{3}-[0-9]{2,3}$"
SHA256_PATTERN = "^[0-9a-f]{64}$"
SEMVER_PATTERN = "^[0-9]+\\.[0-9]+\\.[0-9]+$"
VERSION_PATTERN = "^[0-9]+(\\.[0-9]+)*$"
UTC_PATTERN = "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$"
DATE_PATTERN = "^[0-9]{4}-[0-9]{2}-[0-9]{2}$"

WARNING_CODES = WARNING_MESSAGES


# Building blocks ----------------------------------------------------------------------

def field(types: str | list[str], description: str, examples: list[Any],
          unit: str | None = None, **extra: Any) -> dict[str, Any]:
    out: dict[str, Any] = {"description": description, "examples": examples,
                           "type": types, "x-unit": unit}
    out.update(extra)
    return out


def obj(description: str, examples: list[Any], properties: dict[str, Any],
        required: list[str] | None = None, unit: str | None = None,
        nullable: bool = False) -> dict[str, Any]:
    return field(["object", "null"] if nullable else "object", description, examples, unit,
                 additionalProperties=False, properties=properties,
                 required=list(properties) if required is None else required)


def array(description: str, examples: list[Any], items: dict[str, Any],
          unit: str | None = None, **extra: Any) -> dict[str, Any]:
    return field("array", description, examples, unit, items=items, **extra)


def ref(name: str, description: str, examples: list[Any]) -> dict[str, Any]:
    return {"$ref": f"#/$defs/{name}", "description": description, "examples": examples,
            "x-unit": None}


def schema_version_field() -> dict[str, Any]:
    return field("string", "Version of this file's schema, SemVer. The schema's default is the "
                 "current version.", [VERSION], pattern=SEMVER_PATTERN, default=VERSION)


def region_field(description: str = "Region code (suite contract): en, jp, kr or tw.") -> dict:
    return field("string", description, ["en"], enum=REGIONS)


def game_version_field(description: str = "Game version of the data, as bc-dataset writes it "
                       "(suite contract); compare as integer tuples.") -> dict:
    return field("string", description, ["14.7.0"], pattern=VERSION_PATTERN)


def traits_field(description: str) -> dict[str, Any]:
    return array(description, [["red", "floating"]],
                 {"enum": TRAITS, "type": "string"}, uniqueItems=True)


def stage_id_field(description: str = "Stage ID as bc-dataset builds it: "
                   "<family>-<map>-<stage> from the raw file name (suite contract).") -> dict:
    return field("string", description, ["RS-000-00"], pattern=STAGE_ID_PATTERN)


def unit_ref_props() -> dict[str, Any]:
    return {
        "unit_id": field("integer", "Unit ID as bc-dataset assigns it (suite contract); 0 is "
                         "the Cat.", [0], minimum=0),
        "form": field("integer", "Form index as bc-dataset numbers forms: 0 normal, 1 evolved, "
                      "2 true, 3 ultra (suite contract).", [0], minimum=0, maximum=3),
    }


def status_props(subject: str) -> dict[str, Any]:
    return {
        "status": field("string", f"Verification status of {subject} (CLAUDE.md A3).",
                        ["single-source"], enum=STATUSES),
        "independence_unproven": field(
            "boolean", "True when status is cross-checked but the agreeing sources are not "
            "shown to be independent; people see cross-checked* (suite decision of "
            "2026-10-31). Always false for other statuses.", [False]),
    }


def generated_by_def() -> dict[str, Any]:
    return obj("Which tool and version wrote the file.",
               [{"tool": "bc-counters", "version": "0.1.0"}],
               {"tool": field("string", "Tool name; always bc-counters.", ["bc-counters"],
                              const="bc-counters"),
                "version": field("string", "bc-counters version, SemVer.", ["0.1.0"],
                                 pattern=SEMVER_PATTERN)})


def inputs_def() -> dict[str, Any]:
    dataset = obj(
        "The bc-dataset tables the file was built from (CLAUDE.md A2).",
        [{"dataset_repo": "https://github.com/ASM-21/bc-dataset", "region": "en"}],
        {
            "dataset_repo": field("string", "bc-dataset's repository.",
                                  ["https://github.com/ASM-21/bc-dataset"]),
            "dataset_commit": field(["string", "null"], "bc-dataset commit that built the "
                                    "tables, when known; null otherwise.",
                                    ["04eb5bc61291dfd484d713c318f0d61fb42ffafa"]),
            "dataset_tag": field(["string", "null"], "bc-dataset release tag, or null for an "
                                 "unpublished snapshot.", [None, "en-14.7.0"]),
            "region": region_field(),
            "game_version": game_version_field(),
            "table_schema_version": field("string", "bc-dataset's table schema version.",
                                          ["1.2.0"], pattern=SEMVER_PATTERN),
            "source_name": field("string", "Upstream data source bc-dataset read, as its "
                                 "_versions table names it.",
                                 ["BCData (fieryhenry), GitHub copy"]),
            "source_repo": field("string", "Upstream repository bc-dataset read.",
                                 ["https://github.com/fieryhenry/BCData"]),
            "source_commit": field("string", "Upstream commit bc-dataset read.",
                                   ["ce139aac2d644ecca895e90fc1151f8f1729ae74"]),
            "retrieved_utc": field("string", "When bc-dataset fetched the upstream data, "
                                   "ISO 8601 UTC.", ["2026-10-31T17:49:37Z"],
                                   pattern=UTC_PATTERN),
            "origin": field("string", "File or folder name the tables were read from.",
                            ["bc-dataset-en-15.6.1-subset"]),
            "partial": field("boolean", "True when at least one table holds only some of the "
                             "release's rows (a fixture subset). Results from partial inputs "
                             "say so.", [True]),
            "tables_sha256": field(
                "object", "Table name to the SHA-256 of the CSV file actually read.",
                [{"stages": "0" * 64}], additionalProperties={"pattern": SHA256_PATTERN,
                                                               "type": "string"}),
        })
    calc = obj(
        "The bc-calc release used, or null when no number in the file came from bc-calc.",
        [None, {"version": "0.1.0", "tag": "v0.1.0"}],
        {"version": field("string", "bc-calc version.", ["0.1.0"], pattern=SEMVER_PATTERN),
         "tag": field(["string", "null"], "bc-calc git tag pinned by bc-counters.",
                      ["v0.1.0"])},
        nullable=True)
    return obj("Provenance of the inputs (CLAUDE.md A2).", [{"bc_calc": None}],
               {"bc_dataset": dataset, "bc_calc": calc})


def label_def() -> dict[str, Any]:
    props = {"field": field("string", "Dotted path of the field the label applies to.",
                            ["profiles[].enemies[].hp_base"])}
    props.update(status_props("the field"))
    props["basis"] = field("string", "source: read from an input; derived: computed from "
                           "sources; modeled: a heuristic or forecast.", ["source"],
                           enum=BASES)
    props["source"] = field("string", "Where the value comes from, in a few words with a "
                            "location.", ["bc-dataset enemy_stats.hp"])
    return obj("Verification label for one field of the profiles (CLAUDE.md A3).",
               [{"field": "profiles[].enemies[].hp_base", "basis": "source"}], props)


def base_doc(title: str, description: str, file_name: str,
             properties: dict[str, Any], defs: dict[str, Any] | None = None,
             required: list[str] | None = None) -> dict[str, Any]:
    doc: dict[str, Any] = {
        "$id": ID_BASE + file_name,
        "$schema": DRAFT,
        "additionalProperties": False,
        "description": description,
        "properties": properties,
        "required": list(properties) if required is None else required,
        "title": title,
        "type": "object",
    }
    if defs:
        doc["$defs"] = defs
    return doc


def header_props() -> dict[str, Any]:
    return {
        "schema_version": schema_version_field(),
        "region": region_field(),
        "game_version": game_version_field(),
        "generated_by": ref("generated_by", "Which tool and version wrote the file.",
                            [{"tool": "bc-counters", "version": "0.1.0"}]),
        "inputs": ref("inputs", "Provenance of the inputs.", [{"bc_calc": None}]),
    }


# Schemas ------------------------------------------------------------------------------

def restrictions_def() -> dict[str, Any]:
    group = obj("One unit group rule.", [{"unit_group_id": 2, "list_type": "deny"}],
                {"unit_group_id": field("integer", "bc-dataset unit_group_id.", [2], minimum=0),
                 "list_type": field("string", "allow: only these units; deny: not these.",
                                    ["deny"], enum=["allow", "deny"]),
                 "unit_ids": array("The group's units (bc-dataset unit_group_members).",
                                   [[289, 300]], {"minimum": 0, "type": "integer"})})
    return obj(
        "The stage's lineup rules at the first crown level, combined as bc-dataset's "
        "ID_SCHEME.md describes (masks intersect, smallest limit, highest minimum, lowest "
        "maximum, every group applies). null when the stage family is not linked to the "
        "game's map numbers. Status single-source (the map link).",
        [None, {"rule_count": 1, "rarity_mask": 6}],
        {"rule_count": field("integer", "Rules that apply at the first crown level.", [1],
                             minimum=0),
         "rarity_mask": field(["integer", "null"], "Allowed rarities: bit k set allows "
                              "units.rarity_code k; null for no rarity rule.", [6, None],
                              minimum=0),
         "deploy_limit": field(["integer", "null"], "Most cats on the field at once; null "
                               "for none. Shown, not modeled.", [10, None], minimum=0),
         "first_row_only": field("boolean", "Only the first lineup row may be deployed; the "
                                 "lineup then has 5 slots.", [False]),
         "cost_min": field(["integer", "null"], "Lowest allowed cost in battle; null for "
                           "none. A stage with a cost rule is not ranked.", [None], "cost"),
         "cost_max": field(["integer", "null"], "Highest allowed cost in battle; null for "
                           "none.", [3000, None], "cost"),
         "unit_groups": array("Unit group rules.", [[]], group)},
        nullable=True)


def stage_profile_def() -> dict[str, Any]:
    spawn = obj(
        "One enemy the stage spawns, merged over its spawn lines (bc-dataset stage_spawns).",
        [{"enemy_id": 2, "boss": False}],
        {"enemy_id": field("integer", "Enemy ID; base data in enemies.json.", [2], minimum=0),
         "spawn_lines": field("integer", "Spawn lines with this enemy.", [1], minimum=1),
         "spawn_count_limited": field("integer", "Sum of spawn_count over lines with a "
                                      "limit.", [3], minimum=0),
         "unlimited": field("boolean", "A line has spawn_count 0 (no limit).", [False]),
         "boss": field("boolean", "A line has boss_code 1 or 2.", [False]),
         "is_enemy_base": field("boolean", "The enemy stands in for the enemy base.", [False]),
         "magnification_hp_pct_max": field("integer", "Highest hit point magnification over "
                                           "the lines, before crowns.", [100], "pct",
                                           minimum=0),
         "magnification_atk_pct_max": field("integer", "Highest attack magnification over the "
                                            "lines, before crowns.", [100], "pct", minimum=0),
         "hp_magnified": field(["integer", "null"], "Hit points at that magnification and "
                               "the first crown level, from bc-calc; null when bc-calc "
                               "refuses (hp_magnified_note).", [400, None], minimum=0),
         "hp_magnified_note": field(["string", "null"], "Why hp_magnified is null: "
                                    "readings_disagree (bc-calc's sources round differently, "
                                    "its Q4), alien_or_starred, or refused.", [None],
                                    enum=[None, "readings_disagree", "alien_or_starred",
                                          "refused"]),
         "earliest_spawn_frames": field(["integer", "null"], "Earliest first spawn over lines "
                                        "that start with the battle; null if every line "
                                        "waits for a trigger.", [0, None], "frames",
                                        minimum=0),
         "waits_for_trigger": field("boolean", "A line waits for a base or cat-deaths "
                                    "trigger, or counts its first spawn from one.", [False])})
    return obj(
        "Threat profile of one stage.", [{"stage_id": "RS-000-00", "rankable": True}],
        {"stage_id": stage_id_field(),
         "stage_family": field("string", "Family code from the stage file name.", ["RS"],
                               pattern="^[A-Z]+$"),
         "stage_name": field(["string", "null"], "Display name, or null when the region has "
                             "none.", ["Rich Cat (Easy)", None]),
         "rankable": field("boolean", "False when a blocking feature of the stage data "
                           "applies. The unmodeled-trait rule (A-5) depends on the weights and "
                           "is applied when ranking.", [True]),
         "warnings": array("Warning codes (messages in src/bc_counters/contract.py).",
                           [["restrictions_crowns_unchecked"]],
                           {"enum": list(WARNING_CODES), "type": "string"}),
         "link": field(["string", "null"], "single-source when bc-dataset links the family "
                       "to the game's map numbers (its D-44); null when it does not.",
                       ["single-source", None], enum=["single-source", None]),
         "star_count": field(["integer", "null"], "Crown levels of the map (bc-dataset "
                             "stage_maps.star_count); null when not linked.", [1, None],
                             minimum=1),
         "restrictions": ref("restrictions", "Lineup rules, or null.", [None]),
         "time_limit_min": field("integer", "Time limit; 0 means none.", [0], "min",
                                 minimum=0),
         "enemy_base_hp": field("integer", "Hit points of the enemy base.", [20000],
                                minimum=0),
         "enemy_base_enemy_id": field(["integer", "null"], "Enemy standing in for the base.",
                                      [None], minimum=0),
         "max_enemies": field("integer", "Most enemies at once, raw value.", [8], minimum=0),
         "stage_width": field("integer", "Length of the battlefield, as stored.", [3200],
                              minimum=0),
         "spawns": array("Enemies the stage spawns, by enemy_id, without late filler.", [[]],
                         spawn, minItems=1),
         "late_spawns": array(
             "Late filler left out of spawns and the threat (D-59): non-boss spawn lines "
             "whose first spawn, counted from the start of the battle, is at 27000 frames (15 "
             "minutes) or later, by enemy. An enemy can also be in spawns through its other "
             "lines. A modeled rule.", [[]],
             obj("One enemy left out.", [{"enemy_id": 21, "first_spawn_frames": 27000}],
                 {"enemy_id": field("integer", "Enemy ID.", [21], minimum=0),
                  "first_spawn_frames": field("integer", "Earliest first spawn of its late "
                                              "lines.", [27000], "frames", minimum=0),
                  "spawn_lines": field("integer", "Late lines of this enemy.", [1],
                                       minimum=1)}))})


def stage_family() -> dict[str, Any]:
    props = header_props()
    props.update({
        "stage_family": field("string", "The family code.", ["RS"], pattern="^[A-Z]+$"),
        "label_en": field(["string", "null"], "battlecatsinfo's English label for the family "
                          "(bc-dataset stage_families; single-source community label).",
                          ["Special Stages"]),
        "label_ja": field(["string", "null"], "battlecatsinfo's Japanese label.",
                          ["イベントステージ"]),
        "labels": array("Verification label of each field.", [[]],
                        ref("label", "One label.", [{"field": "profiles[].spawns[]"}])),
        "profiles": array("Threat profiles, sorted by stage_id.", [[]],
                          ref("profile", "One stage.", [{"stage_id": "RS-000-00"}]))})
    return base_doc(
        "Stage threat profiles of one family",
        "site/data/<region>/stages/<FAMILY>.json: what each stage throws at the player, from "
        "bc-dataset and bc-calc. basis: source and derived (see labels).",
        "stage_family.schema.json", props,
        defs={"generated_by": generated_by_def(), "inputs": inputs_def(),
              "label": label_def(), "profile": stage_profile_def(),
              "restrictions": restrictions_def()})


def stage_index() -> dict[str, Any]:
    fam = obj("One stage family.", [{"stage_family": "RS", "linked": True}],
              {"stage_family": field("string", "Family code.", ["RS"], pattern="^[A-Z]+$"),
               "label_en": field(["string", "null"], "battlecatsinfo's English label.",
                                 ["Special Stages"]),
               "label_ja": field(["string", "null"], "battlecatsinfo's Japanese label.",
                                 ["イベントステージ"]),
               "linked": field("boolean", "bc-dataset links the family to map numbers.",
                               [True]),
               "stage_count": field("integer", "Stages in the family.", [10], minimum=1)})
    stage = obj("One stage.", [{"stage_id": "RS-000-00", "rankable": True}],
                {"stage_id": stage_id_field(),
                 "stage_name": field(["string", "null"], "Display name, or null.",
                                     ["Rich Cat (Easy)"]),
                 "stage_family": field("string", "Family code.", ["RS"], pattern="^[A-Z]+$"),
                 "rankable": field("boolean", "False when a warning replaces the ranking at "
                                   "the default weights (the stage's blocking features, or "
                                   "half or more of the threat in unmodeled traits).", [True])})
    props = header_props()
    props["families"] = array("Families, sorted by code.", [[]], fam)
    props["stages"] = array("Stages, sorted by stage_id.", [[]], stage)
    return base_doc("Stage index", "site/data/<region>/stage_index.json: the stage search "
                    "list.", "stage_index.schema.json", props,
                    defs={"generated_by": generated_by_def(), "inputs": inputs_def()})


def enemies() -> dict[str, Any]:
    enemy = obj("One enemy (bc-dataset enemies, enemy_stats, enemy_abilities, names).",
                [{"enemy_id": 2, "traits": ["traitless"]}],
                {"enemy_id": field("integer", "Enemy ID.", [2], minimum=0),
                 "enemy_name": field(["string", "null"], "Display name, or null.",
                                     ["Those Guys", None]),
                 "traits": traits_field("Traits (bc-dataset enemies.trait_*)."),
                 "star_code": field("integer", "Star treasure multiplier code (bc-dataset "
                                    "enemies.star_code; 0 none).", [0], minimum=0),
                 "abilities": array("Ability keys (bc-dataset enemy_abilities).",
                                    [["freeze_immune"]], {"type": "string"}),
                 "hp_base": field("integer", "Hit points at 100% magnification.", [200],
                                  minimum=0),
                 "range": field("integer", "Standing range.", [110], minimum=0),
                 "speed": field("integer", "Movement speed as stored.", [10], minimum=0),
                 "knockbacks": field("integer", "Knockbacks while losing its hit points.",
                                     [1], minimum=0)})
    props = header_props()
    props["enemies"] = array("Every enemy, sorted by enemy_id.", [[]], enemy)
    return base_doc("Enemies", "site/data/<region>/enemies.json: base data of every enemy. "
                    "basis: source.", "enemies.schema.json", props,
                    defs={"generated_by": generated_by_def(), "inputs": inputs_def()})


def units() -> dict[str, Any]:
    tier_entry = obj(
        "bc-calc numbers at one level tier; null when the tier is above the unit's caps or "
        "bc-calc's readings disagree there.", [None, {"hp": 1500}],
        {"base_level": field("integer", "Base level used.", [30], "level", minimum=1),
         "plus_level": field("integer", "Plus level used.", [0], "level", minimum=0),
         "hp": field("integer", "Hit points (bc-calc cat_hp).", [1500], minimum=0),
         "damage_base": field("integer", "Damage of one attack against a trait-less "
                              "hypothetical enemy (bc-calc burst).", [1200], minimum=0),
         "damage_by_trait": field("object", "Trait to damage of one attack against an enemy "
                                  "with that one trait, only where it differs from "
                                  "damage_base.", [{"metal": 1}],
                                  additionalProperties={"minimum": 0, "type": "integer"},
                                  propertyNames={"enum": TRAITS})},
        nullable=True)
    unit = obj(
        "Profile of one unit form.", [{"unit_id": 0, "form": 0, "scored": True}],
        dict(unit_ref_props(), **{
            "unit_name": field(["string", "null"], "Display name, or null.", ["Cat", None]),
            "deployable": field("boolean", "False for a unit another cat summons in battle "
                                "(config/summon_units.yml, D-40); it is never placed in a "
                                "lineup.", [True]),
            "summoned_by": array("[unit_id, form] pairs that summon this unit; empty for most.",
                                 [[], [[824, 0]]], {"items": {"minimum": 0, "type": "integer"},
                                                    "maxItems": 2, "minItems": 2,
                                                    "type": "array"}),
            "rarity_code": field("integer", "bc-dataset units.rarity_code.", [0], minimum=0),
            "max_level": field("integer", "Base level cap (bc-dataset).", [20], "level",
                               minimum=1),
            "max_plus_level": field("integer", "Plus level cap (bc-dataset).", [90], "level",
                                    minimum=0),
            "cost_eoc1_raw": field("integer", "Stored deploy cost; the cost in battle is "
                                   "UNKNOWN (bc-dataset OQ-3).", [50], "cost", minimum=0),
            "recharge_frames": field("integer", "Recharge time.", [150], "frames", minimum=0),
            "range": field("integer", "Standing range.", [140], minimum=0),
            "speed": field("integer", "Movement speed as stored.", [10], minimum=0),
            "knockbacks": field("integer", "Knockbacks while losing its hit points.", [3],
                                minimum=0),
            "target_traits": traits_field("Traits the form targets (bc-dataset targets_*)."),
            "abilities": array("Ability keys (bc-dataset unit_form_abilities).",
                               [["strong_against"]], {"type": "string"}),
            "crowd_control": array(
                "Its freeze, slow and knockback abilities, with their chance (bc-dataset).",
                [[{"ability": "freeze", "chance_pct": 30}]],
                obj("One crowd-control ability.", [{"ability": "freeze", "chance_pct": 30}],
                    {"ability": field("string", "Ability key.", ["freeze"],
                                      enum=["freeze", "slow", "knockback"]),
                     "chance_pct": field(["integer", "null"], "Chance in percent; null when "
                                         "bc-dataset gives none (counted as always).", [30],
                                         "pct", minimum=0, maximum=100)})),
            "offensive_traits": traits_field("Traits it deals more damage to, by bc-calc's "
                                             "numbers (damage_by_trait above damage_base)."),
            "defensive_traits": traits_field("Targeted traits it takes less damage from "
                                             "(resistant or insanely_tough; bc-dataset)."),
            "scored": field("boolean", "False when bc-calc refuses the form; it is then "
                            "listed as not scored on every result (docs/DECISIONS.md D-31).",
                            [True]),
            "not_scored_abilities": array("Abilities behind the refusal.", [[], ["wave"]],
                                          {"type": "string"}),
            "not_scored_reason": field(["string", "null"], "unmodeled_ability, "
                                       "critical_hit_flags (bc-dataset has no per-hit flags), "
                                       "readings_disagree, refused, or null when scored.",
                                       [None], enum=[None, "unmodeled_ability",
                                                     "critical_hit_flags",
                                                     "readings_disagree", "refused"]),
            "not_scored_detail": field(["string", "null"], "bc-calc's own message.", [None]),
            "attack_cycle_lower_bound_frames": field(
                ["integer", "null"], "Lower bound on the time from one attack to the next: "
                "bc-calc's attack interval with no backswing. basis: modeled.", [37, None],
                "frames", minimum=0),
            "tiers": field("object", "Tier id to the numbers at that tier; empty when not "
                           "scored.", [{}], additionalProperties={"$ref": "#/$defs/tier"}),
        }))
    tier = obj("One level tier.", [{"tier_id": "lv30", "level": 30}],
               {"tier_id": field("string", "Tier id.", ["lv30"], pattern="^lv[0-9]+$"),
                "level": field("integer", "Total level (base plus plus level).", [30],
                               "level", minimum=1)})
    props = header_props()
    props["level_tiers"] = array("The level tiers.", [[]], tier)
    props["treasures"] = obj("Treasure values used (a modeled assumption: bc-calc's maximum "
                             "for attack and health, no fruit).", [{"attack": 300}],
                             {"attack": field("integer", "Attack treasure.", [300]),
                              "health": field("integer", "Health treasure.", [300])})
    props["labels"] = array("Verification label of each field.", [[]],
                            ref("label", "One label.", [{"field": "units[].range"}]))
    props["units"] = array("Every form, sorted by unit_id then form.", [[]], unit)
    return base_doc("Unit profiles (units.json)", "site/data/<region>/units.json: what each "
                    "form offers, from bc-dataset and bc-calc v0.1.0.", "units.schema.json",
                    props, defs={"generated_by": generated_by_def(), "inputs": inputs_def(),
                                 "label": label_def(), "tier": tier_entry})


def lineup_result() -> dict[str, Any]:
    unit = obj("A unit form.", [{"unit_id": 0, "form": 0}], unit_ref_props())
    reason = obj(
        "One reason, built from a template with real numbers.",
        [{"template_id": "damage", "text": "About 120 damage per attack.", "numbers": {}}],
        {"template_id": field("string", "Template (docs/HOW_IT_WORKS.md).", ["damage"],
                              enum=["level", "damage", "anti_trait", "defense_trait",
                                    "frontline", "range", "crowd_control", "economy",
                                    "cycle"]),
         "text": field("string", "The reason in plain words.",
                       ["About 120 damage per attack."]),
         "numbers": field("object", "The numbers in the text, by name.", [{"hp": 1500}],
                          additionalProperties={"type": ["number", "string"]})})
    slot = obj(
        "One slot.", [{"row": 1, "position": 1, "unit_id": 0, "form": 0}],
        dict({"row": field("integer", "Row, 1 or 2 (2 rows of 5, single-source).", [1],
                           minimum=1, maximum=2),
              "position": field("integer", "Position in the row, 1 to 5.", [1], minimum=1,
                                maximum=5)},
             **unit_ref_props(),
             **{"unit_name": field(["string", "null"], "Display name, or null.", ["Cat"]),
                "level_tier": field("string", "Tier used.", ["lv30"], pattern="^lv[0-9]+$"),
                "roles": array("Role labels (numeric rules, docs/HOW_IT_WORKS.md).",
                               [["damage"]], {"enum": ["damage", "frontline", "long range",
                                                       "economy", "crowd control",
                                                       "anti-trait"], "type": "string"}),
                "close_call": field("boolean", "True when the best owned form of another cat "
                                    "for this slot came within close_call_pct percent of "
                                    "this one's pick gain (a near-tie, D-53, D-57). basis: "
                                    "modeled.",
                                    [False]),
                "over_role_limit": field("boolean", "True when every cat left had a main role "
                                         "that already held max_same_role slots, so this "
                                         "slot took the best cat left regardless of role "
                                         "(fill with the next best, docs/DECISIONS.md D-71). "
                                         "basis: modeled.", [False]),
                "runner_up": obj("The best form of a different cat for this slot at that "
                                 "pick, never another form of the picked cat (a lineup holds "
                                 "one form per cat, single-source; D-57), or null when there "
                                 "was none.", [None],
                                 dict(unit_ref_props(), unit_name=field(
                                     ["string", "null"], "Display name, or null.", [None])),
                                 nullable=True),
                "reasons": array("Why this form is here.", [[]], reason)}))
    coverage = obj(
        "How one trait group is covered.", [{"trait": "red", "share_pct": 50.0}],
        {"trait": field("string", "The trait.", ["red"], enum=TRAITS),
         "share_pct": field("number", "Share of the threat (modeled weights).", [50.0], "pct",
                            minimum=0, maximum=100),
         "covered_by": array("Forms with a damage or defense bonus against it.", [[]], unit),
         "modeled": field("boolean", "False for traits whose counters are not modeled.",
                          [True])})
    swap = obj(
        "One single swap and what it does to the score.", [{"new_rank": None}],
        {"swap_out": ref("unit", "Form taken out.", [{"unit_id": 0, "form": 0}]),
         "swap_in": ref("unit", "Owned form put in.", [{"unit_id": 1, "form": 0}]),
         "score": field("number", "Score of the changed lineup.", [1.5]),
         "new_rank": field(["integer", "null"], "Rank the changed lineup would take, or null "
                           "below the top three.", [2, None], minimum=1, maximum=3),
         "note": field("string", "Plain explanation.", ["Score 2.1 becomes 1.9."])})
    lineup = obj(
        "One ranked lineup.", [{"rank": 1, "score": 2.5}],
        {"rank": field("integer", "Rank, 1 is best.", [1], minimum=1, maximum=3),
         "score": field("number", "Lineup value (docs/HOW_IT_WORKS.md). basis: modeled.",
                        [2.5]),
         "close_call": field("boolean", "True when the next-ranked lineup's value is within "
                             "close_call_pct percent of this one (a near-tie, A-6). Always "
                             "false for the last lineup. basis: modeled.", [False]),
         "slots": array("The slots.", [[]], slot, maxItems=10),
         "coverage": array("Coverage of the stage's trait groups.", [[]], coverage),
         "weak_points": array("Weak points, in plain words.", [[]], {"type": "string"}),
         "sensitivity": array("Best single swaps (rank 1 only).", [[]], swap, maxItems=3)})
    not_scored = obj(
        "An owned form that is not scored (docs/DECISIONS.md D-31).",
        [{"unit_id": 59, "form": 2, "abilities": ["wave"]}],
        dict(unit_ref_props(), **{
            "unit_name": field(["string", "null"], "Display name, or null.", [None]),
            "abilities": array("Ability names behind the refusal (empty when the reason is "
                               "readings_disagree).", [["wave"]], {"type": "string"})}))
    excluded = obj("An owned form the stage's rules do not allow.",
                   [{"unit_id": 0, "form": 0, "reason": "rarity"}],
                   dict(unit_ref_props(), reason=field(
                       "string", "rarity or unit_group (the stage's rules), or summon_only (a "
                       "unit another cat summons, D-40).", ["rarity"],
                       enum=["rarity", "unit_group", "summon_only"])))
    warning = obj("One warning.", [{"code": "timed_stage", "blocks_ranking": True}],
                  {"code": field("string", "Warning code.", ["timed_stage"],
                                 enum=list(WARNING_CODES)),
                   "message": field("string", "Message shown to people.", ["..."]),
                   "blocks_ranking": field("boolean", "True when it replaces the ranking.",
                                           [True])})
    props = {
        "schema_version": schema_version_field(),
        "disclaimer": field("string", "Shown on every result (spec section 6).", [DISCLAIMER],
                            const=DISCLAIMER),
        "release_label": field("string", "beta until a human has filled and reviewed the "
                               "benchmark.", ["beta"], enum=["beta"]),
        "basis": field("string", "Always modeled.", ["modeled"], const="modeled"),
        "status": field("string", "Always heuristic.", ["heuristic"], const="heuristic"),
        "region": region_field(),
        "game_version": game_version_field(),
        "stage_id": stage_id_field(),
        "stage_name": field(["string", "null"], "Display name, or null.", ["Rich Cat (Easy)"]),
        "generated_by": ref("generated_by", "Which tool and version.", [{"tool": "bc-counters"}]),
        "inputs": ref("inputs", "Provenance of the inputs.", [{"bc_calc": None}]),
        "settings": obj("Settings used.", [{"wallet_level": 5}],
                        {"wallet_level": field("integer", "Wallet setting 1 to 10 (a modeled "
                                               "knob, not a game level; OQ-8).", [5],
                                               minimum=1, maximum=10),
                         "default_level_tier": field("string", "Tier for forms with no "
                                                     "level given.", ["lv30"],
                                                     pattern="^lv[0-9]+$")}),
        "weights": field("object", "The model constants used, by id (config/weights.yml).",
                         [{"offense": 1.0}], additionalProperties={"type": "number"}),
        "owned": obj("What happened to the owned forms.", [{"forms_given": 2}],
                     {"mode": field("string", "Which owned set the result assumed: "
                                    "own_everything (every deployable form with a name in the "
                                    "region), typical_collection (those of rarity Normal to "
                                    "Super Rare, D-63) or owned_list (an owned.json or a "
                                    "typed list). The first two are assumptions "
                                    "(docs/DECISIONS.md D-73).", ["owned_list"],
                                    enum=list(OWNED_MODE_TEXTS)),
                      "forms_given": field("integer", "Owned forms given.", [2], minimum=0),
                      "forms_missing_from_data": array("Forms this data version lacks; "
                                                       "ignored (DECISIONS I-9).", [[]], unit),
                      "forms_excluded": array("Forms the stage's rules exclude.", [[]],
                                              excluded)}),
        "restrictions": ref("restrictions", "The stage's lineup rules, or null.", [None]),
        "ranked": field("boolean", "False when a warning replaces the ranking.", [True]),
        "warnings": array("Warnings.", [[]], warning),
        "lineups": array("Up to three ranked lineups.", [[]], lineup, maxItems=3),
        "not_scored": array("Owned forms not scored, with the ability names.", [[]],
                            not_scored),
        "not_modeled": array("What the model ignores, shown with every result.",
                             [["Combos, talents and orbs."]], {"type": "string"}, minItems=1),
        "data_credit": field("string", "The credit BCData's maintainer asked for, in his "
                             "words, for the game data behind the result (docs/DECISIONS.md "
                             "D-67, D-74).", [DATA_CREDIT], const=DATA_CREDIT),
    }
    return base_doc(
        "Lineup result",
        "What `bc-counters stage --json` prints and the site shows: up to three ranked lineups "
        "for one stage and one owned set. basis: modeled; status: heuristic.",
        "lineup_result.schema.json", props,
        defs={"generated_by": generated_by_def(), "inputs": inputs_def(), "unit": unit,
              "restrictions": restrictions_def()})


def weights() -> dict[str, Any]:
    weight = obj(
        "One constant of the model, shown as a slider in the site.",
        [{"id": "trait_coverage", "value": 1.0}],
        {"id": field("string", "Stable id.", ["trait_coverage"], pattern="^[a-z][a-z0-9_]*$"),
         "value": field("number", "Default value.", [1.0]),
         "min": field("number", "Smallest value the slider allows.", [0.0]),
         "max": field("number", "Largest value the slider allows.", [2.0]),
         "step": field("number", "Slider step.", [0.1], exclusiveMinimum=0),
         "unit": field(["string", "null"], "Unit of the value, or null.", [None]),
         "description": field("string", "What the constant does, in plain words.",
                              ["Weight of trait coverage in the lineup score."]),
         "effect": field("string", "How raising it changes results.",
                         ["Raising it favors cats that counter the stage's traits."])})
    return base_doc(
        "Model weights (config/weights.yml)",
        "Every constant of the ranking model (spec section 5). docs/WEIGHTS.md explains each "
        "one. Empty until milestone M2 defines the model.",
        "weights.schema.json",
        {"schema_version": schema_version_field(),
         "weights": array("The constants, sorted by id.", [[]], weight)})


def golden_case() -> dict[str, Any]:
    return base_doc(
        "Golden case",
        "tests/golden/*.yml: one human observation, in the game or on a wiki revision, that "
        "a fact this tool uses must match (CLAUDE.md A1 S4; docs/HUMAN_VERIFICATION.md).",
        "golden_case.schema.json",
        {"schema_version": schema_version_field(),
         "id": field("string", "Case id: G and four digits, same as the file name.",
                     ["G0001"], pattern="^G[0-9]{4}$"),
         "fact": field("string", "Which fact is checked. lineup_slots: number of lineup "
                       "slots; lineup_rows: number of lineup rows; stage_enemy_ids: the set "
                       "of enemy_ids a stage spawns.", ["lineup_slots"],
                       enum=["lineup_slots", "lineup_rows", "stage_enemy_ids"]),
         "kind": field("string", "in-game (a person looked at the game) or wiki (a wiki "
                       "revision).", ["in-game"], enum=["in-game", "wiki"]),
         "region": region_field("Region of the game or wiki page checked."),
         "game_version": game_version_field("Game version seen."),
         "key": field("object", "What the fact is about: {} for lineup facts, {stage_id} "
                      "for stage facts.", [{}, {"stage_id": "RS-000-00"}],
                      additionalProperties=False,
                      properties={"stage_id": stage_id_field()}),
         "expected": field(["integer", "array"], "Value the person saw: an integer for "
                           "lineup facts, a list of enemy_ids for stage_enemy_ids.",
                           [10, [0, 1, 2]], items={"minimum": 0, "type": "integer"}),
         "evidence": field("string", "Wiki revision URL (with oldid), or the steps and a "
                           "screenshot link from the issue.",
                           ["https://battlecats.miraheze.org/w/index.php?oldid=12345"],
                           minLength=1),
         "observed_by": field("string", "GitHub user name of the person, or 'maintainer'.",
                              ["ASM-21"], minLength=1),
         "observed_on": field("string", "Date of the check, YYYY-MM-DD.", ["2026-11-02"],
                              pattern=DATE_PATTERN),
         "notes": field("string", "Anything else, for example a link to the issue.", [""])},
        required=["schema_version", "id", "fact", "kind", "region", "game_version", "key",
                  "expected", "evidence", "observed_by", "observed_on"])


def benchmark() -> dict[str, Any]:
    stage = obj(
        "One stage with the units a wiki revision recommends.",
        [{"stage_id": "RS-000-00", "region": "en"}],
        {"stage_id": stage_id_field(),
         "region": region_field(),
         "game_version": game_version_field("Game version the wiki page describes, if it "
                                            "says; else the version checked."),
         "wiki_url": field("string", "Permanent revision link (index.php with oldid). Only "
                           "the link and unit IDs are stored, never wiki text.",
                           ["https://battlecats.miraheze.org/w/index.php?title=X&oldid=1"],
                           pattern="^https://battlecats\\.miraheze\\.org/w/index\\.php\\?"
                           ".*oldid=[0-9]+"),
         "recommended": array("Units the page recommends, as bc-dataset IDs. Leave out "
                              "form when the page names the unit but not a form; it then "
                              "matches any form.", [[]],
                              obj("A recommended unit or form.", [{"unit_id": 0, "form": 0}],
                                  unit_ref_props(), required=["unit_id"]), minItems=1),
         "checked_by": field("string", "GitHub user name of the person who filled the "
                             "entry.", ["ASM-21"], minLength=1),
         "checked_on": field("string", "Date, YYYY-MM-DD.", ["2026-11-02"],
                             pattern=DATE_PATTERN),
         "notes": field("string", "Anything else.", [""])},
        required=["stage_id", "region", "game_version", "wiki_url", "recommended",
                  "checked_by", "checked_on"])
    return base_doc(
        "Benchmark: known stages",
        "benchmarks/known_stages.yml: human-curated stages with wiki-recommended units. The "
        "tool reports top-K overlap per stage and overall (spec section 8). Filling it is a "
        "human task (docs/HUMAN_VERIFICATION.md).",
        "benchmark.schema.json",
        {"schema_version": schema_version_field(),
         "top_k": field("integer", "How many top-ranked forms are compared with the "
                        "recommendation.", [10], minimum=1, maximum=10),
         "stages": array("The curated stages.", [[]], stage)})


def held_out_candidates() -> dict[str, Any]:
    candidate = obj(
        "One drawn stage, with the stage facts its wiki page must match.",
        [{"stage_id": "RS-152-02", "enemy_base_hp": 400000}],
        {"stage_id": stage_id_field(),
         "stage_name": field("string", "The stage's name in the region's data; the wiki page "
                             "is looked up by it.", ["Ancient Ruins (Insane)"]),
         "enemy_base_hp": field("integer", "Enemy base hit points (bc-dataset "
                                "stages.enemy_base_hp); the page must show the same.",
                                [400000], minimum=0),
         "stage_width": field("integer", "Stage width in game distance units (bc-dataset "
                              "stages.stage_width); the page must show the same.", [4400],
                              minimum=0),
         "max_enemies": field("integer", "Most enemies on the field (bc-dataset "
                              "stages.max_enemies); recorded, not part of the match.", [10],
                              minimum=0)})
    skipped = obj(
        "A candidate the read passed over, with the reason.",
        [{"stage_id": "RS-152-02", "reason": "no_page"}],
        {"stage_id": stage_id_field(),
         "reason": field("string", "no_page: no wiki page found by the stage's name; "
                         "no_match: the page's base hit points or width differ; "
                         "no_strategy_section: the page has no Strategy section; "
                         "no_cat_link: the Strategy section links no cat page.", ["no_page"],
                         enum=["no_page", "no_match", "no_strategy_section", "no_cat_link"]),
         "wiki_url": field(["string", "null"], "Permanent revision link of the page read, or "
                           "null when there is no page, or when the reading did not record "
                           "the page's revision (note then says so).", [None],
                           pattern="^https://battlecats\\.miraheze\\.org/w/index\\.php\\?"
                           ".*oldid=[0-9]+"),
         "checked_on": field("string", "Date, YYYY-MM-DD.", ["2026-11-27"],
                             pattern=DATE_PATTERN),
         "note": field("string", "Optional: what the reading did not record, or anything else "
                       "a later check needs to know about this skip.", [""])},
        required=["stage_id", "reason", "wiki_url", "checked_on"])
    source = obj(
        "The stage index the candidates were drawn from.",
        [{"stage_index": "site/data/en/stage_index.json"}],
        {"stage_index": field("string", "Path of the stage index in this repo.",
                              ["site/data/en/stage_index.json"]),
         "stage_index_sha256": field("string", "sha256 of that file when the candidates were "
                                     "drawn.", ["0" * 64], pattern=SHA256_PATTERN),
         "dataset_commit": field("string", "bc-dataset commit of the data behind it.",
                                 ["f48d1eb15a9b31b4af2dedf1e703b78dd962b180"],
                                 pattern="^[0-9a-f]{40}$"),
         "game_version": game_version_field("Game version of that data.")})
    return base_doc(
        "Benchmark: held-out candidates",
        "benchmarks/held_out_candidates.yml: the pre-registered draw for the held-out "
        "benchmark set (docs/DECISIONS.md D-78). The held-out set is the first held_out_size "
        "candidates, in this order, that pass the selection rule; every candidate the read "
        "passes over is recorded under skipped with its reason.",
        "held_out_candidates.schema.json",
        {"schema_version": schema_version_field(),
         "region": region_field(),
         "seed": field("integer", "Seed of random.Random for the shuffle.", [20261126]),
         "candidate_count": field("integer", "Candidates drawn.", [80], minimum=1),
         "held_out_size": field("integer", "Stages the held-out set takes.", [20], minimum=1),
         "drawn_on": field("string", "Date of the draw, YYYY-MM-DD.", ["2026-11-26"],
                           pattern=DATE_PATTERN),
         "drawn_by": field("string", "Who drew it.", ["suite orchestrator"], minLength=1),
         "source": source,
         "draw_rule": field("string", "How the candidates were drawn, in words "
                            "(tools/benchmark.py draw_candidates does the same).", ["..."]),
         "selection_rule": field("string", "Which candidates enter the held-out set, in "
                                 "words.", ["..."]),
         "candidates": array("The drawn stages, in draw order.", [[]], candidate),
         "skipped": array("Candidates the read passed over, with the reason.", [[]],
                          skipped)})


def fixture_provenance() -> dict[str, Any]:
    table = obj(
        "One table of the fixture.", [{"copied": "subset", "rows": 11}],
        {"copied": field("string", "whole: the release file, byte for byte; subset: the "
                         "header and the selected lines, each byte for byte.", ["subset"],
                         enum=["whole", "subset"]),
         "rows": field("integer", "Data rows in the fixture file.", [11], minimum=0),
         "sha256": field("string", "SHA-256 of the fixture file.", ["0" * 64],
                         pattern=SHA256_PATTERN),
         "release_rows": field("integer", "Rows of the full table, from _versions.", [5025],
                               minimum=0),
         "release_sha256": field("string", "SHA-256 of the full table, from _versions.",
                                 ["0" * 64], pattern=SHA256_PATTERN)})
    return base_doc(
        "Fixture provenance (bc-dataset subset)",
        "fixtures/<name>/PROVENANCE.json: where a small real fixture was cut from, which "
        "rows were kept, and the hash of every file (CLAUDE.md A2 and A5).",
        "fixture_provenance.schema.json",
        {"schema_version": schema_version_field(),
         "kind": field("string", "Always bc-dataset-subset.", ["bc-dataset-subset"],
                       const="bc-dataset-subset"),
         "dataset_repo": field("string", "bc-dataset's repository (bc-calc reads this key).",
                               ["https://github.com/ASM-21/bc-dataset"]),
         "dataset_commit": field("string", "bc-dataset commit that built the release.",
                                 ["04eb5bc61291dfd484d713c318f0d61fb42ffafa"],
                                 pattern="^[0-9a-f]{40}$"),
         "dataset_published": field("boolean", "False while the release is a dev-only zip "
                                    "(docs/DECISIONS.md D-7).", [False]),
         "release_zip": obj("The release zip the fixture was cut from.",
                            [{"name": "bc-dataset-en-14.7.0.zip"}],
                            {"name": field("string", "File name.",
                                           ["bc-dataset-en-14.7.0.zip"]),
                             "sha256": field("string", "SHA-256 of the zip.", ["0" * 64],
                                             pattern=SHA256_PATTERN),
                             "bytes": field("integer", "Size.", [41567044], "bytes",
                                            minimum=0)}),
         "region": region_field(),
         "game_version": game_version_field(),
         "cut_by": field("string", "Script that cut the fixture.",
                         ["tools/cut_dataset_fixture.py"]),
         "selection": obj(
             "Which rows were kept.", [{"stage_ids": ["RS-000-00"], "unit_ids": [0]}],
             {"stage_ids": array("Stages kept, with all their spawn lines.", [["RS-000-00"]],
                                 {"pattern": STAGE_ID_PATTERN, "type": "string"}),
              "unit_ids": array("Units kept, with all their forms.", [[0]],
                                {"minimum": 0, "type": "integer"}),
              "rule": field("string", "The rule in plain words.",
                            ["Enemies spawned by the kept stages; names of kept rows."]),
              "why": field("string", "Why these rows.", ["They cover the edge cases."])}),
         "tables": field("object", "Table name to its record.", [{}],
                         additionalProperties={"$ref": "#/$defs/table"}),
         "notes": array("Plain notes.", [[]], {"type": "string"})},
        defs={"table": table})


def site_provenance() -> dict[str, Any]:
    return base_doc(
        "Site data provenance",
        "site/data/PROVENANCE.json: what built the site's data files, from which inputs, "
        "and the hash of each file (CLAUDE.md section 2).",
        "site_provenance.schema.json",
        {"schema_version": schema_version_field(),
         "generated_by": ref("generated_by", "Which tool and version wrote the files.",
                             [{"tool": "bc-counters"}]),
         "regions": field("object", "Region code to the provenance of its inputs.", [{}],
                          additionalProperties={"$ref": "#/$defs/inputs"},
                          propertyNames={"enum": REGIONS}),
         "files_sha256": field("object", "Path under site/data/ to the SHA-256 of the file.",
                               [{"en/threat_profiles.json": "0" * 64}],
                               additionalProperties={"pattern": SHA256_PATTERN,
                                                     "type": "string"}),
         "notes": array("Plain notes, for example that the data is a fixture build.", [[]],
                        {"type": "string"})},
        defs={"generated_by": generated_by_def(), "inputs": inputs_def()})


def messages_schema() -> dict[str, Any]:
    s = lambda d, ex: field("string", d, [ex])  # noqa: E731
    return base_doc(
        "Model messages and constants", "site/data/messages.json: the contract constants "
        "and texts the browser model reads, written by the build from "
        "src/bc_counters/contract.py and model.py so both copies of the model share them.",
        "messages.schema.json",
        {"schema_version": schema_version_field(),
         "tool_version": s("bc-counters version.", "0.1.0"),
         "disclaimer": field("string", "Shown on every result.", [DISCLAIMER],
                             const=DISCLAIMER),
         "release_label": s("Release label.", "beta"),
         "warning_messages": field("object", "Warning code to message.",
                                   [{"timed_stage": "..."}],
                                   additionalProperties={"type": "string"},
                                   propertyNames={"enum": list(WARNING_CODES)}),
         "blocking_warnings": array("Codes that replace the ranking.", [["timed_stage"]],
                                    {"enum": list(WARNING_CODES), "type": "string"}),
         "global_not_modeled": array("Lines shown in every not-modeled list.",
                                     [["Combos, talents and orbs."]], {"type": "string"}),
         "frames_per_second": field("integer", "Frame rate (bc-calc frames.py).", [30],
                                    "frames"),
         "lineup_rows": field("integer", "Lineup rows (single-source).", [2]),
         "lineup_slots_per_row": field("integer", "Slots per row (single-source).", [5]),
         "traits": array("Trait names in model order.", [["red"]],
                         {"enum": TRAITS, "type": "string"}),
         "unmodeled_traits": array("Traits whose counters are not modeled.", [["witch"]],
                                   {"enum": TRAITS, "type": "string"}),
         "typical_rarity_codes": array("Rarity codes of the typical collection (D-63; an "
                                       "assumption).", [[0, 1, 2, 3]],
                                       {"minimum": 0, "type": "integer"}),
         "unmodeled_block_pct": field("integer", "No ranking when this percent or more of the "
                                      "threat is enemies with an unmodeled trait "
                                      "(docs/DECISIONS.md D-51; modeled).", [50], "pct", minimum=0,
                                      maximum=100),
         "owned_mode_texts": field("object", "Owned-set mode to the line shown on a result; "
                                   "{forms} is the number of forms given (D-73).",
                                   [{"owned_list": "Cats: the {forms} forms in your list."}],
                                   additionalProperties={"type": "string"},
                                   propertyNames={"enum": list(OWNED_MODE_TEXTS)}),
         "over_role_limit_text": s("Line shown on a slot filled over the role limit; {max} is "
                                   "max_same_role (D-71).", OVER_ROLE_LIMIT_TEXT),
         "data_credit": field("string", "BCData's credit sentence (D-67, D-74).", [DATA_CREDIT],
                              const=DATA_CREDIT)})


def summon_units_schema() -> dict[str, Any]:
    entry = obj("One region's list.", [{"game_version": "14.7.0"}],
                {"game_version": game_version_field("Game version the list was derived for."),
                 "bcdata_commit": field("string", "BCData commit read.", ["ce139aac" + "0" * 32],
                                        pattern="^[0-9a-f]{40}$"),
                 "bcdata_folder": field("string", "BCData version folder.", ["14.7.0en"]),
                 "battlecatsinfo_commit": field("string", "battlecatsinfo commit read.",
                                                ["4baf8c1b" + "0" * 32],
                                                pattern="^[0-9a-f]{40}$"),
                 "unit_ids": array("Summon-only unit IDs (BCU's rule).", [[729]],
                                   {"minimum": 0, "type": "integer"}),
                 "both_readings": array("Of those, the ones battlecatsinfo also marks "
                                        "(a consistency check, not a second source).", [[729]],
                                        {"minimum": 0, "type": "integer"}),
                 "bcu_rule_only": array("The ones battlecatsinfo is silent about "
                                        "(single-source).", [[825]],
                                        {"minimum": 0, "type": "integer"}),
                 "battlecatsinfo_only": array(
                     "Units with no file in bcdata_folder (newer than it) that battlecatsinfo "
                     "marks as summoned and whose every form costs 0 in the bc-dataset release "
                     "of game_version (single-source; their summoners are UNKNOWN; "
                     "docs/DECISIONS.md D-66).", [[838]], {"minimum": 0, "type": "integer"}),
                 "release_only": array(
                     "Units with no file in bcdata_folder, named by hand with --release-only, "
                     "whose every form costs 0 in the bc-dataset release of game_version and "
                     "about which battlecatsinfo is silent (single-source, pending a wiki "
                     "check; their summoners are UNKNOWN; docs/DECISIONS.md D-82).", [[887]],
                     {"minimum": 0, "type": "integer"}),
                 "summoned_by": field("object", "Summoned unit ID to [unit_id, form] summoners.",
                                      [{"825": [[824, 0]]}],
                                      additionalProperties={"type": "array"})})
    return base_doc(
        "Summon-only units", "config/summon_units.yml: units another cat summons in battle, "
        "written by tools/summon_units.py (docs/DECISIONS.md D-40).", "summon_units.schema.json",
        {"schema_version": schema_version_field(),
         "regions": field("object", "Region code to its list.", [{}],
                          additionalProperties={"$ref": "#/$defs/entry"},
                          propertyNames={"enum": REGIONS}),
         "history": field("object", "Region code to its earlier lists, keyed by game version "
                          "(kept when the list moves to a newer version, for data such as the "
                          "test fixture that lags the live release; docs/DECISIONS.md D-82).",
                          [{"en": {"15.6.1": {}}}],
                          additionalProperties={"type": "object", "additionalProperties":
                                                {"$ref": "#/$defs/entry"}},
                          propertyNames={"enum": REGIONS})},
        defs={"entry": entry}, required=["schema_version", "regions"])


SCHEMAS = {
    "summon_units.schema.json": summon_units_schema,
    "messages.schema.json": messages_schema,
    "stage_family.schema.json": stage_family,
    "stage_index.schema.json": stage_index,
    "enemies.schema.json": enemies,
    "units.schema.json": units,
    "lineup_result.schema.json": lineup_result,
    "weights.schema.json": weights,
    "golden_case.schema.json": golden_case,
    "benchmark.schema.json": benchmark,
    "held_out_candidates.schema.json": held_out_candidates,
    "fixture_provenance.schema.json": fixture_provenance,
    "site_provenance.schema.json": site_provenance,
}


def render_all() -> dict[str, str]:
    return {name: dumps(build()) for name, build in SCHEMAS.items()}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Write bc-counters' JSON Schemas from tools/gen_schemas.py.",
        epilog="Examples:\n  python tools/gen_schemas.py\n  python tools/gen_schemas.py --check",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--check", action="store_true", help="compare instead of writing")
    args = parser.parse_args(argv)
    stale = []
    for name, text in render_all().items():
        path = SCHEMA_DIR / name
        current = path.read_text(encoding="utf-8") if path.is_file() else None
        if current == text:
            continue
        if args.check:
            stale.append(name)
        else:
            path.write_text(text, encoding="utf-8", newline="\n")
            print(f"wrote schemas/{name}")
    if stale:
        print("gen_schemas: stale schema(s): " + ", ".join(stale) + ". What to do: run "
              "python tools/gen_schemas.py and commit.", file=sys.stderr)
        return 1
    print(f"gen_schemas: ok ({len(SCHEMAS)} schema(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
