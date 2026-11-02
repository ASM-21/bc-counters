"""owned.json: the hand checks agree with bc-checklist's schema, plus its sort rule."""

import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from bc_counters import owned
from bc_counters.errors import InputError
from tests.synthetic import random_owned

ROOT = Path(__file__).resolve().parent.parent
CASES = ROOT / "tests" / "fixtures" / "owned"
SCHEMA = Draft202012Validator(json.loads((ROOT / "schemas/owned.schema.json").read_text()))
VALID = sorted((CASES / "valid").glob("*.json"))
INVALID = sorted((CASES / "invalid").glob("*.json"))


def doc(path):
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.mark.parametrize("path", VALID, ids=lambda p: p.name)
def test_valid_files_pass_both(path):
    assert list(SCHEMA.iter_errors(doc(path))) == []
    assert owned.problems(doc(path)) == []


@pytest.mark.parametrize("path", INVALID, ids=lambda p: p.name)
def test_invalid_files_fail_the_hand_check(path):
    assert owned.problems(doc(path))
    with pytest.raises(InputError, match="What to do"):
        owned.parse(doc(path), path.name)


@pytest.mark.parametrize("path", INVALID, ids=lambda p: p.name)
def test_hand_check_agrees_with_schema(path):
    """Files named *_sort_* break only the sort rule from DATA_MODEL.md, not the schema."""
    schema_ok = not list(SCHEMA.iter_errors(doc(path)))
    assert schema_ok == ("_sort_" in path.name)


def test_parse_keeps_levels():
    result = owned.load(CASES / "valid" / "SYNTHETIC_owned_two_forms.json")
    assert result.region == "en" and result.game_version == "15.6.0"
    assert [(f.unit_id, f.form, f.level, f.plus_level) for f in result.forms] == [
        (0, 0, 30, 5), (0, 1, 30, 5)]


def test_load_errors_explain(tmp_path):
    with pytest.raises(InputError, match="does not exist"):
        owned.load(tmp_path / "none.json")
    bad = tmp_path / "owned.json"
    bad.write_text("{not json", encoding="utf-8")
    with pytest.raises(InputError, match="is not JSON"):
        owned.load(bad)


@pytest.mark.parametrize("seed", range(20))
def test_random_owned_sets_are_valid_and_repeatable(seed):
    pool = [(u, f) for u in range(30) for f in range(3)]
    first = random_owned(seed, pool, 12)
    assert first == random_owned(seed, pool, 12)
    assert owned.problems(first) == []
    assert list(SCHEMA.iter_errors(first)) == []
