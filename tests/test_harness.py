"""Golden runner, benchmark arithmetic, site data build and the CLI."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

from bc_counters import benchmark, build, service, weights
from bc_counters.cli import main as cli_main
from bc_counters.stage_data import StageData
from tools import build_site_data, golden
from tools.stable_json import dumps
from tools.validate_schemas import load_yaml

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "fixtures" / "bc-dataset-en-15.6.1-subset"
DATA = StageData.open(FIXTURE)


# Golden cases ------------------------------------------------------------------------

def test_real_golden_cases_pass():
    """Every case in tests/golden/ must pass (none is allowed to fail)."""
    outcomes = golden.run(golden.GOLDEN_DIR, [DATA])
    assert [o for o in outcomes if o.verdict == "fail"] == []


def test_real_golden_cases_are_checked_not_skipped():
    """When the inputs move to a new game version, the cases must be re-pinned on purpose
    (D-68): a case left at the old version would be skipped, not checked."""
    outcomes = golden.run(golden.GOLDEN_DIR, [DATA])
    assert [o.case_id for o in outcomes if o.verdict == "skipped"] == []


def test_golden_notes_claim_a_recent_revision_only_when_it_is_dated_so():
    """Delta audit 2: D-68's note said every revision is closer to 15.6.1 than to 14.7.0,
    but G0004's revision is dated 27 Sep 2025 (before en 14.7.0) and G0005's is older.
    Revision ids only grow; revision 506799 is dated 5 Oct 2026 in bc-suite
    captures/2026-11-09-wiki-checks.md, after en 15.6 (2026-09-14). A note may say a
    revision is closer to 15.6.1 only for ids at or above it."""
    import re
    anchor = 506799
    for path in sorted(golden.GOLDEN_DIR.glob("G*.yml")):
        doc = load_yaml(path.read_text(encoding="utf-8"))
        ids = [int(x) for x in re.findall(r"oldid=(\d+)", doc["evidence"])]
        if "which is closer to 15.6.1 than to 14.7.0" in doc.get("notes", ""):
            assert ids and min(ids) >= anchor, path.name


def test_runner_verdicts_on_synthetic_cases():
    outcomes = {o.case_id: o.verdict for o in golden.run(ROOT / "tests/fixtures/golden",
                                                          [DATA])}
    assert outcomes == {"G9001": "pass", "G9002": "pass", "G9003": "skipped",
                        "G9004": "fail", "G9005": "skipped"}


def test_runner_stops_on_bad_file():
    with pytest.raises(golden.CaseFileError, match="differs from the file name"):
        golden.load_cases(ROOT / "tests/fixtures/golden_invalid")


@pytest.mark.parametrize("edit,message", [
    ({"expected": [10]}, "needs an integer expected"),
    ({"key": {"stage_id": "RS-000-00"}}, "needs an integer expected"),
    ({"fact": "stage_enemy_ids"}, "needs a list expected"),
    ({"kind": "rumour"}, "is not one of"),
])
def test_runner_refuses_inconsistent_cases(tmp_path, edit, message):
    case = load_yaml((ROOT / "tests/fixtures/golden/SYNTHETIC_G9001.yml").read_text())
    case.update(edit)
    (tmp_path / "G0001.yml").write_text(json.dumps(dict(case, id="G0001")))
    with pytest.raises(golden.CaseFileError, match=message):
        golden.load_cases(tmp_path)


def test_golden_cli_exit_codes():
    assert golden.main([]) == 0
    assert golden.main(["--dir", str(ROOT / "tests/fixtures/golden")]) == 1
    assert golden.main(["--dir", str(ROOT / "tests/fixtures/golden_invalid")]) == 2


# Benchmark ---------------------------------------------------------------------------

def test_overlap_counts_forms_and_units():
    ranked = [(1, 0), (2, 1), (3, 2), (4, 0)]
    r = benchmark.overlap(ranked, [(2, 1), (3, None), (9, 0), (4, 0)], top_k=3)
    assert (r.matched, r.recommended) == (2, 4)  # (4, 0) is outside the top 3
    assert r.share == 0.5
    assert benchmark.overlap(ranked, [(2, 0)], 10).matched == 0  # wrong form


def test_overlap_repeats_count_once_and_overall_pools():
    r = benchmark.overlap([(1, 0), (1, 0), (2, 0)], [(2, 0), (2, 0)], top_k=2)
    assert (r.matched, r.recommended) == (1, 1)
    total = benchmark.overall([benchmark.Overlap(1, 2), benchmark.Overlap(3, 3)])
    assert (total.matched, total.recommended) == (4, 5)
    assert benchmark.overall([]).share == 0.0
    with pytest.raises(ValueError):
        benchmark.overlap([], [], 0)


def test_benchmark_entries_are_labeled_as_script_reads():
    """D-60: the 20 entries were read by a script from Strategy-section links; each says so,
    and every recommended unit exists in the en data."""
    doc = load_yaml((ROOT / "benchmarks/known_stages.yml").read_text())
    assert len(doc["stages"]) >= 20
    b = service.from_site_data(ROOT / "site" / "data", "en")
    for e in doc["stages"]:
        assert "read by a script" in e["notes"] and "oldid=" in e["wiki_url"]
        assert e["stage_id"] in b.stages
        for r in e["recommended"]:
            assert any(k[0] == r["unit_id"] for k in b.units), (e["stage_id"], r)


# Site data ---------------------------------------------------------------------------

def test_committed_site_data_matches_its_provenance():
    """site/data is built from the dev-only release zips (not in CI); check its integrity."""
    data = ROOT / "site" / "data"
    prov = json.loads((data / "PROVENANCE.json").read_text(encoding="utf-8"))
    files = {p.relative_to(data).as_posix() for p in data.rglob("*.json")} - {"PROVENANCE.json"}
    assert set(prov["files_sha256"]) == files
    for path, digest in prov["files_sha256"].items():
        assert hashlib.sha256((data / path).read_bytes()).hexdigest() == digest, path
    source = json.loads((ROOT / "docs/inputs/bc-dataset/PROVENANCE.json").read_text())
    for region, inputs in prov["regions"].items():
        block = inputs["bc_dataset"]
        assert block["region"] == region
        if block["dataset_tag"]:  # a published release, named by its tag
            assert source["published"] is True
            assert block["dataset_tag"] == source["tag"][region]
        else:  # a dev-only zip, named by bc-dataset's commit
            assert block["dataset_commit"] == source["source_commit"]


def test_fixture_build_matches_tool_output(tmp_path):
    assert build_site_data.main(["--out", str(tmp_path)]) == 0
    assert build_site_data.main(["--out", str(tmp_path), "--check"]) == 0


def test_build_is_deterministic_and_hashed():
    _, doc, _ = weights.load()
    first = build.build([FIXTURE], dumps, doc)
    assert first == build.build([FIXTURE], dumps, doc)
    prov = json.loads(first["PROVENANCE.json"])
    for path, digest in prov["files_sha256"].items():
        assert hashlib.sha256(first[path].encode()).hexdigest() == digest
    assert any("partial fixture" in n for n in prov["notes"])


def test_build_refuses_two_datasets_for_one_region():
    _, doc, _ = weights.load()
    with pytest.raises(ValueError):
        build.build([FIXTURE, FIXTURE], dumps, doc)


# CLI ---------------------------------------------------------------------------------

def run_cli(*args):
    return subprocess.run([sys.executable, "-m", "bc_counters", *args], capture_output=True,
                          text=True, cwd=ROOT, check=False)


@pytest.mark.parametrize("args", [[], ["check-inputs"], ["check-owned"]])
def test_help_has_two_examples_and_exit_codes(args):
    out = run_cli(*args, "--help")
    assert out.returncode == 0
    examples = out.stdout.split("examples:")[1].split("exit codes:")[0]
    assert sum(1 for line in examples.splitlines() if line.strip().startswith("bc-counters")) >= 2
    assert "3  an input" in out.stdout


def test_check_inputs_on_fixture(capsys):
    assert cli_main(["check-inputs", str(FIXTURE)]) == 0
    text = capsys.readouterr().out
    assert text.startswith("ok: bc-dataset en 15.6.1") and "a partial subset" in text


def test_errors_are_plain_with_exit_3():
    out = run_cli("check-inputs", "no-such-folder")
    assert out.returncode == 3
    assert "What to do" in out.stderr and "Traceback" not in out.stderr
    bad = ROOT / "tests/fixtures/owned/invalid/SYNTHETIC_owned_bad_region.json"
    out = run_cli("check-owned", str(bad))
    assert out.returncode == 3 and "$.region" in out.stderr and "Traceback" not in out.stderr


def test_usage_error_exit_2():
    assert run_cli("rank").returncode == 2


def test_benchmark_runner_on_a_synthetic_entry(tmp_path):
    from bc_counters import service
    from tools import benchmark as bench_tool
    b = service.from_site_data(ROOT / "site" / "data", "en")
    values, _, _ = weights.load()
    top = service.rank_stage(b, "EX-029-01", service.all_forms(b),
                             dict(bench_tool.SETTINGS, owned_mode="own_everything"),
                             values)["lineups"][0]["slots"][0]["unit_id"]
    entry = {"schema_version": "0.5.0", "top_k": 10, "stages": [{
        "stage_id": "EX-029-01", "region": "en", "game_version": "15.6.1",
        "wiki_url": "https://battlecats.miraheze.org/w/index.php?title=SYNTHETIC&oldid=1",
        "recommended": [{"unit_id": top}, {"unit_id": 9999, "form": 0}],
        "checked_by": "SYNTHETIC", "checked_on": "2000-01-01"}]}
    path = tmp_path / "SYNTHETIC_known_stages.yml"
    path.write_text(json.dumps(entry))
    assert bench_tool.main(["--file", str(path)]) == 0
    (entry_, result), = bench_tool.run(entry, ROOT / "site" / "data")
    assert (result.matched, result.recommended) == (1, 2)
    assert bench_tool.main([]) == 0


HELD_OUT_FIXTURE = ROOT / "tests" / "fixtures" / "benchmark" / "SYNTHETIC_held_out.yml"


def test_held_out_set_is_scored_and_reported_apart_from_the_first(capsys):
    """D-75 (delta audit 2, E-10): the held-out set is scored separately, in every mode,
    with a chance level and the Uber Rare variant, and never mixed into the first set."""
    from tools import benchmark as bench_tool
    data = ROOT / "site" / "data"
    held = bench_tool.load(HELD_OUT_FIXTURE)
    assert bench_tool.overlap_stages(bench_tool.load(bench_tool.FILE), held) == []
    assert bench_tool.main(["--held-out", str(HELD_OUT_FIXTURE)]) == 0
    out = capsys.readouterr().out.splitlines()
    for name in ("first set", "held-out set"):
        for mode in ("own-everything", "typical", "typical-plus-uber"):
            line = [x for x in out if x.startswith(f"benchmark {name}, {mode}: ")]
            assert line and "chance about" in line[0], (name, mode)
    first = [x for x in out if x.startswith("benchmark first set, own-everything: ")][0]
    assert first.startswith("benchmark first set, own-everything: 20 stage(s)")
    s = bench_tool.summary(held, data, "typical")
    assert (s["stages"], s["recommended"]) == (2, 3)
    assert s["pool"] > 0 and 0 < s["chance"] < 1  # 2 Cats among 10 of hundreds of units
    uber = bench_tool.summary(held, data, "typical-plus-uber")
    assert uber["pool"] > s["pool"]  # Uber Rare cats join the owned set


def test_held_out_set_must_not_repeat_the_first_set(tmp_path, capsys):
    from tools import benchmark as bench_tool
    doc = bench_tool.load(HELD_OUT_FIXTURE)
    doc["stages"][0]["stage_id"] = "RS-000-00"  # in known_stages.yml
    path = tmp_path / "SYNTHETIC_held_out.yml"
    path.write_text(json.dumps(doc))
    assert bench_tool.main(["--held-out", str(path)]) == 2
    assert "RS-000-00" in capsys.readouterr().err
    assert bench_tool.overlap_stages(bench_tool.load(bench_tool.FILE), doc) == ["en RS-000-00"]


def test_empty_held_out_set_says_nothing_to_compare_yet(capsys):
    from tools import benchmark as bench_tool
    doc = bench_tool.load(bench_tool.HELD_OUT)
    assert doc["stages"] == [] or all(e["checked_by"] != "SYNTHETIC" for e in doc["stages"])
    if not doc["stages"]:
        assert bench_tool.report("held-out set", doc, ROOT / "site" / "data", False) == [
            "benchmark held-out set: 0 stage(s) listed; nothing to compare yet "
            "(docs/BENCHMARKS.md)"]



# The held-out draw is pre-registered (D-78, delta audit 3 d3-6) -----------------------

def test_held_out_candidates_equal_a_fresh_draw():
    """The committed candidates are the draw of D-78 from the committed stage index: the
    en stages in file order that are rankable and named, without the first set, shuffled
    with random.Random(20261126), the first 80, with the stage facts the page must match."""
    import hashlib

    from tools import benchmark as bench_tool
    cands = bench_tool.load_candidates()
    assert (cands["seed"], cands["candidate_count"], cands["held_out_size"]) == (20261126, 80, 20)
    assert (cands["draw_rule"], cands["selection_rule"]) == (bench_tool.DRAW_RULE,
                                                             bench_tool.SELECTION_RULE)
    index = ROOT / cands["source"]["stage_index"]
    if hashlib.sha256(index.read_bytes()).hexdigest() != cands["source"]["stage_index_sha256"]:
        pytest.skip("the stage index changed since the draw; the committed list is the draw "
                    "(git history holds the index it was drawn from)")
    fresh = bench_tool.candidates_from_data(ROOT / "site" / "data",
                                            bench_tool.load(bench_tool.FILE))
    assert fresh["source"] == cands["source"]
    assert fresh["candidates"] == cands["candidates"]
    first = {e["stage_id"] for e in bench_tool.load(bench_tool.FILE)["stages"]}
    assert not first & {c["stage_id"] for c in cands["candidates"]}


def test_held_out_entries_can_only_come_from_the_candidates_in_order():
    from tools import benchmark as bench_tool
    committed = bench_tool.load_candidates()
    assert bench_tool.preregistration_problems(bench_tool.load(bench_tool.HELD_OUT),
                                               committed) == []
    # The order rules on the draw with no skips recorded (the committed skips are the
    # 2026-11-30 reading, D-79; test_held_out_read.py checks them).
    cands = dict(committed, skipped=[])
    order = [c["stage_id"] for c in cands["candidates"]]

    def held(*ids, region="en"):
        return {"stages": [{"stage_id": i, "region": region} for i in ids]}

    def with_skips(*skips):
        return dict(cands, skipped=[{"stage_id": s, "reason": "no_page", "wiki_url": None,
                                     "checked_on": "2026-11-27"} for s in skips])
    ok = bench_tool.preregistration_problems
    assert ok(held(order[0], order[1]), cands) == []
    assert ok(held(order[0], order[2]), with_skips(order[1])) == []
    assert "comes before" in ok(held(order[0], order[2]), cands)[0]  # order[1] not recorded
    assert "not one of the pre-registered" in ok(held("RS-000-00"), cands)[0]
    assert "both an entry and recorded as skipped" in ok(held(order[0]), with_skips(order[0]))[0]
    assert "the candidates are en" in ok(held(order[0], region="jp"), cands)[0]
    full = held(*order[:20])
    assert ok(full, cands) == []
    assert "skipped after the set was full" in ok(full, with_skips(order[30]))[0]
    assert "entries; the set holds 20" in ok(held(*order[:21]), cands)[0]


def test_benchmark_stops_when_the_held_out_file_breaks_the_draw(tmp_path, capsys):
    from tools import benchmark as bench_tool
    order = [c["stage_id"] for c in bench_tool.load_candidates()["candidates"]]
    doc = bench_tool.load(HELD_OUT_FIXTURE)
    doc["stages"] = [dict(doc["stages"][0], stage_id=order[2])]  # order[0] left unrecorded
    path = tmp_path / "SYNTHETIC_held_out.yml"
    path.write_text(json.dumps(doc))
    assert bench_tool.main(["--held-out", str(path)]) == 2
    assert "does not follow its pre-registered candidates" in capsys.readouterr().err


def test_candidates_are_never_redrawn(capsys):
    from tools import benchmark as bench_tool
    assert bench_tool.main(["--write-candidates", "--drawn-on", "2026-11-26",
                            "--drawn-by", "SYNTHETIC"]) == 2
    assert "never redrawn" in capsys.readouterr().err


def test_popularity_baseline_on_the_held_out_set(capsys):
    """D-81 (delta audit 4, d4-1): the stage-blind baseline orders units by first-set link
    counts, keeps only units the mode can field, takes top_k, and is printed for the
    held-out set only."""
    from tools import benchmark as bench_tool
    first = {"stages": [
        {"recommended": [{"unit_id": 5}, {"unit_id": 3}, {"unit_id": 3}]},
        {"recommended": [{"unit_id": 5}, {"unit_id": 9}]},
        {"recommended": [{"unit_id": 9}, {"unit_id": 2}]},
    ]}
    # 5 and 9 are linked on two stages, 3 and 2 on one (a repeat on one stage counts once).
    assert bench_tool.popularity_order(first) == [5, 9, 2, 3]
    data = ROOT / "site" / "data"
    real_first = bench_tool.load(bench_tool.FILE)
    held = bench_tool.load(bench_tool.HELD_OUT)
    for mode in ("own-everything", "typical", "typical-plus-uber"):
        n = bench_tool.popularity_baseline(real_first, held, data, mode)
        s = bench_tool.summary(held, data, mode)
        assert 0 <= n <= s["recommended"]
        assert n > s["matched"]  # the finding D-81 states
    assert bench_tool.main([]) == 0
    out = capsys.readouterr().out.splitlines()
    assert not [x for x in out if x.startswith("benchmark first set") and "popularity" in x]
    assert len([x for x in out if x.startswith("benchmark held-out set")
                and "popularity baseline" in x]) == 3
