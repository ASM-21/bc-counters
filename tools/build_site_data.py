"""Write site/data/ from bc-dataset inputs (spec section 4).

One dataset per region. Files are written in canonical JSON and only when
their bytes change (tools/stable_json.py), so a workflow commits only real
changes. Data files are one compact canonical line each (keys sorted); the small
PROVENANCE.json and weights.json are indented. Files under site/data/ that a
build no longer makes are removed (--check reports them).

Examples:
  python tools/build_site_data.py --dataset fixtures/bc-dataset-en-15.6.1-subset
  python tools/build_site_data.py --dataset fixtures/bc-dataset-en-15.6.1-subset --check

Exit codes: 0 ok, 1 site/data differs from a fresh build (with --check),
3 an input is missing or damaged.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from bc_counters import weights  # noqa: E402
from bc_counters.build import build  # noqa: E402
from bc_counters.errors import BcCountersError  # noqa: E402
from tools.stable_json import dumps, dumps_line, write_text_if_changed  # noqa: E402

DEFAULT_OUT = ROOT / "site" / "data"
DEFAULT_DATASET = ROOT / "fixtures" / "bc-dataset-en-15.6.1-subset"


INPUTS = ROOT / "docs" / "inputs" / "bc-dataset" / "PROVENANCE.json"


def known_zip(path: Path) -> dict:
    """Where a zip listed in docs/inputs came from (matched by sha256): a published release
    by its tag (the commit that built it is not in LATEST.json, so it is null, as in
    tools/refresh.py), a dev-only zip by bc-dataset's commit."""
    import hashlib
    import json
    path = Path(path)
    if not path.is_file() or not INPUTS.is_file():
        return {}
    prov = json.loads(INPUTS.read_text(encoding="utf-8"))
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    for tag, asset in prov.get("release_assets", {}).items():
        if asset["sha256"] == digest:
            return {"dataset_commit": None, "dataset_tag": tag}
    for asset in prov.get("release_assets_dev_only", {}).values():
        if asset["sha256"] == digest:
            return {"dataset_commit": prov["source_commit"], "dataset_tag": prov.get("tag")}
    return {}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build site/data/ from bc-dataset inputs.",
        epilog="Examples:\n"
               "  python tools/build_site_data.py --dataset "
               "fixtures/bc-dataset-en-15.6.1-subset\n"
               "  python tools/build_site_data.py --dataset "
               "fixtures/bc-dataset-en-15.6.1-subset --check",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--dataset", type=Path, action="append",
                        help="bc-dataset release zip or folder; repeat for each region "
                             f"(default: {DEFAULT_DATASET.relative_to(ROOT)})")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="output folder")
    parser.add_argument("--check", action="store_true", help="compare instead of writing")
    args = parser.parse_args(argv)
    try:
        _, doc, _ = weights.load()
        files = build(args.dataset or [DEFAULT_DATASET], dumps_line, doc, known_zip)
        for small in ("PROVENANCE.json", "weights.json", "messages.json"):
            import json
            files[small] = dumps(json.loads(files[small]))
        if "PROVENANCE.json" in files:  # hashes refer to the texts as written
            import hashlib
            prov = json.loads(files["PROVENANCE.json"])
            prov["files_sha256"] = {k: hashlib.sha256(v.encode("utf-8")).hexdigest()
                                    for k, v in sorted(files.items()) if k != "PROVENANCE.json"}
            files["PROVENANCE.json"] = dumps(prov)
    except (BcCountersError, ValueError) as exc:
        print(f"build_site_data: {exc}", file=sys.stderr)
        return 3
    existing = {p.relative_to(args.out).as_posix() for p in args.out.rglob("*.json")} \
        if args.out.is_dir() else set()
    extra = sorted(existing - set(files))
    if args.check:
        stale = [rel for rel, text in files.items()
                 if not (args.out / rel).is_file()
                 or (args.out / rel).read_text(encoding="utf-8") != text] + extra
        if stale:
            print("build_site_data: stale: " + ", ".join(sorted(stale)) + ". What to do: "
                  "run python tools/build_site_data.py and commit.", file=sys.stderr)
            return 1
        print(f"build_site_data: ok ({len(files)} file(s) current)")
        return 0
    changed = 0
    for rel in extra:
        (args.out / rel).unlink()
        changed += 1
    for rel, text in sorted(files.items()):
        path = args.out / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        changed += write_text_if_changed(path, text)
    print(f"build_site_data: {changed} of {len(files)} file(s) changed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
