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

from tools.stable_json import dumps  # noqa: E402

SCHEMA_DIR = ROOT / "schemas"
DRAFT = "https://json-schema.org/draft/2020-12/schema"
ID_BASE = "https://github.com/ASM-21/bc-counters/schemas/"

# Current version of every schema written here. 0.x while the tool is in beta:
# fields may still change before 1.0.0 (docs/DECISIONS.md D-13).
VERSION = "0.1.0"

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
DISCLAIMER = "Suggestions, not guarantees. This does not simulate the battle."

WARNING_CODES = {
    "alien_enemy": "an enemy has the alien trait; bc-calc does not compute its stats",
    "starred_enemy": "an enemy is a starred alien",
    "timed_stage": "the stage has a time limit, so its triggers count damage, not percent",
    "multi_crown": "the stage has more than one crown difficulty",
    "crowns_unknown": "the inputs do not say how many crowns the stage has",
    "restrictions_unknown": "the inputs do not carry this stage's lineup restrictions",
    "enemy_abilities_unknown": "the inputs do not carry enemy abilities and immunities",
    "unmodeled_trait": "an enemy has a trait whose counters bc-calc does not model",
    "unnamed_enemy": "an enemy has no name in the region's name file",
    "enemy_base_stand_in": "an enemy stands in for the enemy base",
    "cat_deaths_trigger": "a spawn line waits for a number of cat deaths",
    "missing_field": "a field the model needs is missing from the inputs",
    "unparsed_feature": "the stage has a feature this tool cannot read",
}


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
                            ["bc-dataset-en-14.7.0-subset"]),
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


def warning_def() -> dict[str, Any]:
    return obj(
        "One warning about a stage or result. A warning with blocks_ranking true replaces "
        "the ranking with this warning (spec section 5; Andrew's decision 4c of 2026-11-02).",
        [{"code": "timed_stage", "message": "This stage has a time limit.",
          "blocks_ranking": True}],
        {"code": field("string", "Stable warning code. Codes: " + "; ".join(
            f"{k}: {v}" for k, v in WARNING_CODES.items()) + ".", ["timed_stage"],
                       enum=list(WARNING_CODES)),
         "message": field("string", "Plain-language message shown to people.",
                          ["This stage has a time limit."]),
         "blocks_ranking": field("boolean", "True when no lineup is ranked because of this "
                                 "warning.", [True])})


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

def threat_profiles() -> dict[str, Any]:
    enemy = obj(
        "One enemy that the stage spawns, merged over all its spawn lines.",
        [{"enemy_id": 2, "boss": False}],
        {
            "enemy_id": field("integer", "Enemy ID as bc-dataset assigns it (suite contract).",
                              [2], minimum=0),
            "enemy_name": field(["string", "null"], "Display name from bc-dataset's names "
                                "table; null when the region has none.", ["Those Guys", None]),
            "traits": traits_field("Traits of the enemy (bc-dataset enemies.trait_*)."),
            "spawn_lines": field("integer", "How many spawn lines of the stage spawn this "
                                 "enemy.", [1], minimum=1),
            "spawn_count_limited": field("integer", "Sum of spawn_count over the lines that "
                                         "have a limit.", [3], minimum=0),
            "unlimited": field("boolean", "True when at least one line has spawn_count 0 (no "
                               "limit).", [False]),
            "boss": field("boolean", "True when any line has boss_code 1 or 2.", [False]),
            "magnification_hp_pct_max": field("integer", "Highest hit point magnification "
                                              "over the lines, before crowns.", [100], "pct",
                                              minimum=0),
            "magnification_atk_pct_max": field("integer", "Highest attack magnification over "
                                               "the lines, before crowns.", [100], "pct",
                                               minimum=0),
            "hp_base": field("integer", "Hit points at 100% magnification (bc-dataset "
                             "enemy_stats.hp).", [100], minimum=0),
            "hp_magnified": field(["integer", "null"], "Hit points at the highest "
                                  "magnification, from bc-calc; null when bc-calc refuses "
                                  "(see hp_magnified_null_reason).", [400, None], minimum=0),
            "hp_magnified_null_reason": field(["string", "null"], "Why hp_magnified is null, "
                                              "in plain words; null when it has a value.",
                                              [None]),
            "range": field("integer", "Standing range in game distance units (bc-dataset "
                           "enemy_stats.range).", [140], minimum=0),
            "speed": field("integer", "Movement speed as stored (bc-dataset "
                           "enemy_stats.speed).", [5], minimum=0),
            "earliest_spawn_frames": field(["integer", "null"], "Smallest first_spawn_frames "
                                           "over lines that start at the battle start; null "
                                           "when every line waits for a trigger.", [0, None],
                                           "frames", minimum=0),
            "waits_for_trigger": field("boolean", "True when any line waits for a base hit "
                                       "point trigger, a cat deaths trigger, or counts its "
                                       "first spawn from a trigger.", [False]),
        })
    group = obj(
        "Enemies of the stage that share one trait.",
        [{"trait": "red", "share_pct": 50.0}],
        {"trait": field("string", "The trait.", ["red"], enum=TRAITS),
         "enemy_ids": array("Enemies with the trait.", [[2]],
                            {"minimum": 0, "type": "integer"}),
         "share_pct": field("number", "Share of the stage's enemies with this trait, weighted "
                            "as docs/HOW_IT_WORKS.md defines (M2).", [50.0], "pct",
                            minimum=0, maximum=100),
         "modeled": field("boolean", "False when bc-calc does not model this trait's "
                          "counters (witch, eva, colossus, behemoth, sage).", [True])})
    profile = obj(
        "Threat profile of one stage.",
        [{"stage_id": "RS-000-00", "rankable": True}],
        {
            "stage_id": stage_id_field(),
            "stage_family": field("string", "Family code from the stage file name, as "
                                  "bc-dataset publishes it (not named in game terms).",
                                  ["RS"], pattern="^[A-Z]+$"),
            "stage_name": field(["string", "null"], "Display name from bc-dataset's names "
                                "table; null when the region has none.",
                                ["Rich Cat (Easy)", None]),
            "rankable": field("boolean", "False when a warning blocks ranking.", [True]),
            "warnings": array("Warnings for this stage.", [[]], ref(
                "warning", "One warning.", [{"code": "timed_stage"}])),
            "time_limit_min": field("integer", "Time limit; 0 means none (bc-dataset).", [0],
                                    "min", minimum=0),
            "enemy_base_hp": field("integer", "Hit points of the enemy base (bc-dataset).",
                                   [20000], minimum=0),
            "enemy_base_enemy_id": field(["integer", "null"], "Enemy standing in for the "
                                         "base, or null (bc-dataset).", [None], minimum=0),
            "max_enemies": field("integer", "Most enemies at once, raw value (bc-dataset).",
                                 [8], minimum=0),
            "stage_width": field("integer", "Length of the battlefield, as stored "
                                 "(bc-dataset).", [3200], minimum=0),
            "enemies": array("Enemies the stage spawns, by enemy_id.", [[]], enemy),
            "trait_groups": array("Enemies grouped by trait.", [[]], group),
            "enemy_range_max": field(["integer", "null"], "Longest enemy standing range; "
                                     "null when the stage spawns no enemy.", [400]),
            "enemy_range_min": field(["integer", "null"], "Shortest enemy standing range; "
                                     "null when the stage spawns no enemy.", [110]),
            "not_modeled": array("What the model ignores for this stage, in plain words.",
                                 [["Enemy abilities and immunities."]], {"type": "string"}),
        })
    props = header_props()
    props["labels"] = array("Verification label of each profile field.", [[]],
                            ref("label", "One label.", [{"field": "profiles[].stage_id"}]))
    props["profiles"] = array("One threat profile per stage, sorted by stage_id. Empty until "
                              "milestone M2 builds them.", [[]], profile)
    return base_doc(
        "Threat profiles (threat_profiles.json)",
        "site/data/<region>/threat_profiles.json: what each stage throws at the player, "
        "computed offline from bc-dataset (and bc-calc from M2). basis: derived from sources.",
        "threat_profiles.schema.json", props,
        defs={"generated_by": generated_by_def(), "inputs": inputs_def(),
              "warning": warning_def(), "label": label_def()})


def unit_profiles() -> dict[str, Any]:
    damage_props = {
        "versus_traits": traits_field("Traits of the hypothetical enemy the hit is computed "
                                      "against (bc-calc's trait-only enemy)."),
        "damage_per_attack": field("integer", "Damage of one full attack (all hits) from "
                                   "bc-calc.", [1200], minimum=0),
    }
    damage_props.update(status_props("the bc-calc result"))
    profile = obj(
        "Profile of one unit form at one level tier.",
        [{"unit_id": 0, "form": 0, "scored": True}],
        dict(unit_ref_props(), **{
            "unit_name": field(["string", "null"], "Display name from bc-dataset's names "
                               "table; null when the region has none.", ["Cat", None]),
            "level_tier": field("string", "id of the level tier (level_tiers[].tier_id).",
                                ["lv30"]),
            "scored": field("boolean", "False when bc-calc refuses the form because it has an "
                            "ability bc-calc does not model; the form is then listed as not "
                            "scored on every result (Andrew's decision 3 of 2026-11-02).",
                            [True]),
            "not_scored_abilities": array("Abilities that make bc-calc refuse the form; "
                                          "empty when scored.", [[], ["wave"]],
                                          {"type": "string"}),
            "abilities": array("Every ability key of the form (bc-dataset "
                               "unit_form_abilities.ability).", [["strong_against"]],
                               {"type": "string"}),
            "cost_eoc1_raw": field("integer", "Deploy cost as stored (bc-dataset); the cost "
                                   "shown in battle is UNKNOWN (bc-dataset OQ-3).", [50],
                                   "cost", minimum=0),
            "recharge_frames": field("integer", "Recharge time (bc-dataset).", [150],
                                     "frames", minimum=0),
            "range": field("integer", "Standing range (bc-dataset).", [140], minimum=0),
            "speed": field("integer", "Movement speed as stored (bc-dataset).", [10],
                           minimum=0),
            "knockbacks": field("integer", "Knockbacks while losing its hit points "
                                "(bc-dataset).", [3], minimum=0),
            "hp": field(["integer", "null"], "Hit points at the tier's level from bc-calc; "
                        "null when bc-calc refuses.", [1500, None], minimum=0),
            "target_traits": traits_field("Traits the form targets (bc-dataset "
                                          "unit_form_stats.targets_*)."),
            "damage": array("Damage per attack against each trait mix the stage profiles "
                            "use; empty when not scored. No DPS: no input has the attack "
                            "animation length (Andrew's decision 4b).", [[]],
                            obj("Damage against one trait mix.", [{"versus_traits": []}],
                                damage_props)),
            "attack_cycle_lower_bound_frames": field(
                ["integer", "null"], "Lower bound on the time between attacks: the larger "
                "of time_between_attacks_frames and the last hit's foreswing. basis: modeled. "
                "null when not scored.", [30, None], "frames", minimum=0),
            "roles": array("Roles assigned by the numeric rules in docs/HOW_IT_WORKS.md (M2).",
                           [["frontline"]], {"type": "string"}),
        }))
    tier = obj("One level tier the profiles are computed at.",
               [{"tier_id": "lv30", "level": 30, "plus_level": 0}],
               {"tier_id": field("string", "Tier id.", ["lv30"], pattern="^[a-z0-9_]+$"),
                "level": field("integer", "Base level.", [30], "level", minimum=1),
                "plus_level": field("integer", "Plus level.", [0], "level", minimum=0)})
    props = header_props()
    props["level_tiers"] = array("Level tiers the profiles are computed at.", [[]], tier)
    props["labels"] = array("Verification label of each profile field.", [[]],
                            ref("label", "One label.", [{"field": "profiles[].hp"}]))
    props["profiles"] = array("One profile per unit form and level tier, sorted by unit_id, "
                              "form, level_tier. Empty until milestone M2 builds them.", [[]],
                              profile)
    return base_doc(
        "Unit profiles (unit_profiles.json)",
        "site/data/<region>/unit_profiles.json: what each owned form can offer, computed "
        "offline from bc-dataset and bc-calc (from M2).",
        "unit_profiles.schema.json", props,
        defs={"generated_by": generated_by_def(), "inputs": inputs_def(),
              "label": label_def()})


def lineup_result() -> dict[str, Any]:
    unit = obj("A unit form.", [{"unit_id": 0, "form": 0}], unit_ref_props())
    reason = obj(
        "One reason, built from a template with real numbers.",
        [{"template_id": "anti_trait", "text": "Strong against red: 1.5x damage.",
          "numbers": {"multiplier": 1.5}}],
        {"template_id": field("string", "Template the text was built from "
                              "(docs/HOW_IT_WORKS.md, M2).", ["anti_trait"]),
         "text": field("string", "The reason in plain words.",
                       ["Strong against red: 1.5x damage."]),
         "numbers": field("object", "The numbers filled into the template, by name.",
                          [{"multiplier": 1.5}],
                          additionalProperties={"type": ["number", "string", "boolean"]})})
    slot = obj(
        "One slot of a lineup.", [{"row": 1, "position": 1, "unit_id": 0, "form": 0}],
        dict({"row": field("integer", "Lineup row, 1 or 2 (lineup size: 2 rows of 5, "
                           "single-source, docs/DECISIONS.md D-11).", [1], minimum=1,
                           maximum=2),
              "position": field("integer", "Position in the row, 1 to 5.", [1], minimum=1,
                                maximum=5)},
             **unit_ref_props(),
             **{"unit_name": field(["string", "null"], "Display name, or null.", ["Cat"]),
                "roles": array("Roles of the form (numeric rules, M2).", [["frontline"]],
                               {"type": "string"}),
                "reasons": array("Why this form is in the lineup.", [[]], reason)}))
    coverage = obj(
        "How one trait group of the stage is covered.", [{"trait": "red", "share_pct": 50.0}],
        {"trait": field("string", "The trait.", ["red"], enum=TRAITS),
         "share_pct": field("number", "Share of the stage's threat (threat profile).", [50.0],
                            "pct", minimum=0, maximum=100),
         "covered_by": array("Slots whose forms counter the trait.", [[]], unit),
         "modeled": field("boolean", "False when the trait's counters are not modeled.",
                          [True])})
    swap = obj(
        "One single swap that would change the ranking.",
        [{"note": "Swapping changes rank 1 to rank 2."}],
        {"swap_out": ref("unit", "Form taken out.", [{"unit_id": 0, "form": 0}]),
         "swap_in": ref("unit", "Owned form put in.", [{"unit_id": 1, "form": 0}]),
         "new_rank": field(["integer", "null"], "Rank of the changed lineup, or null when it "
                           "falls out of the top three.", [2, None], minimum=1),
         "note": field("string", "Plain explanation.", ["Swapping changes rank 1 to rank 2."])})
    lineup = obj(
        "One ranked lineup.", [{"rank": 1, "score": 0.5}],
        {"rank": field("integer", "Rank, 1 is best.", [1], minimum=1, maximum=3),
         "score": field("number", "Coverage objective value (docs/HOW_IT_WORKS.md, M2). "
                        "basis: modeled.", [0.5]),
         "slots": array("The slots, at most the lineup size.", [[]], slot, maxItems=10),
         "coverage": array("Coverage table against the stage's trait groups.", [[]],
                           coverage),
         "weak_points": array("Weak points of the lineup, in plain words.", [[]],
                              {"type": "string"}),
         "sensitivity": array("Single swaps that would change the ranking.", [[]], swap)})
    not_scored = obj(
        "An owned form that is not scored (Andrew's decision 3 of 2026-11-02).",
        [{"unit_id": 59, "form": 2, "abilities": ["wave"]}],
        dict(unit_ref_props(), **{
            "unit_name": field(["string", "null"], "Display name, or null.", [None]),
            "abilities": array("Ability names bc-calc does not model.", [["wave"]],
                               {"type": "string"}, minItems=1)}))
    props = {
        "schema_version": schema_version_field(),
        "disclaimer": field("string", "Shown on every result (spec section 6).", [DISCLAIMER],
                            const=DISCLAIMER),
        "release_label": field("string", "beta until a human has filled and reviewed the "
                               "benchmark (spec acceptance criterion 9).", ["beta"],
                               enum=["beta"]),
        "basis": field("string", "Always modeled: the ranking is a heuristic.", ["modeled"],
                       const="modeled"),
        "status": field("string", "Always heuristic: no ground truth without simulation.",
                        ["heuristic"], const="heuristic"),
        "region": region_field(),
        "game_version": game_version_field(),
        "stage_id": stage_id_field(),
        "stage_name": field(["string", "null"], "Display name, or null.", ["Rich Cat (Easy)"]),
        "generated_by": ref("generated_by", "Which tool and version wrote the result.",
                            [{"tool": "bc-counters"}]),
        "inputs": ref("inputs", "Provenance of the inputs.", [{"bc_calc": None}]),
        "settings": obj(
            "Settings the result was computed with.", [{"wallet_level": 1}],
            {"wallet_level": field("integer", "Wallet level the user set; a modeled "
                                   "setting, not a game fact (docs/OPEN_QUESTIONS.md OQ-8).",
                                   [1], minimum=1),
             "weights_sha256": field("string", "SHA-256 of the weights used, so a result can "
                                     "be reproduced.", ["0" * 64], pattern=SHA256_PATTERN),
             "default_level_tier": field("string", "Level tier for forms with no level "
                                         "given.", ["lv30"])}),
        "owned": obj(
            "What was done with the owned forms.", [{"forms_given": 2}],
            {"forms_given": field("integer", "Owned forms in the input.", [2], minimum=0),
             "forms_missing_from_data": array(
                 "Owned forms the data version lacks; ignored and listed "
                 "(docs/DECISIONS.md I-9).", [[]], unit)}),
        "ranked": field("boolean", "False when a warning blocks ranking; lineups is then "
                        "empty.", [True]),
        "warnings": array("Warnings for this stage and input.", [[]],
                          ref("warning", "One warning.", [{"code": "timed_stage"}])),
        "lineups": array("Up to three ranked lineups (spec section 1).", [[]], lineup,
                         maxItems=3),
        "not_scored": array("Owned forms that were not scored, with the ability names.", [[]],
                            not_scored),
        "not_modeled": array("What the model ignores, shown with every result.",
                             [["Enemy abilities and immunities."]], {"type": "string"},
                             minItems=1),
    }
    return base_doc(
        "Lineup result",
        "What the CLI prints with --json and the site shows: up to three ranked lineups for "
        "one stage and one owned set, with reasons, coverage, weak points and what is not "
        "modeled. basis: modeled; status: heuristic.",
        "lineup_result.schema.json", props,
        defs={"generated_by": generated_by_def(), "inputs": inputs_def(),
              "warning": warning_def(), "unit": unit})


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


SCHEMAS = {
    "threat_profiles.schema.json": threat_profiles,
    "unit_profiles.schema.json": unit_profiles,
    "lineup_result.schema.json": lineup_result,
    "weights.schema.json": weights,
    "golden_case.schema.json": golden_case,
    "benchmark.schema.json": benchmark,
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
