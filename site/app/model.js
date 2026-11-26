// The ranking model in the browser: a line-by-line copy of src/bc_counters/model.py.
// It only does arithmetic on precomputed profiles; no game formula lives here
// (spec section 4). tests/test_parity.py checks that it gives exactly the
// Python result on generated cases. Constants come from data/messages.json,
// which the build writes from the Python contract.

export function fmtInt(x) {
  return String(Math.floor(x + 0.5));
}

export function fmt1(x) {
  let n = Math.floor(x * 10 + 0.5);
  const sign = n < 0 ? "-" : "";
  n = Math.abs(n);
  return `${sign}${Math.floor(n / 10)}.${n % 10}`;
}

export function fmt2(x) {
  let n = Math.floor(x * 100 + 0.5);
  const sign = n < 0 ? "-" : "";
  n = Math.abs(n);
  return `${sign}${Math.floor(n / 100)}.${String(n % 100).padStart(2, "0")}`;
}

const pct = (share) => fmtInt(share * 100);

export function closeCallText(slot) {
  const ru = slot.runner_up;
  if (!slot.close_call || ru === null || ru === undefined) return null;
  const name = ru.unit_name || "(no name)";
  return `Close call: another cat, ${name} (unit ${ru.unit_id}, form ${ru.form}), was almost as good for this slot.`;
}
// The line for a slot filled over the role limit (model.py over_role_limit_text, D-71).
export function overRoleLimitText(slot, weights, C) {
  if (!slot.over_role_limit) return null;
  return C.over_role_limit_text.replace("{max}", fmtInt(weights.max_same_role));
}

// The line naming the owned set a result assumed (model.py owned_mode_text, D-73).
export function ownedModeText(result, C) {
  return C.owned_mode_texts[result.owned.mode].replace("{forms}", String(result.owned.forms_given));
}
const ROLE_ORDER = ["damage", "frontline", "long range", "economy", "crowd control"];
const CC_ABILITIES = ["freeze", "slow", "knockback"];

export function tierLevel(tier) {
  return parseInt(tier.slice(2), 10);
}

function tierIds(unit) {
  return Object.keys(unit.tiers).filter((t) => unit.tiers[t] !== null);
}

export function pickTier(unit, level) {
  const available = tierIds(unit).sort((a, b) => tierLevel(a) - tierLevel(b));
  const below = available.filter((t) => tierLevel(t) <= level);
  return below.length ? below[below.length - 1] : available[0];
}

function damageAgainst(tier, traits) {
  const by = tier.damage_by_trait;
  const get = (t) => (Object.prototype.hasOwnProperty.call(by, t) ? by[t] : tier.damage_base);
  if (traits.includes("metal")) return get("metal");
  let best = null;
  for (const t of traits) {
    const d = get(t);
    if (best === null || d > best) best = d;
  }
  return best === null ? tier.damage_base : best;
}

function threatShares(stage, enemies, weights) {
  const raw = [];
  for (const s of stage.spawns) {
    const e = enemies.get(s.enemy_id);
    const count = s.spawn_count_limited + (s.unlimited ? weights.unlimited_spawn_count : 0);
    let w = ((e.hp_base * s.magnification_hp_pct_max) / 100) * count;
    if (s.boss) w = w * weights.boss_weight;
    raw.push(w);
  }
  let total = 0.0;
  for (const w of raw) total = total + w;
  if (total <= 0) return raw.map(() => 1 / raw.length);
  return raw.map((w) => w / total);
}

function unmodeledShare(stage, enemies, shares, C) {
  let share = 0.0;
  stage.spawns.forEach((s, i) => {
    if (enemies.get(s.enemy_id).traits.some((t) => C.unmodeled_traits.includes(t))) {
      share = share + shares[i];
    }
  });
  return share;
}

function traitGroups(stage, enemies, shares, C) {
  const groups = [];
  for (const trait of C.traits) {
    let share = 0.0;
    let found = false;
    stage.spawns.forEach((s, i) => {
      if (enemies.get(s.enemy_id).traits.includes(trait)) {
        share = share + shares[i];
        found = true;
      }
    });
    if (found) groups.push({ trait, share, modeled: !C.unmodeled_traits.includes(trait) });
  }
  return groups;
}

function restrictionFilter(unit, r) {
  if (!r) return null;
  const mask = r.rarity_mask;
  if (mask !== null && Math.floor(mask / 2 ** unit.rarity_code) % 2 === 0) return "rarity";
  for (const g of r.unit_groups) {
    const inside = g.unit_ids.includes(unit.unit_id);
    if ((g.list_type === "allow" && !inside) || (g.list_type === "deny" && inside)) {
      return "unit_group";
    }
  }
  return null;
}

const byId = (a, b) => a.unit_id - b.unit_id || a.form - b.form;

function candidates(stage, enemies, shares, units, unitList, owned, settings, weights, codes, C) {
  const groups = traitGroups(stage, enemies, shares, C);
  const present = groups.filter((g) => g.modeled).map((g) => g.trait);
  const cands = [];
  const notScored = [];
  const excluded = [];
  const missing = [];
  let aboveCap = false;
  for (const o of owned) {
    const unit = units.get(`${o.unit_id}/${o.form}`);
    if (unit === undefined) {
      missing.push({ unit_id: o.unit_id, form: o.form });
      continue;
    }
    const why = !unit.deployable ? "summon_only" : restrictionFilter(unit, stage.restrictions);
    if (why === "summon_only") codes.push("summon_only_listed");
    if (why !== null) {
      excluded.push({ unit_id: o.unit_id, form: o.form, reason: why });
      continue;
    }
    if (!unit.scored) {
      notScored.push({
        unit_id: unit.unit_id, form: unit.form, unit_name: unit.unit_name,
        abilities: unit.not_scored_abilities,
      });
      continue;
    }
    let level;
    let source;
    if (o.level !== undefined && o.level !== null) {
      level = o.level + (o.plus_level || 0);
      if (level > unit.max_level + unit.max_plus_level) aboveCap = true;
      source = "owned";
    } else {
      level = tierLevel(settings.default_level_tier);
      source = "default";
    }
    const tierName = pickTier(unit, level);
    cands.push({ unit, tier_name: tierName, tier: unit.tiers[tierName], level,
      level_source: source });
  }
  if (aboveCap) codes.push("level_above_cap");
  for (const listed of [notScored, excluded, missing]) listed.sort(byId);
  cands.sort((a, b) => byId(a.unit, b.unit));
  // Fixed references: scored forms a lineup can hold (summon-only forms left out).
  const refs = [];
  for (const unit of unitList) {
    if (unit.scored && unit.deployable) {
      const ids = tierIds(unit).sort((a, b) => tierLevel(a) - tierLevel(b));
      refs.push({ unit, tier: unit.tiers[ids[ids.length - 1]] });
    }
  }
  for (const c of refs.concat(cands)) {
    const unit = c.unit;
    const tier = c.tier;
    let offense = 0.0;
    let outrange = 0.0;
    let cc = 0.0;
    stage.spawns.forEach((s, i) => {
      const sh = shares[i];
      const e = enemies.get(s.enemy_id);
      offense = offense + sh * damageAgainst(tier, e.traits);
      if (unit.range > e.range) outrange = outrange + sh;
      // Crowd control reaches only enemies with one of the form's target traits (model.py).
      const targeted = e.traits.some((t) => unit.target_traits.includes(t));
      let best = 0;
      for (const a of unit.crowd_control) {
        const chance = a.chance_pct === null ? 100 : a.chance_pct;
        if (targeted && !e.abilities.includes(`${a.ability}_immune`) && chance > best) best = chance;
      }
      cc = cc + (sh * best) / 100;
    });
    c.offense = offense;
    c.survival = tier.hp / Math.max(unit.cost_eoc1_raw, 1);
    c.range_share = outrange;
    c.cc_share = cc;
    c.covers = present.filter((t) => unit.offensive_traits.includes(t)
      || unit.defensive_traits.includes(t));
  }
  const minOf = (xs) => (xs.length ? xs.reduce((a, b) => (b < a ? b : a)) : null);
  const maxOf = (xs) => (xs.length ? xs.reduce((a, b) => (b > a ? b : a)) : null);
  const minCost = minOf(refs.map((c) => Math.max(c.unit.cost_eoc1_raw, 1))) ?? 1;
  const minRech = minOf(refs.map((c) => Math.max(c.unit.recharge_frames, 1))) ?? 1;
  const maxOff = maxOf(refs.map((c) => c.offense)) ?? 0.0;
  const maxSurv = maxOf(refs.map((c) => c.survival)) ?? 0.0;
  const factor = (11 - settings.wallet_level) / 10;
  for (const c of cands) {
    const unit = c.unit;
    const offN = maxOff > 0 ? c.offense / maxOff : 0.0;
    const survN = maxSurv > 0 ? c.survival / maxSurv : 0.0;
    const econ = (minCost / Math.max(unit.cost_eoc1_raw, 1)
      + minRech / Math.max(unit.recharge_frames, 1)) / 2;
    const raw = [offN, survN, c.range_share, econ, c.cc_share];
    const weighted = [weights.offense * offN, weights.survivability * survN,
      weights.range * c.range_share, weights.economy * factor * econ,
      weights.crowd_control * c.cc_share];
    let score = 0.0;
    for (const w of weighted) score = score + w;
    c.score = score;
    let primary = 0;
    for (let i = 1; i < weighted.length; i++) if (weighted[i] > weighted[primary]) primary = i;
    c.primary_role = ROLE_ORDER[primary];
    const roles = [];
    for (let i = 0; i < raw.length; i++) if (raw[i] >= weights.role_threshold) roles.push(ROLE_ORDER[i]);
    if (c.covers.length) roles.push("anti-trait");
    c.roles = roles;
  }
  return { cands, groups, notScored, excluded, missing };
}

function lineupValue(picks, groups, weights) {
  let total = 0.0;
  for (const c of picks) total = total + c.score;
  for (const g of groups) {
    if (g.modeled && picks.some((c) => c.covers.includes(g.trait))) {
      total = total + weights.coverage * g.share;
    }
  }
  return total;
}

function step(cands, groups, weights, picks, banned, capped) {
  const units = new Set(picks.map((c) => c.unit.unit_id));
  let best = null;
  let bestGain = null;
  let runner = null;
  let runnerGain = null;
  for (const c of cands) {
    if (banned.has(c.unit.unit_id) || units.has(c.unit.unit_id)) continue;
    if (capped && picks.filter((p) => p.primary_role === c.primary_role).length >= weights.max_same_role) {
      continue;
    }
    let gain = c.score;
    for (const g of groups) {
      if (g.modeled && c.covers.includes(g.trait) && !picks.some((p) => p.covers.includes(g.trait))) {
        gain = gain + weights.coverage * g.share;
      }
    }
    // A runner-up is always a different unit: a lineup holds one form per unit (D-57).
    if (bestGain === null || gain > bestGain) {
      if (best !== null && best.unit.unit_id !== c.unit.unit_id) {
        runner = best;
        runnerGain = bestGain;
      }
      best = c;
      bestGain = gain;
    } else if (c.unit.unit_id !== best.unit.unit_id && (runnerGain === null || gain > runnerGain)) {
      runner = c;
      runnerGain = gain;
    }
  }
  return [best, bestGain, runner, runnerGain];
}

// Fill with the next best (model.py greedy, D-71): with no form left under the role limit,
// the step is rerun without it and the pick is marked as over the limit.
function greedy(cands, groups, weights, size, banned, meta = null) {
  const picks = [];
  while (picks.length < size) {
    let over = false;
    let [best, bestGain, runner, runnerGain] = step(cands, groups, weights, picks, banned, true);
    if (best === null) {
      over = true;
      [best, bestGain, runner, runnerGain] = step(cands, groups, weights, picks, banned, false);
    }
    if (best === null) break;
    picks.push(best);
    if (meta !== null) meta.push([bestGain, runner, runnerGain, over]);
  }
  return picks;
}

function closeCall(higher, lower, weights) {
  if (lower === null) return false;
  return higher - lower <= (weights.close_call_pct / 100) * higher;
}

function reasons(c, groups, fps) {
  const unit = c.unit;
  const tier = c.tier;
  const where = c.level_source === "owned" ? "from your list" : "the default";
  const out = [
    { template_id: "level", text: `Level ${c.level} (${where}); tier ${c.tier_name} used.`,
      numbers: { level: c.level, tier: c.tier_name } },
    { template_id: "damage",
      text: `About ${fmtInt(c.offense)} damage per attack against this stage's enemies, weighted by their share of the threat.`,
      numbers: { damage_per_attack: c.offense } },
  ];
  const byTrait = (t) => (Object.prototype.hasOwnProperty.call(tier.damage_by_trait, t)
    ? tier.damage_by_trait[t] : tier.damage_base);
  for (const g of groups) {
    const t = g.trait;
    if (unit.offensive_traits.includes(t) && c.covers.includes(t)) {
      out.push({ template_id: "anti_trait",
        text: `Deals ${byTrait(t)} per attack to ${t} enemies, against ${tier.damage_base} to others; ${t} enemies are ${pct(g.share)}% of the threat.`,
        numbers: { trait: t, share: g.share } });
    } else if (unit.defensive_traits.includes(t) && c.covers.includes(t)) {
      out.push({ template_id: "defense_trait",
        text: `Takes less damage from ${t} enemies; they are ${pct(g.share)}% of the threat.`,
        numbers: { trait: t, share: g.share } });
    }
  }
  out.push({ template_id: "frontline",
    text: `${tier.hp} hit points for a stored cost of ${unit.cost_eoc1_raw}.`,
    numbers: { hp: tier.hp, cost: unit.cost_eoc1_raw } });
  out.push({ template_id: "range",
    text: `Range ${unit.range}: longer than ${pct(c.range_share)}% of the threat.`,
    numbers: { range: unit.range, share: c.range_share } });
  if (unit.crowd_control.length) {
    const list = unit.crowd_control.map((a) => a.ability
      + (a.chance_pct !== null ? ` (${a.chance_pct}% chance)` : "")).join(", ");
    out.push({ template_id: "crowd_control",
      text: `Has ${list}; expected effect on ${pct(c.cc_share)}% of the threat (chance times the share it targets and that is not immune).`,
      numbers: { share: c.cc_share } });
  }
  out.push({ template_id: "economy",
    text: `Stored cost ${unit.cost_eoc1_raw}, recharge ${fmt1(unit.recharge_frames / fps)} s.`,
    numbers: { cost: unit.cost_eoc1_raw, recharge_frames: unit.recharge_frames } });
  const cycle = unit.attack_cycle_lower_bound_frames;
  if (cycle !== null) {
    out.push({ template_id: "cycle",
      text: `At least ${fmt1(cycle / fps)} s between attacks (a modeled lower bound).`,
      numbers: { frames: cycle } });
  }
  return out;
}

function weakPoints(picks, stage, enemies, shares, groups, weights, size, over = 0) {
  const out = [];
  for (const g of groups) {
    if (!g.modeled) {
      out.push(`${g.trait} enemies (${pct(g.share)}% of the threat): killer and slayer abilities are not modeled.`);
    } else if (g.share * 100 >= weights.weak_share_pct && !picks.some((c) => c.covers.includes(g.trait))) {
      out.push(`No cat here has a damage or defense bonus against ${g.trait} enemies (${pct(g.share)}% of the threat).`);
    }
  }
  if (picks.length) {
    const longest = picks.map((c) => c.unit.range).reduce((a, b) => (b > a ? b : a));
    let share = 0.0;
    let count = 0;
    stage.spawns.forEach((s, i) => {
      if (enemies.get(s.enemy_id).range >= longest) {
        share = share + shares[i];
        count = count + 1;
      }
    });
    if (count) {
      out.push(`${count} enemy type(s) (${pct(share)}% of the threat) reach at least range ${longest}, the longest in this lineup.`);
    }
  }
  if (over) {
    out.push(`${over} of ${picks.length} slots hold cats over the role limit: every cat left had a main role that already held ${fmtInt(weights.max_same_role)} slots (the diversity rule, max_same_role in docs/WEIGHTS.md), so the best cats left were added regardless of role.`);
  }
  // Over-limit filling (D-71) means a lineup is short only when the eligible cats ran out.
  if (picks.length < size) out.push(`Only ${picks.length} of ${size} slots could be filled from your cats.`);
  return out;
}

function notModeled(stage, enemies, C) {
  const out = C.global_not_modeled.slice();
  if (stage.link === null) {
    out.push("This stage family's lineup restrictions and crowns (not linked in bc-dataset).");
  }
  const r = stage.restrictions;
  if (r && r.deploy_limit !== null) out.push(`The limit of ${r.deploy_limit} cats on the field at once.`);
  const immunities = CC_ABILITIES.map((x) => `${x}_immune`);
  for (const s of stage.spawns) {
    const e = enemies.get(s.enemy_id);
    const extra = e.abilities.filter((a) => !immunities.includes(a));
    if (extra.length) out.push(`Enemy ${e.enemy_name || e.enemy_id}: ${extra.join(", ")}.`);
  }
  const late = stage.late_spawns || [];
  if (late.length) {
    const who = late.map((x) => String(enemies.get(x.enemy_id).enemy_name || x.enemy_id)).join(", ");
    out.push(`Left out as late filler: the spawns of ${who} that first appear only after 15 minutes or more; they are not in the threat (docs/DECISIONS.md D-59).`);
  }
  return out;
}

function sensitivity(best, cands, groups, weights, values) {
  const base = lineupValue(best, groups, weights);
  const keys = new Set(best.map((c) => `${c.unit.unit_id}/${c.unit.form}`));
  const unitsIn = best.map((c) => c.unit.unit_id);
  const options = [];
  best.forEach((out, i) => {
    for (const c of cands) {
      if (keys.has(`${c.unit.unit_id}/${c.unit.form}`) || unitsIn.includes(c.unit.unit_id)) continue;
      const changed = best.slice(0, i).concat([c], best.slice(i + 1));
      options.push({ value: lineupValue(changed, groups, weights), i, out, c });
    }
  });
  options.sort((a, b) => {
    if (a.value !== b.value) return a.value > b.value ? -1 : 1;
    return a.i - b.i || a.c.unit.unit_id - b.c.unit.unit_id || a.c.unit.form - b.c.unit.form;
  });
  return options.slice(0, 3).map(({ value, out, c }) => {
    let higher = 0;
    for (const v of values) if (v > value) higher = higher + 1;
    return {
      swap_out: { unit_id: out.unit.unit_id, form: out.unit.form },
      swap_in: { unit_id: c.unit.unit_id, form: c.unit.form },
      new_rank: higher < 3 ? higher + 1 : null,
      score: value,
      note: `Score ${fmt2(base)} becomes ${fmt2(value)}${value <= base ? "." : ", higher than this lineup."}`,
    };
  });
}

// data: {stage, enemies: Map, units: Map("u/f" -> unit), unitList: [], C: messages.json}
export function rank(data, owned, settings, weights, header) {
  const { stage, enemies, units, unitList, C } = data;
  const codes = stage.warnings.slice();
  const shares = threatShares(stage, enemies, weights);
  let ranked = stage.rankable;
  if (ranked && unmodeledShare(stage, enemies, shares, C) * 100 >= C.unmodeled_block_pct) {
    codes.push("unmodeled_trait_majority");
    ranked = false;
  }
  const { cands, groups, notScored, excluded, missing } = candidates(
    stage, enemies, shares, units, unitList, owned, settings, weights, codes, C);
  const firstRow = Boolean(stage.restrictions && stage.restrictions.first_row_only);
  const size = firstRow ? C.lineup_slots_per_row : C.lineup_rows * C.lineup_slots_per_row;
  const lineups = [];
  if (ranked) {
    const firstMeta = [];
    const first = greedy(cands, groups, weights, size, new Set(), firstMeta);
    const found = first.length ? [first] : [];
    const metas = first.length ? [firstMeta] : [];
    const keyOf = (picks) => picks.map((c) => `${c.unit.unit_id}/${c.unit.form}`).sort().join(",");
    for (const p of first) {
      if (found.length >= 3) break;
      const altMeta = [];
      const alt = greedy(cands, groups, weights, size, new Set([p.unit.unit_id]), altMeta);
      if (alt.length && found.every((f) => keyOf(f) !== keyOf(alt))) {
        found.push(alt);
        metas.push(altMeta);
      }
    }
    const values = found.map((f) => lineupValue(f, groups, weights));
    const order = found.map((_, i) => i).sort((a, b) => {
      if (values[a] !== values[b]) return values[a] > values[b] ? -1 : 1;
      return a - b;
    }).slice(0, 3);
    order.forEach((i, n) => {
      const picks = found[i];
      const next = n + 1 < order.length ? values[order[n + 1]] : null;
      lineups.push({
        rank: n + 1, score: values[i],
        close_call: closeCall(values[i], next, weights),
        slots: picks.map((c, k) => {
          const [gain, runner, runnerGain, over] = metas[i][k];
          return {
            row: 1 + Math.floor(k / C.lineup_slots_per_row), position: 1 + (k % C.lineup_slots_per_row),
            unit_id: c.unit.unit_id, form: c.unit.form, unit_name: c.unit.unit_name,
            level_tier: c.tier_name, roles: c.roles,
            close_call: closeCall(gain, runnerGain, weights),
            over_role_limit: over,
            runner_up: runner === null ? null
              : { unit_id: runner.unit.unit_id, form: runner.unit.form, unit_name: runner.unit.unit_name },
            reasons: reasons(c, groups, C.frames_per_second),
          };
        }),
        coverage: groups.map((g) => ({
          trait: g.trait, share_pct: g.share * 100,
          covered_by: picks.filter((c) => c.covers.includes(g.trait))
            .map((c) => ({ unit_id: c.unit.unit_id, form: c.unit.form })),
          modeled: g.modeled,
        })),
        weak_points: weakPoints(picks, stage, enemies, shares, groups, weights, size,
          metas[i].filter((m) => m[3]).length),
        sensitivity: [],
      });
    });
    if (lineups.length) lineups[0].sensitivity = sensitivity(found[order[0]], cands, groups, weights, values);
  }
  const warnings = [...new Set(codes)].map((code) => ({
    code, message: C.warning_messages[code], blocks_ranking: C.blocking_warnings.includes(code),
  }));
  return {
    ...header,
    schema_version: C.schema_version, disclaimer: C.disclaimer, release_label: C.release_label,
    basis: "modeled", status: "heuristic", stage_id: stage.stage_id, stage_name: stage.stage_name,
    generated_by: { tool: "bc-counters", version: C.tool_version },
    settings: { wallet_level: settings.wallet_level, default_level_tier: settings.default_level_tier },
    owned: { mode: settings.owned_mode, forms_given: owned.length, forms_missing_from_data: missing, forms_excluded: excluded },
    restrictions: stage.restrictions,
    ranked, warnings, lineups, not_scored: notScored, not_modeled: notModeled(stage, enemies, C),
    data_credit: C.data_credit,
  };
}

// Index loaded files into the shape rank() takes.
export function prepare(stage, enemiesDoc, unitsDoc, messages) {
  const enemies = new Map(enemiesDoc.enemies.map((e) => [e.enemy_id, e]));
  const units = new Map(unitsDoc.units.map((u) => [`${u.unit_id}/${u.form}`, u]));
  return { stage, enemies, units, unitList: unitsDoc.units, C: messages };
}
