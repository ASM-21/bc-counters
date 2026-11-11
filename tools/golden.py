"""Run the golden cases: human observations that facts this tool uses must match.

A golden case (tests/golden/G0001.yml and so on; schemas/golden_case.schema.json)
records one thing a person saw in the game or on a wiki revision (CLAUDE.md A1,
source S4). Each case is checked against what bc-counters uses:

  lineup_slots     the lineup size (src/bc_counters/contract.py)
  lineup_rows      the number of lineup rows
  stage_enemy_ids  the set of enemy_ids on the spawn lines the tool counts (late filler
                   lines left out, docs/DECISIONS.md D-59), including an
                   enemy standing in for the base, read from the dataset given
                   with --dataset for the case's region and game version

A case is skipped, with the reason, when no dataset of its region and game
version is given, or when a partial dataset lacks the stage. A file that breaks
the schema, or whose id differs from its file name, stops the run: a bad case
is never skipped quietly.

Examples:
  python tools/golden.py
  python tools/golden.py --dataset fixtures/bc-dataset-en-14.7.0-subset --verbose

Exit codes: 0 no case failed, 1 a case failed, 2 a case file is not valid.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from bc_counters.contract import LINEUP_ROWS, lineup_slots  # noqa: E402
from bc_counters.errors import BcCountersError  # noqa: E402
from bc_counters.profiles import counted_lines  # noqa: E402
from bc_counters.stage_data import StageData  # noqa: E402
from tools.validate_schemas import load_yaml  # noqa: E402

GOLDEN_DIR = ROOT / "tests" / "golden"
SCHEMA = ROOT / "schemas" / "golden_case.schema.json"
DEFAULT_DATASET = ROOT / "fixtures" / "bc-dataset-en-14.7.0-subset"
SYNTHETIC_PREFIX = "SYNTHETIC_"


class CaseFileError(Exception):
    """A golden case file is not valid; the run stops."""


@dataclass
class Outcome:
    case_id: str
    verdict: str  # pass, fail or skipped
    detail: str


def load_cases(folder: Path) -> list[tuple[Path, dict[str, Any]]]:
    validator = Draft202012Validator(json.loads(SCHEMA.read_text(encoding="utf-8")))
    cases = []
    seen: dict[str, Path] = {}
    for path in sorted(folder.glob("*.yml")):
        try:
            doc = load_yaml(path.read_text(encoding="utf-8"))
        except yaml.YAMLError as exc:
            raise CaseFileError(f"{path.name}: not valid YAML: {exc}") from None
        errors = sorted(validator.iter_errors(doc), key=lambda e: list(e.path))
        if errors:
            where = "/".join(str(p) for p in errors[0].absolute_path) or "(top)"
            raise CaseFileError(f"{path.name}: at {where}: {errors[0].message}")
        stem = path.stem.removeprefix(SYNTHETIC_PREFIX)
        if doc["id"] != stem:
            raise CaseFileError(f"{path.name}: id {doc['id']!r} differs from the file name")
        if doc["id"] in seen:
            raise CaseFileError(f"{path.name}: id {doc['id']} is also used by "
                                f"{seen[doc['id']].name}")
        seen[doc["id"]] = path
        lineup = doc["fact"] in ("lineup_slots", "lineup_rows")
        if lineup != isinstance(doc["expected"], int) or lineup == ("stage_id" in doc["key"]):
            raise CaseFileError(f"{path.name}: fact {doc['fact']} needs "
                                + ("an integer expected and an empty key" if lineup else
                                   "a list expected and key.stage_id"))
        cases.append((path, doc))
    return cases


def check(doc: dict[str, Any], datasets: list[StageData]) -> Outcome:
    cid, fact, expected = doc["id"], doc["fact"], doc["expected"]
    if fact in ("lineup_slots", "lineup_rows"):
        actual = lineup_slots() if fact == "lineup_slots" else LINEUP_ROWS.value
        verdict = "pass" if actual == expected else "fail"
        return Outcome(cid, verdict, f"{fact}: expected {expected}, bc-counters uses {actual}")
    stage_id = doc["key"]["stage_id"]
    match = [d for d in datasets
             if (d.region, d.game_version) == (doc["region"], doc["game_version"])]
    if not match:
        return Outcome(cid, "skipped", f"no dataset for {doc['region']} "
                                       f"{doc['game_version']} was given")
    data = match[0]
    if stage_id not in data.stage_ids():
        if data.partial:
            return Outcome(cid, "skipped", f"{stage_id} is not in the partial {data.label}")
        return Outcome(cid, "fail", f"{stage_id} is not in {data.label}")
    kept, _ = counted_lines(data.spawns(stage_id))  # late filler left out (D-59)
    actual_ids = sorted({line.enemy_id for line in kept})
    want = sorted(set(expected))
    verdict = "pass" if actual_ids == want else "fail"
    return Outcome(cid, verdict, f"{stage_id} enemy_ids: expected {want}, data has "
                                 f"{actual_ids}")


def run(folder: Path, datasets: list[StageData]) -> list[Outcome]:
    return [check(doc, datasets) for _, doc in load_cases(folder)]


def summary(outcomes: list[Outcome]) -> str:
    count = {v: sum(1 for o in outcomes if o.verdict == v) for v in ("pass", "fail",
                                                                      "skipped")}
    return (f"golden: {len(outcomes)} case(s): {count['pass']} pass, {count['fail']} fail, "
            f"{count['skipped']} skipped")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Check the golden cases in tests/golden/.",
        epilog="Examples:\n  python tools/golden.py\n"
               "  python tools/golden.py --dataset fixtures/bc-dataset-en-14.7.0-subset "
               "--verbose",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--dataset", type=Path, action="append",
                        help="bc-dataset release zip or folder; repeat for more regions "
                             f"(default: {DEFAULT_DATASET.relative_to(ROOT)})")
    parser.add_argument("--dir", type=Path, default=GOLDEN_DIR, help=argparse.SUPPRESS)
    parser.add_argument("--verbose", action="store_true", help="print every case")
    args = parser.parse_args(argv)
    try:
        datasets = [StageData.open(p) for p in (args.dataset or [DEFAULT_DATASET])]
        outcomes = run(args.dir, datasets)
    except CaseFileError as exc:
        print(f"golden: {exc}. What to do: fix the case file (schemas/golden_case.schema.json)",
              file=sys.stderr)
        return 2
    except BcCountersError as exc:
        print(f"golden: {exc}", file=sys.stderr)
        return 2
    for o in outcomes:
        if args.verbose or o.verdict == "fail":
            print(f"{o.verdict.upper()} {o.case_id}: {o.detail}")
    print(summary(outcomes))
    return 1 if any(o.verdict == "fail" for o in outcomes) else 0


if __name__ == "__main__":
    sys.exit(main())
