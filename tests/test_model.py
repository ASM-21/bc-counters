"""The ranking model: SYNTHETIC known-answer tests, property tests and edge cases.

Spec section 8 (known answers by construction; properties) and section 9 (edge
cases). Every stage and unit here is SYNTHETIC (tests/synthetic.py): it tests the
model's logic, not game facts. Numbers come from bc-calc on that synthetic data.
"""

import json
import random
from pathlib import Path

import pytest

from bc_counters import owned, service, weights
from bc_counters.errors import InputError
from tests.synthetic import random_owned, write_release

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "fixtures" / "bc-dataset-en-15.6.1-subset"
SETTINGS = {"wallet_level": 5, "default_level_tier": "lv30"}
W, _, _ = weights.load()
STAGE = "SYN-000-00"


def release(tmp_path, enemies, forms, abilities=(), name="rel", **kw):
    spawns = [{"stage_id": STAGE, "enemy_id": e["enemy_id"], "spawn_count": 2}
              for e in enemies]
    stages = kw.pop("stages", [{"stage_id": STAGE}])
    write_release(tmp_path / name, stages=stages, spawns=kw.pop("spawns", spawns),
                  enemies=enemies, forms=forms, abilities=list(abilities), **kw)
    return service.from_dataset(tmp_path / name)


def rank(bundle, owned_list=None, stage=STAGE, settings=SETTINGS, w=W):
    mode = "own_everything" if owned_list is None else "owned_list"
    owned_list = service.all_forms(bundle) if owned_list is None else owned_list
    return service.rank_stage(bundle, stage, owned_list, dict(settings, owned_mode=mode), w)


def first_ids(result):
    return [(s["unit_id"], s["form"]) for s in result["lineups"][0]["slots"]]


def slot_score_order(bundle, ids):
    """Rank by putting each form alone in an owned list (one-slot lineups)."""
    return {i: rank(bundle, [{"unit_id": i[0], "form": i[1]}])["lineups"][0]["score"]
            for i in ids}


# Known answers by construction (spec section 8) --------------------------------------

def test_trait_counter_beats_equal_cat_on_one_trait_stage(tmp_path):
    b = release(tmp_path, [{"enemy_id": 0, "traits": ["red"]},
                           {"enemy_id": 1, "traits": ["red"]}],
                [{"unit_id": 0, "form": 0}, {"unit_id": 1, "form": 0, "targets_red": True}],
                [{"unit_id": 1, "form": 0, "ability": "strong_against"}])
    scores = slot_score_order(b, [(0, 0), (1, 0)])
    assert scores[(1, 0)] > scores[(0, 0)]
    assert first_ids(rank(b))[0] == (1, 0)


def test_long_range_enemies_penalize_short_range_cats(tmp_path):
    b = release(tmp_path, [{"enemy_id": 0, "traits": [], "range": 500}],
                [{"unit_id": 0, "form": 0, "range": 300},
                 {"unit_id": 1, "form": 0, "range": 600}])
    scores = slot_score_order(b, [(0, 0), (1, 0)])
    assert scores[(1, 0)] > scores[(0, 0)]


# Crowd control reaches only enemies with one of the cat's target traits (BCU
# processProcs; Stage 3 audit), so these cats target the enemies' trait.
TARGETED = [{"unit_id": 0, "form": 0, "targets_traitless": True},
            {"unit_id": 1, "form": 0, "targets_traitless": True}]


def test_immunity_removes_crowd_control_credit(tmp_path):
    forms = TARGETED
    freeze = [{"unit_id": 1, "form": 0, "ability": "freeze", "chance_pct": 100}]
    immune = release(tmp_path, [{"enemy_id": 0, "traits": ["traitless"],
                                 "abilities": ["freeze_immune"]}], forms, freeze, name="a")
    s = slot_score_order(immune, [(0, 0), (1, 0)])
    assert s[(1, 0)] == s[(0, 0)]
    open_ = release(tmp_path, [{"enemy_id": 0, "traits": ["traitless"]}], forms, freeze,
                    name="b")
    s = slot_score_order(open_, [(0, 0), (1, 0)])
    assert s[(1, 0)] > s[(0, 0)]


def test_crowd_control_credit_scales_with_chance(tmp_path):
    forms = TARGETED
    abil = [{"unit_id": 0, "form": 0, "ability": "slow", "chance_pct": 20},
            {"unit_id": 1, "form": 0, "ability": "slow", "chance_pct": 80}]
    b = release(tmp_path, [{"enemy_id": 0, "traits": ["traitless"]}], forms, abil)
    s = slot_score_order(b, [(0, 0), (1, 0)])
    assert s[(1, 0)] > s[(0, 0)]


def test_crowd_control_needs_a_target_trait(tmp_path):
    """Stage 3 audit: a cat that freezes red enemies gets no crowd-control credit on a
    stage of traitless enemies, and full credit on a stage of red ones."""
    forms = [{"unit_id": 0, "form": 0}, {"unit_id": 1, "form": 0, "targets_red": True}]
    freeze = [{"unit_id": 1, "form": 0, "ability": "freeze", "chance_pct": 100}]
    other = release(tmp_path, [{"enemy_id": 0, "traits": ["traitless"]}], forms, freeze,
                    name="a")
    s = slot_score_order(other, [(0, 0), (1, 0)])
    assert s[(1, 0)] == s[(0, 0)]
    slot = rank(other, [{"unit_id": 1, "form": 0}])["lineups"][0]["slots"][0]
    assert "crowd control" not in slot["roles"]
    red = release(tmp_path, [{"enemy_id": 0, "traits": ["red"]}], forms, freeze, name="b")
    s = slot_score_order(red, [(0, 0), (1, 0)])
    assert s[(1, 0)] > s[(0, 0)]


# Properties ------------------------------------------------------------------------------

@pytest.fixture(scope="module")
def real():
    return service.from_dataset(FIXTURE)


RANKABLE = ["EX-029-01", "RS-000-00", "RS-130-00", "RC-081-01", "RA-021-00", "L-000-00",
            "EX-051-00", "RC-004-00", "L-000-22"]


def scored_pool(bundle):
    return [k for k, u in sorted(bundle.units.items()) if u["scored"]]


def test_summon_only_forms_are_not_score_references(real):
    """Stage 3 audit: a summon-only form (stored cost 0, recharge 0) must not set the
    references, or the economy term is near zero for every cat a player can deploy."""
    assert any(not u["deployable"] and u["scored"] for u in real.units.values())
    deployable = service.Bundle(real.header, real.stages, real.enemies,
                                {k: u for k, u in real.units.items() if u["deployable"]})
    for stage in ("RS-000-00", "EX-029-01"):
        a, b = rank(real, stage=stage), rank(deployable, stage=stage)
        assert a["lineups"] == b["lineups"]
    shuffled = dict(W, economy=2.0)
    cheap = rank(real, stage="RS-000-00", w=shuffled, settings=dict(SETTINGS, wallet_level=1))
    assert first_ids(cheap) != first_ids(rank(real, stage="RS-000-00"))


@pytest.mark.parametrize("seed", range(40))
def test_adding_an_owned_unit_never_lowers_the_best_score(real, seed):
    rng = random.Random(seed)  # noqa: S311 (test data)
    stage = RANKABLE[seed % len(RANKABLE)]
    pool = scored_pool(real)
    doc = random_owned(seed, pool, rng.randint(1, 12))
    base = rank(real, doc["units"], stage)
    extra = [k for k in pool if {"unit_id": k[0], "form": k[1]} not in doc["units"]]
    add = rng.choice(extra)
    more = sorted(doc["units"] + [{"unit_id": add[0], "form": add[1]}],
                  key=lambda o: (o["unit_id"], o["form"]))
    bigger = rank(real, more, stage)
    best = base["lineups"][0]["score"] if base["lineups"] else 0.0
    assert (bigger["lineups"][0]["score"] if bigger["lineups"] else 0.0) >= best


@pytest.mark.parametrize("stage", RANKABLE)
def test_results_are_deterministic_and_order_free(real, stage):
    owned_list = service.all_forms(real)
    first = json.dumps(rank(real, owned_list, stage), sort_keys=True)
    assert first == json.dumps(rank(real, owned_list, stage), sort_keys=True)
    shuffled = owned_list[:]
    random.Random(1).shuffle(shuffled)  # noqa: S311 (test data)
    assert first == json.dumps(rank(real, shuffled, stage), sort_keys=True)


@pytest.mark.parametrize("stage", ["RS-130-00", "RC-081-01"])
def test_restrictions_are_never_violated(real, stage):
    r = rank(real, None, stage)
    rules = r["restrictions"]
    assert rules["rule_count"] >= 1
    for lineup in r["lineups"]:
        for s in lineup["slots"]:
            unit = real.units[(s["unit_id"], s["form"])]
            if rules["rarity_mask"] is not None:
                assert (rules["rarity_mask"] >> unit["rarity_code"]) & 1
            for g in rules["unit_groups"]:
                inside = s["unit_id"] in g["unit_ids"]
                assert inside if g["list_type"] == "allow" else not inside
    assert r["owned"]["forms_excluded"]


def test_one_form_per_unit_and_ten_slots(real):
    for stage in RANKABLE:
        for lineup in rank(real, None, stage)["lineups"]:
            ids = [s["unit_id"] for s in lineup["slots"]]
            assert len(ids) == len(set(ids)) and len(ids) <= 10


def test_first_row_only_limits_to_five(tmp_path):
    forms = [{"unit_id": u, "form": 0} for u in range(8)]
    b = release(tmp_path, [{"enemy_id": 0, "traits": []}], forms,
                restrictions=[{"stage_id": STAGE, "first_row_only": True,
                               "applies_to_whole_map": True}])
    slots = rank(b, w=dict(W, max_same_role=10))["lineups"][0]["slots"]
    assert len(slots) == 5 and {s["row"] for s in slots} == {1}


def test_role_cap_then_fill_with_the_next_best(tmp_path):
    """D-71 (delta audit 2, E-1): eight identical cats share one main role. The first
    max_same_role picks are within the role limit; the rest are the best cats left, each
    marked as over the limit, so the lineup holds every eligible cat."""
    forms = [{"unit_id": u, "form": 0} for u in range(8)]
    b = release(tmp_path, [{"enemy_id": 0, "traits": []}], forms)
    cap = int(W["max_same_role"])
    lineup = rank(b)["lineups"][0]
    assert [s["over_role_limit"] for s in lineup["slots"]] == [False] * cap + [True] * (8 - cap)
    assert f"{8 - cap} of 8 slots hold cats over the role limit" in " ".join(lineup["weak_points"])
    assert "Only 8 of 10 slots could be filled from your cats." in lineup["weak_points"]
    off = rank(b, w=dict(W, max_same_role=10))["lineups"][0]
    assert len(off["slots"]) == 8 and not any(s["over_role_limit"] for s in off["slots"])
    assert not any("over the role limit" in w for w in off["weak_points"])
    # The value of a filled lineup counts its over-the-limit cats (delta audit 3: D-71 said
    # lineup values are unchanged; the rule is, the values of filled lineups are not).
    four = rank(b, [{"unit_id": u, "form": 0} for u in range(cap)])["lineups"][0]
    assert len(four["slots"]) == cap and lineup["score"] == pytest.approx(off["score"])
    assert lineup["score"] == pytest.approx(four["score"] * 8 / cap)


def test_allow_group_keeps_only_listed_units(tmp_path):
    forms = [{"unit_id": u, "form": 0} for u in range(4)]
    b = release(tmp_path, [{"enemy_id": 0, "traits": []}], forms,
                restrictions=[{"stage_id": STAGE, "unit_group_id": 7,
                               "applies_to_whole_map": True}],
                groups={7: ("allow", [1, 3])})
    r = rank(b)
    assert sorted(first_ids(r)) == [(1, 0), (3, 0)]
    assert {e["unit_id"] for e in r["owned"]["forms_excluded"]} == {0, 2}


# Edge cases (spec section 9) -------------------------------------------------------------

def test_owned_set_smaller_than_lineup(real):
    r = rank(real, [{"unit_id": 0, "form": 2}], "EX-029-01")
    assert len(r["lineups"]) == 1 and len(r["lineups"][0]["slots"]) == 1
    assert any("slots could be filled" in w for w in r["lineups"][0]["weak_points"])


def test_role_cap_fills_the_remaining_slots_with_the_next_best(real):
    """D-71 (delta audit 2, E-1): with eligible cats left but every one over the role
    limit, the remaining slots take the best of them and say so; a lineup is short only
    when the cats ran out."""
    r = rank(real, None, "EX-029-01", w=dict(W, max_same_role=1))
    lineup = r["lineups"][0]
    eligible = {o["unit_id"] for o in service.all_forms(real)
                if real.units[(o["unit_id"], o["form"])]["scored"]}
    assert len(lineup["slots"]) == min(10, len(eligible))
    flags = [s["over_role_limit"] for s in lineup["slots"]]
    assert any(flags) and flags == sorted(flags)  # within the limit first, then over it
    within = [s for s in lineup["slots"] if not s["over_role_limit"]]
    assert len(within) <= 5  # one per main role at most (five main roles)
    over = sum(flags)
    assert [w for w in lineup["weak_points"] if "over the role limit" in w] == [
        f"{over} of {len(flags)} slots hold cats over the role limit: every cat left had a "
        "main role that already held 1 slots (the diversity rule, max_same_role in "
        "docs/WEIGHTS.md), so the best cats left were added regardless of role."]
    assert not any("diversity rule" in w and w.startswith("Only ") for w in lineup["weak_points"])


def test_a_stage_with_a_capped_lineup_now_holds_ten_cats():
    """D-71 on real data: RH-008-00 with the typical collection stopped at 6 cats before
    (delta audit 2, E-1: 596 en stages were short in that mode); it now holds 10."""
    b = service.from_site_data(ROOT / "site" / "data", "en")
    r = service.rank_stage(b, "RH-008-00", service.typical_forms(b),
                           dict(SETTINGS, owned_mode="typical_collection"), W)
    for lineup in r["lineups"]:
        assert len(lineup["slots"]) == 10
    slots = r["lineups"][0]["slots"]
    assert 0 < sum(s["over_role_limit"] for s in slots) < 10
    assert not any(w.startswith("Only ") for w in r["lineups"][0]["weak_points"])


def test_allow_list_with_no_named_unit_is_not_ranked(tmp_path):
    """D-72 (delta audit 2, E-8): a stage whose allow-list leaves no unit with a name in
    the region gets a warning instead of a ranking; with one named unit allowed it ranks."""
    forms = [{"unit_id": 0, "form": 0}, {"unit_id": 1, "form": 0, "nameless": True}]
    rule = [{"stage_id": STAGE, "unit_group_id": 7, "applies_to_whole_map": True}]
    b = release(tmp_path, [{"enemy_id": 0, "traits": []}], forms, restrictions=rule,
                groups={7: ("allow", [1])}, name="a")
    r = rank(b, [{"unit_id": 1, "form": 0}])
    assert not r["ranked"] and not r["lineups"]
    assert [w["code"] for w in r["warnings"] if w["blocks_ranking"]] == ["no_named_unit_allowed"]
    b2 = release(tmp_path, [{"enemy_id": 0, "traits": []}], forms, restrictions=rule,
                 groups={7: ("allow", [0, 1])}, name="b")
    assert rank(b2)["ranked"]


def test_allow_lists_with_no_named_unit_in_the_real_data():
    """In en 15.6.1, 27 stages allow only units with no en name: RC-078 (units 249 to 256,
    434 and 567; already not ranked for its crowns), RC-179 to RC-182 (units 626 to 628) and
    RC-203 (units 701 to 704). The last 22 are the ones delta audit 2 found ranked with no
    possible lineup (E-8); jp names those units and ranks the stages."""
    import json as _json

    from bc_counters.contract import BLOCKING_WARNINGS
    data = ROOT / "site" / "data"
    profiles = [p for f in (data / "en" / "stages").glob("*.json")
                for p in _json.loads(f.read_text())["profiles"]]
    flagged = sorted(p["stage_id"] for p in profiles if "no_named_unit_allowed" in p["warnings"])
    assert {s.rsplit("-", 1)[0] for s in flagged} == {"RC-078", "RC-179", "RC-180", "RC-181",
                                                       "RC-182", "RC-203"}
    only = [p["stage_id"] for p in profiles if "no_named_unit_allowed" in p["warnings"]
            and not set(p["warnings"]) - {"no_named_unit_allowed"} & BLOCKING_WARNINGS]
    assert (len(flagged), len(only)) == (27, 22)
    assert all(not p["rankable"] for p in profiles if p["stage_id"] in flagged)
    allowed = {}
    for p in profiles:
        if p["stage_id"] in flagged:
            ids = tuple(u for g in p["restrictions"]["unit_groups"] if g["list_type"] == "allow"
                        for u in g["unit_ids"])
            allowed.setdefault(p["stage_id"].rsplit("-", 1)[0], set()).add(ids)
    assert allowed == {"RC-078": {(249, 250, 251, 252, 253, 254, 255, 256, 434, 567)},
                       **{f: {(626, 627, 628)} for f in ("RC-179", "RC-180", "RC-181", "RC-182")},
                       "RC-203": {(701, 702, 703, 704)}}  # delta audit 3: D-72 said 249 to 254
    jp = service.from_site_data(data, "jp")
    assert "no_named_unit_allowed" not in jp.stages["RC-179-00"]["warnings"]


def test_late_only_alien_still_blocks_the_stage(tmp_path):
    """D-59 and delta audit 2, E-11: the late filler rule leaves a line out of the threat,
    not out of the reasons a stage is not ranked."""
    spawns = [{"stage_id": STAGE, "enemy_id": 0, "spawn_count": 2},
              {"stage_id": STAGE, "enemy_id": 1, "spawn_count": 1, "first_spawn_frames": 27000},
              {"stage_id": STAGE, "enemy_id": 2, "spawn_count": 1, "first_spawn_frames": 27000}]
    b = release(tmp_path, [{"enemy_id": 0, "traits": []},
                           {"enemy_id": 1, "traits": ["alien"]},
                           {"enemy_id": 2, "traits": [], "star_code": 1}],
                [{"unit_id": 0, "form": 0}], spawns=spawns)
    stage = b.stages[STAGE]
    assert [s["enemy_id"] for s in stage["spawns"]] == [0]
    assert {x["enemy_id"] for x in stage["late_spawns"]} == {1, 2}
    assert {"alien_enemy", "starred_enemy"} <= set(stage["warnings"])
    assert not stage["rankable"] and not rank(b)["ranked"]


def test_empty_owned_set_is_ranked_with_no_lineup(real):
    r = rank(real, [], "EX-029-01")
    assert r["ranked"] and r["lineups"] == []


def test_ties_break_by_unit_id(tmp_path):
    forms = [{"unit_id": u, "form": 0} for u in (5, 3, 9)]
    b = release(tmp_path, [{"enemy_id": 0, "traits": []}], forms)
    assert first_ids(rank(b))[0] == (3, 0)


def test_enemies_immune_to_everything_offered(tmp_path):
    forms = [{"unit_id": 0, "form": 0}]
    b = release(tmp_path, [{"enemy_id": 0, "traits": [],
                            "abilities": ["freeze_immune", "slow_immune",
                                          "knockback_immune"]}], forms,
                [{"unit_id": 0, "form": 0, "ability": "freeze", "chance_pct": 100}])
    slot = rank(b)["lineups"][0]["slots"][0]
    assert "crowd control" not in slot["roles"]
    cc = [x for x in slot["reasons"] if x["template_id"] == "crowd_control"][0]
    assert "0% of the threat" in cc["text"]


def test_units_with_no_abilities_still_rank(real):
    r = rank(real, [{"unit_id": 1, "form": 0}, {"unit_id": 4, "form": 0}], "RS-000-00")
    assert len(r["lineups"][0]["slots"]) == 2


def test_only_one_form_of_a_unit_owned(real):
    r = rank(real, [{"unit_id": 2, "form": 1}], "EX-029-01")
    assert first_ids(r) == [(2, 1)]


def test_not_scored_forms_are_listed_with_ability_names(real):
    r = rank(real, [{"unit_id": 59, "form": 2}, {"unit_id": 0, "form": 0}], "EX-029-01")
    assert r["not_scored"] == [{"unit_id": 59, "form": 2,
                                "unit_name": real.units[(59, 2)]["unit_name"],
                                "abilities": ["wave"]}]
    assert first_ids(r) == [(0, 0)]


@pytest.mark.parametrize("stage,code", [("RR-000-00", "timed_stage"),
                                        ("EX-031-00", "alien_enemy"),
                                        ("EX-036-01", "starred_enemy"),
                                        ("RN-000-00", "multi_crown"),
                                        ("RC-086-02", "cost_restriction")])
def test_blocking_warnings_replace_the_ranking(real, stage, code):
    r = rank(real, None, stage)
    assert not r["ranked"] and r["lineups"] == []
    assert any(w["code"] == code and w["blocks_ranking"] for w in r["warnings"])
    assert r["not_modeled"]


def test_unlinked_family_warns_but_ranks(real):
    r = rank(real, None, "L-000-00")
    assert r["ranked"] and r["restrictions"] is None
    w = [x for x in r["warnings"] if x["code"] == "restrictions_crowns_unchecked"][0]
    assert not w["blocks_ranking"] and "not checked" in w["message"]


def test_level_override_above_cap_is_an_error(real):
    owned_list = [{"unit_id": 0, "form": 0}]
    with pytest.raises(InputError, match="above its cap"):
        service.apply_level_overrides(real, owned_list, {0: 999})
    ok = service.apply_level_overrides(real, owned_list, {0: 15})
    assert rank(real, ok, "RS-000-00")["lineups"][0]["slots"][0]["level_tier"] == "lv10"


def test_owned_level_above_cap_is_reported_not_clamped(real):
    r = rank(real, [{"unit_id": 0, "form": 0, "level": 500, "plus_level": 0}], "RS-000-00")
    assert any(w["code"] == "level_above_cap" for w in r["warnings"])


def test_missing_forms_are_listed(real):
    r = rank(real, [{"unit_id": 9999, "form": 0}], "RS-000-00")
    assert r["owned"]["forms_missing_from_data"] == [{"unit_id": 9999, "form": 0}]


def test_missing_column_is_refused(tmp_path):
    b_path = tmp_path / "rel"
    write_release(b_path, stages=[{"stage_id": STAGE}],
                  spawns=[{"stage_id": STAGE, "enemy_id": 0}],
                  enemies=[{"enemy_id": 0, "traits": []}], forms=[{"unit_id": 0, "form": 0}])
    path = b_path / "csv" / "stage_restrictions.csv"
    path.write_text(path.read_text().replace("rarity_mask", "rarity_x"), encoding="utf-8")
    with pytest.raises(Exception, match="lacks column"):
        service.from_dataset(b_path)


def test_regional_data_stays_separate(tmp_path):
    en = release(tmp_path, [{"enemy_id": 0, "traits": ["red"]}],
                 [{"unit_id": 0, "form": 0}], name="en")
    jp = release(tmp_path, [{"enemy_id": 0, "traits": ["black"]}],
                 [{"unit_id": 0, "form": 0}], name="jp", region="jp")
    assert rank(en)["region"] == "en" and rank(jp)["region"] == "jp"
    assert rank(en)["lineups"][0]["coverage"][0]["trait"] == "red"
    assert rank(jp)["lineups"][0]["coverage"][0]["trait"] == "black"


def test_cli_refuses_owned_for_another_region(tmp_path):
    doc = {"schema_version": "1.0.0", "region": "jp", "game_version": "15.6.0",
           "units": [{"unit_id": 0, "form": 0}]}
    path = tmp_path / "owned.json"
    path.write_text(json.dumps(doc))
    from bc_counters.cli import main
    assert main(["stage", "RS-000-00", "--owned", str(path), "--dataset", str(FIXTURE)]) == 3
    assert owned.load(path).region == "jp"


# Post-audit decisions of 2026-11-04 (Andrew): A-5 and A-6 ------------------------------

def test_unmodeled_trait_majority_blocks_the_ranking(tmp_path):
    forms = [{"unit_id": 0, "form": 0}]
    witch = release(tmp_path, [{"enemy_id": 0, "traits": ["witch"], "hp": 1000},
                               {"enemy_id": 1, "traits": ["red"], "hp": 1000}], forms, name="a")
    r = rank(witch)  # 50% witch: blocked (the rule is "50% or more")
    assert not r["ranked"] and r["lineups"] == []
    w = [x for x in r["warnings"] if x["code"] == "unmodeled_trait_majority"][0]
    assert w["blocks_ranking"]
    minority = release(tmp_path, [{"enemy_id": 0, "traits": ["witch"], "hp": 999},
                                  {"enemy_id": 1, "traits": ["red"], "hp": 1001}], forms,
                       name="b")
    r = rank(minority)
    assert r["ranked"] and r["lineups"]
    assert any(x["code"] == "unmodeled_trait" and not x["blocks_ranking"]
               for x in r["warnings"])


def test_unmodeled_majority_follows_the_threat_weights(tmp_path):
    forms = [{"unit_id": 0, "form": 0}]
    spawns = [{"stage_id": STAGE, "enemy_id": 0, "spawn_count": 1, "boss_code": 1},
              {"stage_id": STAGE, "enemy_id": 1, "spawn_count": 2}]
    b = release(tmp_path, [{"enemy_id": 0, "traits": ["eva"], "hp": 1000},
                           {"enemy_id": 1, "traits": ["red"], "hp": 1000}], forms,
                spawns=spawns)
    assert not rank(b)["ranked"]  # boss weight 2: eva is 2 of 4
    assert rank(b, w=dict(W, boss_weight=1.0))["ranked"]  # eva is 1 of 3


def test_real_witch_stage_is_blocked(real):
    r = rank(real, None, "RC-081-01")
    assert not r["ranked"]
    assert any(w["code"] == "unmodeled_trait_majority" for w in r["warnings"])


def test_close_calls_mark_near_ties(tmp_path):
    forms = [{"unit_id": u, "form": 0, "hp": hp} for u, hp in ((0, 1000), (1, 995), (2, 500))]
    b = release(tmp_path, [{"enemy_id": 0, "traits": []}], forms)
    slots = rank(b, w=dict(W, close_call_pct=5.0))["lineups"][0]["slots"]
    assert slots[0]["unit_id"] == 0 and slots[0]["close_call"]
    assert slots[0]["runner_up"]["unit_id"] == 1
    assert slots[-1]["runner_up"] is None and not slots[-1]["close_call"]
    exact = rank(b, w=dict(W, close_call_pct=0.0))["lineups"][0]["slots"]
    assert not exact[0]["close_call"]


def test_close_call_margin_changes_labels_only(real):
    for stage in ("EX-029-01", "RS-000-00"):
        a = rank(real, None, stage, w=dict(W, close_call_pct=0.0))
        b = rank(real, None, stage, w=dict(W, close_call_pct=20.0))
        ids = [[(s["unit_id"], s["form"]) for s in lu["slots"]] for lu in a["lineups"]]
        assert ids == [[(s["unit_id"], s["form"]) for s in lu["slots"]] for lu in b["lineups"]]
        assert [lu["score"] for lu in a["lineups"]] == [lu["score"] for lu in b["lineups"]]
        flagged = sum(s["close_call"] for lu in b["lineups"] for s in lu["slots"])
        assert flagged >= sum(s["close_call"] for lu in a["lineups"] for s in lu["slots"])
    last = rank(real, None, "EX-029-01")["lineups"][-1]
    assert last["close_call"] is False


def test_every_result_carries_the_timing_caveat(real):
    for stage in ("RS-000-00", "RR-000-00"):
        assert any(line.startswith("When enemies appear") for line in
                   rank(real, None, stage)["not_modeled"])


def test_close_call_text_names_another_cat():
    """The runner-up is always another cat (D-57), and the text says so. Same text in
    model.js (tests/js/format.test.mjs)."""
    from bc_counters.model import close_call_text
    other = {"unit_id": 0, "form": 0, "unit_name": "Cat", "close_call": True,
             "runner_up": {"unit_id": 168, "form": 2, "unit_name": "Assassinlan Pasalan"}}
    assert close_call_text(other) == ("Close call: another cat, Assassinlan Pasalan (unit "
                                      "168, form 2), was almost as good for this slot.")
    assert close_call_text(dict(other, close_call=False)) is None
    assert close_call_text(dict(other, runner_up=None)) is None


def test_runner_up_is_never_another_form_of_the_picked_cat(tmp_path):
    """D-57 (delta audit C-5): the game allows one form per unit in a lineup
    (single-source), so another form of the picked cat is no alternative for its slot."""
    forms = [{"unit_id": 0, "form": 0, "hp": 1000}, {"unit_id": 0, "form": 1, "hp": 999},
             {"unit_id": 1, "form": 0, "hp": 600}]
    b = release(tmp_path, [{"enemy_id": 0, "traits": []}], forms)
    slot = rank(b, w=dict(W, close_call_pct=5.0))["lineups"][0]["slots"][0]
    assert (slot["unit_id"], slot["form"]) == (0, 0)
    assert slot["runner_up"]["unit_id"] == 1  # not form 1 of unit 0, which is closer
    assert not slot["close_call"]  # unit 1 is far behind
    only = release(tmp_path, [{"enemy_id": 0, "traits": []}], forms[:2], name="only")
    slot = rank(only)["lineups"][0]["slots"][0]
    assert slot["runner_up"] is None and not slot["close_call"]


def test_no_runner_up_shares_the_slot_unit_on_real_stages(real):
    for stage in ("EX-029-01", "RS-000-00", "RS-130-00", "L-000-00"):
        for lu in rank(real, None, stage)["lineups"]:
            for s in lu["slots"]:
                assert s["runner_up"] is None or s["runner_up"]["unit_id"] != s["unit_id"]


def test_cli_close_call_line_never_names_a_form_of_the_same_cat(capsys):
    from bc_counters.cli import main
    path = ROOT / "tests/fixtures/owned/valid/SYNTHETIC_owned_two_forms.json"
    assert main(["stage", "RS-000-00", "--owned", str(path), "--data",
                 str(ROOT / "site" / "data")]) == 0
    out = capsys.readouterr().out
    assert "another form of this cat" not in out and "Close call" not in out


def test_typical_collection_is_normal_to_super_rare(real):
    """D-63: the typical collection is every own-everything form with rarity code 0 to 3."""
    from bc_counters.contract import TYPICAL_RARITY_CODES
    typical = service.typical_forms(real)
    everything = service.all_forms(real)
    assert typical and len(typical) < len(everything)
    assert all(o in everything for o in typical)
    for o in everything:
        code = real.units[(o["unit_id"], o["form"])]["rarity_code"]
        assert (o in typical) == (code in TYPICAL_RARITY_CODES)
    assert TYPICAL_RARITY_CODES == (0, 1, 2, 3)


def test_cli_typical_mode(capsys):
    from bc_counters.cli import main
    assert main(["stage", "EX-029-01", "--typical", "--dataset", str(FIXTURE), "--json"]) == 0
    out = json.loads(capsys.readouterr().out)
    b = service.from_dataset(FIXTURE)
    for lu in out["lineups"]:
        for s in lu["slots"]:
            assert b.units[(s["unit_id"], s["form"])]["rarity_code"] <= 3
    msgs = json.loads((ROOT / "site" / "data" / "messages.json").read_text())
    assert msgs["typical_rarity_codes"] == [0, 1, 2, 3]
