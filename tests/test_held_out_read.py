"""The held-out set comes from the 2026-11-30 wiki reading and nothing else (D-78, D-79)."""

from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

import pytest

from tools import benchmark as bench_tool
from tools import held_out_read as tool

ROOT = Path(__file__).resolve().parent.parent
UNITS = json.loads((ROOT / "site" / "data" / "en" / "units.json").read_text(encoding="utf-8"))


def reading() -> dict:
    return json.loads(tool.CAPTURE.read_text(encoding="utf-8"))


def test_committed_held_out_set_and_skips_are_exactly_the_reading(capsys):
    """benchmarks/held_out_stages.yml and the skip list equal what the copied reading gives,
    and the copy is the file the provenance note names."""
    assert tool.main([]) == 0
    assert "20 entries and 41 skip records match" in capsys.readouterr().out
    note = (ROOT / "benchmarks" / "captures" / "README.md").read_text(encoding="utf-8")
    assert hashlib.sha256(tool.CAPTURE.read_bytes()).hexdigest() in note
    held = bench_tool.load(bench_tool.HELD_OUT)
    cands = bench_tool.load_candidates()
    assert len(held["stages"]) == cands["held_out_size"] == 20
    assert bench_tool.preregistration_problems(held, cands) == []
    order = [c["stage_id"] for c in cands["candidates"]]
    recorded = {e["stage_id"] for e in held["stages"]} | {s["stage_id"] for s in cands["skipped"]}
    assert recorded == set(order[:reading()["candidates_read"]])


def test_a_skip_without_a_recorded_revision_says_so():
    """RA-067-06 (no_match): the reading found a page but recorded no title or revision, so
    the link is null and a note says why; nothing is filled in."""
    skip = {s["stage_id"]: s for s in bench_tool.load_candidates()["skipped"]}["RA-067-06"]
    assert skip["reason"] == "no_match" and skip["wiki_url"] is None
    assert "not its title or revision" in skip["note"]


def test_cat_titles_map_by_first_form_name_and_rarity():
    index = tool.name_index(UNITS)
    assert tool.cat_unit("Bahamut_Cat_(Special_Cat)", index) == 25
    assert tool.cat_unit("Rei_Ayanami_(???)_(Super_Rare_Cat)", index) > 0
    for bad in ("Bahamut_Cat_(Rare_Cat)", "SYNTHETIC_No_Such_Cat_(Rare_Cat)", "Bahamut_Cat"):
        with pytest.raises(tool.Disagreement):
            tool.cat_unit(bad, index)


def test_wiki_links_encode_what_would_break_the_title():
    assert tool.wiki_url("Devils_&_Angels", 252210).endswith(
        "title=Devils_%26_Angels&oldid=252210")
    assert tool.wiki_url("Li'l_Gau_(Rare_Cat)", 1).endswith("title=Li'l_Gau_(Rare_Cat)&oldid=1")


@pytest.mark.parametrize("change, stop_at, why", [
    (lambda r: r["passed"][1].update(title="SYNTHETIC_Other_Page"), "RA-062-08",
     "is not the stage's name"),
    (lambda r: r["passed"][2]["cats"].append("SYNTHETIC_No_Such_Cat_(Rare_Cat)"), "RC-208-01",
     "matches 0 units"),
    (lambda r: r["passed"][2]["cats"].append(r["passed"][2]["cats"][0]), "RC-208-01",
     "recorded twice"),
    (lambda r: r["skipped"].insert(0, r["skipped"].pop(1)), "RA-042-04", "before it"),
    (lambda r: r["skipped"].pop(1), "RA-013-00", "no record of it"),
    (lambda r: r["skipped"][0].__setitem__(1, "SYNTHETIC_reason"), "RA-042-04",
     "unknown reason"),
])
def test_the_reading_stops_at_the_first_disagreement(change, stop_at, why):
    """Where the reading and the candidate list disagree, that candidate is stopped and
    reported, and nothing after it is derived (the order rule allows no entry past it)."""
    r = copy.deepcopy(reading())
    change(r)
    got = tool.derive(r, bench_tool.load_candidates(), UNITS)
    stop = [p for p in got["problems"] if p.startswith("candidate ")]
    assert len(stop) == 1 and f", {stop_at}: " in stop[0] and why in stop[0], got["problems"]
    order = [c["stage_id"] for c in bench_tool.load_candidates()["candidates"]]
    derived = [e["stage_id"] for e in got["entries"]] + [s["stage_id"] for s in got["skipped"]]
    assert all(order.index(s) < order.index(stop_at) for s in derived)


def test_a_reading_past_the_full_set_or_short_of_it_is_refused():
    cands = bench_tool.load_candidates()
    r = copy.deepcopy(reading())
    r["skipped"].append([cands["candidates"][61]["stage_id"], "no_page"])  # 62nd candidate
    r["candidates_read"] += 1
    assert any("after the set was full" in p for p in tool.derive(r, cands, UNITS)["problems"])
    twice = copy.deepcopy(reading())
    twice["skipped"].append(["RA-006-03", "no_page"])
    assert any("recorded twice" in p for p in tool.derive(twice, cands, UNITS)["problems"])
    short = copy.deepcopy(reading())
    short["passed"].pop()
    short["candidates_read"] -= 1
    assert any("RS-153-00: the reading has no record of it" in p
               for p in tool.derive(short, cands, UNITS)["problems"])


def test_a_reading_is_written_once(capsys):
    assert tool.main(["--write"]) == 2
    assert "written once" in capsys.readouterr().err
