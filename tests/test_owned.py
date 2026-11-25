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
    # Stage 3 audit: a folder (or any unreadable path) explains itself, no stack trace.
    with pytest.raises(InputError, match="cannot read"):
        owned.load(tmp_path)


def test_cli_unreadable_paths_exit_3_without_traceback(tmp_path, capsys):
    """Stage 3 audit: --weights and check-owned on a missing file or a folder exit 3."""
    from bc_counters.cli import main

    data = str(ROOT / "site" / "data")
    for argv in (["stage", "RS-000-00", "--all", "--data", data, "--weights",
                  str(tmp_path / "none.yml")],
                 ["stage", "RS-000-00", "--all", "--data", data, "--weights", str(tmp_path)],
                 ["check-owned", str(tmp_path)]):
        assert main(argv) == 3
        err = capsys.readouterr().err
        assert err.startswith("error: ") and "What to do" in err and "Traceback" not in err


@pytest.mark.parametrize("extra", [["--all"], ["--typical"], ["--owned", "x.json"]])
def test_cli_refuses_two_sources_of_cats(extra, capsys):
    """Delta audit 2: --typical (or --all) with --owned ranked the assumed collection and
    silently ignored the player's file. Two sources of cats are a wrong command line."""
    from bc_counters.cli import main

    data = str(ROOT / "site" / "data")
    owned_file = str(CASES / "valid" / "SYNTHETIC_owned_two_forms.json")
    first = ["--typical"] if extra != ["--typical"] else ["--owned", owned_file]
    with pytest.raises(SystemExit) as stop:
        main(["stage", "RS-000-00", "--data", data, *first, *extra])
    assert stop.value.code == 2
    assert "not allowed with argument" in capsys.readouterr().err


@pytest.mark.parametrize("seed", range(20))
def test_random_owned_sets_are_valid_and_repeatable(seed):
    pool = [(u, f) for u in range(30) for f in range(3)]
    first = random_owned(seed, pool, 12)
    assert first == random_owned(seed, pool, 12)
    assert owned.problems(first) == []
    assert list(SCHEMA.iter_errors(first)) == []
