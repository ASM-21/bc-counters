"""Summon-only units are never suggested (orchestrator spot check of d8d2291; D-40, D-41).

Uses the real rows of units 732, 824 and 825 from bc-dataset en 15.6.1 (fixture):
unit 732 form 0 has cost 0, recharge 0 and no name; unit 824 summons unit 825.
"""

from pathlib import Path

import pytest

from bc_counters import service, summons, weights
from bc_counters.errors import DatasetError

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "fixtures" / "bc-dataset-en-15.6.1-subset"
SETTINGS = {"wallet_level": 5, "default_level_tier": "lv30", "owned_mode": "own_everything"}


@pytest.fixture(scope="module")
def bundle():
    return service.from_dataset(FIXTURE)


def test_real_summon_rows_are_not_deployable(bundle):
    for key in [(732, 0), (825, 0)]:
        unit = bundle.units[key]
        assert unit["deployable"] is False and unit["cost_eoc1_raw"] == 0
    assert bundle.units[(825, 0)]["summoned_by"] == [[824, 0], [824, 1], [824, 2]]
    assert bundle.units[(824, 0)]["deployable"] is True


def test_own_everything_leaves_out_summons_and_nameless_forms(bundle):
    forms = {(o["unit_id"], o["form"]) for o in service.all_forms(bundle)}
    assert (732, 0) not in forms and (825, 0) not in forms and (824, 0) in forms
    assert all(bundle.units[k]["unit_name"] is not None for k in forms)
    values, _, _ = weights.load()
    for stage in ("RS-000-00", "EX-029-01", "L-000-00"):
        r = service.rank_stage(bundle, stage, service.all_forms(bundle), SETTINGS, values)
        slots = [(s["unit_id"], s["form"]) for lu in r["lineups"] for s in lu["slots"]]
        assert slots and not {(732, 0), (825, 0)} & set(slots)
        assert any("Summoning" in line for line in r["not_modeled"])


def test_a_listed_summon_is_left_out_with_a_warning(bundle):
    values, _, _ = weights.load()
    owned = [{"unit_id": 0, "form": 0}, {"unit_id": 732, "form": 0}]
    r = service.rank_stage(bundle, "RS-000-00", owned, dict(SETTINGS, owned_mode="owned_list"),
                           values)
    assert r["owned"]["forms_excluded"] == [{"unit_id": 732, "form": 0,
                                             "reason": "summon_only"}]
    assert any(w["code"] == "summon_only_listed" for w in r["warnings"])
    assert [(s["unit_id"], s["form"]) for s in r["lineups"][0]["slots"]] == [(0, 0)]


def test_gate_fails_closed_when_the_list_does_not_fit():
    with pytest.raises(DatasetError, match="does not fit"):
        summons.for_data("en", "15.6.1", {(0, 0): 50, (5000, 0): 0})
    with pytest.raises(DatasetError, match="does not fit"):
        summons.for_data("en", "15.6.1", {(732, 0): 75})
    with pytest.raises(DatasetError, match="does not fit"):
        summons.for_data("en", "99.0.0", {(732, 0): 0})
    listed, entry = summons.for_data("en", "99.0.0", {(0, 0): 50})
    assert listed == {} and entry is None


def test_list_is_consistent():
    doc = summons.load()
    for region, entry in doc["regions"].items():
        assert sorted(entry["both_readings"] + entry["bcu_rule_only"]
                      + entry["battlecatsinfo_only"] + entry["release_only"]) == entry["unit_ids"]
        assert sorted(int(k) for k in entry["summoned_by"]) == entry["unit_ids"], region


def test_newer_units_need_both_readings():
    """D-66: a unit newer than the BCData folder is listed only when battlecatsinfo marks it
    and every form costs 0 in the release; one reading alone stops the tool."""
    from tools.summon_units import newer_units
    said = {5, 10, 11, 13}
    costs = {4: [0], 5: [0], 10: [0, 0], 11: [0, 50], 12: [0], 14: [75]}
    listed, disagree = newer_units(said, costs, unit_files=10)
    assert listed == [10]
    assert disagree == [11, 12]  # 11: marked but costs 50; 12: cost 0 but not marked


def test_every_result_names_both_readings_behind_the_summon_list():
    """Delta audit 2: the not-modeled line said the list is Battle Cats Ultimate's rule on
    the game files; for the live data that rule was read on older files and carried over,
    and the newer units rest on battlecatsinfo (D-66). The line must say both, and the
    site must carry the same line."""
    import json

    from bc_counters.model import GLOBAL_NOT_MODELED
    line = [x for x in GLOBAL_NOT_MODELED if x.startswith("Summoning:")]
    assert len(line) == 1
    doc = summons.load()
    if any(e.get("battlecatsinfo_only") for e in doc["regions"].values()):
        assert "battlecatsinfo" in line[0] and "D-66" in line[0]
        assert "carried over" in line[0]
    site = json.loads((ROOT / "site" / "data" / "messages.json").read_text(encoding="utf-8"))
    assert line[0] in site["global_not_modeled"]


def test_newer_summons_are_listed_without_summoners():
    doc = summons.load()
    for region, entry in doc["regions"].items():
        for unit in entry["battlecatsinfo_only"] + entry["release_only"]:
            assert entry["summoned_by"][str(unit)] == [], region


def test_release_only_needs_a_silent_battlecatsinfo(tmp_path, monkeypatch):
    """D-82: --release-only lists a newer cost-0 unit battlecatsinfo is silent about, and
    refuses one it gives another obtain text, one older than the folder, or one that costs."""
    import tools.summon_units as su
    monkeypatch.setattr(su, "OUT", tmp_path / "summon_units.yml")
    monkeypatch.setattr(su, "git", lambda repo, *a, data=None: b"0" * 40 + b"\n")
    monkeypatch.setattr(su, "bcu_reading", lambda repo, commit, folder: ({}, 10))
    monkeypatch.setattr(su, "bcinfo_reading", lambda repo, commit: {12: "", 13: "gacha"})
    monkeypatch.setattr(su, "release_costs", lambda path: ("en", "99.0.0",
                                                           {4: [0], 12: [0], 13: [0], 14: [5]}))
    base = ["--bcdata", "b", "--commit", "c", "--folder", "1.0.0en", "--bcinfo", "i",
            "--bcinfo-commit", "c", "--region", "en", "--data", "d.zip"]
    assert su.main(base) == 1  # 12 and 13 cost 0, battlecatsinfo does not mark them
    for bad in ("13", "4", "14"):
        assert su.main(base + ["--release-only", "12", "--release-only", bad]) == 1
    assert su.main(base + ["--release-only", "12"]) == 1  # 13 still unexplained
    monkeypatch.setattr(su, "release_costs", lambda path: ("en", "99.0.0", {4: [0], 12: [0]}))
    assert su.main(base + ["--release-only", "12"]) == 0
    import yaml
    entry = yaml.safe_load(su.OUT.read_text(encoding="utf-8"))["regions"]["en"]
    assert entry["release_only"] == [12] and entry["summoned_by"]["12"] == []
