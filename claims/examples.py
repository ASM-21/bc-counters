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
SETTINGS = {"wallet_level": 5, "default_level_tier": "lv30", "owned_mode": "own_everything"}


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


def first_bonus() -> dict:
    """The trait group with the largest share that the README example's first pick covers
    (HOW_IT_WORKS worked example; delta audit 3, d3-4)."""
    lineup = result()["lineups"][0]
    s = lineup["slots"][0]
    pick = {"unit_id": s["unit_id"], "form": s["form"]}
    return max((c for c in lineup["coverage"] if pick in c["covered_by"]),
               key=lambda c: c["share_pct"])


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
def bench(set_name: str = "first", mode: str = "own-everything") -> dict:
    """tools/benchmark.py's summary for one set (first or held-out) and mode (D-75)."""
    from tools import benchmark as tool
    path = tool.FILE if set_name == "first" else tool.HELD_OUT
    return tool.summary(tool.load(path), DATA, mode)


def benchmark_result(mode: str = "own-everything") -> tuple:
    from bc_counters.benchmark import Overlap
    s = bench("first", mode)
    return Overlap(s["matched"], s["recommended"]), s, s["not_in"]


def typical_pool() -> tuple[int, float]:
    """(scored units in the typical collection, chance level: expected recommended units
    among 10 random distinct units of that pool, summed over the first set's stages)."""
    s = bench("first", "typical")
    return s["pool"], s["chance"]


@functools.cache
def heldout_stages_hit(mode: str) -> int:
    """Held-out stages whose lineup 1 holds at least one recommended cat (D-79)."""
    from tools import benchmark as tool
    return sum(1 for _, r in tool.run(tool.load(tool.HELD_OUT), DATA, mode) if r.matched)


@functools.cache
def heldout_reading() -> dict:
    """Counts of the held-out reading (D-79): candidates read, skips by reason, and the
    recommended cats on the three stages with the longest lists."""
    from tools import benchmark as tool
    cands = tool.load_candidates()
    held = tool.load(tool.HELD_OUT)
    reasons = [s["reason"] for s in cands["skipped"]]
    lengths = sorted((len(e["recommended"]) for e in held["stages"]), reverse=True)
    return {"read": len(held["stages"]) + len(reasons), "skipped": len(reasons),
            **{r: reasons.count(r) for r in tool.SKIP_REASONS}, "top3": sum(lengths[:3])}


def heldout_summary() -> str:
    """The held-out set's result in one phrase, or that it is not scored yet (D-75)."""
    own, typ, uber = (bench("held-out", m) for m in ("own-everything", "typical",
                                                       "typical-plus-uber"))
    if not typ["stages"]:
        from tools import benchmark as tool
        cands = tool.load_candidates()
        return (f"fixed in advance but not read yet: {len(cands['candidates'])} candidate stages "
                f"drawn with seed {cands['seed']} before any page was read "
                "(benchmarks/held_out_candidates.yml); the set will be the first "
                f"{cands['held_out_size']} of them, in that order, that pass the selection rule")
    return (f"on {typ['stages']} stages ({typ['ranked']} ranked), the typical collection "
            f"puts {typ['matched']} of {typ['recommended']} recommended cats in lineup 1 "
            f"(chance about {typ['chance']:.1f}), every form owned {own['matched']} "
            f"(chance {own['chance']:.1f}), and the typical collection plus Uber Rare cats "
            f"{uber['matched']} (chance {uber['chance']:.1f})")


@functools.cache
def heldout_popularity(mode: str) -> int:
    """The stage-blind popularity baseline on the held-out set (D-81, audit d4-1)."""
    from tools import benchmark as tool
    return tool.popularity_baseline(tool.load(tool.FILE), tool.load(tool.HELD_OUT), DATA, mode)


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
    "how-bonus-trait": lambda: first_bonus()["trait"],
    "how-bonus-share": lambda: model.fmt_int(first_bonus()["share_pct"]),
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
    "benchmark-scored-recommended": lambda: str(bench()["scored_recommended"]),
    "benchmark-not-scored": lambda: str(bench()["not_in"]),
    "benchmark-median-percentile": lambda: str(round(bench()["median_pct"])),
    "benchmark-ranked-stage-count": lambda: str(bench()["ranked"]),
    "benchmark-own-chance": lambda: f"{bench()['chance']:.1f}",
    "benchmark-typical-matched": lambda: str(benchmark_result("typical")[0].matched),
    "benchmark-typical-share-pct": lambda: str(round(100 * benchmark_result("typical")[0].share)),
    "benchmark-typical-scored": lambda: str(bench("first", "typical")["scored_recommended"]),
    "benchmark-typical-not-in": lambda: str(bench("first", "typical")["not_in"]),
    "benchmark-typical-median-percentile": lambda: str(round(
        bench("first", "typical")["median_pct"])),
    "benchmark-uber-matched": lambda: str(bench("first", "typical-plus-uber")["matched"]),
    "benchmark-uber-share-pct": lambda: str(round(
        100 * bench("first", "typical-plus-uber")["share"])),
    "benchmark-uber-chance": lambda: f"{bench('first', 'typical-plus-uber')['chance']:.1f}",
    "benchmark-heldout-stage-count": lambda: str(bench("held-out", "typical")["stages"]),
    "benchmark-heldout-summary": heldout_summary,
    "benchmark-heldout-popularity-typical": lambda: str(heldout_popularity("typical")),
    "benchmark-heldout-popularity-own": lambda: str(heldout_popularity("own-everything")),
    "benchmark-heldout-popularity-uber": lambda: str(heldout_popularity("typical-plus-uber")),
    "benchmark-heldout-recommended": lambda: str(bench("held-out", "typical")["recommended"]),
    "benchmark-heldout-ranked": lambda: str(bench("held-out", "typical")["ranked"]),
    "benchmark-heldout-typical-matched": lambda: str(bench("held-out", "typical")["matched"]),
    "benchmark-heldout-typical-share-pct": lambda: str(round(
        100 * bench("held-out", "typical")["share"])),
    "benchmark-heldout-typical-chance": lambda: f"{bench('held-out', 'typical')['chance']:.1f}",
    "benchmark-heldout-typical-scored": lambda: str(
        bench("held-out", "typical")["scored_recommended"]),
    "benchmark-heldout-typical-not-in": lambda: str(bench("held-out", "typical")["not_in"]),
    "benchmark-heldout-typical-median-percentile": lambda: str(round(
        bench("held-out", "typical")["median_pct"])),
    "benchmark-heldout-typical-stages-hit": lambda: str(heldout_stages_hit("typical")),
    "benchmark-heldout-own-matched": lambda: str(bench("held-out", "own-everything")["matched"]),
    "benchmark-heldout-own-share-pct": lambda: str(round(
        100 * bench("held-out", "own-everything")["share"])),
    "benchmark-heldout-own-chance": lambda: f"{bench('held-out', 'own-everything')['chance']:.1f}",
    "benchmark-heldout-own-scored": lambda: str(
        bench("held-out", "own-everything")["scored_recommended"]),
    "benchmark-heldout-own-not-in": lambda: str(bench("held-out", "own-everything")["not_in"]),
    "benchmark-heldout-own-median-percentile": lambda: str(round(
        bench("held-out", "own-everything")["median_pct"])),
    "benchmark-heldout-own-stages-hit": lambda: str(heldout_stages_hit("own-everything")),
    "benchmark-heldout-uber-matched": lambda: str(
        bench("held-out", "typical-plus-uber")["matched"]),
    "benchmark-heldout-uber-share-pct": lambda: str(round(
        100 * bench("held-out", "typical-plus-uber")["share"])),
    "benchmark-heldout-uber-chance": lambda: (
        f"{bench('held-out', 'typical-plus-uber')['chance']:.1f}"),
    "benchmark-heldout-uber-median-percentile": lambda: str(round(
        bench("held-out", "typical-plus-uber")["median_pct"])),
    "benchmark-heldout-uber-stages-hit": lambda: str(heldout_stages_hit("typical-plus-uber")),
    "benchmark-heldout-read-count": lambda: str(heldout_reading()["read"]),
    "benchmark-heldout-skipped-count": lambda: str(heldout_reading()["skipped"]),
    "benchmark-heldout-skip-no-page": lambda: str(heldout_reading()["no_page"]),
    "benchmark-heldout-skip-no-cat-link": lambda: str(heldout_reading()["no_cat_link"]),
    "benchmark-heldout-skip-no-match": lambda: str(heldout_reading()["no_match"]),
    "benchmark-heldout-top3-recommended": lambda: str(heldout_reading()["top3"]),
    "benchmark-heldout-candidate-count": lambda: str(len(__import__(
        "tools.benchmark", fromlist=["load_candidates"]).load_candidates()["candidates"])),
    "typical-pool-units": lambda: str(typical_pool()[0]),
    "typical-chance-baseline": lambda: f"{typical_pool()[1]:.1f}",
    "golden-schema-json": lambda: json.dumps(sorted(load_yaml(
        (ROOT / "schemas" / "golden_case.schema.json").read_text())["properties"]["fact"][
        "enum"])),
}
