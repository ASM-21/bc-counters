"""Derive the list of summon-only units (config/summon_units.yml).

Some unit IDs are not deployed from the lineup: another cat summons them in
battle. bc-dataset does not publish this (its registry leaves raw unit-file index
110 unread), so this tool derives the list from two readings, each at a pinned
commit, and records both:

1. BCU's rule (Battle Cats Ultimate, battle/data/DataUnit.java line 200 at
   8920447e): a form whose stat line has index 110 other than -1 summons the unit
   with that ID ("SPIRIT"); battle/LineUp.java lines 354-364 attach that unit to
   its summoner, not to a lineup slot. The rule is applied to the raw
   DataLocal/unitNNN.csv files of BCData's GitHub copy (read with git, read only;
   nothing from them is committed except the derived IDs).
2. battlecatsinfo (MIT) data/cat.tsv: row k is unit k-1 after the header; its
   obtain column reads 可由貓咪召喚出 ("can be summoned by a cat") for these units.

The list is the BCU rule's IDs. It is written only when battlecatsinfo does not
contradict it (calling another unit summoned, or giving another obtain text);
units battlecatsinfo is silent about are recorded as bcu_rule_only.

Examples:
  python tools/summon_units.py --bcdata ../BCData --commit ce139aac --folder 14.7.0en \\
      --bcinfo ../battlecatsinfo --bcinfo-commit 4baf8c1b --region en
  python tools/summon_units.py --help

Exit codes: 0 written, 1 the readings disagree, 2 bad input.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import yaml

from bc_counters.contract import SCHEMA_VERSION

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "config" / "summon_units.yml"
SUMMON_TEXT = "可由貓咪召喚出"


def git(repo: Path, *args: str, data: bytes | None = None) -> bytes:
    return subprocess.run(["git", "-C", str(repo), *args], input=data, capture_output=True,
                          check=True).stdout


def bcu_reading(repo: Path, commit: str, folder: str) -> tuple[dict[int, list[list[int]]],
                                                                 int]:
    """Summoned unit ID -> summoner [unit_id, form] pairs, and the number of unit files."""
    listing = git(repo, "ls-tree", "--name-only", commit, "--", f"{folder}/DataLocal/")
    paths = [p for p in listing.decode().split()
             if p.rsplit("/", 1)[1].startswith("unit") and p.endswith(".csv")
             and p.rsplit("/", 1)[1][4:-4].isdigit()]
    batch = "".join(f"{commit}:{p}\n" for p in paths).encode()
    raw = git(repo, "cat-file", "--batch", data=batch)
    targets: dict[int, list[list[int]]] = {}
    pos = 0
    for path in paths:
        header_end = raw.index(b"\n", pos)
        size = int(raw[pos:header_end].split()[2])
        body = raw[header_end + 1: header_end + 1 + size].decode("utf-8")
        pos = header_end + 1 + size + 1
        unit_id = int(path.rsplit("/", 1)[1][4:-4]) - 1
        for form, line in enumerate(body.splitlines()):
            cells = line.split("//")[0].split(",")
            if len(cells) > 110 and cells[110].strip() not in ("", "-1"):
                targets.setdefault(int(cells[110]), []).append([unit_id, form])
    return targets, len(paths)


def bcinfo_reading(repo: Path, commit: str) -> dict[int, str]:
    """Unit ID -> battlecatsinfo's obtain text (empty when it gives none)."""
    text = git(repo, "show", f"{commit}:data/cat.tsv").decode("utf-8")
    lines = text.splitlines()
    column = lines[0].split("\t").index("obtain")
    return {k: line.split("\t")[column] for k, line in enumerate(lines[1:])}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Derive summon-only unit IDs from BCU's rule on BCData and battlecatsinfo.",
        epilog=__doc__.split("Examples:")[1].split("Exit codes")[0],
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--bcdata", type=Path, required=True, help="clone of BCData")
    parser.add_argument("--commit", required=True, help="BCData commit")
    parser.add_argument("--folder", required=True, help="version folder, e.g. 14.7.0en")
    parser.add_argument("--bcinfo", type=Path, required=True, help="clone of battlecatsinfo")
    parser.add_argument("--bcinfo-commit", required=True, help="battlecatsinfo commit")
    parser.add_argument("--region", required=True, choices=["en", "jp", "kr", "tw"])
    args = parser.parse_args(argv)
    try:
        commit = git(args.bcdata, "rev-parse", args.commit).decode().strip()
        info_commit = git(args.bcinfo, "rev-parse", args.bcinfo_commit).decode().strip()
        bcu, unit_files = bcu_reading(args.bcdata, commit, args.folder)
        info = bcinfo_reading(args.bcinfo, info_commit)
    except (subprocess.CalledProcessError, ValueError, IndexError) as exc:
        print(f"summon_units: cannot read the sources: {exc}", file=sys.stderr)
        return 2
    # battlecatsinfo describes a newer game version: compare only units this region has.
    # It contradicts the BCU rule when it calls a unit summoned that the rule does not, or
    # gives another obtain text for one the rule finds. An empty cell is silence.
    said = {u for u, text in info.items() if text == SUMMON_TEXT and u < unit_files}
    contradict = sorted((said - set(bcu))
                        | {u for u in bcu if info.get(u, "") not in ("", SUMMON_TEXT)})
    if contradict:
        print(f"summon_units: readings disagree on unit(s) {contradict}", file=sys.stderr)
        return 1
    doc = yaml.safe_load(OUT.read_text(encoding="utf-8")) if OUT.is_file() else None
    doc = doc or {"schema_version": SCHEMA_VERSION, "regions": {}}
    doc["schema_version"] = SCHEMA_VERSION  # the writer's schema, also for an existing file
    version = args.folder.rstrip("enjpkrtw")
    doc["regions"][args.region] = {
        "game_version": version,
        "bcdata_commit": commit, "bcdata_folder": args.folder,
        "battlecatsinfo_commit": info_commit,
        "unit_ids": sorted(bcu),
        "both_readings": sorted(u for u in bcu if u in said),
        "bcu_rule_only": sorted(u for u in bcu if u not in said),
        "summoned_by": {str(k): v for k, v in sorted(bcu.items())},
    }
    header = ("# Summon-only units: unit IDs another cat summons in battle, which a player\n"
              "# does not deploy from the lineup. Written by tools/summon_units.py from two\n"
              "# readings that must agree (BCU's index 110 rule on BCData's unit files, and\n"
              "# battlecatsinfo's cat.tsv); docs/DECISIONS.md D-40. Do not edit by hand.\n")
    OUT.write_text(header + yaml.safe_dump(doc, sort_keys=True, allow_unicode=True),
                   encoding="utf-8")
    print(f"summon_units: {args.region} {version}: {len(bcu)} summon-only unit(s), "
          f"{len(said & set(bcu))} agreeing with battlecatsinfo (a consistency check), "
          "none contradicted")
    return 0


if __name__ == "__main__":
    sys.exit(main())
