"""Refresh site/data/ from bc-dataset's published releases (run by .github/workflows/refresh.yml).

Steps, failing closed at each (CLAUDE.md A7):
1. Read bc-dataset's LATEST.json. A region whose release is not published
   (asset_url null) is skipped; if none is published, nothing changes and the
   run ends with exit 0.
2. Download each published zip once (tools/polite_http.py) and check its sha256
   against LATEST.json.
3. Build every file into a temporary folder (bc_counters.build), which also runs
   the loader's hash checks and the summon-list gate.
4. Gates: every file validates against its schema; per region, the stage count
   and the form count may not drop by more than --max-drop-pct; at most
   --max-changed-pct of the stage profiles may change unless --accept-large.
5. Only if every gate passes, write the files that changed and remove stale ones,
   then copy docs/inputs/bc-dataset/ (samples, dictionary, tags) from the same
   zips (tools/inputs_copy.py), so the inputs name the releases site/data uses.

On failure it writes the failure key to --key-file and a report to --report, so
the workflow can call tools/gh_issue.py (one issue per key), and keeps the last
good site/data. The LATEST.json URL is unverified until bc-dataset is public
(docs/FIRST_RUN_CHECKLIST.md).

Examples:
  python tools/refresh.py --dry-run
  python tools/refresh.py --latest-url https://example.invalid/LATEST.json --dry-run

Exit codes: 0 refreshed or nothing to do, 1 a gate or a fetch failed, 2 usage error.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jsonschema import Draft202012Validator  # noqa: E402

from bc_counters import weights  # noqa: E402
from bc_counters.build import build  # noqa: E402
from bc_counters.errors import BcCountersError  # noqa: E402
from tools import inputs_copy  # noqa: E402
from tools.polite_http import FetchError, PoliteClient  # noqa: E402
from tools.stable_json import dumps, dumps_line, write_text_if_changed  # noqa: E402

LATEST_URL = "https://raw.githubusercontent.com/ASM-21/bc-dataset/main/LATEST.json"
OUT = ROOT / "site" / "data"
SCHEMA_FOR = {"stage_index.json": "stage_index", "enemies.json": "enemies",
              "units.json": "units", "weights.json": "weights", "messages.json": "messages",
              "PROVENANCE.json": "site_provenance"}


class GateError(Exception):
    def __init__(self, key: str, message: str) -> None:
        super().__init__(message)
        self.key = key


def schema_for(rel: str) -> str:
    name = rel.rsplit("/", 1)[-1]
    return "stage_family" if "/stages/" in rel else SCHEMA_FOR[name]


def validate(files: dict[str, str]) -> None:
    schemas = {p.name.removesuffix(".schema.json"): json.loads(p.read_text("utf-8"))
               for p in (ROOT / "schemas").glob("*.schema.json")}
    for rel, text in files.items():
        v = Draft202012Validator(schemas[schema_for(rel)])
        error = next(iter(v.iter_errors(json.loads(text))), None)
        if error is not None:
            raise GateError("refresh:schema", f"{rel} breaks its schema: {error.message}")


def counts(files: dict[str, str] | None, folder: Path | None, region: str) -> tuple[int, int]:
    def read(rel: str) -> dict | None:
        if files is not None:
            return json.loads(files[rel]) if rel in files else None
        path = folder / rel
        return json.loads(path.read_text("utf-8")) if path.is_file() else None
    index, units = read(f"{region}/stage_index.json"), read(f"{region}/units.json")
    return (len(index["stages"]) if index else 0, len(units["units"]) if units else 0)


def gates(files: dict[str, str], current: Path, max_drop: float, max_changed: float,
          accept_large: bool) -> None:
    validate(files)
    regions = sorted({rel.split("/")[0] for rel in files if "/" in rel})
    for region in regions:
        new_stages, new_units = counts(files, None, region)
        old_stages, old_units = counts(None, current, region)
        for what, old, new in (("stages", old_stages, new_stages), ("forms", old_units,
                                                                    new_units)):
            if old and (old - new) * 100 > max_drop * old:
                raise GateError(f"refresh:{region}-{what}-drop",
                                f"{region}: {what} fell from {old} to {new}")
        changed = total = 0
        for rel, text in files.items():
            if rel.startswith(f"{region}/stages/"):
                new = {p["stage_id"]: p for p in json.loads(text)["profiles"]}
                path = current / rel
                old = {p["stage_id"]: p for p in json.loads(path.read_text("utf-8"))[
                    "profiles"]} if path.is_file() else {}
                total += len(new)
                changed += sum(1 for k, v in new.items() if old.get(k) != v)
        if total and old_stages and changed * 100 > max_changed * total and not accept_large:
            raise GateError(f"refresh:{region}-large-change",
                            f"{region}: {changed} of {total} stage profiles changed; rerun "
                            "with --accept-large after a human check")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Refresh site/data/ from bc-dataset's published releases.",
        epilog="Examples:\n  python tools/refresh.py --dry-run\n"
               "  python tools/refresh.py --latest-url https://example.invalid/LATEST.json "
               "--dry-run",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--latest-url", default=LATEST_URL)
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--dry-run", action="store_true", help="check, write nothing")
    parser.add_argument("--inputs", type=Path, default=None,
                        help="docs/inputs/bc-dataset folder to update with site/data "
                             "(default: that folder when --out is site/data, else none)")
    parser.add_argument("--max-drop-pct", type=float, default=10.0)
    parser.add_argument("--max-changed-pct", type=float, default=50.0)
    parser.add_argument("--accept-large", action="store_true")
    parser.add_argument("--key-file", type=Path, default=ROOT / ".cache" / "refresh-key.txt")
    parser.add_argument("--report", type=Path, default=ROOT / ".cache" / "refresh-report.md")
    args = parser.parse_args(argv)
    if args.inputs is None and args.out.resolve() == OUT.resolve():
        args.inputs = inputs_copy.INPUTS_DIR

    def fail(key: str, message: str) -> int:
        args.key_file.parent.mkdir(parents=True, exist_ok=True)
        args.key_file.write_text(key + "\n", encoding="utf-8")
        args.report.write_text(f"The site data refresh stopped and changed nothing.\n\n"
                               f"Gate: `{key}`\n\n{message}\n\nThe last good site/data was "
                               "kept. See docs/MAINTAINING.md.\n", encoding="utf-8")
        print(f"refresh: {key}: {message}. Nothing was changed.", file=sys.stderr)
        return 1

    client = PoliteClient()
    try:
        latest = client.get(args.latest_url).json()
    except (FetchError, ValueError) as exc:
        return fail("refresh:latest-json", f"could not read {args.latest_url}: {exc}")
    published = {r: e for r, e in sorted(latest.get("regions", {}).items())
                 if e.get("published") and e.get("asset_url")}
    if not published:
        print("refresh: bc-dataset has no published release yet; nothing to do")
        return 0
    with tempfile.TemporaryDirectory() as tmp:
        paths = []
        for region, entry in published.items():
            try:
                body = client.get(entry["asset_url"]).body
            except FetchError as exc:
                return fail(f"refresh:{region}-download", str(exc))
            if hashlib.sha256(body).hexdigest() != entry["asset_sha256"]:
                return fail(f"refresh:{region}-sha256", f"{entry['asset_name']} does not "
                            "match the sha256 in LATEST.json")
            path = Path(tmp) / entry["asset_name"]
            path.write_bytes(body)
            paths.append(path)

        def known(path: Path) -> dict:
            for entry in published.values():
                if entry["asset_name"] == Path(path).name:
                    return {"dataset_tag": entry.get("tag"),
                            "dataset_commit": entry.get("dataset_commit")}
            return {}

        try:
            _, doc, _ = weights.load()
            files = build(paths, dumps_line, doc, known)
            for small in ("PROVENANCE.json", "weights.json", "messages.json"):
                files[small] = dumps(json.loads(files[small]))
            prov = json.loads(files["PROVENANCE.json"])
            prov["files_sha256"] = {k: hashlib.sha256(v.encode("utf-8")).hexdigest()
                                    for k, v in sorted(files.items()) if k != "PROVENANCE.json"}
            files["PROVENANCE.json"] = dumps(prov)
            gates(files, args.out, args.max_drop_pct, args.max_changed_pct, args.accept_large)
        except GateError as exc:
            return fail(exc.key, str(exc))
        except (BcCountersError, ValueError) as exc:
            return fail("refresh:build", str(exc))
        if args.dry_run:
            print(f"refresh: dry run: {len(files)} file(s) built and every gate passed")
            return 0
        stale = {p.relative_to(args.out).as_posix() for p in args.out.rglob("*.json")} - set(files)
        for rel in stale:
            (args.out / rel).unlink()
        changed = len(stale)
        for rel, text in sorted(files.items()):
            path = args.out / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            changed += write_text_if_changed(path, text)
        if args.inputs is not None:
            # docs/inputs/bc-dataset/ names the releases site/data is built from; move it too.
            sources = {r: Path(tmp) / e["asset_name"] for r, e in published.items()}
            moved = inputs_copy.update_inputs(
                sources, {r: e["tag"] for r, e in published.items()},
                {r: e["asset_sha256"] for r, e in published.items()},
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"), args.inputs)
            print(f"refresh: docs/inputs/bc-dataset {'updated' if moved else 'unchanged'}")
    print(f"refresh: {changed} file(s) changed")
    return 0

if __name__ == "__main__":
    sys.exit(main())
