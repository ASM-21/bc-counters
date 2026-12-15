"""The ranking model: the Python reference that site/app/model.js mirrors exactly.

Input is plain data as it sits in site/data/ (a stage profile, the region's enemy
table, unit profiles), the owned forms, the settings and the weights. Nothing
here reads bc-calc or game files: every game number was computed offline
(bc_counters.profiles). The arithmetic uses only +, -, *, /, comparisons and
floor, in a fixed order, so the JavaScript copy gives the same doubles; the
parity test (tests/test_parity.py) checks this on generated cases.

The model is a heuristic (basis modeled, status heuristic). docs/HOW_IT_WORKS.md
defines every step; docs/WEIGHTS.md every constant.
"""

from __future__ import annotations

import math
from typing import Any

from bc_counters import __version__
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
    UNMODELED_BLOCK_PCT,
    UNMODELED_TRAITS,
    WARNING_MESSAGES,
)

GLOBAL_NOT_MODELED = (
    "The battle itself: timing, walking, knockback, lane positions and player skill.",
    "Combos, talents and orbs.",
    "Waves, surges, barriers, shields, killers, slayers and every other ability bc-calc "
    "does not model.",
    "Damage over time: only damage per attack is used, because no input has the attack "
    "animation length.",
    "Treasures: assumed at maximum for attack and health, with no fruit treasures.",
    "The cost a unit has in battle: only the stored cost is known.",
    "Money, the wallet and worker cat levels: the wallet setting is a heuristic.",
    "When enemies appear: an enemy that only shows up after many minutes counts as much as "
    "one that is there from the start, so a late boss can steer the lineup more than it "
    "should. This stays until the benchmark can test a better rule (docs/DECISIONS.md "
    "D-52).",
    "Summoning: units that only appear when another cat summons them are left out of "
    "lineups. The list is Battle Cats Ultimate's rule read on older game files (en, kr and "
    "tw 14.7.0, jp 15.0.0) and carried over, plus newer units that battlecatsinfo marks as "
    "summoned and that cost 0 in this data, and one newer unit (887) listed on its cost alone, "
    "pending a wiki check; who summons those is unknown (docs/DECISIONS.md D-66, D-82). "
    "The own-everything and typical modes also leave out forms with no name in this "
    "region, which may not be available there.",
)
ROLE_ORDER = ("damage", "frontline", "long range", "economy", "crowd control")
CC_ABILITIES = ("freeze", "slow", "knockback")


def fmt_int(x: float) -> str:
    """Round half up to an integer and print it (same rule in model.js)."""
    return str(int(math.floor(x + 0.5)))


def fmt_1(x: float) -> str:
    """Round half up to one decimal and print it, from integers only (same in model.js)."""
    n = int(math.floor(x * 10 + 0.5))
    sign = "-" if n < 0 else ""
    n = abs(n)
    return f"{sign}{n // 10}.{n % 10}"


def fmt_2(x: float) -> str:
    """Round half up to two decimals and print it, from integers only (same in model.js)."""
    n = int(math.floor(x * 100 + 0.5))
    sign = "-" if n < 0 else ""
    n = abs(n)
    return f"{sign}{n // 100}.{n % 100:02d}"


def pct(share: float) -> str:
    return fmt_int(share * 100)


def close_call_text(slot: dict[str, Any]) -> str | None:
    """The close-call line for a result slot, or None (same text in model.js). The
    runner-up is always another cat, never another form of the picked one (D-57)."""
    ru = slot.get("runner_up")
    if not slot.get("close_call") or ru is None:
        return None
    name = ru["unit_name"] or "(no name)"
    return (f"Close call: another cat, {name} (unit {ru['unit_id']}, form {ru['form']}), was "
            "almost as good for this slot.")


def over_role_limit_text(slot: dict[str, Any], weights: dict[str, float]) -> str | None:
    """The line for a slot filled over the role limit (D-71), or None (same in model.js)."""
    if not slot.get("over_role_limit"):
        return None
    return OVER_ROLE_LIMIT_TEXT.replace("{max}", fmt_int(weights["max_same_role"]))


def owned_mode_text(result: dict[str, Any]) -> str:
    """The line naming the owned set a result assumed (D-73; the site uses the same text)."""
    return OWNED_MODE_TEXTS[result["owned"]["mode"]].replace(
        "{forms}", str(result["owned"]["forms_given"]))


def tier_ids(unit: dict[str, Any]) -> list[str]:
    return [t for t, v in unit["tiers"].items() if v is not None]


def tier_level(tier: str) -> int:
    return int(tier[2:])


def pick_tier(unit: dict[str, Any], level: int) -> str:
    """Highest available tier at or below the level; the lowest tier if none is."""
    available = sorted(tier_ids(unit), key=tier_level)
    below = [t for t in available if tier_level(t) <= level]
    return below[-1] if below else available[0]


def damage_against(tier: dict[str, Any], traits: list[str]) -> int:
    by_trait = tier["damage_by_trait"]
    if "metal" in traits:
        return by_trait.get("metal", tier["damage_base"])
    best = None
    for t in traits:
        d = by_trait.get(t, tier["damage_base"])
        if best is None or d > best:
            best = d
    return tier["damage_base"] if best is None else best


def threat_shares(stage: dict[str, Any], enemies: dict[int, dict[str, Any]],
                  weights: dict[str, float]) -> list[float]:
    """Each spawned enemy's share of the stage's threat: modeled hit points times count."""
    raw = []
    for s in stage["spawns"]:
        e = enemies[s["enemy_id"]]
        count = s["spawn_count_limited"] + (weights["unlimited_spawn_count"]
                                            if s["unlimited"] else 0)
        w = e["hp_base"] * s["magnification_hp_pct_max"] / 100 * count
        if s["boss"]:
            w = w * weights["boss_weight"]
        raw.append(w)
    total = 0.0
    for w in raw:
        total = total + w
    if total <= 0:
        return [1 / len(raw) for _ in raw]
    return [w / total for w in raw]


def unmodeled_share(stage: dict[str, Any], enemies: dict[int, dict[str, Any]],
                    shares: list[float]) -> float:
    """Share of the threat from enemies with a trait whose counters are not scored."""
    share = 0.0
    for s, sh in zip(stage["spawns"], shares, strict=True):
        if any(t in UNMODELED_TRAITS for t in enemies[s["enemy_id"]]["traits"]):
            share = share + sh
    return share


def blocked_by_unmodeled(stage: dict[str, Any], enemies: dict[int, dict[str, Any]],
                         shares: list[float]) -> bool:
    """Andrew's rule of 2026-11-04 (A-5): block at UNMODELED_BLOCK_PCT percent or more."""
    return unmodeled_share(stage, enemies, shares) * 100 >= UNMODELED_BLOCK_PCT


def trait_groups(stage: dict[str, Any], enemies: dict[int, dict[str, Any]],
                 shares: list[float]) -> list[dict[str, Any]]:
    groups = []
    for trait in TRAITS:
        share = 0.0
        found = False
        for s, sh in zip(stage["spawns"], shares, strict=True):
            if trait in enemies[s["enemy_id"]]["traits"]:
                share = share + sh
                found = True
        if found:
            groups.append({"trait": trait, "share": share,
                           "modeled": trait not in UNMODELED_TRAITS})
    return groups


def restriction_filter(unit: dict[str, Any], restrictions: dict[str, Any] | None) -> str | None:
    """Why a form may not be deployed on the stage, or None."""
    if not restrictions:
        return None
    mask = restrictions["rarity_mask"]
    if mask is not None and (mask // (2 ** unit["rarity_code"])) % 2 == 0:
        return "rarity"
    for group in restrictions["unit_groups"]:
        inside = unit["unit_id"] in group["unit_ids"]
        if (group["list_type"] == "allow" and not inside) or \
                (group["list_type"] == "deny" and inside):
            return "unit_group"
    return None


def _candidates(stage, enemies, shares, units, owned, settings, weights, warnings):
    groups = trait_groups(stage, enemies, shares)
    present = [g["trait"] for g in groups if g["modeled"]]
    cands, not_scored, excluded, missing = [], [], [], []
    above_cap = False
    for o in owned:
        unit = units.get((o["unit_id"], o["form"]))
        if unit is None:
            missing.append({"unit_id": o["unit_id"], "form": o["form"]})
            continue
        why = "summon_only" if not unit["deployable"] else \
            restriction_filter(unit, stage["restrictions"])
        if why == "summon_only":
            warnings.append("summon_only_listed")
        if why is not None:
            excluded.append({"unit_id": o["unit_id"], "form": o["form"], "reason": why})
            continue
        if not unit["scored"]:
            not_scored.append({"unit_id": unit["unit_id"], "form": unit["form"],
                               "unit_name": unit["unit_name"],
                               "abilities": unit["not_scored_abilities"]})
            continue
        if o.get("level") is not None:
            level = o["level"] + (o.get("plus_level") or 0)
            if level > unit["max_level"] + unit["max_plus_level"]:
                above_cap = True
            source = "owned"
        else:
            level = tier_level(settings["default_level_tier"])
            source = "default"
        tier_name = pick_tier(unit, level)
        cands.append({"unit": unit, "tier_name": tier_name, "tier": unit["tiers"][tier_name],
                      "level": level, "level_source": source})
    if above_cap:
        warnings.append("level_above_cap")
    for listed in (not_scored, excluded, missing):
        listed.sort(key=lambda x: (x["unit_id"], x["form"]))
    cands.sort(key=lambda c: (c["unit"]["unit_id"], c["unit"]["form"]))
    # Fixed references: every scored form a lineup can hold, at its highest computed tier,
    # so a form's score does not depend on which other forms are owned (no owned form can
    # exceed them). Summon-only forms are left out: their stored cost and recharge of 0
    # are not lineup economics and would make the economy term vanish (Stage 3 audit).
    refs = []
    for key in sorted(units):
        unit = units[key]
        if unit["scored"] and unit["deployable"]:
            name = sorted(tier_ids(unit), key=tier_level)[-1]
            refs.append({"unit": unit, "tier": unit["tiers"][name]})
    for c in refs + cands:
        unit, tier = c["unit"], c["tier"]
        offense = 0.0
        outrange = 0.0
        cc = 0.0
        for s, sh in zip(stage["spawns"], shares, strict=True):
            e = enemies[s["enemy_id"]]
            offense = offense + sh * damage_against(tier, e["traits"])
            if unit["range"] > e["range"]:
                outrange = outrange + sh
            # Freeze, slow and knockback reach only enemies with one of the form's target
            # traits: BCU Entity.processProcs returns early unless traitCompatible
            # (battle/entity/Entity.java lines 1889-1891 and 2341-2353 at 8920447e;
            # single-source, Stage 3 audit).
            targeted = any(t in unit["target_traits"] for t in e["traits"])
            best = 0
            for a in unit["crowd_control"]:
                chance = 100 if a["chance_pct"] is None else a["chance_pct"]
                if targeted and (a["ability"] + "_immune") not in e["abilities"] \
                        and chance > best:
                    best = chance
            cc = cc + sh * best / 100
        c["offense"] = offense
        c["survival"] = tier["hp"] / max(unit["cost_eoc1_raw"], 1)
        c["range_share"] = outrange
        c["cc_share"] = cc
        c["covers"] = [t for t in present
                       if t in unit["offensive_traits"] or t in unit["defensive_traits"]]
    min_cost = min((max(c["unit"]["cost_eoc1_raw"], 1) for c in refs), default=1)
    min_rech = min((max(c["unit"]["recharge_frames"], 1) for c in refs), default=1)
    max_off = max((c["offense"] for c in refs), default=0.0)
    max_surv = max((c["survival"] for c in refs), default=0.0)
    factor = (11 - settings["wallet_level"]) / 10
    for c in cands:
        unit = c["unit"]
        off_n = c["offense"] / max_off if max_off > 0 else 0.0
        surv_n = c["survival"] / max_surv if max_surv > 0 else 0.0
        econ = (min_cost / max(unit["cost_eoc1_raw"], 1)
                + min_rech / max(unit["recharge_frames"], 1)) / 2
        raw = (off_n, surv_n, c["range_share"], econ, c["cc_share"])
        weighted = (weights["offense"] * off_n, weights["survivability"] * surv_n,
                    weights["range"] * c["range_share"], weights["economy"] * factor * econ,
                    weights["crowd_control"] * c["cc_share"])
        score = 0.0
        for w in weighted:
            score = score + w
        c["score"] = score
        primary = 0
        for i in range(1, len(weighted)):
            if weighted[i] > weighted[primary]:
                primary = i
        c["primary_role"] = ROLE_ORDER[primary]
        roles = [ROLE_ORDER[i] for i in range(len(raw)) if raw[i] >= weights["role_threshold"]]
        if c["covers"]:
            roles.append("anti-trait")
        c["roles"] = roles
    return cands, groups, not_scored, excluded, missing


def lineup_value(picks: list[dict[str, Any]], groups: list[dict[str, Any]],
                 weights: dict[str, float]) -> float:
    total = 0.0
    for c in picks:
        total = total + c["score"]
    for g in groups:
        if g["modeled"] and any(g["trait"] in c["covers"] for c in picks):
            total = total + weights["coverage"] * g["share"]
    return total


def _step(cands, groups, weights, picks, banned, capped):
    """One greedy step: (best, its gain, runner-up, its gain). With capped, a form whose
    main role already holds max_same_role picks is skipped (the diversity rule)."""
    units = {c["unit"]["unit_id"] for c in picks}
    best, best_gain = None, None
    runner, runner_gain = None, None
    for c in cands:
        if c["unit"]["unit_id"] in banned or c["unit"]["unit_id"] in units:
            continue
        if capped and sum(1 for p in picks if p["primary_role"] == c["primary_role"]) \
                >= weights["max_same_role"]:
            continue
        gain = c["score"]
        for g in groups:
            if g["modeled"] and g["trait"] in c["covers"] and \
                    not any(g["trait"] in p["covers"] for p in picks):
                gain = gain + weights["coverage"] * g["share"]
        if best_gain is None or gain > best_gain:
            if best is not None and best["unit"]["unit_id"] != c["unit"]["unit_id"]:
                runner, runner_gain = best, best_gain
            best, best_gain = c, gain
        elif c["unit"]["unit_id"] != best["unit"]["unit_id"] and \
                (runner_gain is None or gain > runner_gain):
            runner, runner_gain = c, gain
    return best, best_gain, runner, runner_gain


def greedy(cands, groups, weights, size, banned, meta=None):
    """Pick forms by marginal gain. meta, if given, receives per pick (gain, runner-up,
    runner-up gain, over the role limit): the runner-up is the best eligible form of a
    different unit at that step, or None. Other forms of the picked unit are never
    runner-ups: a lineup holds one form per unit (single-source, BCU battle/LineUp.java
    lines 165 to 175), so they are not an alternative for the slot (D-57).

    Fill with the next best (D-71, Andrew's decision of 2026-11-26): when no form is left
    under the role limit but slots and forms are, the step is rerun without the limit and
    the pick is marked as over it. Roles only fill up, so once a step needs this, every
    later step does too."""
    picks: list[dict[str, Any]] = []
    while len(picks) < size:
        over = False
        best, best_gain, runner, runner_gain = _step(cands, groups, weights, picks, banned,
                                                     True)
        if best is None:
            over = True
            best, best_gain, runner, runner_gain = _step(cands, groups, weights, picks,
                                                         banned, False)
        if best is None:
            break
        picks.append(best)
        if meta is not None:
            meta.append((best_gain, runner, runner_gain, over))
    return picks


def close_call(higher: float, lower: float | None, weights: dict[str, float]) -> bool:
    """A near-tie: lower is within close_call_pct percent of higher (A-6, modeled)."""
    if lower is None:
        return False
    return higher - lower <= weights["close_call_pct"] / 100 * higher


def _reasons(c, stage, enemies, shares, groups):
    unit, tier = c["unit"], c["tier"]
    where = "from your list" if c["level_source"] == "owned" else "the default"
    out = [{"template_id": "level",
            "text": f"Level {c['level']} ({where}); tier {c['tier_name']} used.",
            "numbers": {"level": c["level"], "tier": c["tier_name"]}},
           {"template_id": "damage",
            "text": f"About {fmt_int(c['offense'])} damage per attack against this stage's "
                    "enemies, weighted by their share of the threat.",
            "numbers": {"damage_per_attack": c["offense"]}}]
    for g in groups:
        t = g["trait"]
        if t in unit["offensive_traits"] and t in c["covers"]:
            out.append({"template_id": "anti_trait",
                        "text": f"Deals {tier['damage_by_trait'].get(t, tier['damage_base'])} "
                                f"per attack to {t} enemies, against {tier['damage_base']} to "
                                f"others; {t} enemies are {pct(g['share'])}% of the threat.",
                        "numbers": {"trait": t, "share": g["share"]}})
        elif t in unit["defensive_traits"] and t in c["covers"]:
            out.append({"template_id": "defense_trait",
                        "text": f"Takes less damage from {t} enemies; they are "
                                f"{pct(g['share'])}% of the threat.",
                        "numbers": {"trait": t, "share": g["share"]}})
    out.append({"template_id": "frontline",
                "text": f"{tier['hp']} hit points for a stored cost of {unit['cost_eoc1_raw']}.",
                "numbers": {"hp": tier["hp"], "cost": unit["cost_eoc1_raw"]}})
    out.append({"template_id": "range",
                "text": f"Range {unit['range']}: longer than {pct(c['range_share'])}% of the "
                        "threat.",
                "numbers": {"range": unit["range"], "share": c["range_share"]}})
    if unit["crowd_control"]:
        out.append({"template_id": "crowd_control",
                    "text": "Has " + ", ".join(
                        f"{a['ability']}" + (f" ({a['chance_pct']}% chance)"
                                             if a["chance_pct"] is not None else "")
                        for a in unit["crowd_control"])
                    + f"; expected effect on {pct(c['cc_share'])}% of the threat (chance "
                      "times the share it targets and that is not immune).",
                    "numbers": {"share": c["cc_share"]}})
    out.append({"template_id": "economy",
                "text": f"Stored cost {unit['cost_eoc1_raw']}, recharge "
                        f"{fmt_1(unit['recharge_frames'] / FRAMES_PER_SECOND)} s.",
                "numbers": {"cost": unit["cost_eoc1_raw"],
                            "recharge_frames": unit["recharge_frames"]}})
    cycle = unit["attack_cycle_lower_bound_frames"]
    if cycle is not None:
        out.append({"template_id": "cycle",
                    "text": f"At least {fmt_1(cycle / FRAMES_PER_SECOND)} s between attacks "
                            "(a modeled lower bound).",
                    "numbers": {"frames": cycle}})
    return out


def _weak_points(picks, stage, enemies, shares, groups, weights, size, over=0):
    out = []
    for g in groups:
        if not g["modeled"]:
            out.append(f"{g['trait']} enemies ({pct(g['share'])}% of the threat): killer and "
                       "slayer abilities are not modeled.")
        elif g["share"] * 100 >= weights["weak_share_pct"] and \
                not any(g["trait"] in c["covers"] for c in picks):
            out.append(f"No cat here has a damage or defense bonus against {g['trait']} "
                       f"enemies ({pct(g['share'])}% of the threat).")
    if picks:
        longest = max(c["unit"]["range"] for c in picks)
        share = 0.0
        count = 0
        for s, sh in zip(stage["spawns"], shares, strict=True):
            if enemies[s["enemy_id"]]["range"] >= longest:
                share = share + sh
                count = count + 1
        if count:
            out.append(f"{count} enemy type(s) ({pct(share)}% of the threat) reach at least "
                       f"range {longest}, the longest in this lineup.")
    if over:
        out.append(f"{over} of {len(picks)} slots hold cats over the role limit: every cat "
                   "left had a main role that already held "
                   f"{fmt_int(weights['max_same_role'])} slots (the diversity rule, "
                   "max_same_role in docs/WEIGHTS.md), so the best cats left were added "
                   "regardless of role.")
    if len(picks) < size:
        # Over-limit filling (D-71) means a lineup is short only when the eligible cats ran
        # out (the banned unit of an alternative aside).
        out.append(f"Only {len(picks)} of {size} slots could be filled from your cats.")
    return out


def _not_modeled(stage, enemies):
    out = list(GLOBAL_NOT_MODELED)
    if stage["link"] is None:
        out.append("This stage family's lineup restrictions and crowns (not linked in "
                   "bc-dataset).")
    r = stage["restrictions"]
    if r and r["deploy_limit"] is not None:
        out.append(f"The limit of {r['deploy_limit']} cats on the field at once.")
    for s in stage["spawns"]:
        e = enemies[s["enemy_id"]]
        extra = [a for a in e["abilities"] if a not in [x + "_immune" for x in CC_ABILITIES]]
        if extra:
            out.append(f"Enemy {e['enemy_name'] or e['enemy_id']}: " + ", ".join(extra) + ".")
    late = stage.get("late_spawns") or []
    if late:
        who = ", ".join(str(enemies[x["enemy_id"]]["enemy_name"] or x["enemy_id"]) for x in late)
        out.append(f"Left out as late filler: the spawns of {who} that first appear only "
                   "after 15 minutes or more; they are not in the threat (docs/DECISIONS.md "
                   "D-59).")
    return out


def rank(stage: dict[str, Any], enemies: dict[int, dict[str, Any]],
         units: dict[tuple[int, int], dict[str, Any]], owned: list[dict[str, Any]],
         settings: dict[str, Any], weights: dict[str, float],
         header: dict[str, Any]) -> dict[str, Any]:
    """The lineup result for one stage (schemas/lineup_result.schema.json)."""
    codes = list(stage["warnings"])
    shares = threat_shares(stage, enemies, weights)
    ranked = stage["rankable"]
    if ranked and blocked_by_unmodeled(stage, enemies, shares):
        codes.append("unmodeled_trait_majority")
        ranked = False
    cands, groups, not_scored, excluded, missing = _candidates(
        stage, enemies, shares, units, owned, settings, weights, codes)
    first_row = bool(stage["restrictions"] and stage["restrictions"]["first_row_only"])
    size = LINEUP_SLOTS_PER_ROW.value if first_row else \
        LINEUP_ROWS.value * LINEUP_SLOTS_PER_ROW.value
    lineups: list[dict[str, Any]] = []
    if ranked:
        first_meta: list = []
        first = greedy(cands, groups, weights, size, set(), first_meta)
        found = [first] if first else []
        metas = [first_meta] if first else []
        for p in first:
            if len(found) >= 3:
                break
            alt_meta: list = []
            alt = greedy(cands, groups, weights, size, {p["unit"]["unit_id"]}, alt_meta)
            keys = {(c["unit"]["unit_id"], c["unit"]["form"]) for c in alt}
            if alt and all(keys != {(c["unit"]["unit_id"], c["unit"]["form"]) for c in f}
                           for f in found):
                found.append(alt)
                metas.append(alt_meta)
        values = [lineup_value(f, groups, weights) for f in found]
        order = sorted(range(len(found)), key=lambda i: (-values[i], i))[:3]
        for rank_no, i in enumerate(order, start=1):
            picks = found[i]
            nxt = values[order[rank_no]] if rank_no < len(order) else None
            lineups.append({
                "rank": rank_no, "score": values[i],
                "close_call": close_call(values[i], nxt, weights),
                "slots": [{"row": 1 + n // LINEUP_SLOTS_PER_ROW.value,
                           "position": 1 + n % LINEUP_SLOTS_PER_ROW.value,
                           "unit_id": c["unit"]["unit_id"], "form": c["unit"]["form"],
                           "unit_name": c["unit"]["unit_name"], "level_tier": c["tier_name"],
                           "roles": c["roles"],
                           "close_call": close_call(metas[i][n][0], metas[i][n][2], weights),
                           "over_role_limit": metas[i][n][3],
                           "runner_up": None if metas[i][n][1] is None else {
                               "unit_id": metas[i][n][1]["unit"]["unit_id"],
                               "form": metas[i][n][1]["unit"]["form"],
                               "unit_name": metas[i][n][1]["unit"]["unit_name"]},
                           "reasons": _reasons(c, stage, enemies, shares, groups)}
                          for n, c in enumerate(picks)],
                "coverage": [{"trait": g["trait"], "share_pct": g["share"] * 100,
                              "covered_by": [{"unit_id": c["unit"]["unit_id"],
                                              "form": c["unit"]["form"]}
                                             for c in picks if g["trait"] in c["covers"]],
                              "modeled": g["modeled"]} for g in groups],
                "weak_points": _weak_points(picks, stage, enemies, shares, groups, weights,
                                            size, sum(1 for m in metas[i] if m[3])),
                "sensitivity": [],
            })
        if lineups:
            best = found[order[0]]
            lineups[0]["sensitivity"] = _sensitivity(best, cands, groups, weights, values)
    warnings = [{"code": c, "message": WARNING_MESSAGES[c], "blocks_ranking": c in
                 BLOCKING_WARNINGS} for c in dict.fromkeys(codes)]
    return dict(header, **{
        "schema_version": SCHEMA_VERSION, "disclaimer": DISCLAIMER,
        "release_label": RELEASE_LABEL, "basis": "modeled", "status": "heuristic",
        "stage_id": stage["stage_id"], "stage_name": stage["stage_name"],
        "generated_by": {"tool": "bc-counters", "version": __version__},
        "settings": {"wallet_level": settings["wallet_level"],
                     "default_level_tier": settings["default_level_tier"]},
        "owned": {"mode": settings["owned_mode"], "forms_given": len(owned),
                  "forms_missing_from_data": missing, "forms_excluded": excluded},
        "restrictions": stage["restrictions"],
        "ranked": ranked, "warnings": warnings, "lineups": lineups,
        "not_scored": not_scored, "not_modeled": _not_modeled(stage, enemies),
        "data_credit": DATA_CREDIT,
    })


def _sensitivity(best, cands, groups, weights, values):
    base = lineup_value(best, groups, weights)
    keys = {(c["unit"]["unit_id"], c["unit"]["form"]) for c in best}
    options = []
    for i, out in enumerate(best):
        units_in = [c["unit"]["unit_id"] for c in best]
        for c in cands:
            if (c["unit"]["unit_id"], c["unit"]["form"]) in keys or \
                    c["unit"]["unit_id"] in units_in:
                continue
            changed = best[:i] + [c] + best[i + 1:]
            options.append((lineup_value(changed, groups, weights), i, out, c))
    options.sort(key=lambda o: (-o[0], o[1], o[3]["unit"]["unit_id"], o[3]["unit"]["form"]))
    result = []
    for value, _, out, c in options[:3]:
        higher = 0
        for v in values:
            if v > value:
                higher = higher + 1
        new_rank = higher + 1 if higher < 3 else None
        result.append({
            "swap_out": {"unit_id": out["unit"]["unit_id"], "form": out["unit"]["form"]},
            "swap_in": {"unit_id": c["unit"]["unit_id"], "form": c["unit"]["form"]},
            "new_rank": new_rank, "score": value,
            "note": f"Score {fmt_2(base)} becomes {fmt_2(value)}"
                    + ("." if value <= base else ", higher than this lineup."),
        })
    return result
