"""Fixtures are honest (CLAUDE.md A5): real fixtures are hash-checked; synthetic ones say so."""

import hashlib
import json
from pathlib import Path

from bc_counters import build
from bc_counters.stage_data import StageData
from tests.synthetic import write_release

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "fixtures" / "bc-dataset-en-15.6.1-subset"


def test_real_fixture_files_match_their_provenance():
    prov = json.loads((FIXTURE / "PROVENANCE.json").read_text(encoding="utf-8"))
    files = sorted((FIXTURE / "csv").glob("*.csv"))
    assert {p.stem for p in files} == set(prov["tables"])
    for path in files:
        record = prov["tables"][path.stem]
        data = path.read_bytes()
        assert hashlib.sha256(data).hexdigest() == record["sha256"], path.name
        assert data.count(b"\n") - 1 == record["rows"], path.name
        if record["copied"] == "whole":
            assert record["sha256"] == record["release_sha256"]
        else:
            assert record["rows"] < record["release_rows"]


def test_real_fixture_dataset_commit_matches_inputs():
    prov = json.loads((FIXTURE / "PROVENANCE.json").read_text(encoding="utf-8"))
    inputs = json.loads((ROOT / "docs/inputs/bc-dataset/PROVENANCE.json").read_text())
    assert prov["dataset_commit"] == inputs["source_commit"]
    assets = inputs["release_assets" if prov["dataset_published"] else "release_assets_dev_only"]
    assert prov["release_zip"]["sha256"] == assets["en-15.6.1"]["sha256"]
    assert sorted(prov["selection"]["stage_ids"]) == StageData.open(FIXTURE).stage_ids()


def test_synthetic_files_are_named_and_marked():
    for path in sorted((ROOT / "tests" / "fixtures").rglob("*")):
        if path.is_file():
            assert path.name.startswith("SYNTHETIC_"), path
            if path.suffix == ".yml":  # YAML can say so in a header comment
                assert path.read_text(encoding="utf-8").startswith("# SYNTHETIC"), path


def test_synthetic_release_names_say_synthetic(tmp_path):
    folder = write_release(tmp_path / "rel", stages=[{"stage_id": "SYN-000-00"}],
                           spawns=[{"stage_id": "SYN-000-00", "enemy_id": 0}],
                           enemies=[{"enemy_id": 0, "traits": ["red"]}],
                           units=[{"unit_id": 0}], forms=[{"unit_id": 0, "form": 0}])
    data = StageData.open(folder)
    assert data.stage_name("SYN-000-00").startswith("SYNTHETIC")
    assert data.enemy_name(0).startswith("SYNTHETIC")
    assert data.unit_name(0, 0).startswith("SYNTHETIC")
    assert data.source["source_name"] == "SYNTHETIC"


def test_bc_calc_comes_from_its_public_tag():
    """D-83: bc-calc is installed from its public git tag v0.1.0, which is the release/0.1
    merge commit ceccc84 (D-80); the vendored wheel is gone, and the site says the same."""
    lock = (ROOT / "uv.lock").read_text(encoding="utf-8")
    assert ('source = { git = "https://github.com/ASM-21/bc-calc?tag=v0.1.0'
            '#ceccc84e2e71d7f0d4caef9ee36ca06a13d54a4c" }') in lock
    assert not (ROOT / "vendor" / "bc-calc").exists()
    site = json.loads((ROOT / "site" / "data" / "PROVENANCE.json").read_text(encoding="utf-8"))
    assert build.bc_calc_note() in site["notes"]
    import bc_calc.query
    assert "site-packages" in bc_calc.query.__file__ or ".venv" in bc_calc.query.__file__


def test_notice_names_the_bc_dataset_commit_behind_fixture_and_site_data():
    """Stage 3 audit: NOTICE named an older bc-dataset commit (04eb5bc) for data built
    from 5b30c99. Every commit the fixture and site/data record must appear in NOTICE."""
    notice = (ROOT / "NOTICE").read_text(encoding="utf-8")
    fixture = json.loads((FIXTURE / "PROVENANCE.json").read_text(encoding="utf-8"))
    site = json.loads((ROOT / "site" / "data" / "PROVENANCE.json").read_text(encoding="utf-8"))
    commits = {fixture["dataset_commit"]} | {
        r["bc_dataset"]["dataset_commit"] or r["bc_dataset"]["dataset_tag"]
        for r in site["regions"].values()}
    for commit in commits:
        assert commit in notice, commit


# Strongest first; "modeled" is a basis of its own, not a rung on this ladder.
STATUSES = ("verified-in-game", "cross-checked", "cross-checked*", "single-source",
            "unverified")


def test_accuracy_rows_carry_one_status_and_no_ported_second_source():
    """Stage 3 audit: a row must not hide a weaker status for part of its item in the
    source text, and a source that ports another's code is not independent of it."""
    import re

    text = (ROOT / "docs" / "ACCURACY.md").read_text(encoding="utf-8")
    table = text.split("<!-- status-table -->")[1].split("<!-- /status-table -->")[0]
    rows = [r for r in table.splitlines() if r.startswith("| ") and not r.startswith("| Item")]
    assert rows
    for row in rows:
        cells = [c.strip().replace("\\", "") for c in row.strip("|").split("|")]
        status, source = cells[2], cells[3]
        assert status in STATUSES + ("modeled",), row
        if status == "modeled":
            continue
        weaker = [s for s in STATUSES[STATUSES.index(status) + 1:]
                  if re.search(rf"(?<![\w-]){re.escape(s)}(?![\w*-])", source)]
        assert not weaker, row
        if status.startswith("cross-checked"):
            assert not re.search(r"\bfollows?\b|\bports?\b|line by line", source), row


def test_accuracy_legend_agrees_with_the_cross_checked_star_rows():
    """Delta audit 2: the status legend must not say no row is cross-checked* while the
    table has such rows (D-62 and D-64 added two after D-55 removed the others)."""
    text = (ROOT / "docs" / "ACCURACY.md").read_text(encoding="utf-8")
    legend, rest = text.split("<!-- status-table -->", 1)
    table = rest.split("<!-- /status-table -->")[0]
    starred = [r for r in table.splitlines() if "| cross-checked\\* |" in r]
    says_none = "No row below is cross-checked" in legend
    assert not (starred and says_none)
    assert starred or says_none
