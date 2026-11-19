"""Claim producers for bc-counters: every number in the docs comes from a real file.

Sources: the real fixture cut from bc-dataset (fixtures/), the built site data
(site/data/), the golden cases, the benchmark file, the schemas and the lineup
size in the code. tools/claims.py rewrites and checks the markers.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for extra in (ROOT, ROOT / "src"):
    if str(extra) not in sys.path:
        sys.path.insert(0, str(extra))

from bc_counters.contract import lineup_slots  # noqa: E402
from bc_counters.stage_data import StageData  # noqa: E402
from tools.validate_schemas import load_yaml  # noqa: E402

FIXTURE = ROOT / "fixtures" / "bc-dataset-en-15.6.1-subset"


def _fixture() -> StageData:
    return StageData.open(FIXTURE)


def _fixture_prov() -> dict:
    return json.loads((FIXTURE / "PROVENANCE.json").read_text(encoding="utf-8"))


def _site(name: str, region: str = "en") -> dict:
    return json.loads((ROOT / "site" / "data" / region / name).read_text(encoding="utf-8"))


CLAIMS = {
    "fixture-stage-count": lambda: str(len(_fixture().stage_ids())),
    "fixture-spawn-line-count": lambda: str(_fixture().spawn_line_count),
    "fixture-enemy-count": lambda: str(len(_fixture().enemy_ids())),
    "fixture-unit-count": lambda: str(_fixture_prov()["tables"]["units"]["rows"]),
    "fixture-release-stage-count": lambda: str(
        _fixture_prov()["tables"]["stages"]["release_rows"]),
    "fixture-dataset-commit": lambda: _fixture_prov()["dataset_commit"][:7],
    "fixture-region-version": lambda: f"{_fixture().region} {_fixture().game_version}",
    "golden-case-count": lambda: str(len(list((ROOT / "tests" / "golden").glob("*.yml")))),
    "benchmark-stage-count": lambda: str(len(load_yaml(
        (ROOT / "benchmarks" / "known_stages.yml").read_text(encoding="utf-8"))["stages"])),
    "lineup-slot-count": lambda: str(lineup_slots()),
    "site-stage-count": lambda: str(len(_site("stage_index.json")["stages"])),
    "site-rankable-count": lambda: str(sum(s["rankable"]
                                           for s in _site("stage_index.json")["stages"])),
    "site-form-count": lambda: str(len(_site("units.json")["units"])),
    "site-scored-count": lambda: str(sum(u["scored"] for u in _site("units.json")["units"])),
    "schema-count": lambda: str(len(list((ROOT / "schemas").glob("*.schema.json")))),
    "site-linked-family-count": lambda: str(sum(
        f["linked"] for f in _site("stage_index.json")["families"])),
    "site-family-count": lambda: str(len(_site("stage_index.json")["families"])),
    "level-tier-list": lambda: ", ".join(
        str(t["level"]) for t in _site("units.json")["level_tiers"]),
}
