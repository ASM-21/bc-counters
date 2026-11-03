// The number formatting the result texts use rounds half up with integers only,
// the same rule as src/bc_counters/model.py (fmt_int, fmt_1, fmt_2).
import { test } from "node:test";
import assert from "node:assert/strict";
import { fmt1, fmt2, fmtInt, pickTier } from "../../site/app/model.js";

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
