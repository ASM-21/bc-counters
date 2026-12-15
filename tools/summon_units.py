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

With --data (a bc-dataset release of a newer game version than the BCData
folder; docs/DECISIONS.md D-66), the list is written for the release's version:
the BCU rule's IDs from the older folder are carried over, and units the older
folder has no file for are listed when battlecatsinfo marks them and every form
of theirs costs 0 in the release (battlecatsinfo_only; their summoners are
UNKNOWN). A unit with no file in the older folder that only one of the two
readings marks stops the tool, unless it is named with --release-only (D-82):
then it is listed under release_only when every form costs 0 in the release
and battlecatsinfo gives it no obtain text at all (silence, not a contradiction).

Examples:
  python tools/summon_units.py --bcdata ../BCData --commit ce139aac --folder 14.7.0en \\
      --bcinfo ../battlecatsinfo --bcinfo-commit 4baf8c1b --region en
  python tools/summon_units.py --bcdata ../BCData --commit ce139aac --folder 14.7.0en \\
      --bcinfo ../battlecatsinfo --bcinfo-commit 4baf8c1b --region en \\
      --data ../bc-dataset-en-15.6.1.zip
  python tools/summon_units.py --bcdata ../BCData --commit ce139aac --folder 14.7.0en \\
      --bcinfo ../battlecatsinfo --bcinfo-commit 4baf8c1b --region en \\
      --data ../bc-dataset-en-16.0.0.zip --release-only 887
  python tools/summon_units.py --help

Exit codes: 0 written, 1 the readings disagree, 2 bad input.
"""

from __future__ import annotations

import argparse
import csv
import io
import subprocess
import sys
import zipfile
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


def release_costs(path: Path) -> tuple[str, str, dict[int, list[int]]]:
    """Region, game version and unit ID -> stored costs of its forms, from a release."""
    path = Path(path)
    if path.is_file():
        with zipfile.ZipFile(path) as zf:
            text = zf.read("csv/unit_form_stats.csv").decode("utf-8")
    else:
        text = (path / "csv" / "unit_form_stats.csv").read_text(encoding="utf-8")
    costs: dict[int, list[int]] = {}
    seen: set[tuple[str, str]] = set()
    for row in csv.DictReader(io.StringIO(text, newline="")):
        seen.add((row["region"], row["game_version"]))
        costs.setdefault(int(row["unit_id"]), []).append(int(row["cost_eoc1_raw"]))
    if len(seen) != 1:
        raise ValueError(f"{path}: expected one region and version, found {sorted(seen)}")
    region, version = seen.pop()
    return region, version, costs


def newer_units(said: set[int], costs: dict[int, list[int]], unit_files: int
                ) -> tuple[list[int], list[int]]:
    """Units with no file in the older folder: (listed, contradicted).

    Listed: battlecatsinfo marks the unit and every form costs 0 in the release.
    Contradicted: only one of the two says so.
    """
    newer = {u for u in costs if u >= unit_files}
    cost0 = {u for u in newer if all(c == 0 for c in costs[u])}
    marked = {u for u in said if u in newer}
    return sorted(cost0 & marked), sorted(cost0 ^ marked)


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
    parser.add_argument("--data", type=Path, help="bc-dataset release (zip or folder) of a "
                        "newer game version to write the list for (D-66)")
    parser.add_argument("--release-only", type=int, action="append", default=[],
                        metavar="UNIT", help="a newer unit to list on the release's costs "
                        "alone, when battlecatsinfo is silent about it (D-82); repeatable")
    args = parser.parse_args(argv)
    try:
        commit = git(args.bcdata, "rev-parse", args.commit).decode().strip()
        info_commit = git(args.bcinfo, "rev-parse", args.bcinfo_commit).decode().strip()
        bcu, unit_files = bcu_reading(args.bcdata, commit, args.folder)
        info = bcinfo_reading(args.bcinfo, info_commit)
        release = release_costs(args.data) if args.data else None
    except (subprocess.CalledProcessError, ValueError, IndexError, OSError, KeyError,
            zipfile.BadZipFile) as exc:
        print(f"summon_units: cannot read the sources: {exc}", file=sys.stderr)
        return 2
    # battlecatsinfo describes a newer game version: compare only units this region has.
    # It contradicts the BCU rule when it calls a unit summoned that the rule does not, or
    # gives another obtain text for one the rule finds. An empty cell is silence.
    said = {u for u, text in info.items() if text == SUMMON_TEXT and u < unit_files}
    contradict = sorted((said - set(bcu))
                        | {u for u in bcu if info.get(u, "") not in ("", SUMMON_TEXT)})
    version = args.folder.rstrip("enjpkrtw")
    info_only: list[int] = []
    release_only: list[int] = []
    if args.release_only and release is None:
        print("summon_units: --release-only needs --data", file=sys.stderr)
        return 2
    if release is not None:
        region, version, costs = release
        if region != args.region:
            print(f"summon_units: --data is region {region}, not {args.region}",
                  file=sys.stderr)
            return 2
        all_said = {u for u, text in info.items() if text == SUMMON_TEXT}
        info_only, disagree = newer_units(all_said, costs, unit_files)
        accepted = set(args.release_only)
        for unit in sorted(accepted):
            if (unit < unit_files or unit not in costs or any(c != 0 for c in costs[unit])
                    or info.get(unit, "") != ""):
                print(f"summon_units: --release-only {unit} does not qualify: it must be "
                      "newer than the folder, cost 0 in every form of the release and "
                      "have no obtain text in battlecatsinfo", file=sys.stderr)
                return 1
        release_only = sorted(accepted & set(disagree))
        disagree = sorted(set(disagree) - accepted)
        contradict = sorted(set(contradict) | set(disagree))
    if contradict:
        print(f"summon_units: readings disagree on unit(s) {contradict}", file=sys.stderr)
        return 1
    doc = yaml.safe_load(OUT.read_text(encoding="utf-8")) if OUT.is_file() else None
    doc = doc or {"schema_version": SCHEMA_VERSION, "regions": {}}
    doc["schema_version"] = SCHEMA_VERSION  # the writer's schema, also for an existing file
    old = doc["regions"].get(args.region)
    if old is not None and old["game_version"] != version:
        # Keep the earlier version's list: the test fixture can lag the live data (D-82).
        old.setdefault("release_only", [])
        doc.setdefault("history", {}).setdefault(args.region, {})[old["game_version"]] = old
    summoned = dict(bcu)
    summoned.update({u: [] for u in info_only + release_only})  # summoners UNKNOWN
    doc["regions"][args.region] = {
        "game_version": version,
        "bcdata_commit": commit, "bcdata_folder": args.folder,
        "battlecatsinfo_commit": info_commit,
        "unit_ids": sorted(summoned),
        "both_readings": sorted(u for u in bcu if u in said),
        "bcu_rule_only": sorted(u for u in bcu if u not in said),
        "battlecatsinfo_only": info_only,
        "release_only": release_only,
        "summoned_by": {str(k): v for k, v in sorted(summoned.items())},
    }
    header = ("# Summon-only units: unit IDs another cat summons in battle, which a player\n"
              "# does not deploy from the lineup. Written by tools/summon_units.py from two\n"
              "# readings that must agree (BCU's index 110 rule on BCData's unit files, and\n"
              "# battlecatsinfo's cat.tsv); docs/DECISIONS.md D-40. When game_version is\n"
              "# newer than bcdata_folder, the BCU reading is carried over from that folder\n"
              "# and battlecatsinfo_only lists newer units battlecatsinfo marks that cost 0\n"
              "# in that version's bc-dataset release (D-66); release_only lists newer\n"
              "# units named by hand that cost 0 there and that battlecatsinfo is silent\n"
              "# about (D-82). history keeps each region's earlier lists by game version,\n"
              "# for data (such as the test fixture) that lags the live release (D-82).\n"
              "# Do not edit by hand.\n")
    OUT.write_text(header + yaml.safe_dump(doc, sort_keys=True, allow_unicode=True),
                   encoding="utf-8")
    print(f"summon_units: {args.region} {version}: {len(summoned)} summon-only unit(s), "
          f"{len(said & set(bcu))} agreeing with battlecatsinfo (a consistency check), "
          f"{len(info_only)} from battlecatsinfo and the release's costs (D-66), "
          f"{len(release_only)} on the release's costs alone (D-82), "
          "none contradicted")
    return 0


if __name__ == "__main__":
    sys.exit(main())
