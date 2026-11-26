// bc-counters site: loads precomputed data from this site's own data/ folder and
// ranks with model.js. Everything the user enters stays in this browser; the
// share link puts the settings in the URL hash, which browsers do not send to
// the server.
import { closeCallText, overRoleLimitText, ownedModeText, prepare, rank } from "./model.js";

const $ = (id) => document.getElementById(id);
const state = { region: "en", stageId: null, cache: {}, weightsDoc: null, messages: null };

async function getJson(path) {
  if (!state.cache[path]) {
    state.cache[path] = fetch(`data/${path}`).then((r) => {
      if (!r.ok) throw new Error(`could not load data/${path} (HTTP ${r.status})`);
      return r.json();
    });
  }
  return state.cache[path];
}

function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === "text") node.textContent = v;
    else node.setAttribute(k, v);
  }
  for (const c of children) if (c !== null && c !== undefined) node.append(c);
  return node;
}

// Settings and the share link ------------------------------------------------------------

function currentWeights() {
  const out = {};
  for (const w of state.weightsDoc.weights) {
    const input = $(`w-${w.id}`);
    out[w.id] = Number(input.value);
  }
  return out;
}

function readHash() {
  const params = new URLSearchParams(location.hash.slice(1));
  return Object.fromEntries(params.entries());
}

function writeHash() {
  const params = new URLSearchParams();
  params.set("r", state.region);
  if (state.stageId) params.set("s", state.stageId);
  params.set("m", document.querySelector("input[name=mode]:checked").value);
  params.set("t", $("tier").value);
  params.set("wl", $("wallet").value);
  const q = $("quick").value.trim().split(/\s+/).filter(Boolean).join(",");
  if (q) params.set("q", q);
  for (const w of state.weightsDoc.weights) {
    const v = Number($(`w-${w.id}`).value);
    if (v !== w.value) params.set(`w.${w.id}`, String(v));
  }
  history.replaceState(null, "", `#${params.toString()}`);
}

// Owned cats -------------------------------------------------------------------------------

function parseQuick(text) {
  const owned = [];
  const problems = [];
  for (const raw of text.split(/[\s,]+/).filter(Boolean)) {
    const m = raw.match(/^(\d+)\/(\d)(?:=(\d+))?$/);
    if (!m) {
      problems.push(raw);
      continue;
    }
    const o = { unit_id: Number(m[1]), form: Number(m[2]) };
    if (m[3]) {
      o.level = Number(m[3]);
      o.plus_level = 0;
    }
    owned.push(o);
  }
  const seen = new Set();
  const unique = owned.filter((o) => {
    const k = `${o.unit_id}/${o.form}`;
    if (seen.has(k)) return false;
    seen.add(k);
    return true;
  });
  unique.sort((a, b) => a.unit_id - b.unit_id || a.form - b.form);
  return { owned: unique, problems };
}

async function importOwned(file) {
  const text = await file.text();
  let doc;
  try {
    doc = JSON.parse(text);
  } catch {
    $("ownedstatus").textContent = `${file.name} is not JSON. Export owned.json again from bc-checklist.`;
    return;
  }
  if (!doc || !Array.isArray(doc.units) || !/^1\.\d+\.\d+$/.test(String(doc.schema_version))) {
    $("ownedstatus").textContent = `${file.name} is not a bc-checklist owned.json (schema 1.x). Nothing was imported.`;
    return;
  }
  if (doc.region !== state.region) {
    $("ownedstatus").textContent = `${file.name} is for region ${doc.region}; switch the region first. Nothing was imported.`;
    return;
  }
  const lines = doc.units.map((u) => {
    const level = u.level ? (u.level + (u.plus_level || 0)) : null;
    return `${u.unit_id}/${u.form}${level ? `=${level}` : ""}`;
  });
  $("quick").value = lines.join("\n");
  document.querySelector("input[name=mode][value=list]").checked = true;
  $("ownedstatus").textContent = `Imported ${lines.length} owned form(s) from ${file.name} (game version ${doc.game_version}). The file stays on this device.`;
}

// Stage search ----------------------------------------------------------------------------

async function loadRegion(region) {
  state.region = region;
  const index = await getJson(`${region}/stage_index.json`);
  const prov = index.inputs.bc_dataset;
  $("dataversion").textContent = `Data: ${index.region} ${index.game_version}, bc-dataset ${String(prov.dataset_commit || "").slice(0, 7)}${prov.partial ? " (partial sample)" : ""}`;
  state.labels = Object.fromEntries(index.families.map((f) => [f.stage_family, f.label_en || f.stage_family]));
  state.index = index;
  renderSearch();
}

function renderSearch() {
  const q = $("search").value.trim().toLowerCase();
  const list = $("stagelist");
  list.replaceChildren();
  if (!q || !state.index) return;
  const hits = state.index.stages.filter((s) => s.stage_id.toLowerCase().includes(q)
    || (s.stage_name || "").toLowerCase().includes(q)
    || (state.labels[s.stage_family] || "").toLowerCase().includes(q)).slice(0, 50);
  for (const s of hits) {
    const label = `${s.stage_name || "(no name)"} [${s.stage_id}], ${state.labels[s.stage_family]}${s.rankable ? "" : ", warning only"}`;
    const button = el("button", { type: "button", text: label });
    button.addEventListener("click", () => pickStage(s.stage_id));
    list.append(el("li", {}, button));
  }
}

function pickStage(stageId) {
  state.stageId = stageId;
  const s = state.index && state.index.stages.find((x) => x.stage_id === stageId);
  $("stagepicked").textContent = s ? `Picked: ${s.stage_name || "(no name)"} [${stageId}]` : `Picked: ${stageId}`;
  writeHash();
}

// Results ----------------------------------------------------------------------------------

function listOf(items) {
  return el("ul", {}, ...items.map((t) => el("li", { text: t })));
}

function renderResult(r) {
  const box = $("results");
  box.replaceChildren();
  box.append(el("p", { class: "warn" }, el("strong", { text: r.disclaimer }),
    ` Status: ${r.status}. Basis: ${r.basis}. Release: ${r.release_label}.`));
  box.append(el("h3", { text: `${r.stage_name || "(no name)"} [${r.stage_id}], ${r.region} ${r.game_version}` }));
  box.append(el("p", { text: ownedModeText(r, state.messages) }));
  if (r.warnings.length) box.append(listOf(r.warnings.map((w) => `Warning: ${w.message}`)));
  if (!r.ranked) box.append(el("p", { text: "No ranking for this stage; see the warning above." }));
  if (r.ranked && !r.lineups.length) box.append(el("p", { text: "None of your cats can be used here." }));
  for (const lineup of r.lineups) {
    const card = el("article", { class: "lineup" });
    card.append(el("h4", { text: `Lineup ${lineup.rank} (score ${lineup.score.toFixed(3)})${lineup.close_call ? ": close call, the next lineup scores almost the same" : ""}` }));
    const ol = el("ol");
    for (const s of lineup.slots) {
      const d = el("details");
      d.append(el("summary", { text: `Row ${s.row}, slot ${s.position}: ${s.unit_name || "(no name)"} (unit ${s.unit_id}, form ${s.form})${s.roles.length ? `: ${s.roles.join(", ")}` : ""}${s.close_call ? " (close call)" : ""}${s.over_role_limit ? " (over the role limit)" : ""}` }));
      const reasonTexts = s.reasons.map((x) => x.text);
      const overText = overRoleLimitText(s, r.weights, state.messages);
      if (overText) reasonTexts.unshift(overText);
      const closeText = closeCallText(s);
      if (closeText) reasonTexts.unshift(closeText);
      d.append(listOf(reasonTexts));
      ol.append(el("li", {}, d));
    }
    card.append(ol);
    const table = el("table");
    table.append(el("caption", { text: "Coverage of the stage's enemy traits" }));
    table.append(el("tr", {}, el("th", { scope: "col", text: "Trait" }),
      el("th", { scope: "col", text: "Share of threat" }), el("th", { scope: "col", text: "Covered by" })));
    for (const c of lineup.coverage) {
      table.append(el("tr", {}, el("td", { text: c.trait }), el("td", { text: `${Math.floor(c.share_pct + 0.5)}%` }),
        el("td", { text: c.covered_by.map((u) => `${u.unit_id}/${u.form}`).join(", ") || (c.modeled ? "none" : "not modeled") })));
    }
    card.append(table);
    if (lineup.weak_points.length) card.append(el("h5", { text: "Weak points" }), listOf(lineup.weak_points));
    if (lineup.sensitivity.length) {
      card.append(el("h5", { text: "Closest single swaps" }), listOf(lineup.sensitivity.map((x) =>
        `${x.swap_out.unit_id}/${x.swap_out.form} for ${x.swap_in.unit_id}/${x.swap_in.form}: ${x.note}`)));
    }
    box.append(card);
  }
  if (r.not_scored.length) {
    const d = el("details");
    d.append(el("summary", { text: `Not scored: ${r.not_scored.length} of your forms (bc-calc gives no number)` }));
    d.append(listOf(r.not_scored.map((n) => `${n.unit_name || "(no name)"} (${n.unit_id}/${n.form}): ${n.abilities.join(", ") || "no number at any level tier"}`)));
    box.append(d);
  }
  if (r.owned.forms_excluded.length) {
    box.append(el("p", { text: `Left out: ${r.owned.forms_excluded.map((x) => `${x.unit_id}/${x.form} (${x.reason})`).join(", ")}` }));
  }
  if (r.owned.forms_missing_from_data.length) {
    box.append(el("p", { text: `Not in this data version: ${r.owned.forms_missing_from_data.map((x) => `${x.unit_id}/${x.form}`).join(", ")}` }));
  }
  box.append(el("h4", { text: "Not modeled" }), listOf(r.not_modeled));
}

async function go() {
  const out = $("results");
  if (!state.stageId) {
    out.replaceChildren(el("p", { text: "Pick a stage first." }));
    return;
  }
  out.replaceChildren(el("p", { text: "Working..." }));
  try {
    const region = state.region;
    const family = state.stageId.split("-")[0];
    const [famDoc, enemies, units, index] = await Promise.all([
      getJson(`${region}/stages/${family}.json`), getJson(`${region}/enemies.json`),
      getJson(`${region}/units.json`), getJson(`${region}/stage_index.json`)]);
    const stage = famDoc.profiles.find((p) => p.stage_id === state.stageId);
    if (!stage) throw new Error(`stage ${state.stageId} is not in the ${region} data`);
    const mode = document.querySelector("input[name=mode]:checked").value;
    let owned;
    if (mode === "all" || mode === "typical") {
      // typical: rarity codes in messages.json typical_rarity_codes (D-63), same as the CLI
      const typical = state.messages.typical_rarity_codes;
      owned = units.units.filter((u) => u.deployable && u.unit_name !== null
        && (mode === "all" || typical.includes(u.rarity_code))).map((u) => ({ unit_id: u.unit_id, form: u.form }));
    } else {
      const parsed = parseQuick($("quick").value);
      if (parsed.problems.length) {
        $("ownedstatus").textContent = `Ignored lines that are not unit_id/form: ${parsed.problems.join(", ")}`;
      }
      owned = parsed.owned;
    }
    const weights = currentWeights();
    const ownedMode = { all: "own_everything", typical: "typical_collection", list: "owned_list" }[mode];
    const settings = { wallet_level: Number($("wallet").value), default_level_tier: $("tier").value,
      owned_mode: ownedMode };
    const header = { region: index.region, game_version: index.game_version, inputs: index.inputs, weights };
    const result = rank(prepare(stage, enemies, units, state.messages), owned, settings, weights, header);
    renderResult(result);
    writeHash();
  } catch (err) {
    out.replaceChildren(el("p", { class: "warn", text: `Something went wrong: ${err.message}. Reload the page; if it keeps happening, report it on GitHub.` }));
  }
}

// Start --------------------------------------------------------------------------------------

async function start() {
  const [provenance, weightsDoc, messages] = await Promise.all([
    getJson("PROVENANCE.json"), getJson("weights.json"), getJson("messages.json")]);
  state.weightsDoc = weightsDoc;
  state.messages = messages;
  const regions = Object.keys(provenance.regions).sort();
  $("region").replaceChildren(...regions.map((r) => el("option", { value: r, text: r })));
  const tiers = ["lv1", "lv10", "lv20", "lv30", "lv40", "lv50"];
  $("tier").replaceChildren(...tiers.map((t) => el("option", { value: t, text: `level ${t.slice(2)}` })));
  $("tier").value = "lv30";
  const wbox = $("weights");
  for (const w of weightsDoc.weights) {
    const id = `w-${w.id}`;
    const out = el("output", { id: `${id}-out`, text: String(w.value) });
    const input = el("input", { id, type: "range", min: String(w.min), max: String(w.max), step: String(w.step), value: String(w.value) });
    input.addEventListener("input", () => { out.textContent = input.value; });
    wbox.append(el("div", { class: "weight" }, el("label", { for: id, text: `${w.id.replaceAll("_", " ")}: ` }, out), input,
      el("small", { text: `${w.description} ${w.effect}` })));
  }
  const h = readHash();
  const region = regions.includes(h.r) ? h.r : regions[0];
  $("region").value = region;
  if (h.t && tiers.includes(h.t)) $("tier").value = h.t;
  if (h.wl) $("wallet").value = h.wl;
  $("walletout").textContent = $("wallet").value;
  if (h.m === "all" || h.m === "typical") document.querySelector(`input[name=mode][value=${h.m}]`).checked = true;
  if (h.q) $("quick").value = h.q.split(",").join("\n");
  for (const w of weightsDoc.weights) {
    if (h[`w.${w.id}`] !== undefined) {
      $(`w-${w.id}`).value = h[`w.${w.id}`];
      $(`w-${w.id}-out`).textContent = $(`w-${w.id}`).value;
    }
  }
  await loadRegion(region);
  if (h.s) pickStage(h.s);
  $("region").addEventListener("change", (e) => { state.stageId = null; loadRegion(e.target.value); });
  $("search").addEventListener("input", renderSearch);
  $("wallet").addEventListener("input", () => { $("walletout").textContent = $("wallet").value; });
  $("ownedfile").addEventListener("change", (e) => { if (e.target.files[0]) importOwned(e.target.files[0]); });
  $("resetweights").addEventListener("click", () => {
    for (const w of weightsDoc.weights) {
      $(`w-${w.id}`).value = String(w.value);
      $(`w-${w.id}-out`).textContent = String(w.value);
    }
  });
  $("go").addEventListener("click", go);
  $("share").addEventListener("click", async () => {
    writeHash();
    try {
      await navigator.clipboard.writeText(location.href);
      $("sharestatus").textContent = "Link copied. It holds your settings and quick list, nothing else.";
    } catch {
      $("sharestatus").textContent = "Copy the address bar: it now holds your settings.";
    }
  });
  // A pasted share link changes only the hash; start over with its settings. The page's
  // own updates use replaceState, which does not fire this event.
  window.addEventListener("hashchange", () => location.reload());
  if (h.s) go();
}

start().catch((err) => {
  $("results").replaceChildren(el("p", { class: "warn", text: `The data could not be loaded: ${err.message}.` }));
});
