"""Turn a wiki reading of the held-out candidates into benchmark entries and skip records.

The held-out benchmark set (docs/DECISIONS.md D-75, D-78, D-79) is filled from a reading
of the wiki pages of benchmarks/held_out_candidates.yml, done in a browser outside this
repo and copied into benchmarks/captures/. This tool reads that copy and derives:

- the entries of benchmarks/held_out_stages.yml: one per candidate the reading passed,
  with the permanent revision link and the unit IDs of the cat pages linked in the
  Strategy section; and
- the `skipped` records of benchmarks/held_out_candidates.yml: one per candidate the
  reading passed over, with its reason.

A cat page title such as `Salon_Cat_(Rare_Cat)` becomes a unit ID when exactly one unit
of the region's data (site/data/<region>/units.json, bc-dataset names) has that name as
its first form and the rarity code the title names (Normal 0, Special 1, Rare 2, Super
Rare 3, Uber Rare 4, Legend Rare 5; D-64). Nothing is guessed: the candidates are walked
in their order, and at the first candidate where the reading and the candidate list
disagree (a record out of order or missing, a page title that is not the stage's name, a
cat title that maps to no unit or to several, a repeated cat, an unknown reason, more
than held_out_size passes) the tool stops, reports why, and derives nothing after it,
because the pre-registration (D-78) allows no entry past an unrecorded candidate.

Examples:
  python tools/held_out_read.py
  python tools/held_out_read.py --capture benchmarks/captures/2026-11-30-heldout-read.json --write

Without --write it checks that the committed files equal what the reading gives.
Exit codes: 0 the files match (or were written), 1 they differ, 2 the reading and the
candidate list disagree, or an input is not valid.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import quote

import yaml

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import benchmark as bench_tool  # noqa: E402
from tools.validate_schemas import load_yaml  # noqa: E402

CAPTURE = ROOT / "benchmarks" / "captures" / "2026-11-30-heldout-read.json"
WIKI = "https://battlecats.miraheze.org/w/index.php?title="
# Characters MediaWiki leaves unencoded in a title (wfUrlencode); everything else, such as
# "&" in "Devils_&_Angels", is percent-encoded so the link names the right page.
TITLE_SAFE = ";@$!*(),/~:'"
RARITY = {"Normal_Cat": 0, "Special_Cat": 1, "Rare_Cat": 2, "Super_Rare_Cat": 3,
          "Uber_Rare_Cat": 4, "Legend_Rare_Cat": 5}
CAT_TITLE = re.compile(r"(?P<name>.+)_\((?P<rarity>" + "|".join(RARITY) + r")\)")
CHECKED_BY = "orchestrator (strategy-section links, Andrew's Chrome)"
HELD_OUT_HEADER = """\
# Benchmark, held-out set (docs/DECISIONS.md D-75, D-78, D-79; schemas/benchmark.schema.json;
# the same format as benchmarks/known_stages.yml). Stages that played no part in defining
# the typical collection (D-63), taken in order from the pre-registered candidates of
# benchmarks/held_out_candidates.yml. Each entry gives the stage, a permanent wiki revision
# link (with oldid) and the bc-dataset unit IDs of the cats linked in the page's Strategy
# section. Entries come from people reading the wiki; the tool never adds or guesses one,
# and never copies wiki text (the wiki's text is CC BY-SA 4.0).
#
# Written by `python tools/held_out_read.py --write` from the reading of {read_on}
# (benchmarks/captures/{capture}; who read it and how: benchmarks/captures/README.md).
# The comment after `recommended:` gives the en names of the units, from the data.
# `python tools/benchmark.py` scores this set separately from the first 20 stages.
"""


class Disagreement(Exception):
    """The reading and the candidate list disagree at one candidate."""


def wiki_url(title: str, rev: int) -> str:
    return f"{WIKI}{quote(title, safe=TITLE_SAFE)}&oldid={rev}"


def name_index(units_doc: dict) -> dict[tuple[str, int], list[int]]:
    """(first-form name, rarity code) -> unit IDs, from a region's units.json."""
    out: dict[tuple[str, int], list[int]] = {}
    for u in units_doc["units"]:
        if u["form"] == 0 and u["unit_name"] is not None:
            out.setdefault((u["unit_name"], u["rarity_code"]), []).append(u["unit_id"])
    return out


def cat_unit(title: str, index: dict[tuple[str, int], list[int]]) -> int:
    m = CAT_TITLE.fullmatch(title)
    if not m:
        raise Disagreement(f"cat page {title!r} does not end in a rarity such as (Rare_Cat)")
    name = m.group("name").replace("_", " ")
    ids = index.get((name, RARITY[m.group("rarity")]), [])
    if len(ids) != 1:
        raise Disagreement(f"cat page {title!r} matches {len(ids)} units by first-form name "
                           f"and rarity; it must match exactly one")
    return ids[0]


def derive(capture: dict, cands: dict, units_doc: dict) -> dict[str, Any]:
    """Entries, skip records and problems (a list with at most one stop) from a reading."""
    index = name_index(units_doc)
    order = cands["candidates"]
    by_id: dict[str, tuple[str, Any]] = {}
    problems: list[str] = []
    for p in capture["passed"]:
        by_id.setdefault(p["stage_id"], ("passed", p))
    for s in capture["skipped"]:
        if s[0] in by_id:
            problems.append(f"{s[0]} is recorded twice in the reading")
        by_id.setdefault(s[0], ("skipped", s))
    known = {c["stage_id"] for c in order}
    problems += [f"{sid} is in the reading but is not a candidate"
                 for sid in sorted(set(by_id) - known)]
    read = capture["candidates_read"]
    if len(capture["passed"]) + len(capture["skipped"]) != read:
        problems.append(f"the reading says {read} candidates were read but records "
                        f"{len(capture['passed']) + len(capture['skipped'])}")
    entries: list[dict[str, Any]] = []
    skipped: list[dict[str, Any]] = []
    stop = None
    seq = {"passed": [p["stage_id"] for p in capture["passed"]],
           "skipped": [s[0] for s in capture["skipped"]]}
    for pos, cand in enumerate(order):
        if len(entries) == cands["held_out_size"]:
            break
        sid = cand["stage_id"]
        try:
            if sid not in by_id:
                raise Disagreement("the reading has no record of it, though it comes before "
                                   "the set is full")
            kind, rec = by_id[sid]
            # Records of each kind must come in candidate order.
            if seq[kind] and seq[kind][0] != sid:
                raise Disagreement(f"the reading's {kind} list has {seq[kind][0]} before it")
            seq[kind].pop(0)
            if kind == "passed":
                entries.append(_entry(cand, rec, cands, capture, index))
            else:
                skipped.append(_skip(cand, rec, capture))
        except Disagreement as exc:
            stop = f"candidate {pos + 1}, {sid}: {exc}"
            break
    if stop:
        problems.append(stop)
    elif len(entries) < cands["held_out_size"]:
        problems.append(f"the reading gives {len(entries)} entries; the set holds "
                        f"{cands['held_out_size']} (read on until it is full)")
    else:
        left = seq["passed"] + seq["skipped"]
        if left:
            problems.append("the reading records candidates after the set was full: "
                            + ", ".join(left))
    return {"entries": entries, "skipped": skipped, "problems": problems}


def _same_name(cand: dict, title: str) -> None:
    if title.replace("_", " ") != cand["stage_name"]:
        raise Disagreement(f"page title {title!r} is not the stage's name "
                           f"{cand['stage_name']!r}")


def _entry(cand: dict, rec: dict, cands: dict, capture: dict, index: dict) -> dict[str, Any]:
    _same_name(cand, rec["title"])
    if not rec["cats"]:
        raise Disagreement("passed, but no cat page is recorded")
    units = [cat_unit(t, index) for t in rec["cats"]]
    if len(set(units)) != len(units):
        raise Disagreement("a unit is recorded twice")
    return {"stage_id": cand["stage_id"], "region": cands["region"],
            "game_version": cands["source"]["game_version"],
            "wiki_url": wiki_url(rec["title"], rec["rev"]),
            "recommended": [{"unit_id": u} for u in units],
            "checked_by": CHECKED_BY, "checked_on": capture["read_on"],
            "notes": "recommended = the cats linked in the page's Strategy section, as the "
                     "reading records them (benchmarks/captures/); page title to first-form "
                     f"name and rarity to unit_id through bc-dataset {cands['region']} "
                     f"{cands['source']['game_version']} names; base hit points and width "
                     "matched by the reader, not rechecked here; not a person's judgment of "
                     "the best cats."}


def _skip(cand: dict, rec: list, capture: dict) -> dict[str, Any]:
    reason = rec[1]
    if reason not in bench_tool.SKIP_REASONS:
        raise Disagreement(f"unknown reason {reason!r}")
    out: dict[str, Any] = {"stage_id": cand["stage_id"], "reason": reason, "wiki_url": None,
                           "checked_on": capture["read_on"]}
    if len(rec) == 4:
        if reason == "no_page":
            raise Disagreement("no_page, but a page is recorded")
        _same_name(cand, rec[2])
        out["wiki_url"] = wiki_url(rec[2], rec[3])
    elif len(rec) != 2:
        raise Disagreement(f"a skip record has {len(rec)} items, not 2 or 4")
    elif reason != "no_page":
        out["note"] = (f"{reason}: the reading records that the page was found but not its "
                       "title or revision, so there is no link; ask the reader for it.")
    return out


def held_out_text(entries: list[dict], units_doc: dict, capture: dict,
                  capture_name: str) -> str:
    names = {u["unit_id"]: u["unit_name"] for u in units_doc["units"] if u["form"] == 0}
    lines = [HELD_OUT_HEADER.format(read_on=capture["read_on"], capture=capture_name),
             'schema_version: "0.5.0"', "top_k: 10", "stages:"]
    for e in entries:
        comment = ", ".join(names[r["unit_id"]] for r in e["recommended"])
        lines += [f"  - stage_id: {e['stage_id']}", f"    region: {e['region']}",
                  f'    game_version: "{e["game_version"]}"',
                  f"    wiki_url: {json.dumps(e['wiki_url'])}",
                  f"    recommended:   # {comment}"]
        lines += [f"      - unit_id: {r['unit_id']}" for r in e["recommended"]]
        lines += [f"    checked_by: {json.dumps(e['checked_by'])}",
                  f'    checked_on: "{e["checked_on"]}"',
                  f"    notes: {json.dumps(e['notes'])}"]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Derive the held-out benchmark entries and skip records from a wiki "
                    "reading of the candidates (docs/DECISIONS.md D-79), and check or write "
                    "them.",
        epilog="Examples:\n  python tools/held_out_read.py\n"
               "  python tools/held_out_read.py --capture "
               "benchmarks/captures/2026-11-30-heldout-read.json --write",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--capture", type=Path, default=CAPTURE,
                        help="the reading (default: the committed 2026-11-30 reading)")
    parser.add_argument("--data", type=Path, default=ROOT / "site" / "data",
                        help="site data folder with the region's units.json")
    parser.add_argument("--held-out", type=Path, default=bench_tool.HELD_OUT,
                        help=argparse.SUPPRESS)
    parser.add_argument("--candidates", type=Path, default=bench_tool.CANDIDATES,
                        help=argparse.SUPPRESS)
    parser.add_argument("--write", action="store_true",
                        help="write the entries and skip records (only into an empty set)")
    args = parser.parse_args(argv)
    try:
        capture = json.loads(args.capture.read_text(encoding="utf-8"))
        cands = bench_tool.load_candidates(args.candidates)
        units_doc = json.loads((args.data / cands["region"] / "units.json").read_text(
            encoding="utf-8"))
        held = bench_tool.load(args.held_out)
    except (OSError, ValueError, KeyError) as exc:
        print(f"held_out_read: cannot read an input: {exc}. What to do: check the paths "
              "(--help).", file=sys.stderr)
        return 2
    got = derive(capture, cands, units_doc)
    if got["problems"]:
        print("held_out_read: the reading and the candidates disagree: "
              + "; ".join(got["problems"]) + ". Nothing derived past that point. What to do: "
              "ask the reader to recheck that candidate; never fill it in by guess "
              "(docs/DECISIONS.md D-78, D-79).", file=sys.stderr)
        return 2
    rel = args.capture.name
    if args.write:
        if held["stages"] or cands["skipped"]:
            print("held_out_read: the held-out set or its skip list is not empty; a reading "
                  "is written once. What to do: compare with the default check instead.",
                  file=sys.stderr)
            return 2
        args.held_out.write_text(held_out_text(got["entries"], units_doc, capture, rel),
                                 encoding="utf-8")
        cands["skipped"] = got["skipped"]
        args.candidates.write_text(bench_tool.CANDIDATES_HEADER + yaml.safe_dump(
            cands, sort_keys=False, allow_unicode=True, width=88), encoding="utf-8")
        bench_tool.load(args.held_out)
        bench_tool.load_candidates(args.candidates)
        print(f"held_out_read: wrote {len(got['entries'])} entries and "
              f"{len(got['skipped'])} skip records")
        return 0
    held_doc = load_yaml(args.held_out.read_text(encoding="utf-8"))
    if held_doc["stages"] != got["entries"] or cands["skipped"] != got["skipped"]:
        print(f"held_out_read: the committed files differ from what {rel} gives. What to do: "
              "find out why before changing either; the reading is the record.",
              file=sys.stderr)
        return 1
    print(f"held_out_read: ok ({len(got['entries'])} entries and {len(got['skipped'])} skip "
          f"records match {rel})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
