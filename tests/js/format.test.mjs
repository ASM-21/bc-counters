// The number formatting the result texts use rounds half up with integers only,
// the same rule as src/bc_counters/model.py (fmt_int, fmt_1, fmt_2).
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { closeCallText, fmt1, fmt2, fmtInt, overRoleLimitText, ownedModeText, pickTier, prepare, rank } from "../../site/app/model.js";

test("fmtInt rounds half up", () => {
  assert.equal(fmtInt(2.5), "3");
  assert.equal(fmtInt(0.49), "0");
  assert.equal(fmtInt(1199.5), "1200");
});

test("fmt1 and fmt2 print fixed decimals", () => {
  assert.equal(fmt1(0.25), "0.3");
  assert.equal(fmt1(60), "60.0");
  assert.equal(fmt2(8.7316), "8.73");
  assert.equal(fmt2(-0.5), "-0.50");
});

test("pickTier takes the highest tier at or below the level", () => {
  const unit = { tiers: { lv1: {}, lv10: {}, lv20: null, lv30: {} } };
  assert.equal(pickTier(unit, 25), "lv10");
  assert.equal(pickTier(unit, 30), "lv30");
  assert.equal(pickTier(unit, 0), "lv1");
});

test("closeCallText names another cat", () => {
  const other = { unit_id: 0, form: 0, unit_name: "Cat", close_call: true,
    runner_up: { unit_id: 168, form: 2, unit_name: "Assassinlan Pasalan" } };
  assert.equal(closeCallText(other),
    "Close call: another cat, Assassinlan Pasalan (unit 168, form 2), was almost as good for this slot.");
  assert.equal(closeCallText({ ...other, close_call: false }), null);
  assert.equal(closeCallText({ ...other, runner_up: null }), null);
});

// D-57: a slot's runner-up is never another form of the picked cat. A SYNTHETIC
// stage and three forms (two of unit 0) run through rank().
test("rank never names another form of the picked cat as runner-up", () => {
  const C = JSON.parse(readFileSync(new URL("../../site/data/messages.json", import.meta.url)));
  const tier = (hp) => ({ lv30: { base_level: 30, plus_level: 0, hp, damage_base: 100, damage_by_trait: {} } });
  const unit = (unit_id, form, hp) => ({
    unit_id, form, unit_name: `SYNTHETIC ${unit_id}/${form}`, deployable: true, scored: true,
    rarity_code: 0, max_level: 50, max_plus_level: 0, cost_eoc1_raw: 100, recharge_frames: 60,
    range: 140, crowd_control: [], target_traits: [], offensive_traits: [], defensive_traits: [],
    not_scored_abilities: [], attack_cycle_lower_bound_frames: 30, tiers: tier(hp),
  });
  const stage = { stage_id: "SYN-000-00", stage_name: "SYNTHETIC", rankable: true, warnings: [],
    link: "single-source", restrictions: null,
    spawns: [{ enemy_id: 0, spawn_count_limited: 1, unlimited: false, boss: false, magnification_hp_pct_max: 100 }] };
  const enemies = { enemies: [{ enemy_id: 0, enemy_name: "SYNTHETIC", traits: [], abilities: [], hp_base: 100, range: 100 }] };
  const weights = Object.fromEntries(JSON.parse(readFileSync(new URL("../../site/data/weights.json", import.meta.url)))
    .weights.map((w) => [w.id, w.value]));
  weights.close_call_pct = 5;
  const run = (units) => rank(prepare(stage, enemies, { units }, C), units.map((u) => ({ unit_id: u.unit_id, form: u.form })),
    { wallet_level: 5, default_level_tier: "lv30", owned_mode: "owned_list" }, weights, {});
  const three = run([unit(0, 0, 1000), unit(0, 1, 999), unit(1, 0, 600)]).lineups[0].slots[0];
  assert.deepEqual([three.unit_id, three.form, three.runner_up.unit_id], [0, 0, 1]);
  assert.equal(three.close_call, false);
  const two = run([unit(0, 0, 1000), unit(0, 1, 999)]).lineups[0].slots[0];
  assert.equal(two.runner_up, null);
  assert.equal(two.close_call, false);
});

// D-71 (delta audit 2, E-1): once every cat left is over the role limit, the remaining
// slots take the best of them, each marked; a lineup is short only when cats ran out.
// Four SYNTHETIC units with the same stats share one main role.
test("a capped lineup is filled with the next best and says so", () => {
  const C = JSON.parse(readFileSync(new URL("../../site/data/messages.json", import.meta.url)));
  const unit = (unit_id) => ({
    unit_id, form: 0, unit_name: `SYNTHETIC ${unit_id}`, deployable: true, scored: true,
    rarity_code: 0, max_level: 50, max_plus_level: 0, cost_eoc1_raw: 100, recharge_frames: 60,
    range: 140, crowd_control: [], target_traits: [], offensive_traits: [], defensive_traits: [],
    not_scored_abilities: [], attack_cycle_lower_bound_frames: 30,
    tiers: { lv30: { base_level: 30, plus_level: 0, hp: 1000, damage_base: 100, damage_by_trait: {} } },
  });
  const stage = { stage_id: "SYN-000-00", stage_name: "SYNTHETIC", rankable: true, warnings: [],
    link: "single-source", restrictions: null,
    spawns: [{ enemy_id: 0, spawn_count_limited: 1, unlimited: false, boss: false, magnification_hp_pct_max: 100 }] };
  const enemies = { enemies: [{ enemy_id: 0, enemy_name: "SYNTHETIC", traits: [], abilities: [], hp_base: 100, range: 100 }] };
  const weights = Object.fromEntries(JSON.parse(readFileSync(new URL("../../site/data/weights.json", import.meta.url)))
    .weights.map((w) => [w.id, w.value]));
  const run = (units, w) => rank(prepare(stage, enemies, { units }, C), units.map((u) => ({ unit_id: u.unit_id, form: u.form })),
    { wallet_level: 5, default_level_tier: "lv30", owned_mode: "owned_list" }, w, {});
  const four = [unit(0), unit(1), unit(2), unit(3)];
  const capped = run(four, { ...weights, max_same_role: 2 });
  const lineup = capped.lineups[0];
  assert.deepEqual(lineup.slots.map((s) => s.over_role_limit), [false, false, true, true]);
  assert.deepEqual(lineup.weak_points.filter((w) => w.includes("over the role limit")),
    ["2 of 4 slots hold cats over the role limit: every cat left had a main role that already held 2 slots (the diversity rule, max_same_role in docs/WEIGHTS.md), so the best cats left were added regardless of role."]);
  assert.deepEqual(lineup.weak_points.filter((w) => w.startsWith("Only ")), ["Only 4 of 10 slots could be filled from your cats."]);
  assert.equal(overRoleLimitText(lineup.slots[2], { max_same_role: 2 }, C),
    "Over the role limit: every cat left has a main role that already holds 2 slots (max_same_role), so this is the best cat left, picked regardless of role.");
  assert.equal(overRoleLimitText(lineup.slots[0], { max_same_role: 2 }, C), null);
  const few = run(four, { ...weights, max_same_role: 10 }).lineups[0];
  assert.ok(few.slots.every((s) => !s.over_role_limit));
  assert.deepEqual(few.weak_points.filter((w) => w.startsWith("Only ")), ["Only 4 of 10 slots could be filled from your cats."]);
  // D-73 and D-74: the owned mode line and the credit sentence.
  assert.equal(capped.owned.mode, "owned_list");
  assert.equal(ownedModeText(capped, C), "Cats: the 4 forms in your list.");
  assert.equal(capped.data_credit, "game data sourced from BCData (https://git.battlecatsmodding.org/fieryhenry/BCData) which is hosted by fieryhenry (https://codeberg.org/fieryhenry)");
});
