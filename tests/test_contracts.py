"""Schemas, contract constants and the vendored owned.json schema stay in step."""

import hashlib
import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from bc_counters import contract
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
    assert contract.LINEUP_ROWS.status == "single-source"
    assert "LineUp.java" in contract.LINEUP_ROWS.sources[0]
    slot = load("lineup_result.schema.json")["$defs"]
    assert slot  # $defs exist; slot bounds are checked below through validation


def result(name="SYNTHETIC_result_ranked.json"):
    return json.loads((ROOT / "tests/fixtures/results/valid" / name).read_text())


def errors(doc):
    v = Draft202012Validator(load("lineup_result.schema.json"))
    return list(v.iter_errors(doc))


def test_synthetic_results_are_valid():
    assert errors(result()) == []
    assert errors(result("SYNTHETIC_result_blocked.json")) == []


@pytest.mark.parametrize("change", [
    lambda d: d.pop("disclaimer"),
    lambda d: d.update(disclaimer="Best lineup."),
    lambda d: d.update(status="verified"),
    lambda d: d.update(not_modeled=[]),
    lambda d: d.update(lineups=d["lineups"] * 4),
    lambda d: d["lineups"][0]["slots"][0].update(row=3),
    lambda d: d["lineups"][0]["slots"][0].update(position=6),
    lambda d: d["not_scored"][0].update(abilities=[]),
    lambda d: d.update(release_label="stable"),
])
def test_result_schema_refuses(change):
    doc = result()
    change(doc)
    assert errors(doc)


def test_warning_codes_documented_in_schema():
    codes = load("threat_profiles.schema.json")["$defs"]["warning"]["properties"]["code"]
    for code in codes["enum"]:
        assert code in codes["description"]
