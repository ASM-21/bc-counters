"""bc-counters command line.

Milestone M1 has the input checks only. The ranking command
(bc-counters stage <id> --owned owned.json, spec section 4) arrives in M2.
"""

from __future__ import annotations

import argparse
import sys

from bc_counters import __version__, owned
from bc_counters.errors import BcCountersError
from bc_counters.stage_data import StageData

EXIT_CODES = """exit codes:
  0  ok
  2  the command line is wrong (argparse usage error)
  3  an input is missing, damaged or not valid; the message says what to do"""

WARNING = ("bc-counters never asks for, stores or sends transfer codes, confirmation codes "
           "or any account data.")


def _check_inputs(args: argparse.Namespace) -> int:
    data = StageData.open(args.dataset)
    named = sum(1 for s in data.stage_ids() if data.stage_name(s) is not None)
    print(f"ok: {data.label}")
    print(f"  {len(data.stage_ids())} stages ({named} with a name), {data.spawn_line_count} "
          f"spawn lines, {len(data.enemy_ids())} enemies")
    how = ("full tables match _versions; subset tables match the fixture's PROVENANCE.json"
           if data.partial else "every table matches its hash in _versions")
    print(f"  hashes: {how}")
    return 0


def _check_owned(args: argparse.Namespace) -> int:
    result = owned.load(args.owned)
    print(f"ok: {args.owned.split('/')[-1]}: region {result.region}, game version "
          f"{result.game_version}, {len(result.forms)} owned form(s)")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bc-counters",
        description="Battle Cats lineup suggestions with every reason shown. Not a battle "
                    "simulator. This version checks inputs; ranking comes in a later "
                    "milestone. " + WARNING,
        epilog="examples:\n"
               "  bc-counters check-inputs fixtures/bc-dataset-en-14.7.0-subset\n"
               "  bc-counters check-inputs bc-dataset-en-14.7.0.zip\n"
               "  bc-counters check-owned tests/fixtures/owned/valid/SYNTHETIC_owned_two_forms"
               ".json\n\n" + EXIT_CODES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--version", action="version", version=f"bc-counters {__version__}")
    sub = parser.add_subparsers(dest="command", required=True, metavar="command")
    p = sub.add_parser(
        "check-inputs", help="read and hash-check bc-dataset's stage tables",
        description="Read bc-dataset's stage, spawn, enemy and name tables from a release "
                    "zip or folder, check every hash, and print what they hold.",
        epilog="examples:\n"
               "  bc-counters check-inputs fixtures/bc-dataset-en-14.7.0-subset\n"
               "  bc-counters check-inputs bc-dataset-en-14.7.0.zip\n\n" + EXIT_CODES,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("dataset", help="bc-dataset release zip, extracted folder or fixture folder")
    p.set_defaults(func=_check_inputs)
    p = sub.add_parser(
        "check-owned", help="check an owned.json exported by bc-checklist",
        description="Check an owned.json against bc-checklist's schema 1.x. The file is "
                    "read locally and never sent anywhere. " + WARNING,
        epilog="examples:\n"
               "  bc-counters check-owned owned.json\n"
               "  bc-counters check-owned tests/fixtures/owned/valid/"
               "SYNTHETIC_owned_two_forms.json\n\n" + EXIT_CODES,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("owned", help="path to owned.json")
    p.set_defaults(func=_check_owned)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except BcCountersError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return exc.exit_code


if __name__ == "__main__":
    sys.exit(main())
