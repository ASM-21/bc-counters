"""Run the benchmark: top-K overlap between the tool and wiki-recommended units.

Two files, scored and reported separately (docs/DECISIONS.md D-75):
- benchmarks/known_stages.yml, the first set (20 stages, read on 2026-11-09). The typical
  collection (D-63) was defined after the own-everything result on these stages, so they
  cannot test that choice.
- benchmarks/held_out_stages.yml, the held-out set: stages that played no part in
  defining the typical collection. It is filled from wiki readings by people; the tool
  never adds entries. Which stages may enter it is fixed in advance
  (benchmarks/held_out_candidates.yml, D-78): 80 candidates drawn with seed 20261126
  (draw_candidates below), read in order; the set is the first 20 that pass the
  selection rule, and every skipped candidate is recorded with its reason. The tool
  stops if the held-out file breaks that order.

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

Exit codes: 0 ran (or nothing to run), 2 a benchmark file or the data is not valid, a
stage is in both sets, or the held-out set does not follow its pre-registered candidates.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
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
CANDIDATES = ROOT / "benchmarks" / "held_out_candidates.yml"
CANDIDATES_SCHEMA = ROOT / "schemas" / "held_out_candidates.schema.json"
# The held-out draw (D-78): seed, candidates drawn, and the size of the set.
DRAW_SEED = 20261126
CANDIDATE_COUNT = 80
HELD_OUT_SIZE = 20
SKIP_REASONS = ("no_page", "no_match", "no_strategy_section", "no_cat_link")
DRAW_RULE = ("The stages of site/data/en/stage_index.json, in its file order, that the tool "
             "ranks at the default weights (rankable) and that have a name, leaving out the 20 "
             "stages of benchmarks/known_stages.yml; shuffled with Python's "
             "random.Random(20261126).shuffle; the first 80 (tools/benchmark.py "
             "draw_candidates).")
SELECTION_RULE = ("Read the candidates in this order. A candidate enters the held-out set when "
                  "its wiki stage page is found by the stage's name, the page's enemy base hit "
                  "points and stage width equal enemy_base_hp and stage_width here, and the page "
                  "has a Strategy section that links at least one cat page. The set is the first "
                  "20 that pass; the read stops there. Every candidate passed over before that is "
                  "recorded under skipped with its reason (no_page, no_match, "
                  "no_strategy_section, no_cat_link). The recommended cats are the cat pages "
                  "linked in the Strategy section only, mapped to unit IDs as in the first 20 "
                  "(benchmarks/known_stages.yml).")
CANDIDATES_HEADER = (
    "# Benchmark, held-out candidates (docs/DECISIONS.md D-78; schema\n"
    "# schemas/held_out_candidates.schema.json). The pre-registered draw for\n"
    "# benchmarks/held_out_stages.yml, fixed before any wiki page is read, so the read cannot\n"
    "# pick stages to suit the tool. Written once by `python tools/benchmark.py\n"
    "# --write-candidates`; after that only `skipped` grows, one record per candidate the\n"
    "# read passes over. A test checks the list against a fresh draw from the committed\n"
    "# stage index, and the benchmark stops if the held-out file breaks the order.\n")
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


def draw_candidates(index: dict, first: dict, seed: int = DRAW_SEED,
                    count: int = CANDIDATE_COUNT) -> list[str]:
    """The held-out draw (D-78): the stages of a region's stage_index.json, in its file
    order, that the tool ranks (rankable at the default weights) and that have a name,
    leaving out the first set's stages; shuffled with random.Random(seed); the first
    count. A name is needed because the wiki page is looked up by it."""
    first_ids = {e["stage_id"] for e in first["stages"] if e["region"] == index["region"]}
    pool = [s["stage_id"] for s in index["stages"]
            if s["rankable"] and s["stage_name"] is not None and s["stage_id"] not in first_ids]
    random.Random(seed).shuffle(pool)  # noqa: S311 (a reproducible sample, not security)
    return pool[:count]


def candidates_from_data(data_dir: Path, first: dict, region: str = "en") -> dict[str, Any]:
    """The candidates part of benchmarks/held_out_candidates.yml, drawn from site data:
    the source (stage index hash and inputs) and each candidate with the stage facts the
    wiki page must match."""
    index_path = Path(data_dir) / region / "stage_index.json"
    raw = index_path.read_bytes()
    index = json.loads(raw)
    ids = draw_candidates(index, first)
    profiles = {}
    for path in sorted((Path(data_dir) / region / "stages").glob("*.json")):
        for p in json.loads(path.read_text(encoding="utf-8"))["profiles"]:
            profiles[p["stage_id"]] = p
    return {
        "region": region, "seed": DRAW_SEED, "candidate_count": CANDIDATE_COUNT,
        "held_out_size": HELD_OUT_SIZE,
        "source": {"stage_index": f"site/data/{region}/stage_index.json",
                   "stage_index_sha256": hashlib.sha256(raw).hexdigest(),
                   "dataset_commit": index["inputs"]["bc_dataset"]["dataset_commit"],
                   "game_version": index["game_version"]},
        "candidates": [{"stage_id": i, "stage_name": profiles[i]["stage_name"],
                        "enemy_base_hp": profiles[i]["enemy_base_hp"],
                        "stage_width": profiles[i]["stage_width"],
                        "max_enemies": profiles[i]["max_enemies"]} for i in ids],
    }


def load_candidates(path: Path = CANDIDATES) -> dict[str, Any]:
    """benchmarks/held_out_candidates.yml, checked against its schema."""
    doc = load_yaml(Path(path).read_text(encoding="utf-8"))
    schema = json.loads(CANDIDATES_SCHEMA.read_text(encoding="utf-8"))
    errors = list(Draft202012Validator(schema).iter_errors(doc))
    if errors:
        raise ValueError(f"{Path(path).name} is not valid: {errors[0].message}")
    return doc


def preregistration_problems(held: dict, cands: dict) -> list[str]:
    """Where the held-out file breaks its pre-registration (D-78), or []. Entries must be
    candidates of the same region, taken in draw order, each candidate before the last
    entry either an entry or recorded as skipped, at most held_out_size entries, and no
    skip recorded after the set is full."""
    order = [c["stage_id"] for c in cands["candidates"]]
    skipped = [s["stage_id"] for s in cands["skipped"]]
    problems = []
    for sid in sorted({s for s in skipped if skipped.count(s) > 1}):
        problems.append(f"{sid} is recorded as skipped more than once")
    for sid in skipped:
        if sid not in order:
            problems.append(f"skipped {sid} is not a candidate")
    held_ids = [e["stage_id"] for e in held["stages"]]
    for e in held["stages"]:
        if e["region"] != cands["region"]:
            problems.append(f"{e['region']} {e['stage_id']}: the candidates are {cands['region']}")
        elif e["stage_id"] not in order:
            problems.append(f"{e['stage_id']} is not one of the pre-registered candidates")
        elif e["stage_id"] in skipped:
            problems.append(f"{e['stage_id']} is both an entry and recorded as skipped")
    if len(held_ids) > cands["held_out_size"]:
        problems.append(f"{len(held_ids)} entries; the set holds {cands['held_out_size']}")
    if problems:
        return problems
    pending = list(held_ids)
    last = -1
    for pos, sid in enumerate(order):
        if not pending:
            break
        if sid in skipped:
            continue
        if sid != pending[0]:
            problems.append(f"{sid} comes before {pending[0]} in the draw but is neither an "
                            "entry nor recorded as skipped")
            return problems
        pending.pop(0)
        last = pos
    if len(held_ids) == cands["held_out_size"]:
        late = [sid for sid in skipped if order.index(sid) > last]
        if late:
            problems.append("skipped after the set was full: " + ", ".join(late))
    return problems


def popularity_order(first: dict) -> list[int]:
    """Unit IDs ordered by how many first-set stages link them (most first, ties by unit ID).
    The first set played no part in the held-out pages, so this list is stage-blind there
    (delta audit 4, d4-1; D-80)."""
    counts: dict[int, int] = {}
    for entry in first["stages"]:
        for uid in {r["unit_id"] for r in entry["recommended"]}:
            counts[uid] = counts.get(uid, 0) + 1
    return sorted(counts, key=lambda u: (-counts[u], u))


def popularity_baseline(first: dict, doc: dict, data_dir: Path, mode: str) -> int:
    """Recommended units the stage-blind popularity list puts in its top_k on each stage of
    doc: the most-linked units of the first set that the mode can field on that stage (the
    candidates the model scores), first top_k of them, summed over the stages (D-80)."""
    values, _, _ = weights.load()
    owned_mode, forms = MODES[mode]
    order = popularity_order(first)
    matched = 0
    for entry in doc["stages"]:
        b = _bundle(data_dir, entry["region"])
        stage = b.stages[entry["stage_id"]]
        shares = model.threat_shares(stage, b.enemies, values)
        cands, *_ = model._candidates(stage, b.enemies, shares, b.units, forms(b),
                                      dict(SETTINGS, owned_mode=owned_mode), values, [])
        eligible = {c["unit"]["unit_id"] for c in cands}
        picked = [u for u in order if u in eligible][:doc["top_k"]]
        wanted = {r["unit_id"] for r in entry["recommended"]}
        matched += len(wanted & set(picked))
    return matched


def overlap_stages(first: dict, held: dict) -> list[str]:
    """Stages listed in both sets (the held-out set must not repeat the first set)."""
    a = {(e["region"], e["stage_id"]) for e in first["stages"]}
    return sorted(f"{r} {s}" for r, s in {(e["region"], e["stage_id"])
                                         for e in held["stages"]} & a)


def report(name: str, doc: dict, data_dir: Path, verbose: bool,
           first: dict | None = None) -> list[str]:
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
        if first is not None:
            pop = popularity_baseline(first, doc, data_dir, mode)
            lines.append(f"benchmark {name}, {mode}: popularity baseline, the {doc['top_k']} "
                         f"cats the first set links most that the mode can field: {pop} of "
                         f"{s['recommended']}")
        if s["median_pct"] is not None:
            lines.append(f"benchmark {name}, {mode}: recommended units in the owned set and "
                         f"scored: {s['scored_recommended']}, median rank in the top "
                         f"{round(s['median_pct'])}% of scored units; {s['not_in']} not "
                         "scored or not in the set")
    return lines


def write_candidates(args: argparse.Namespace) -> int:
    """Write the pre-registered draw once; never overwrite it (its skipped records and its
    hash would be lost)."""
    import yaml

    from bc_counters.contract import SCHEMA_VERSION
    if args.candidates.exists():
        print(f"benchmark: {args.candidates.name} exists; a pre-registered draw is never "
              "redrawn. What to do: record skips in it, or start a new set with a new "
              "decision.", file=sys.stderr)
        return 2
    if not (args.drawn_on and args.drawn_by):
        print("benchmark: --write-candidates needs --drawn-on and --drawn-by.", file=sys.stderr)
        return 2
    drawn = candidates_from_data(args.data, load(args.file))
    doc = {"schema_version": SCHEMA_VERSION, "region": drawn["region"], "seed": drawn["seed"],
           "candidate_count": drawn["candidate_count"], "held_out_size": drawn["held_out_size"],
           "drawn_on": args.drawn_on, "drawn_by": args.drawn_by, "source": drawn["source"],
           "draw_rule": DRAW_RULE, "selection_rule": SELECTION_RULE,
           "candidates": drawn["candidates"], "skipped": []}
    text = CANDIDATES_HEADER + yaml.safe_dump(doc, sort_keys=False, allow_unicode=True,
                                              width=88)
    args.candidates.write_text(text, encoding="utf-8")
    load_candidates(args.candidates)
    print(f"benchmark: wrote {len(doc['candidates'])} candidate(s) to {args.candidates.name}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Report top-K overlap with wiki-recommended units, for the first set and "
                    "the held-out set separately.",
        epilog="Examples:\n  python tools/benchmark.py\n"
               "  python tools/benchmark.py --data site/data --verbose",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--file", type=Path, default=FILE, help=argparse.SUPPRESS)
    parser.add_argument("--held-out", type=Path, default=HELD_OUT, help=argparse.SUPPRESS)
    parser.add_argument("--candidates", type=Path, default=CANDIDATES, help=argparse.SUPPRESS)
    parser.add_argument("--data", type=Path, default=ROOT / "site" / "data",
                        help="site data folder (default site/data)")
    parser.add_argument("--verbose", action="store_true", help="print every stage")
    parser.add_argument("--write-candidates", action="store_true",
                        help="draw the held-out candidates (D-78) and write them, only if "
                             "benchmarks/held_out_candidates.yml does not exist yet")
    parser.add_argument("--drawn-on", help="date of the draw, YYYY-MM-DD (with --write-candidates)")
    parser.add_argument("--drawn-by", help="who drew it (with --write-candidates)")
    args = parser.parse_args(argv)
    if args.write_candidates:
        return write_candidates(args)
    try:
        first = load(args.file)
        held = load(args.held_out) if args.held_out.is_file() else {"stages": []}
    except ValueError as exc:
        print(f"benchmark: {exc}. What to do: fix it (schemas/benchmark.schema.json).",
              file=sys.stderr)
        return 2
    try:
        cands = load_candidates(args.candidates)
    except (ValueError, OSError) as exc:
        print(f"benchmark: {exc}. What to do: restore benchmarks/held_out_candidates.yml "
              "(schemas/held_out_candidates.schema.json).", file=sys.stderr)
        return 2
    broken = preregistration_problems(held, cands)
    if broken:
        print(f"benchmark: {args.held_out.name} does not follow its pre-registered candidates: "
              f"{'; '.join(broken)}. What to do: take entries in draw order and record every "
              f"skipped candidate in {args.candidates.name} (docs/DECISIONS.md D-78).",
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
            base = first if doc is held else None
            for line in report(name, doc, args.data, args.verbose, first=base):
                print(line)
    except BcCountersError as exc:
        print(f"benchmark: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
