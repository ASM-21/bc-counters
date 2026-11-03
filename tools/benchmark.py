"""Run the benchmark: top-K overlap between the tool and wiki-recommended units.

benchmarks/known_stages.yml (schemas/benchmark.schema.json) lists stages with
the units a Battle Cats Wiki revision recommends. For each stage the tool ranks
lineups as if every form were owned, takes the first top_k forms of lineup 1,
and counts how many recommended units appear (bc_counters.benchmark.overlap).
The result is a plain count; the wiki's list is also an opinion. Filling the
file is a human task (docs/HUMAN_VERIFICATION.md).

Examples:
  python tools/benchmark.py
  python tools/benchmark.py --data site/data --verbose

Exit codes: 0 ran (or nothing to run), 2 the benchmark file or data is not valid.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from bc_counters import benchmark, service, weights  # noqa: E402
from bc_counters.errors import BcCountersError  # noqa: E402
from tools.validate_schemas import load_yaml  # noqa: E402

FILE = ROOT / "benchmarks" / "known_stages.yml"
SCHEMA = ROOT / "schemas" / "benchmark.schema.json"
SETTINGS = {"wallet_level": 5, "default_level_tier": "lv30"}


def run(doc: dict, data_dir: Path) -> list[tuple[dict, benchmark.Overlap]]:
    values, _, _ = weights.load()
    bundles: dict[str, service.Bundle] = {}
    out = []
    for entry in doc["stages"]:
        region = entry["region"]
        if region not in bundles:
            bundles[region] = service.from_site_data(data_dir, region)
        b = bundles[region]
        result = service.rank_stage(b, entry["stage_id"], service.all_forms(b), SETTINGS,
                                    values)
        ranked = [(s["unit_id"], s["form"]) for s in
                  (result["lineups"][0]["slots"] if result["lineups"] else [])]
        wanted = [(r["unit_id"], r.get("form")) for r in entry["recommended"]]
        out.append((entry, benchmark.overlap(ranked, wanted, doc["top_k"])))
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Report top-K overlap with wiki-recommended units.",
        epilog="Examples:\n  python tools/benchmark.py\n"
               "  python tools/benchmark.py --data site/data --verbose",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--file", type=Path, default=FILE, help=argparse.SUPPRESS)
    parser.add_argument("--data", type=Path, default=ROOT / "site" / "data",
                        help="site data folder (default site/data)")
    parser.add_argument("--verbose", action="store_true", help="print every stage")
    args = parser.parse_args(argv)
    doc = load_yaml(args.file.read_text(encoding="utf-8"))
    errors = list(Draft202012Validator(json.loads(SCHEMA.read_text())).iter_errors(doc))
    if errors:
        print(f"benchmark: {args.file.name} is not valid: {errors[0].message}. What to do: "
              "fix it (schemas/benchmark.schema.json).", file=sys.stderr)
        return 2
    if not doc["stages"]:
        print("benchmark: 0 stage(s) listed; nothing to compare (filling it is a human task, "
              "docs/HUMAN_VERIFICATION.md)")
        return 0
    try:
        results = run(doc, args.data)
    except BcCountersError as exc:
        print(f"benchmark: {exc}", file=sys.stderr)
        return 2
    for entry, r in results:
        if args.verbose:
            print(f"{entry['region']} {entry['stage_id']}: {r.matched} of {r.recommended} "
                  f"recommended unit(s) in the top {doc['top_k']}")
    total = benchmark.overall(r for _, r in results)
    print(f"benchmark: {len(results)} stage(s): {total.matched} of {total.recommended} "
          f"recommended unit(s) in the top {doc['top_k']} ({round(100 * total.share)}%)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
