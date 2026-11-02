"""Write site/data/ from bc-dataset inputs (spec section 4).

One dataset per region. Files are written in canonical JSON and only when
their bytes change (tools/stable_json.py), so a workflow commits only real
changes. Until milestone M2 the profile lists are empty.

Examples:
  python tools/build_site_data.py --dataset fixtures/bc-dataset-en-14.7.0-subset
  python tools/build_site_data.py --dataset fixtures/bc-dataset-en-14.7.0-subset --check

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

from bc_counters.build import build  # noqa: E402
from bc_counters.errors import BcCountersError  # noqa: E402
from bc_counters.stage_data import StageData  # noqa: E402
from tools.stable_json import dumps, write_text_if_changed  # noqa: E402

DEFAULT_OUT = ROOT / "site" / "data"
DEFAULT_DATASET = ROOT / "fixtures" / "bc-dataset-en-14.7.0-subset"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build site/data/ from bc-dataset inputs.",
        epilog="Examples:\n"
               "  python tools/build_site_data.py --dataset "
               "fixtures/bc-dataset-en-14.7.0-subset\n"
               "  python tools/build_site_data.py --dataset "
               "fixtures/bc-dataset-en-14.7.0-subset --check",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--dataset", type=Path, action="append",
                        help="bc-dataset release zip or folder; repeat for each region "
                             f"(default: {DEFAULT_DATASET.relative_to(ROOT)})")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="output folder")
    parser.add_argument("--check", action="store_true", help="compare instead of writing")
    args = parser.parse_args(argv)
    try:
        datasets = [StageData.open(p) for p in (args.dataset or [DEFAULT_DATASET])]
        files = build(datasets, dumps)
    except (BcCountersError, ValueError) as exc:
        print(f"build_site_data: {exc}", file=sys.stderr)
        return 3
    if args.check:
        stale = [rel for rel, text in files.items()
                 if not (args.out / rel).is_file()
                 or (args.out / rel).read_text(encoding="utf-8") != text]
        if stale:
            print("build_site_data: stale: " + ", ".join(sorted(stale)) + ". What to do: "
                  "run python tools/build_site_data.py and commit.", file=sys.stderr)
            return 1
        print(f"build_site_data: ok ({len(files)} file(s) current)")
        return 0
    changed = 0
    for rel, text in sorted(files.items()):
        path = args.out / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        changed += write_text_if_changed(path, text)
    print(f"build_site_data: {changed} of {len(files)} file(s) changed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
