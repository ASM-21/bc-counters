"""Python and JavaScript rankings match exactly (spec section 4 and acceptance criterion 2).

Generates at least 100 cases over the committed site data (every stage family,
blocked and rankable stages, random owned sets with levels, missing and
not-scored forms, random settings and weights within their slider ranges),
runs src/bc_counters/model.py and site/app/model.js on them, and requires the
two results to be identical. Without node the test fails in CI and is skipped
locally with a note.
"""

import json
import os
import random
import shutil
import subprocess
from pathlib import Path

import pytest

from bc_counters import service, weights

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "site" / "data"
CASES = 120


def make_cases():
    _, doc, _ = weights.load()
    rng = random.Random(20261103)  # noqa: S311 (test data)
    cases = []
    regions = sorted(p.name for p in DATA.iterdir() if p.is_dir())
    bundles = {r: service.from_site_data(DATA, r) for r in regions}
    for i in range(CASES):
        region = regions[i % len(regions)]
        b = bundles[region]
        stage_ids = sorted(b.stages)
        rankable = [s for s in stage_ids if b.stages[s]["rankable"]]
        stage_id = rng.choice(rankable if i % 4 else stage_ids)
        forms = sorted(b.units)
        owned = []
        for u, f in sorted(rng.sample(forms, rng.randint(0, min(40, len(forms))))):
            o = {"unit_id": u, "form": f}
            if rng.random() < 0.3:
                o["level"] = rng.randint(1, 60)
                o["plus_level"] = rng.choice([0, 0, 5, 40])
            owned.append(o)
        if rng.random() < 0.2:
            owned.append({"unit_id": 99999, "form": 0})
        mode = "owned_list"
        if i % 10 == 0:
            owned, mode = service.all_forms(b), "own_everything"
        elif i % 10 == 5:  # the typical collection (D-63) exercises over-limit filling (D-71)
            owned, mode = service.typical_forms(b), "typical_collection"
        w = {}
        for entry in doc["weights"]:
            if isinstance(entry["value"], int) and isinstance(entry["step"], int):
                w[entry["id"]] = rng.randint(entry["min"], entry["max"])
            else:
                w[entry["id"]] = rng.uniform(entry["min"], entry["max"])
        if i % 5 == 0:
            w = {e["id"]: e["value"] for e in doc["weights"]}
        settings = {"wallet_level": rng.randint(1, 10),
                    "default_level_tier": rng.choice(["lv1", "lv10", "lv20", "lv30",
                                                      "lv40", "lv50"]),
                    "owned_mode": mode}
        cases.append({"region": region, "stage_id": stage_id, "owned": owned,
                      "settings": settings, "weights": w})
    return cases, bundles


def test_python_and_javascript_rankings_are_identical(tmp_path):
    node = shutil.which("node")
    if node is None:
        if os.environ.get("CI"):
            pytest.fail("node is needed for the parity test in CI")
        pytest.skip("node not found; the parity test needs it")
    cases, bundles = make_cases()
    path = tmp_path / "cases.json"
    path.write_text(json.dumps({"data_dir": str(DATA), "cases": cases}))
    out = subprocess.run([node, str(ROOT / "tests/js/parity_runner.mjs"), str(path)],
                         capture_output=True, text=True, check=True, timeout=600)
    js = json.loads(out.stdout)
    # site/app/*.js are ES modules; without "type": "module" in package.json,
    # node warns on every import and parses each file twice.
    assert "MODULE_TYPELESS_PACKAGE_JSON" not in out.stderr, out.stderr
    assert len(js) == len(cases) >= 100
    ranked = 0
    for case, got in zip(cases, js, strict=True):
        py = service.rank_stage(bundles[case["region"]], case["stage_id"], case["owned"],
                                case["settings"], case["weights"])
        expected = json.loads(json.dumps(py))
        assert got == expected, f"{case['region']} {case['stage_id']}"
        ranked += bool(expected["lineups"])
    assert ranked >= 50  # most cases exercise a real ranking
    blocked = sum(any(w["code"] == "unmodeled_trait_majority" for w in r["warnings"])
                  for r in js)
    close = sum(s["close_call"] for r in js for lu in r["lineups"] for s in lu["slots"])
    assert blocked >= 3 and close >= 10  # the post-audit rules (A-5, A-6) are exercised
    assert all(s["runner_up"] is None or s["runner_up"]["unit_id"] != s["unit_id"]
               for r in js for lu in r["lineups"] for s in lu["slots"])  # D-57
    over = sum(s["over_role_limit"] for r in js for lu in r["lineups"] for s in lu["slots"])
    modes = {r["owned"]["mode"] for r in js}
    assert over >= 10  # fill with the next best (D-71) is exercised
    assert modes == {"own_everything", "typical_collection", "owned_list"}  # D-73
