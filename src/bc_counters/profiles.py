"""Threat profiles (per stage) and unit profiles (per form) from bc-dataset and bc-calc.

This module runs offline (spec section 4). Every game number in a profile is
either read from bc-dataset (basis source) or computed by bc-calc v0.1.0 (basis
derived); the profile never re-implements a formula. Anything bc-calc refuses
is recorded as null with bc-calc's own reason. docs/HOW_IT_WORKS.md explains
each field.

Choices that are not game facts, and so are labeled modeled (docs/DECISIONS.md):
- Treasures: attack and health at bc-calc's default maximum (300), fruit 0.
- Damage is per attack against a hypothetical enemy that has one trait and no
  abilities (a mode bc-calc supports). No DPS: no input has the attack
  animation length (Andrew's decision 4b).
- The attack cycle lower bound is bc-calc's attack interval with the animation
  ending at the last hit (no backswing), so it can only be longer in the game.
- Level tiers: totals 1, 10, 20, 30, 40 and 50, split into base and plus levels
  within the unit's caps.
"""

from __future__ import annotations

from typing import Any

from bc_calc.dataset import Dataset
from bc_calc.errors import BcCalcError, ReadingsDisagree
from bc_calc.model import IGNORED_CAT_ONLY, IGNORED_FOR_DAMAGE, MODELED_CAT_ABILITIES
from bc_calc.query import evaluate

from bc_counters import summons
from bc_counters.contract import BLOCKING_WARNINGS, TRAITS, UNMODELED_TRAITS
from bc_counters.stage_data import StageData

QUERY_VERSION = "1.1.0"
TREASURES = {"attack": 300, "health": 300}
LEVEL_TIERS = (1, 10, 20, 30, 40, 50)
CC_ABILITIES = ("freeze", "slow", "knockback")
# Abilities that make a cat take less damage from its target traits (bc-dataset keys).
DEFENSIVE_TRAIT_ABILITIES = ("resistant", "insanely_tough")
OFFENSIVE_TRAIT_ABILITIES = ("strong_against", "massive_damage", "insane_damage")
# Enemy abilities the ranking uses: immunities to the cats' crowd control.
USED_ENEMY_ABILITIES = tuple(f"{a}_immune" for a in CC_ABILITIES)


def tier_id(level: int) -> str:
    return f"lv{level}"


def _status(result: Any) -> str:
    status = str(getattr(result.status, "value", result.status))
    return status + ("*" if getattr(result, "independence_unproven", False) else "")


def _plain_enemy(traits: list[str]) -> dict[str, Any]:
    return {"name": "hypothetical", "hp": 1, "hits": [{"attack": 1}], "traits": traits,
            "abilities": [], "star": 0}


# Threat profiles -------------------------------------------------------------------------

def combined_restrictions(data: StageData, stage_id: str, star_level: int = 1) -> dict:
    """Combine a stage's rules at one star level as bc-dataset's ID_SCHEME.md describes.

    Rarity masks intersect, the smallest deploy limit wins, first_row_only if any rule
    says so, the highest cost_min and lowest cost_max win, and every named unit group
    applies (allow: only its units; deny: not its units).
    """
    rules = [r for r in data.restrictions.get(stage_id, [])
             if r["star_level"] in (None, star_level)]
    out: dict[str, Any] = {"rule_count": len(rules), "rarity_mask": None, "deploy_limit": None,
                           "first_row_only": False, "cost_min": None, "cost_max": None,
                           "unit_groups": []}
    for r in rules:
        if r["rarity_mask"] is not None:
            out["rarity_mask"] = r["rarity_mask"] if out["rarity_mask"] is None \
                else out["rarity_mask"] & r["rarity_mask"]
        if r["deploy_limit"] is not None:
            out["deploy_limit"] = r["deploy_limit"] if out["deploy_limit"] is None \
                else min(out["deploy_limit"], r["deploy_limit"])
        out["first_row_only"] = out["first_row_only"] or r["first_row_only"]
        if r["cost_min"] is not None:
            out["cost_min"] = r["cost_min"] if out["cost_min"] is None \
                else max(out["cost_min"], r["cost_min"])
        if r["cost_max"] is not None:
            out["cost_max"] = r["cost_max"] if out["cost_max"] is None \
                else min(out["cost_max"], r["cost_max"])
        gid = r["unit_group_id"]
        if gid is not None and all(g["unit_group_id"] != gid for g in out["unit_groups"]):
            group = data.groups[gid]
            out["unit_groups"].append({"unit_group_id": gid, "list_type": group["list_type"],
                                       "unit_ids": sorted(group["unit_ids"])})
    return out


def _enemy_hp(data: StageData, enemy_id: int, mag_hp: int, crown: int) -> tuple[int | None,
                                                                                 str | None]:
    e = data.enemy(enemy_id)
    query = {"schema_version": QUERY_VERSION, "quantity": "enemy_hp",
             "enemy": {"enemy_id": enemy_id, "hp": max(e.hp, 1), "hits": [{"attack": 0}],
                       "traits": list(e.traits), "abilities": list(e.abilities),
                       "star": e.star_code},
             "magnification": {"hp_pct": max(mag_hp, 1), "attack_pct": 100,
                               "crown_pct": crown}}
    if e.hp < 1:
        return 0, None
    try:
        return int(evaluate(query).value), None
    except ReadingsDisagree:
        return None, "readings_disagree"
    except BcCalcError:
        if "alien" in e.traits or e.star_code > 0:
            return None, "alien_or_starred"
        return None, "refused"


def enemy_table(data: StageData) -> list[dict[str, Any]]:
    """The region's enemies: base data the stage profiles refer to by enemy_id."""
    out = []
    for enemy_id in data.enemy_ids():
        e = data.enemy(enemy_id)
        out.append({"enemy_id": enemy_id, "enemy_name": data.enemy_name(enemy_id),
                    "traits": list(e.traits), "star_code": e.star_code,
                    "abilities": list(e.abilities), "hp_base": e.hp, "range": e.range,
                    "speed": e.speed, "knockbacks": e.knockbacks})
    return out


# Late filler lines (docs/DECISIONS.md D-59): a non-boss line whose first spawn, counted
# from the start of the battle, is at or after this many frames (15 minutes at 30 frames
# per second) is left out of the enemy list and the threat and shown as a note. The wiki
# does not list such lines (2026-11-09 check of five stage pages); a modeled rule.
LATE_SPAWN_FRAMES = 27000


def is_late_filler(line: Any) -> bool:
    return (line.first_spawn_frames >= LATE_SPAWN_FRAMES and line.boss_code == 0
            and not line.first_spawn_after_trigger and not line.is_enemy_base)


def counted_lines(lines: list[Any]) -> tuple[list[Any], list[Any]]:
    """(lines the tool counts, late filler lines left out). If every line is late
    filler, all are counted, so a stage never has an empty enemy list."""
    kept = [x for x in lines if not is_late_filler(x)]
    if not kept:
        return list(lines), []
    return kept, [x for x in lines if is_late_filler(x)]


def no_named_unit_allowed(restrictions: dict[str, Any] | None,
                          named_units: dict[int, int] | None) -> bool:
    """True when the stage's rules leave no deployable, named unit of the region (delta
    audit 2, E-8; docs/DECISIONS.md D-72). named_units maps unit_id to rarity_code; None
    (a partial fixture, whose unit list is a subset) never blocks."""
    if not restrictions or named_units is None:
        return False
    from bc_counters.model import restriction_filter
    return not any(restriction_filter({"unit_id": u, "rarity_code": rarity}, restrictions)
                   is None for u, rarity in named_units.items())


def named_deployable_units(data: StageData) -> dict[int, int] | None:
    """unit_id to rarity_code for units with a deployable form that has a name in the
    region (the own-everything set's units, D-40, D-41); None for a partial fixture."""
    if data.partial:
        return None
    summoners, _ = summons.for_data(data.region, data.game_version,
                                    {k: v["cost_eoc1_raw"] for k, v in data.form_stats.items()})
    return {u: data.units[u]["rarity_code"] for (u, f) in sorted(data.form_stats)
            if u not in summoners and data.unit_name(u, f) is not None}


def threat_profile(data: StageData, stage_id: str,
                   named_units: dict[int, int] | None = None) -> dict[str, Any]:
    stage = data.stage(stage_id)
    lines, late = counted_lines(data.spawns(stage_id))
    link = data.maps.get((stage.stage_family, stage.map_index))
    star_count = link["star_count"] if link else None
    crown = link["star_1_magnification_pct"] if link else 100
    codes: list[str] = []

    def warn(code: str) -> None:
        if code not in codes:
            codes.append(code)

    by_enemy: dict[int, list[Any]] = {}
    for line in lines:
        by_enemy.setdefault(line.enemy_id, []).append(line)
    spawns = []
    for enemy_id in sorted(by_enemy):
        el = by_enemy[enemy_id]
        e = data.enemy(enemy_id)
        mag_hp = max(x.magnification_hp_pct for x in el)
        hp, note = _enemy_hp(data, enemy_id, mag_hp, crown)
        starts = [x.first_spawn_frames for x in el if x.base_hp_trigger >= 100
                  and x.cat_deaths_trigger == 0 and not x.first_spawn_after_trigger
                  and not x.is_enemy_base]
        spawns.append({
            "enemy_id": enemy_id, "spawn_lines": len(el),
            "spawn_count_limited": sum(x.spawn_count for x in el if x.spawn_count > 0),
            "unlimited": any(x.spawn_count == 0 for x in el),
            "boss": any(x.boss_code in (1, 2) for x in el),
            "is_enemy_base": any(x.is_enemy_base for x in el),
            "magnification_hp_pct_max": mag_hp,
            "magnification_atk_pct_max": max(x.magnification_atk_pct for x in el),
            "hp_magnified": hp, "hp_magnified_note": note,
            "earliest_spawn_frames": min(starts) if starts else None,
            "waits_for_trigger": len(starts) < len(el),
        })
        if "alien" in e.traits:
            warn("alien_enemy")
        if e.star_code > 0:
            warn("starred_enemy")
        if any(t in UNMODELED_TRAITS for t in e.traits):
            warn("unmodeled_trait")
        if data.enemy_name(enemy_id) is None:
            warn("unnamed_enemy")
    # Alien and starred enemies block the stage even when they come only as late filler
    # (delta audit 2, E-11; docs/DECISIONS.md D-59): the late filler rule leaves lines out
    # of the threat, never out of the reasons a stage cannot be ranked.
    for line in late:
        e = data.enemy(line.enemy_id)
        if "alien" in e.traits:
            warn("alien_enemy")
        if e.star_code > 0:
            warn("starred_enemy")
    if stage.time_limit_min > 0:
        warn("timed_stage")
    if link is None:
        warn("restrictions_crowns_unchecked")
    elif star_count > 1:
        warn("multi_crown")
    restrictions = combined_restrictions(data, stage_id) if link else None
    if restrictions and (restrictions["cost_min"] is not None
                         or restrictions["cost_max"] is not None):
        warn("cost_restriction")
    if no_named_unit_allowed(restrictions, named_units):
        warn("no_named_unit_allowed")
    if any(x.is_enemy_base for x in lines):
        warn("enemy_base_stand_in")
    if any(x.cat_deaths_trigger > 0 for x in lines):
        warn("cat_deaths_trigger")
    return {
        "stage_id": stage_id, "stage_family": stage.stage_family,
        "stage_name": data.stage_name(stage_id),
        "rankable": not any(c in BLOCKING_WARNINGS for c in codes),
        "warnings": codes,
        "link": "single-source" if link else None,
        "star_count": star_count,
        "restrictions": restrictions,
        "time_limit_min": stage.time_limit_min, "enemy_base_hp": stage.enemy_base_hp,
        "enemy_base_enemy_id": stage.enemy_base_enemy_id, "max_enemies": stage.max_enemies,
        "stage_width": stage.stage_width,
        "spawns": spawns,
        "late_spawns": [{"enemy_id": eid,
                         "first_spawn_frames": min(x.first_spawn_frames for x in late
                                                   if x.enemy_id == eid),
                         "spawn_lines": sum(1 for x in late if x.enemy_id == eid)}
                        for eid in sorted({x.enemy_id for x in late})],
    }


# Unit profiles ---------------------------------------------------------------------------

def _split(level: int, unit: dict[str, Any]) -> tuple[int, int] | None:
    base = min(level, unit["max_level"])
    plus = level - base
    return None if plus > unit["max_plus_level"] else (base, plus)


def unit_profile(data: StageData, calc: Dataset, unit_id: int, form: int,
                 seen: dict[str, set[str]] | None = None,
                 summoners: dict[int, list[list[int]]] | None = None) -> dict[str, Any]:
    """One form's profile. seen collects the bc-calc statuses met (hp and damage)."""
    seen = seen if seen is not None else {"hp": set(), "damage": set()}
    stats = data.form_stats[(unit_id, form)]
    unit = data.units[unit_id]
    abilities = data.form_abilities.get((unit_id, form), [])
    names = [a["ability"] for a in abilities]
    targets = [t for t in TRAITS if stats.get(f"targets_{t}")]
    unmodeled = [a for a in names if a not in MODELED_CAT_ABILITIES
                 and a not in IGNORED_FOR_DAMAGE and a not in IGNORED_CAT_ONLY]
    cat = calc.cat(unit_id, form)
    profile: dict[str, Any] = {
        "unit_id": unit_id, "form": form, "unit_name": data.unit_name(unit_id, form),
        "deployable": unit_id not in (summoners or {}),
        "summoned_by": (summoners or {}).get(unit_id, []),
        "rarity_code": unit["rarity_code"], "max_level": unit["max_level"],
        "max_plus_level": unit["max_plus_level"], "cost_eoc1_raw": stats["cost_eoc1_raw"],
        "recharge_frames": stats["recharge_frames"], "range": stats["range"],
        "speed": stats["speed"], "knockbacks": stats["knockbacks"],
        "target_traits": targets, "abilities": names,
        "crowd_control": [{"ability": a["ability"], "chance_pct": a["chance_pct"]}
                          for a in abilities if a["ability"] in CC_ABILITIES],
        "defensive_traits": targets if any(a in names for a in DEFENSIVE_TRAIT_ABILITIES)
        else [],
        "scored": True, "not_scored_abilities": [], "not_scored_reason": None,
        "not_scored_detail": None,
        "attack_cycle_lower_bound_frames": None, "tiers": {},
    }
    try:
        last = max(h["foreswing_frames"] for h in cat["hits"])
        cycle = evaluate({"schema_version": QUERY_VERSION, "quantity": "attack_interval",
                          "cat": dict(cat, attack_animation_frames=last)})
        profile["attack_cycle_lower_bound_frames"] = int(cycle.value)
    except BcCalcError:
        profile["attack_cycle_lower_bound_frames"] = None
    for level in LEVEL_TIERS:
        split = _split(level, unit)
        if split is None:
            profile["tiers"][tier_id(level)] = None
            continue
        base, plus = split
        levels = {"base": base, "plus": plus}
        try:
            hp = evaluate({"schema_version": QUERY_VERSION, "quantity": "cat_hp", "cat": cat,
                           "levels": levels, "treasures": TREASURES})
            damage: dict[str, int] = {}
            statuses = {"hp": {_status(hp)}, "damage": set()}
            for trait in (None,) + TRAITS:
                r = evaluate({"schema_version": QUERY_VERSION, "quantity": "burst",
                              "cat": cat, "levels": levels, "treasures": TREASURES,
                              "enemy": _plain_enemy([] if trait is None else [trait])})
                statuses["damage"].add(_status(r))
                damage["none" if trait is None else trait] = int(r.value)
        except ReadingsDisagree:
            profile["tiers"][tier_id(level)] = None
            continue
        except BcCalcError as exc:
            profile["scored"] = False
            profile["not_scored_abilities"] = unmodeled or (
                ["critical"] if "critical" in names else [])
            profile["not_scored_reason"] = ("unmodeled_ability" if unmodeled else
                                            "critical_hit_flags" if "critical" in names
                                            else "refused")
            profile["not_scored_detail"] = str(exc)
            profile["tiers"] = {}
            break
        seen["hp"] |= statuses["hp"]
        seen["damage"] |= statuses["damage"]
        base_damage = damage["none"]
        profile["tiers"][tier_id(level)] = {
            "base_level": base, "plus_level": plus, "hp": int(hp.value),
            "damage_base": base_damage,
            "damage_by_trait": {t: v for t, v in damage.items()
                                if t != "none" and v != base_damage},
        }
    if profile["scored"] and not any(profile["tiers"].values()):
        profile.update(scored=False, not_scored_reason="readings_disagree",
                       not_scored_detail="bc-calc's sourced readings disagree at every "
                       "level tier.", tiers={})
    if profile["scored"]:
        bonus = set()
        for tier in profile["tiers"].values():
            if tier:
                bonus |= {t for t, v in tier["damage_by_trait"].items()
                          if v > tier["damage_base"]}
        profile["offensive_traits"] = [t for t in TRAITS if t in bonus]
    else:
        profile["offensive_traits"] = []
    return profile


def unit_profiles(data: StageData, calc: Dataset) -> tuple[list[dict[str, Any]],
                                                          dict[str, list[str]]]:
    """Every form's profile, and the bc-calc statuses met for hp and damage."""
    seen: dict[str, set[str]] = {"hp": set(), "damage": set()}
    summoners, _ = summons.for_data(data.region, data.game_version,
                                    {k: v["cost_eoc1_raw"] for k, v in data.form_stats.items()})
    out = [unit_profile(data, calc, u, f, seen, summoners) for (u, f) in sorted(data.form_stats)]
    return out, {k: sorted(v) for k, v in seen.items()}


def threat_profiles(data: StageData) -> list[dict[str, Any]]:
    named = named_deployable_units(data)
    return [threat_profile(data, s, named) for s in data.stage_ids()]
