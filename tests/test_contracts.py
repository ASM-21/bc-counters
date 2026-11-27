"""Schemas, contract constants and the vendored owned.json schema stay in step."""

import hashlib
import json
import re
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from bc_counters import contract, service, weights
from tools import gen_schemas

ROOT = Path(__file__).resolve().parent.parent
SCHEMAS = ROOT / "schemas"


def load(name):
    return json.loads((SCHEMAS / name).read_text(encoding="utf-8"))


def test_generated_schemas_are_current():
    assert gen_schemas.main(["--check"]) == 0


def test_owned_schema_is_bc_checklists_byte_for_byte():
    vendored = (SCHEMAS / "owned.schema.json").read_bytes()
    original = (ROOT / "docs/inputs/bc-checklist/schemas/owned.schema.json").read_bytes()
    assert vendored == original
    prov = json.loads((ROOT / "docs/inputs/bc-checklist/PROVENANCE.json").read_text())
    assert hashlib.sha256(vendored).hexdigest() == \
        prov["files_sha256"]["schemas/owned.schema.json"]
    assert load("owned.schema.json")["properties"]["schema_version"]["default"].startswith(
        f"{contract.OWNED_SUPPORTED_MAJOR}.")


@pytest.mark.parametrize("name", sorted(gen_schemas.SCHEMAS))
def test_schema_version_default_matches_code(name):
    assert load(name)["properties"]["schema_version"]["default"] == contract.SCHEMA_VERSION


def test_disclaimer_and_labels_match_code():
    props = load("lineup_result.schema.json")["properties"]
    assert props["disclaimer"]["const"] == contract.DISCLAIMER == gen_schemas.DISCLAIMER
    assert props["basis"]["const"] == contract.RESULT_BASIS
    assert props["status"]["const"] == contract.RESULT_STATUS
    assert props["release_label"]["enum"] == [contract.RELEASE_LABEL]


def test_traits_and_regions_match_code():
    assert tuple(gen_schemas.TRAITS) == contract.TRAITS
    assert tuple(gen_schemas.REGIONS) == contract.REGIONS
    assert set(contract.UNMODELED_TRAITS) <= set(contract.TRAITS)


def test_lineup_size_is_two_rows_of_five_and_labeled():
    assert contract.lineup_slots() == 10
    assert contract.LINEUP_ROWS.status == "cross-checked"
    assert contract.LINEUP_ROWS.independence_unproven
    assert "LineUp.java" in contract.LINEUP_ROWS.sources[0]
    slot = load("lineup_result.schema.json")["$defs"]
    assert slot  # $defs exist; slot bounds are checked below through validation


FIXTURE = ROOT / "fixtures" / "bc-dataset-en-15.6.1-subset"
SETTINGS = {"wallet_level": 5, "default_level_tier": "lv30", "owned_mode": "own_everything"}


@pytest.fixture(scope="module")
def bundle():
    return service.from_dataset(FIXTURE)


def make_result(bundle, stage_id="EX-029-01"):
    values, _, _ = weights.load()
    return service.rank_stage(bundle, stage_id, service.all_forms(bundle), SETTINGS, values)


def errors(doc):
    v = Draft202012Validator(load("lineup_result.schema.json"))
    return list(v.iter_errors(json.loads(json.dumps(doc))))


@pytest.mark.parametrize("stage_id", ["EX-029-01", "RS-130-00", "RC-081-01", "RR-000-00",
                                      "L-000-22", "EX-036-01"])
def test_real_results_are_valid(bundle, stage_id):
    assert errors(make_result(bundle, stage_id)) == []


@pytest.mark.parametrize("change", [
    lambda d: d.pop("disclaimer"),
    lambda d: d.update(disclaimer="Best lineup."),
    lambda d: d.update(status="verified"),
    lambda d: d.update(not_modeled=[]),
    lambda d: d.update(lineups=d["lineups"] * 4),
    lambda d: d["lineups"][0]["slots"][0].update(row=3),
    lambda d: d["lineups"][0]["slots"][0].update(position=6),
    lambda d: d["not_scored"][0].update(unit_id=-1),
    lambda d: d.update(release_label="stable"),
])
def test_result_schema_refuses(bundle, change):
    doc = json.loads(json.dumps(make_result(bundle)))
    change(doc)
    assert errors(doc)


def test_warning_codes_match_code():
    enum = load("stage_family.schema.json")["$defs"]["profile"]["properties"]["warnings"]
    assert set(enum["items"]["enum"]) == set(contract.WARNING_MESSAGES)
    assert set(contract.WARNING_MESSAGES) >= contract.BLOCKING_WARNINGS


def test_bc_calc_is_never_resolved_from_a_package_index():
    """Stage 3 audit: pip ignores [tool.uv.sources], so the dependency itself must point
    at bc-calc's git tag; a bare name would be looked up on PyPI, where it does not exist."""
    import tomllib

    doc = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    deps = [d for d in doc["project"]["dependencies"] if d.replace(" ", "").startswith("bc-calc")]
    assert deps == ["bc-calc @ git+https://github.com/ASM-21/bc-calc@v0.1.0"]
    assert doc["tool"]["hatch"]["metadata"]["allow-direct-references"] is True


def test_player_facing_text_points_to_decisions_not_to_who_decided():
    """Delta audit: player-facing text (CLI and site messages, README, the docs it links
    for players, schema descriptions) explains a rule and points to docs/DECISIONS.md
    instead of naming who decided it."""
    import re

    from bc_counters import contract, model
    pattern = re.compile(r"Andrew('s| decided|,)")
    texts = {"GLOBAL_NOT_MODELED": "\n".join(model.GLOBAL_NOT_MODELED),
             "WARNING_MESSAGES": "\n".join(contract.WARNING_MESSAGES.values())}
    root = Path(__file__).resolve().parent.parent
    files = ["README.md", "config/weights.yml", "docs/HOW_IT_WORKS.md", "docs/LIMITATIONS.md",
             "docs/ACCURACY.md", "docs/WEIGHTS.md", "docs/GLOSSARY.md",
             "docs/DATA_DICTIONARY.md", "site/index.html", "site/app/main.js",
             "site/app/model.js", "site/data/messages.json", "site/data/weights.json"]
    files += [str(p.relative_to(root)) for p in sorted((root / "schemas").glob("*.json"))]
    for name in files:
        texts[name] = (root / name).read_text(encoding="utf-8")
    hits = [name for name, text in texts.items() if pattern.search(text)]
    assert hits == []


def test_data_credit_is_where_the_data_is_shown_or_shipped(capsys):
    """D-67: BCData's maintainer asked for this credit wherever the data goes."""
    from bc_counters.contract import DATA_CREDIT
    assert DATA_CREDIT.startswith("game data sourced from BCData (https://git.battlecatsmodding")
    for rel in ("README.md", "NOTICE", "site/index.html"):
        text = (ROOT / rel).read_text(encoding="utf-8")
        plain = re.sub(r"<[^>]+>", "", text)  # the site links the two URLs
        assert DATA_CREDIT in plain, rel
    site = json.loads((ROOT / "site/data/PROVENANCE.json").read_text(encoding="utf-8"))
    fixture = json.loads((FIXTURE / "PROVENANCE.json").read_text(encoding="utf-8"))
    for notes in (site["notes"], fixture["notes"]):
        assert f"Data credit: {DATA_CREDIT}." in notes
    from bc_counters.cli import main as cli_main
    assert cli_main(["stage", "RS-000-00", "--all", "--dataset", str(FIXTURE)]) == 0
    assert capsys.readouterr().out.rstrip().endswith(f"Data credit: {DATA_CREDIT}.")


def test_readme_numbers_outside_claim_markers_are_only_the_known_inputs():
    """Delta audit 2: the heuristic caveat gave the benchmark as "a first 20-stage
    benchmark" and "about one in ten", and the FAQ the margin as "2 percent", outside
    claim markers, so they could go stale silently (CLAUDE.md A6, spec criterion 8). Only
    numbers that are inputs or names may stay loose: the "30 seconds" heading, the
    SYNTHETIC fixture's description, the example's level 30, decision numbers, exit
    codes and licence versions (Stage 3 audit, step 2)."""
    import sys

    sys.path.insert(0, str(ROOT))
    from tools.claims import loose_numbers

    text = (ROOT / "README.md").read_text(encoding="utf-8")
    allowed = [
        re.compile(r"^## Use it in 30 seconds$"),
        re.compile(r"^`--typical` assumes a typical collection instead"),
        re.compile(r"^For <!-- claim:example-stage -->"),
        re.compile(r"^The reasons shown for slot 1,"),
        re.compile(r"^Coverage of the stage's enemy traits:"),
        re.compile(r"^Commands, each with `--help` and examples:"),
        re.compile(r"^\*\*What is a close call\?\*\*"),
        re.compile(r"^Built on bc-dataset and bc-calc"),
        re.compile(r"^Code and docs are under the Apache License 2\.0"),
    ]
    loose = [(n, num, line) for n, num, line in loose_numbers(text)
             if not any(p.search(line) for p in allowed)]
    assert loose == []
    # in the allowed lines, only decision numbers, the level input and slot 1 may be loose
    for _, num, line in loose_numbers(text):
        if line.startswith("**What is a close call?**") or line.startswith("Coverage of"):
            assert re.search(rf"D-{num}\b", line), (num, line)
    assert "one in ten" not in text and "almost none" not in text


def test_every_result_names_its_owned_mode_and_carries_the_credit(capsys):
    """D-73 (delta audit 2, E-9) and D-74 (E-12): text and JSON results say which owned set
    they assumed, and JSON results carry BCData's full credit sentence."""
    from bc_counters import model
    from bc_counters.cli import main as cli_main
    from bc_counters.contract import DATA_CREDIT
    schema = Draft202012Validator(load("lineup_result.schema.json"))
    owned_file = ROOT / "tests/fixtures/owned/valid/SYNTHETIC_owned_two_forms.json"
    for flag, mode in (("--all", "own_everything"), ("--typical", "typical_collection"),
                       ("--owned", "owned_list")):
        args = ["stage", "RS-000-00", "--data", str(ROOT / "site" / "data"), flag]
        args += [str(owned_file)] if flag == "--owned" else []
        assert cli_main(args + ["--json"]) == 0
        result = json.loads(capsys.readouterr().out)
        assert result["owned"]["mode"] == mode and result["data_credit"] == DATA_CREDIT
        assert not list(schema.iter_errors(result))
        assert cli_main(args) == 0
        lines = capsys.readouterr().out.splitlines()
        assert lines[2] == model.owned_mode_text(result) and lines[2].startswith("Cats: ")


def test_cli_marks_slots_filled_over_the_role_limit(capsys):
    """D-71: the text result says which slots took the best cat left regardless of role."""
    from bc_counters.cli import main as cli_main
    assert cli_main(["stage", "RH-008-00", "--typical", "--data",
                     str(ROOT / "site" / "data")]) == 0
    out = capsys.readouterr().out
    assert "      Over the role limit: every cat left has a main role that already holds 4 " \
           "slots (max_same_role), so this is the best cat left, picked regardless of role." \
           in out


def test_worked_example_names_the_trait_the_first_pick_covers():
    """Delta audit 3, d3-4: HOW_IT_WORKS said the first pick's bonus is against traitless
    enemies, "most of this stage's threat"; on RS-000-00 it is floating, 67 percent (traitless
    is 33). The trait and its share are now claim markers from the example result."""
    import sys

    sys.path.insert(0, str(ROOT))
    from claims import examples

    lineup = examples.result()["lineups"][0]
    first = {"unit_id": lineup["slots"][0]["unit_id"], "form": lineup["slots"][0]["form"]}
    covered = [c for c in lineup["coverage"] if first in c["covered_by"]]
    top = max(covered, key=lambda c: c["share_pct"])
    assert examples.CLAIMS["how-bonus-trait"]() == top["trait"]
    assert examples.CLAIMS["how-bonus-share"]() == model_fmt_int(top["share_pct"])
    text = (ROOT / "docs" / "HOW_IT_WORKS.md").read_text(encoding="utf-8")
    assert "<!-- claim:how-bonus-trait -->" in text and "<!-- claim:how-bonus-share -->" in text
    assert "which are most of this stage's threat" not in text


def model_fmt_int(x: float) -> str:
    from bc_counters.model import fmt_int
    return fmt_int(x)
