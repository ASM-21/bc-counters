"""Run the benchmark: top-K overlap between the tool and wiki-recommended units.

Two files, scored and reported separately (docs/DECISIONS.md D-75):
- benchmarks/known_stages.yml, the first set (20 stages, read on 2026-11-09). The typical
  collection (D-63) was defined after the own-everything result on these stages, so they
  cannot test that choice.
- benchmarks/held_out_stages.yml, the held-out set: stages that played no part in
  defining the typical collection (a seeded sample of rankable en stages not in the
  first set). It is filled from wiki readings by people; the tool never adds entries.

Both use schemas/benchmark.schema.json and list stages with the units a Battle Cats Wiki
revision recommends. For each stage and owned-set mode the tool ranks lineups and counts
how many recommended units are among the first top_k forms of lineup 1
(bc_counters.benchmark.overlap). Modes: own-everything, typical (Normal to Super Rare,
D-63) and typical-plus-uber, the Uber Rare variant (rarity codes 0 to 4), reported
because the delta audit found the typical result does not survive it. Each mode also gets
a chance level: the recommended units expected among 10 random distinct units of the
mode's scored units, summed over the stages. The result is a plain count; the wiki's
list is also an opinion.

Examples:
  python tools/benchmark.py
  python tools/benchmark.py --data site/data --verbose

Exit codes: 0 ran (or nothing to run), 2 a benchmark file or the data is not valid, or a
stage is in both sets.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from bc_counters import benchmark, model, service, weights  # noqa: E402
from bc_counters.contract import TYPICAL_RARITY_CODES  # noqa: E402
from bc_counters.errors import BcCountersError  # noqa: E402
from tools.validate_schemas import load_yaml  # noqa: E402

FILE = ROOT / "benchmarks" / "known_stages.yml"
HELD_OUT = ROOT / "benchmarks" / "held_out_stages.yml"
SCHEMA = ROOT / "schemas" / "benchmark.schema.json"
SETTINGS = {"wallet_level": 5, "default_level_tier": "lv30"}
UBER_RARE = 4
CHANCE_PICKS = 10


def _uber(bundle: service.Bundle) -> list[dict[str, Any]]:
    return service.typical_forms(bundle, TYPICAL_RARITY_CODES + (UBER_RARE,))


# mode -> (the result's owned.mode, the owned list). The Uber Rare variant is a list the
# benchmark builds, not a mode of the CLI or the site, so it is labeled owned_list.
MODES = {"own-everything": ("own_everything", service.all_forms),
         "typical": ("typical_collection", service.typical_forms),
         "typical-plus-uber": ("owned_list", _uber)}


def load(path: Path) -> dict[str, Any]:
    """A benchmark file, checked against its schema (ValueError when it is not valid)."""
    doc = load_yaml(Path(path).read_text(encoding="utf-8"))
    errors = list(Draft202012Validator(json.loads(SCHEMA.read_text())).iter_errors(doc))
    if errors:
        raise ValueError(f"{Path(path).name} is not valid: {errors[0].message}")
    return doc


_BUNDLES: dict[tuple[str, str], service.Bundle] = {}


def _bundle(data_dir: Path, region: str) -> service.Bundle:
    key = (str(data_dir), region)
    if key not in _BUNDLES:
        _BUNDLES[key] = service.from_site_data(data_dir, region)
    return _BUNDLES[key]


def run(doc: dict, data_dir: Path, mode: str = "own-everything"
        ) -> list[tuple[dict, benchmark.Overlap]]:
    values, _, _ = weights.load()
    owned_mode, forms = MODES[mode]
    out = []
    for entry in doc["stages"]:
        b = _bundle(data_dir, entry["region"])
        result = service.rank_stage(b, entry["stage_id"], forms(b),
                                    dict(SETTINGS, owned_mode=owned_mode), values)
        ranked = [(s["unit_id"], s["form"]) for s in
                  (result["lineups"][0]["slots"] if result["lineups"] else [])]
        wanted = [(r["unit_id"], r.get("form")) for r in entry["recommended"]]
        out.append((entry, benchmark.overlap(ranked, wanted, doc["top_k"])))
    return out


def ranked_stages(doc: dict, data_dir: Path) -> int:
    """Stages the tool ranks at the default weights (the others get a warning instead)."""
    values, _, _ = weights.load()
    n = 0
    for entry in doc["stages"]:
        b = _bundle(data_dir, entry["region"])
        stage = b.stages[entry["stage_id"]]
        shares = model.threat_shares(stage, b.enemies, values)
        n += stage["rankable"] and not model.blocked_by_unmodeled(stage, b.enemies, shares)
    return n


def unit_percentiles(doc: dict, data_dir: Path, mode: str = "own-everything"
                     ) -> tuple[list[float], int]:
    """Second view (D-60): for each recommended unit the tool can score in the mode's owned
    set, its rank among the stage's scored units (best form each, default tier), as a
    percent of the number of units (1 is best). Returns (percents, recommended units not
    scored or not in the owned set)."""
    values, _, _ = weights.load()
    owned_mode, forms = MODES[mode]
    out: list[float] = []
    not_scored = 0
    for entry in doc["stages"]:
        b = _bundle(data_dir, entry["region"])
        stage = b.stages[entry["stage_id"]]
        shares = model.threat_shares(stage, b.enemies, values)
        cands, *_ = model._candidates(stage, b.enemies, shares, b.units, forms(b),
                                      dict(SETTINGS, owned_mode=owned_mode), values, [])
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


def chance(doc: dict, data_dir: Path, mode: str = "typical") -> tuple[int, float]:
    """(scored units in the mode's owned set, chance level): the recommended units expected
    among CHANCE_PICKS random distinct units of that pool, summed over the stages (one pool
    per region; the first region's size is returned)."""
    _, forms = MODES[mode]
    expected = 0.0
    size = 0
    for entry in doc["stages"]:
        b = _bundle(data_dir, entry["region"])
        pool = {o["unit_id"] for o in forms(b) if b.units[(o["unit_id"], o["form"])]["scored"]}
        size = size or len(pool)
        expected += sum(1 for r in entry["recommended"] if r["unit_id"] in pool) \
            * CHANCE_PICKS / len(pool)
    return size, expected


def summary(doc: dict, data_dir: Path, mode: str) -> dict[str, Any]:
    """Everything the report and the claims state for one set and mode."""
    total = benchmark.overall(r for _, r in run(doc, data_dir, mode))
    pcts, not_in = unit_percentiles(doc, data_dir, mode)
    pool, expected = chance(doc, data_dir, mode)
    return {"stages": len(doc["stages"]), "ranked": ranked_stages(doc, data_dir),
            "matched": total.matched, "recommended": total.recommended, "share": total.share,
            "pool": pool, "chance": expected, "scored_recommended": len(pcts),
            "not_in": not_in, "median_pct": statistics.median(pcts) if pcts else None}


def overlap_stages(first: dict, held: dict) -> list[str]:
    """Stages listed in both sets (the held-out set must not repeat the first set)."""
    a = {(e["region"], e["stage_id"]) for e in first["stages"]}
    return sorted(f"{r} {s}" for r, s in {(e["region"], e["stage_id"])
                                         for e in held["stages"]} & a)


def report(name: str, doc: dict, data_dir: Path, verbose: bool) -> list[str]:
    if not doc["stages"]:
        return [f"benchmark {name}: 0 stage(s) listed; nothing to compare yet "
                "(docs/BENCHMARKS.md)"]
    lines = []
    for mode in MODES:
        if verbose:
            for entry, r in run(doc, data_dir, mode):
                lines.append(f"{name} {mode} {entry['region']} {entry['stage_id']}: "
                             f"{r.matched} of {r.recommended} recommended unit(s) in the top "
                             f"{doc['top_k']}")
        s = summary(doc, data_dir, mode)
        lines.append(f"benchmark {name}, {mode}: {s['stages']} stage(s), {s['ranked']} "
                     f"ranked: {s['matched']} of {s['recommended']} recommended unit(s) in "
                     f"the top {doc['top_k']} ({round(100 * s['share'])}%); chance about "
                     f"{s['chance']:.1f} from {CHANCE_PICKS} random of {s['pool']} scored units")
        if s["median_pct"] is not None:
            lines.append(f"benchmark {name}, {mode}: recommended units in the owned set and "
                         f"scored: {s['scored_recommended']}, median rank in the top "
                         f"{round(s['median_pct'])}% of scored units; {s['not_in']} not "
                         "scored or not in the set")
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Report top-K overlap with wiki-recommended units, for the first set and "
                    "the held-out set separately.",
        epilog="Examples:\n  python tools/benchmark.py\n"
               "  python tools/benchmark.py --data site/data --verbose",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--file", type=Path, default=FILE, help=argparse.SUPPRESS)
    parser.add_argument("--held-out", type=Path, default=HELD_OUT, help=argparse.SUPPRESS)
    parser.add_argument("--data", type=Path, default=ROOT / "site" / "data",
                        help="site data folder (default site/data)")
    parser.add_argument("--verbose", action="store_true", help="print every stage")
    args = parser.parse_args(argv)
    try:
        first = load(args.file)
        held = load(args.held_out) if args.held_out.is_file() else {"stages": []}
    except ValueError as exc:
        print(f"benchmark: {exc}. What to do: fix it (schemas/benchmark.schema.json).",
              file=sys.stderr)
        return 2
    both = overlap_stages(first, held)
    if both:
        print(f"benchmark: stage(s) in both the first and the held-out set: {', '.join(both)}. "
              "What to do: the held-out set must be new stages; remove them from "
              f"{args.held_out.name}.", file=sys.stderr)
        return 2
    if not first["stages"] and not held["stages"]:
        print("benchmark: 0 stage(s) listed; nothing to compare (filling it is a human task, "
              "docs/HUMAN_VERIFICATION.md)")
        return 0
    try:
        for name, doc in (("first set", first), ("held-out set", held)):
            for line in report(name, doc, args.data, args.verbose):
                print(line)
    except BcCountersError as exc:
        print(f"benchmark: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
