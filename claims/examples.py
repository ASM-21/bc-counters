"""Claim producers for the README, HOW_IT_WORKS, WEIGHTS and ACCURACY.

Every example is computed from the committed site data (en) with the default
weights and settings, the same way `bc-counters stage --data site/data` does.
"""

import functools
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for extra in (ROOT, ROOT / "src"):
    if str(extra) not in sys.path:
        sys.path.insert(0, str(extra))

from bc_counters import model, service, weights  # noqa: E402
from tools.validate_schemas import load_yaml  # noqa: E402

DATA = ROOT / "site" / "data"
STAGE = "RS-000-00"
SETTINGS = {"wallet_level": 5, "default_level_tier": "lv30"}


@functools.cache
def bundle(region: str = "en") -> service.Bundle:
    return service.from_site_data(DATA, region)


@functools.cache
def result() -> dict:
    values, _, _ = weights.load()
    b = bundle()
    return service.rank_stage(b, STAGE, service.all_forms(b), SETTINGS, values)


def name(unit_id: int, form: int) -> str:
    return bundle().units[(unit_id, form)]["unit_name"] or "(no name)"


def lineup_table() -> str:
    rows = ["", "| Row | Slot | Cat | unit/form | Roles |", "|---|---|---|---|---|"]
    for s in result()["lineups"][0]["slots"]:
        rows.append(f"| {s['row']} | {s['position']} | {s['unit_name']} | "
                    f"{s['unit_id']}/{s['form']} | {', '.join(s['roles'])} |")
    return "\n".join(rows) + "\n"


def first_reasons() -> str:
    s = result()["lineups"][0]["slots"][0]
    return "\n" + "\n".join(f"- {r['text']}" for r in s["reasons"]) + "\n"


def first_cat() -> str:
    s = result()["lineups"][0]["slots"][0]
    return f"{s['unit_name']} ({s['unit_id']}/{s['form']})"


def coverage_line() -> str:
    parts = []
    for c in result()["lineups"][0]["coverage"]:
        who = ", ".join(name(u["unit_id"], u["form"]) for u in c["covered_by"]) or "none"
        parts.append(f"{c['trait']} {model.fmt_int(c['share_pct'])}% (covered by {who})")
    return "; ".join(parts)


def weak_points() -> str:
    items = result()["lineups"][0]["weak_points"] or ["(none)"]
    return "\n" + "\n".join(f"- {w}" for w in items) + "\n"


def region_table() -> str:
    rows = ["", "| Region | Game version | Stages | Ranked | Forms | Scored |",
            "|---|---|---|---|---|---|"]
    for region in ("en", "jp", "kr", "tw"):
        b = bundle(region)
        index = json.loads((DATA / region / "stage_index.json").read_text(encoding="utf-8"))
        stages = index["stages"]
        rows.append(f"| {region} | {b.header['game_version']} | {len(stages)} | "
                    f"{sum(s['rankable'] for s in stages)} | {len(b.units)} | "
                    f"{sum(u['scored'] for u in b.units.values())} |")
    return "\n".join(rows) + "\n"


def enemies_table() -> str:
    values, _, _ = weights.load()
    b = bundle()
    stage = b.stages[STAGE]
    shares = model.threat_shares(stage, b.enemies, values)
    rows = ["", "| Enemy | Traits | Hit points at 100% | Magnification | Counted spawns | Boss "
            "| Share of the threat |", "|---|---|---|---|---|---|---|"]
    for s, sh in zip(stage["spawns"], shares, strict=True):
        e = b.enemies[s["enemy_id"]]
        count = s["spawn_count_limited"] + (values["unlimited_spawn_count"]
                                            if s["unlimited"] else 0)
        rows.append(f"| {e['enemy_name'] or e['enemy_id']} | {', '.join(e['traits'])} | "
                    f"{e['hp_base']} | {s['magnification_hp_pct_max']}% | "
                    f"{count}{' (no limit)' if s['unlimited'] else ''} | "
                    f"{'yes' if s['boss'] else 'no'} | {model.fmt_1(sh * 100)}% |")
    return "\n".join(rows) + "\n"


@functools.cache
def first_components() -> dict:
    values, _, _ = weights.load()
    b = bundle()
    stage = b.stages[STAGE]
    s = result()["lineups"][0]["slots"][0]
    shares = model.threat_shares(stage, b.enemies, values)
    codes: list[str] = []
    cands, *_ = model._candidates(stage, b.enemies, shares, b.units,
                                  [{"unit_id": s["unit_id"], "form": s["form"]}],
                                  SETTINGS, values, codes)
    return cands[0]


def component(key: str, digits: int = 2) -> str:
    v = first_components()[key]
    return model.fmt_2(v) if digits == 2 else model.fmt_int(v)


def weights_table() -> str:
    doc = load_yaml((ROOT / "config" / "weights.yml").read_text(encoding="utf-8"))
    rows = ["", "| Constant | Default | Slider range | Unit | What it does | Raising it |",
            "|---|---|---|---|---|---|"]
    for w in doc["weights"]:
        rows.append(f"| `{w['id']}` | {w['value']} | {w['min']} to {w['max']} (step "
                    f"{w['step']}) | {w['unit'] or 'none'} | {w['description']} | "
                    f"{w['effect']} |")
    return "\n".join(rows) + "\n"


def accuracy_count(status: str) -> str:
    text = (ROOT / "docs" / "ACCURACY.md").read_text(encoding="utf-8")
    table = text.split("<!-- status-table -->")[1].split("<!-- /status-table -->")[0]
    statuses = [row.split("|")[3].strip() for row in table.splitlines()
                if row.startswith("| ") and not row.startswith("| Item")]
    return str(sum(1 for s in statuses if re.sub(r"\\", "", s) == status))


def late_filler_names() -> str:
    """Enemies left out of the example stage as late filler (D-59)."""
    b = bundle()
    return ", ".join(b.enemies[x["enemy_id"]]["enemy_name"] or str(x["enemy_id"])
                     for x in b.stages[STAGE]["late_spawns"])


def late_filler_stages(region: str = "en") -> str:
    return str(sum(1 for s in bundle(region).stages.values() if s["late_spawns"]))


@functools.cache
def benchmark_result(mode: str = "own-everything") -> tuple:
    from tools import benchmark as tool
    doc = load_yaml((ROOT / "benchmarks" / "known_stages.yml").read_text(encoding="utf-8"))
    from bc_counters.benchmark import overall
    total = overall(r for _, r in tool.run(doc, DATA, mode))
    pcts, not_scored = tool.unit_percentiles(doc, DATA, mode)
    return total, pcts, not_scored


@functools.cache
def typical_pool() -> tuple[int, float]:
    """(scored units in the typical collection, chance baseline: expected recommended units
    among 10 random distinct units of that pool, summed over the benchmark stages)."""
    doc = load_yaml((ROOT / "benchmarks" / "known_stages.yml").read_text(encoding="utf-8"))
    b = bundle()
    pool = {o["unit_id"] for o in service.typical_forms(b)
            if b.units[(o["unit_id"], o["form"])]["scored"]}
    expected = sum(sum(1 for r in e["recommended"] if r["unit_id"] in pool) * 10 / len(pool)
                   for e in doc["stages"])
    return len(pool), expected


def summon_count() -> str:
    doc = load_yaml((ROOT / "config" / "summon_units.yml").read_text(encoding="utf-8"))
    return str(len(doc["regions"]["en"]["unit_ids"]))


def blocked_unmodeled(region: str = "en") -> str:
    """Stages the A-5 rule blocks at the default weights (otherwise rankable)."""
    b = bundle(region)
    index = json.loads((DATA / region / "stage_index.json").read_text(encoding="utf-8"))
    ranked = {s["stage_id"] for s in index["stages"] if s["rankable"]}
    return str(sum(1 for sid, s in b.stages.items() if s["rankable"] and sid not in ranked))


def close_call_share() -> str:
    """Percent of slots marked close calls in the README example."""
    slots = [s for lu in result()["lineups"] for s in lu["slots"]]
    return model.fmt_int(100 * sum(s["close_call"] for s in slots) / len(slots))


def close_call_lineups() -> str:
    lineups = result()["lineups"]
    return str(sum(lu["close_call"] for lu in lineups))


CLAIMS = {
    "blocked-unmodeled-en": blocked_unmodeled,
    "example-close-call-slot-pct": close_call_share,
    "example-close-call-lineups": close_call_lineups,
    "close-call-default": lambda: str(weights.load()[0]["close_call_pct"]),
    "unmodeled-block-pct": lambda: str(model.UNMODELED_BLOCK_PCT),
    "example-stage": lambda: f"{result()['stage_name']} ({STAGE})",
    "example-data": lambda: f"{result()['region']} {result()['game_version']}",
    "example-lineup": lineup_table,
    "example-first-cat": first_cat,
    "example-first-reasons": first_reasons,
    "example-coverage": coverage_line,
    "example-weak-points": weak_points,
    "example-score": lambda: model.fmt_2(result()["lineups"][0]["score"]),
    "example-not-scored": lambda: str(len(result()["not_scored"])),
    "region-table": region_table,
    "how-enemies": enemies_table,
    "how-offense": lambda: component("offense", 0),
    "how-survival": lambda: component("survival"),
    "how-range": lambda: model.fmt_2(first_components()["range_share"]),
    "how-cc": lambda: model.fmt_2(first_components()["cc_share"]),
    "how-score": lambda: component("score"),
    "how-roles": lambda: ", ".join(first_components()["roles"]) or "(none)",
    "how-tier": lambda: first_components()["tier_name"],
    "weights-table": weights_table,
    "accuracy-cross-checked": lambda: accuracy_count("cross-checked"),
    "accuracy-cross-checked-star": lambda: accuracy_count("cross-checked*"),
    "accuracy-single-source": lambda: accuracy_count("single-source"),
    "accuracy-unverified": lambda: accuracy_count("unverified"),
    "accuracy-verified": lambda: accuracy_count("verified-in-game"),
    "accuracy-modeled": lambda: accuracy_count("modeled"),
    "summon-count": summon_count,
    "example-late-filler": late_filler_names,
    "late-filler-stage-count-en": late_filler_stages,
    "benchmark-matched": lambda: str(benchmark_result()[0].matched),
    "benchmark-recommended": lambda: str(benchmark_result()[0].recommended),
    "benchmark-share-pct": lambda: str(round(100 * benchmark_result()[0].share)),
    "benchmark-scored-recommended": lambda: str(len(benchmark_result()[1])),
    "benchmark-not-scored": lambda: str(benchmark_result()[2]),
    "benchmark-median-percentile": lambda: str(round(__import__("statistics").median(
        benchmark_result()[1]))),
    "benchmark-typical-matched": lambda: str(benchmark_result("typical")[0].matched),
    "benchmark-typical-share-pct": lambda: str(round(100 * benchmark_result("typical")[0].share)),
    "benchmark-typical-scored": lambda: str(len(benchmark_result("typical")[1])),
    "benchmark-typical-not-in": lambda: str(benchmark_result("typical")[2]),
    "benchmark-typical-median-percentile": lambda: str(round(__import__("statistics").median(
        benchmark_result("typical")[1]))),
    "typical-pool-units": lambda: str(typical_pool()[0]),
    "typical-chance-baseline": lambda: f"{typical_pool()[1]:.1f}",
    "golden-schema-json": lambda: json.dumps(sorted(load_yaml(
        (ROOT / "schemas" / "golden_case.schema.json").read_text())["properties"]["fact"][
        "enum"])),
}
