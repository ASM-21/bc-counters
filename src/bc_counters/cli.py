"""bc-counters command line: rank lineups for a stage, and check inputs.

bc-counters stage <id> --owned owned.json (spec section 4) mirrors the web tool:
same profiles, same model (bc_counters.model), same result.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from bc_counters import __version__, owned, service, weights
from bc_counters.contract import DATA_CREDIT, DISCLAIMER
from bc_counters.errors import (
    BcCountersError,  # noqa: F811
    InputError,
    explain,
)
from bc_counters.model import close_call_text, over_role_limit_text, owned_mode_text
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


def _levels(values: list[str]) -> dict[int, int]:
    out = {}
    for v in values:
        try:
            unit, level = v.split("=")
            out[int(unit)] = int(level)
        except ValueError:
            raise InputError(explain(f"--level {v!r} is not UNIT=LEVEL",
                                     "a level override names a unit_id and a total level",
                                     "write it like --level 8=40")) from None
    return out


def print_result(r: dict) -> None:
    print(f"{r['stage_id']} {r['stage_name'] or '(no name)'}: {r['region']} "
          f"{r['game_version']}")
    print(f"{DISCLAIMER} Status: {r['status']}, basis: {r['basis']}, {r['release_label']}.")
    print(owned_mode_text(r))
    for w in r["warnings"]:
        print(f"warning: {w['message']}")
    if not r["ranked"]:
        print("No ranking for this stage (see the warning above).")
    for lineup in r["lineups"]:
        close = (", close call: the next lineup is within the margin"
                 if lineup["close_call"] else "")
        print(f"\nLineup {lineup['rank']} (score {lineup['score']:.3f}{close})")
        for s in lineup["slots"]:
            print(f"  row {s['row']} slot {s['position']}: unit {s['unit_id']} form "
                  f"{s['form']} {s['unit_name'] or ''} [{', '.join(s['roles'])}]".rstrip())
            close_text = close_call_text(s)
            if close_text:
                print(f"      {close_text}")
            over_text = over_role_limit_text(s, r["weights"])
            if over_text:
                print(f"      {over_text}")
            for reason in s["reasons"]:
                print(f"      {reason['text']}")
        cov = [f"{c['trait']} {c['share_pct']:.0f}%: "
               + (", ".join(f"{u['unit_id']}/{u['form']}" for u in c["covered_by"])
                  or ("not modeled" if not c["modeled"] else "none"))
               for c in lineup["coverage"]]
        if cov:
            print("  coverage: " + "; ".join(cov))
        for w in lineup["weak_points"]:
            print(f"  weak point: {w}")
        for s in lineup["sensitivity"]:
            print(f"  swap {s['swap_out']['unit_id']}/{s['swap_out']['form']} for "
                  f"{s['swap_in']['unit_id']}/{s['swap_in']['form']}: {s['note']}")
    if r["not_scored"]:
        items = [f"{n['unit_id']}/{n['form']} {n['unit_name'] or ''} "
                 f"({', '.join(n['abilities']) or 'no number at any tier'})"
                 for n in r["not_scored"]]
        print("\nNot scored (bc-calc gives no number): " + "; ".join(items))
    for ex in r["owned"]["forms_excluded"]:
        print(f"excluded by the stage's rules ({ex['reason']}): {ex['unit_id']}/{ex['form']}")
    if r["owned"]["forms_missing_from_data"]:
        print("not in this data version: " + ", ".join(
            f"{m['unit_id']}/{m['form']}" for m in r["owned"]["forms_missing_from_data"]))
    print("\nNot modeled:")
    for line in r["not_modeled"]:
        print(f"  - {line}")
    print(f"\nData credit: {DATA_CREDIT}.")


def _stage(args: argparse.Namespace) -> int:
    if (args.dataset is None) == (args.data is None):
        raise InputError(explain("give exactly one of --dataset and --data",
                                 "profiles come from a bc-dataset release or from site/data",
                                 "add --dataset PATH or --data site/data --region en"))
    bundle = (service.from_dataset(args.dataset) if args.dataset
              else service.from_site_data(args.data, args.region))
    if args.all:
        mode, owned_list = "own_everything", service.all_forms(bundle)
    elif args.typical:
        mode, owned_list = "typical_collection", service.typical_forms(bundle)
    elif args.owned:
        mode = "owned_list"
        o = owned.load(args.owned)
        if o.region != bundle.region:
            raise InputError(explain(
                f"{Path(args.owned).name} is for region {o.region}, the data for "
                f"{bundle.region}", "unit IDs and forms are per region",
                "use data for the same region"))
        owned_list = [{"unit_id": f.unit_id, "form": f.form, "level": f.level,
                       "plus_level": f.plus_level} for f in o.forms]
    else:
        raise InputError(explain("no owned cats given", "the ranking picks from your cats",
                                 "add --owned owned.json, --typical for a typical "
                                 "collection, or --all to assume you own "
                                 "everything"))
    owned_list = service.apply_level_overrides(bundle, owned_list, _levels(args.level))
    values, _, _ = weights.load(args.weights)
    settings = {"wallet_level": args.wallet, "default_level_tier": args.default_tier,
                "owned_mode": mode}
    result = service.rank_stage(bundle, args.stage_id, owned_list, settings, values)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
    else:
        print_result(result)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bc-counters",
        description="Battle Cats lineup suggestions with every reason shown. Not a battle "
                    "simulator. " + WARNING,
        epilog="examples:\n"
               "  bc-counters stage EX-029-01 --all --dataset "
               "fixtures/bc-dataset-en-15.6.1-subset\n"
               "  bc-counters check-inputs fixtures/bc-dataset-en-15.6.1-subset\n"
               "  bc-counters check-owned tests/fixtures/owned/valid/SYNTHETIC_owned_two_forms"
               ".json\n\n" + EXIT_CODES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--version", action="version", version=f"bc-counters {__version__}")
    sub = parser.add_subparsers(dest="command", required=True, metavar="command")
    p = sub.add_parser(
        "stage", help="rank up to three lineups for one stage from your cats",
        description="Rank up to three lineups for one stage from the cats you own, with the "
                    "reasons. " + DISCLAIMER + " Your owned.json is read locally and never "
                    "sent anywhere.",
        epilog="examples:\n"
               "  bc-counters stage EX-029-01 --all --dataset "
               "fixtures/bc-dataset-en-15.6.1-subset\n"
               "  bc-counters stage RS-000-00 --owned owned.json --data site/data --region en\n"
               "  bc-counters stage RS-000-00 --all --data site/data --region en --level "
               "8=40 --wallet 3 --json\n\n" + EXIT_CODES,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("stage_id", help="stage ID, for example RS-000-00")
    # One source of cats per run: a second one would be silently ignored (delta audit 2).
    who = p.add_mutually_exclusive_group()
    who.add_argument("--owned", help="owned.json exported by bc-checklist")
    who.add_argument("--all", action="store_true", help="assume you own every form")
    who.add_argument("--typical", action="store_true",
                   help="assume a typical collection: every Normal, Special, Rare and Super "
                        "Rare form, no Uber or Legend Rare (an assumption, "
                        "docs/DECISIONS.md D-63)")
    p.add_argument("--dataset", help="bc-dataset release zip or folder (profiles computed "
                   "with bc-calc)")
    p.add_argument("--data", help="site data folder with built profiles, such as site/data")
    p.add_argument("--region", default="en", choices=["en", "jp", "kr", "tw"],
                   help="region of --data (default en)")
    p.add_argument("--level", action="append", default=[], metavar="UNIT=LEVEL",
                   help="total level for a unit_id; above the unit's cap is an error")
    p.add_argument("--default-tier", default="lv30",
                   choices=["lv1", "lv10", "lv20", "lv30", "lv40", "lv50"],
                   help="level tier for cats with no level given (default lv30)")
    p.add_argument("--wallet", type=int, default=5, choices=range(1, 11), metavar="1-10",
                   help="wallet setting, a modeled knob: higher makes cost matter less "
                        "(default 5)")
    p.add_argument("--weights", help="another weights file (default config/weights.yml)")
    p.add_argument("--json", action="store_true",
                   help="print the result as JSON (schemas/lineup_result.schema.json)")
    p.set_defaults(func=_stage)
    p = sub.add_parser(
        "check-inputs", help="read and hash-check bc-dataset's stage tables",
        description="Read bc-dataset's stage, spawn, enemy and name tables from a release "
                    "zip or folder, check every hash, and print what they hold.",
        epilog="examples:\n"
               "  bc-counters check-inputs fixtures/bc-dataset-en-15.6.1-subset\n"
               "  bc-counters check-inputs bc-dataset-en-15.6.1.zip\n\n" + EXIT_CODES,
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
