"""Cut a small real fixture from a bc-dataset release zip (CLAUDE.md A5).

The fixture is a folder in the release's own layout (csv/ plus PROVENANCE.json),
so bc-counters' stage loader and, from M2, bc-calc's loader can both open it.
Every kept line is copied byte for byte from the release; nothing is edited or
invented. _versions and _columns are copied whole, so the loader can still
check the full tables' row counts and the subset's own hashes.

Which rows are kept (SELECTION below, with the reason for each):
  stages and stage_spawns  the chosen stages, with every spawn line
  enemies, enemy_stats     every enemy those stages spawn, plus base stand-ins
  units and unit_* tables  the chosen units, with every form
  names                    names of the kept stages, enemies and unit forms

The release zips are dev-only and never committed (docs/DECISIONS.md D-7).

Examples:
  python tools/cut_dataset_fixture.py --zip /path/bc-dataset-en-15.6.1.zip
  python tools/cut_dataset_fixture.py --zip /path/bc-dataset-en-15.6.1.zip --check

Exit codes: 0 ok, 1 the committed fixture differs (with --check), 2 bad input.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from bc_counters.contract import DATA_CREDIT, SCHEMA_VERSION  # noqa: E402
from tools.stable_json import dumps  # noqa: E402

DEFAULT_OUT = ROOT / "fixtures" / "bc-dataset-en-15.6.1-subset"
INPUT_PROVENANCE = ROOT / "docs" / "inputs" / "bc-dataset" / "PROVENANCE.json"

# Stage IDs and why each one is in the fixture (counts from docs/RECON.md 1a scans).
STAGES = {
    "RS-000-00": "Wiki check list item 4 (docs/STAGE1_REPORT.md); boss line and base hit "
                 "point triggers.",
    "RN-000-00": "Wiki check list item 4; a short ordinary stage.",
    "L-000-00": "Wiki check list item 4; a boss line.",
    "RR-000-00": "Wiki check list item 4; a timed stage with an enemy standing in for the "
                 "base.",
    "RNA-046-05": "Wiki check list item 4; cat-deaths triggers.",
    "EX-051-00": "An enemy stands in for the base on a short stage.",
    "RNA-020-05": "A boss with the boss shockwave (boss_code 2).",
    "RC-004-00": "A stage with no name in the en name file.",
    "L-000-18": "A spawn line that counts its first spawn from the trigger.",
    "EX-031-00": "An alien enemy (bc-calc refuses alien stats).",
    "L-000-22": "An enemy with a trait whose counters bc-calc does not model.",
    "RS-130-00": "A rarity restriction on a one-star map.",
    "RC-081-01": "A deny-list unit group restriction.",
    "RC-086-01": "First-row-only restrictions on a four-star map.",
    "RC-086-02": "A cost restriction (the cost in battle is UNKNOWN).",
    "RA-021-00": "A deploy limit on a one-star map.",
    "EX-036-01": "Starred aliens (star_code 1).",
    "EX-029-01": "Red, floating and black enemies on a one-star map with no rule.",
}
# Unit IDs and why.
UNITS = {
    0: "The Cat, unit_id 0 (ID scheme anchor).",
    1: "No abilities.", 2: "strong_against on every form.", 3: "strong_against on form 2.",
    4: "No abilities.", 5: "weaken on form 2 (bc-calc refuses weaken).",
    6: "critical on form 2.", 7: "No abilities.", 8: "knockback on form 2.",
    9: "No abilities.", 10: "An immunity only (ignored for damage by bc-calc).",
    11: "zombie_killer on form 2 (refused).", 16: "critical on form 0.",
    19: "zombie_killer with strong_against.", 20: "slow.", 22: "knockback.",
    23: "barrier_breaker (refused).", 24: "freeze.",
    59: "wave (refused) and four forms.", 138: "metal_killer and four forms.",
    339: "A unit with one form.",
    289: "In the deny group of RC-081-01.",
    732: "A summon-only unit (cost 0, no name); summoned by another cat.",
    824: "Summons unit 825 (raw stat index 110).",
    825: "A summon-only unit that battlecatsinfo does not mark (BCU rule only).",
}
SUBSET_TABLES = ("stages", "stage_spawns", "enemies", "enemy_stats", "names", "units",
                 "unit_forms", "unit_form_stats", "unit_form_abilities", "enemy_abilities",
                 "stage_maps", "stage_restrictions", "unit_groups", "unit_group_members")
WHOLE_TABLES = ("_versions", "_columns", "stage_families")


class CutError(Exception):
    pass


def split_lines(data: bytes, table: str) -> tuple[bytes, list[bytes], list[list[str]]]:
    """Split a CSV file into its header and data lines, each one record, byte for byte."""
    if not data.endswith(b"\n"):
        raise CutError(f"{table}.csv does not end with a newline")
    raw = data[:-1].split(b"\n")
    header, lines = raw[0], raw[1:]
    rows = []
    for n, line in enumerate(lines, start=2):
        parsed = list(csv.reader(io.StringIO(line.decode("utf-8"), newline="")))
        if len(parsed) != 1:
            raise CutError(f"{table}.csv line {n} is not exactly one record; cannot cut "
                           "byte for byte")
        rows.append(parsed[0])
    if header + b"\n" + b"".join(x + b"\n" for x in lines) != data:
        raise CutError(f"{table}.csv does not split back into the same bytes")
    return header, lines, rows


def cut(zip_path: Path) -> tuple[dict[str, bytes], dict]:
    with zipfile.ZipFile(zip_path) as zf:
        files = {t: zf.read(f"csv/{t}.csv") for t in SUBSET_TABLES + WHOLE_TABLES}
    zip_bytes = zip_path.read_bytes()
    parsed = {t: split_lines(files[t], t) for t in SUBSET_TABLES}

    def col(table: str, name: str) -> int:
        header = next(csv.reader([parsed[table][0].decode("utf-8")]))
        return header.index(name)

    def keep(table: str, pred) -> bytes:
        header, lines, rows = parsed[table]
        kept = [line for line, row in zip(lines, rows, strict=True) if pred(row)]
        return header + b"\n" + b"".join(x + b"\n" for x in kept)

    stage_ids = set(STAGES)
    unit_ids = {str(u) for u in UNITS}
    sid = col("stage_spawns", "stage_id")
    eid = col("stage_spawns", "enemy_id")
    enemy_ids = {r[eid] for r in parsed["stage_spawns"][2] if r[sid] in stage_ids}
    base = col("stages", "enemy_base_enemy_id")
    st = col("stages", "stage_id")
    enemy_ids |= {r[base] for r in parsed["stages"][2] if r[st] in stage_ids and r[base]}
    missing = stage_ids - {r[st] for r in parsed["stages"][2]}
    if missing:
        raise CutError("stages not in the release: " + ", ".join(sorted(missing)))

    out: dict[str, bytes] = {t: files[t] for t in WHOLE_TABLES}
    out["stages"] = keep("stages", lambda r: r[st] in stage_ids)
    out["stage_spawns"] = keep("stage_spawns", lambda r: r[sid] in stage_ids)
    fam, mi = col("stages", "stage_family"), col("stages", "map_index")
    kept_maps = {(r[fam], r[mi]) for r in parsed["stages"][2] if r[st] in stage_ids}
    mf, mm = col("stage_maps", "stage_family"), col("stage_maps", "map_index")
    out["stage_maps"] = keep("stage_maps", lambda r: (r[mf], r[mm]) in kept_maps)
    rsid, rgid = col("stage_restrictions", "stage_id"), col("stage_restrictions", "unit_group_id")
    out["stage_restrictions"] = keep("stage_restrictions", lambda r: r[rsid] in stage_ids)
    group_ids = {r[rgid] for r in parsed["stage_restrictions"][2]
                 if r[rsid] in stage_ids and r[rgid]}
    for t in ("unit_groups", "unit_group_members"):
        c = col(t, "unit_group_id")
        out[t] = keep(t, lambda r, c=c: r[c] in group_ids)
    for t in ("enemies", "enemy_stats", "enemy_abilities"):
        c = col(t, "enemy_id")
        out[t] = keep(t, lambda r, c=c: r[c] in enemy_ids)
    for t in ("units", "unit_forms", "unit_form_stats", "unit_form_abilities"):
        c = col(t, "unit_id")
        out[t] = keep(t, lambda r, c=c: r[c] in unit_ids)
    et, nu, ne, ns = (col("names", c) for c in ("entity_type", "unit_id", "enemy_id",
                                                  "stage_id"))
    out["names"] = keep("names", lambda r: (r[et] == "stage" and r[ns] in stage_ids)
                        or (r[et] == "enemy" and r[ne] in enemy_ids)
                        or (r[et] == "unit_form" and r[nu] in unit_ids))

    versions = {r["table"]: r for r in csv.DictReader(
        io.StringIO(files["_versions"].decode("utf-8"), newline=""))}
    first = next(iter(versions.values()))
    tables = {}
    for t, data in sorted(out.items()):
        rows = data.count(b"\n") - 1
        digest = hashlib.sha256(data).hexdigest()
        if t == "_versions":  # _versions does not list itself; it is copied whole
            release_rows, release_sha = rows, digest
        else:
            v = versions[t]
            release_rows, release_sha = int(v["rows"]), v["csv_sha256"]
            if hashlib.sha256(files[t]).hexdigest() != release_sha:
                raise CutError(f"{t}.csv in the zip does not match its _versions hash")
        tables[t] = {"copied": "whole" if t in WHOLE_TABLES else "subset", "rows": rows,
                     "sha256": digest, "release_rows": release_rows,
                     "release_sha256": release_sha}
    inputs = json.loads(INPUT_PROVENANCE.read_text(encoding="utf-8"))
    zip_sha = hashlib.sha256(zip_bytes).hexdigest()
    tag = next((t for t, a in inputs.get("release_assets", {}).items()
                if a["sha256"] == zip_sha), None)
    provenance = {
        "schema_version": SCHEMA_VERSION,
        "kind": "bc-dataset-subset",
        "dataset_repo": "https://github.com/ASM-21/bc-dataset",
        "dataset_commit": inputs["source_commit"],
        "dataset_published": tag is not None,
        "release_zip": {"name": zip_path.name, "sha256": zip_sha,
                        "bytes": len(zip_bytes)},
        "region": first["region"],
        "game_version": first["game_version"],
        "cut_by": "tools/cut_dataset_fixture.py",
        "selection": {
            "stage_ids": sorted(stage_ids),
            "unit_ids": sorted(int(u) for u in unit_ids),
            "rule": "stages and stage_spawns: the listed stages with every spawn line; "
                    "enemies and enemy_stats: every enemy those stages spawn or use as the "
                    "base; units, unit_forms, unit_form_stats and unit_form_abilities: the "
                    "listed units with every form; names: names of the kept stages, enemies "
                    "and unit forms; enemy_abilities: the kept enemies; stage_maps: the kept "
                    "stages' maps; stage_restrictions: the kept stages; unit_groups and "
                    "unit_group_members: the groups those restrictions name, with every member "
                    "(members may name units outside the fixture); _versions, _columns and "
                    "stage_families: whole. Every line is copied byte for byte.",
            "why": " ".join(f"{k}: {v}" for k, v in sorted(STAGES.items())) + " Units: "
                   + " ".join(f"{k}: {v}" for k, v in sorted(UNITS.items())),
        },
        "tables": tables,
        "notes": [
            (f"Real data, a small subset of the published bc-dataset release {tag}. "
             "Not synthetic." if tag else
             "Real data, a small subset of an unpublished, dev-only bc-dataset release zip "
             "(docs/DECISIONS.md D-7). Not synthetic."),
            "The full zip is not committed. Its tables are hash-checked against its own "
            "_versions table when the fixture is cut.",
            "Game data is the property of PONOS; facts only, no assets "
            "(CLAUDE.md section 3).",
            f"Data credit: {DATA_CREDIT}.",
        ],
    }
    return {f"csv/{t}.csv": d for t, d in out.items()}, provenance


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Cut the small real bc-dataset fixture from a dev-only release zip.",
        epilog="Examples:\n"
               "  python tools/cut_dataset_fixture.py --zip /path/bc-dataset-en-15.6.1.zip\n"
               "  python tools/cut_dataset_fixture.py --zip /path/bc-dataset-en-15.6.1.zip "
               "--check",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--zip", type=Path, required=True, help="bc-dataset release zip")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="fixture folder")
    parser.add_argument("--check", action="store_true",
                        help="compare with the committed fixture instead of writing")
    args = parser.parse_args(argv)
    try:
        files, provenance = cut(args.zip)
    except (CutError, OSError, KeyError, zipfile.BadZipFile) as exc:
        print(f"cut_dataset_fixture: cannot cut from {args.zip}: {exc}. What to do: pass a "
              "bc-dataset release zip.", file=sys.stderr)
        return 2
    files["PROVENANCE.json"] = dumps(provenance).encode("utf-8")
    stale = []
    for rel, data in sorted(files.items()):
        path = args.out / rel
        if args.check:
            if not path.is_file() or path.read_bytes() != data:
                stale.append(rel)
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    if stale:
        print("cut_dataset_fixture: differs from the zip: " + ", ".join(stale),
              file=sys.stderr)
        return 1
    verb = "matches" if args.check else "wrote"
    print(f"cut_dataset_fixture: {verb} {len(files)} file(s) in {args.out.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
