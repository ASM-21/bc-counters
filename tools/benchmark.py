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


MODES = {"own-everything": service.all_forms, "typical": service.typical_forms}


def run(doc: dict, data_dir: Path, mode: str = "own-everything"
        ) -> list[tuple[dict, benchmark.Overlap]]:
    values, _, _ = weights.load()
    bundles: dict[str, service.Bundle] = {}
    out = []
    for entry in doc["stages"]:
        region = entry["region"]
        if region not in bundles:
            bundles[region] = service.from_site_data(data_dir, region)
        b = bundles[region]
        result = service.rank_stage(b, entry["stage_id"], MODES[mode](b), SETTINGS,
                                    values)
        ranked = [(s["unit_id"], s["form"]) for s in
                  (result["lineups"][0]["slots"] if result["lineups"] else [])]
        wanted = [(r["unit_id"], r.get("form")) for r in entry["recommended"]]
        out.append((entry, benchmark.overlap(ranked, wanted, doc["top_k"])))
    return out


def unit_percentiles(doc: dict, data_dir: Path, mode: str = "own-everything"
                     ) -> tuple[list[float], int]:
    """Second view (D-60): for each recommended unit the tool can score in the mode's owned
    set, its rank among the stage's scored units (best form each, default tier), as a
    percent of the number of units (1 is best). Returns (percents, recommended units not
    scored or not in the owned set)."""
    from bc_counters import model

    values, _, _ = weights.load()
    out: list[float] = []
    not_scored = 0
    bundles: dict[str, service.Bundle] = {}
    for entry in doc["stages"]:
        region = entry["region"]
        if region not in bundles:
            bundles[region] = service.from_site_data(data_dir, region)
        b = bundles[region]
        stage = b.stages[entry["stage_id"]]
        shares = model.threat_shares(stage, b.enemies, values)
        cands, *_ = model._candidates(stage, b.enemies, shares, b.units, MODES[mode](b),
                                      SETTINGS, values, [])
        best: dict[int, float] = {}
        for c in cands:
            uid = c["unit"]["unit_id"]
            best[uid] = max(best.get(uid, c["score"]), c["score"])
        for rec in entry["recommended"]:
            if rec["unit_id"] not in best:
                not_scored += 1
                continue
            higher = sum(1 for v in best.values() if v > best[rec["unit_id"]])
            out.append(100 * (higher + 1) / len(best))
    return out, not_scored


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
    import statistics
    for mode in MODES:
        try:
            results = run(doc, args.data, mode)
        except BcCountersError as exc:
            print(f"benchmark: {exc}", file=sys.stderr)
            return 2
        for entry, r in results:
            if args.verbose:
                print(f"{mode} {entry['region']} {entry['stage_id']}: {r.matched} of "
                      f"{r.recommended} recommended unit(s) in the top {doc['top_k']}")
        total = benchmark.overall(r for _, r in results)
        print(f"benchmark {mode}: {len(results)} stage(s): {total.matched} of "
              f"{total.recommended} recommended unit(s) in the top {doc['top_k']} "
              f"({round(100 * total.share)}%)")
        pcts, not_in = unit_percentiles(doc, args.data, mode)
        if pcts:
            print(f"benchmark {mode}: recommended units in the owned set and scored: "
                  f"{len(pcts)}, median rank in the top {round(statistics.median(pcts))}% "
                  f"of scored units; {not_in} not scored or not in the set")
    return 0


if __name__ == "__main__":
    sys.exit(main())
