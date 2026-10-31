# SPEC: bc-counters

Repo name: `bc-counters`. Alternates if there is a name collision: `bc-lineups`, `bc-stagehelp`.
Repo description (apply later): "Stuck on a Battle Cats stage? Pick the stage and your cats, get ranked lineup suggestions with the reasons. Open, offline, heuristic."
Extra topics: `lineup`, `stage-guide`, `team-builder`, `optimizer`, `heuristic`.

Read the sections "Stage 1 stop conditions" and "Inputs from sibling repos" at the end of this file before starting Stage 1. This file is saved as docs/SPEC.md in the repo.

## 1. What this is and who it is for

A tool that takes a stage and the cats a player owns, and returns up to three ranked candidate lineups, each with a per-slot explanation in plain language, a coverage table against the stage's threats, a list of weak points, and a list of what the model ignores. It is a transparent scoring tool, NOT a battle simulator, and every screen says so. Audiences: mid-game and endgame players stuck on stages, content creators, and anyone learning why certain cats work on certain stages.

## 2. Why it is worth building, and the honest caveats

- Existing resources: My Gamatoto lists enemies by stage; Battle Cats Ultimate can simulate battles but is heavy; wiki strategy pages are prose. A recommendation layer with visible reasoning was not found.
- Demand ("what beats this stage") is inferred from how tower-defense communities behave. No specific request thread was retrieved. State that in docs/ACCURACY.md.
- There is no ground truth for "best lineup" without simulation. Ship the first release labeled `beta`, with the model's limits stated prominently, and with a benchmark harness that a human fills (section 8).

## 3. Upstream facts to verify in Stage 1

- Inputs come from sibling tools. Check for released bc-dataset tables (stages, stage_spawns, enemies, units, unit_form_abilities) and the bc-calc library. If they do not exist yet as real outputs, Stage 1 ends NO-GO (see Stage 1 stop conditions). Do not build against synthetic stand-ins.
- Source from data or documentation, never memory: lineup size, stage restriction types (cost, rarity, specific units, no continues, and others), how enemies spawn (timers, base-HP triggers, boss flags), how magnification applies, which abilities enemies are immune to, and the wallet and cost model.
- Read the Miraheze wiki stage and strategy pages for a handful of stages to understand what players consider relevant. Record URLs. Do not copy strategy text.

## 4. Architecture (one source of truth for the math, a light browser)

- Offline, in Python, run by Actions: compute `threat_profiles.json` (per stage) and `unit_profiles.json` (per unit form and level tier) using bc-calc. Vendor the inputs with PROVENANCE.json.
- In the browser, plain JavaScript does only the ranking arithmetic and UI from those precomputed tables. No formulas are re-implemented in JavaScript.
- Parity test: for at least 100 generated stage and owned-set cases, the JavaScript ranking equals the Python reference ranking exactly. CI fails on any difference.
- A CLI mirrors the web tool: `bc-counters stage <id> --owned owned.json`.

## 5. The model (every constant in `config/weights.yml`, shown as sliders in the UI)

Define precisely, document in docs/HOW_IT_WORKS.md with a worked example computed from real data:
- Threat profile per stage: enemy groups by trait, effective HP per group (with magnification), share of the spawn timeline, bosses, maximum and minimum enemy range, speeds, relevant abilities and immunities, base HP and triggers, and lineup restrictions if verified.
- Unit score per form: effective damage against the stage's threat mix (from bc-calc, with statuses carried over), survivability proxy (HP relative to cost, knockbacks), range class compared with enemy ranges, cost and cooldown economics at a wallet level the user sets, and crowd-control utility where enemies are not immune. Roles (for example frontline, damage, anti-trait, crowd control) are assigned by numeric rules you document and source, not by hand-written opinions.
- Lineup selection: pick up to the sourced lineup size subject to restrictions, maximizing a documented coverage objective with a diversity constraint. Use a deterministic algorithm (greedy by marginal gain with stable tie-breaks, or a small beam search) and document it. Same input gives same output.
- Output per lineup: per-slot reasons built from templates with real numbers; coverage table; weak points; "not modeled" list; `basis: modeled`; `status: heuristic`. Also show sensitivity: which single swaps would change the ranking.
- Anything the model cannot represent (special stage mechanics you cannot source, boss behaviors, level-up timing, player skill) goes in the "not modeled" list shown with every result. If a stage has features you cannot parse, show a warning on that stage instead of a confident ranking.

## 6. UI (static, from `site/`)

Stage search by name, ID and chapter; region and data version selector; owned-cats input by importing a bc-checklist `owned.json`, by a quick list, or an "assume I own everything" mode; level defaults with per-unit overrides; wallet level; results with expandable reasons; a shareable URL hash with no server. All inputs stay in the browser. Same mobile, accessibility and plain-language standards as CLAUDE.md section 5. Every results screen carries: "Suggestions, not guarantees. This does not simulate the battle."

## 7. Docs to write

README (the order in CLAUDE.md section 5; first example is a real stage and a real result from `make claims`), docs/HOW_IT_WORKS.md, docs/LIMITATIONS.md (what is not modeled, in plain words), docs/WEIGHTS.md (every constant, what it does, how changing it affects results), docs/GLOSSARY.md (terms defined by linking to the wiki), docs/BENCHMARKS.md, docs/MAINTAINING.md.

## 8. Accuracy plan specific to this tool

Adversarial audit items below are run in Stage 3 by a fresh session. Stage 2 runs only the 5-record self-check from CLAUDE.md section 9.

- Tests with `SYNTHETIC_` stages built so the right answer is known by construction: for example a stage of enemies sharing one trait must rank cats that counter that trait above equally strong cats that do not; a stage of long-range enemies penalizes short-range cats; an immunity removes a cat's crowd-control credit.
- Property tests: adding an owned unit never lowers the best achievable score; results are deterministic; restrictions are never violated.
- Benchmark harness: `benchmarks/known_stages.yml`, human-curated, listing stages with wiki-recommended units (each with a URL). The tool reports top-K overlap per stage and overall. Ship the harness and an empty template; filling at least 20 stages is a human task in docs/HUMAN_VERIFICATION.md. ACCURACY.md must state plainly whether the benchmark has been run and its result.
- Optional later cross-check against Battle Cats Ultimate headless simulation for sample lineups: write docs/CROSSCHECK_BCU.md describing how a human would do it; do not implement in v1.
- Adversarial audit: take five stages and read the suggestions as a skeptical player would; find a case where the model's top lineup is clearly wrong and trace why; perturb each weight by 20 percent and list which stage results flip; list every stage feature you could not parse.

## 9. Edge cases that need tests

Stages with lineup restrictions; stages with several spawn waves or base-HP triggers; owned sets smaller than the lineup size; units with no abilities; enemies immune to everything the owned set offers; ties; ownership of only one form of a unit; a stage whose data is missing a field (warn, never invent); level overrides above the cap (error); regional differences in data.

## 10. Repo layout

`src/bc_counters/` (profiles, model, select, cli), `config/weights.yml`, `site/` (index.html, app modules, `data/` with PROVENANCE.json), `benchmarks/`, `fixtures/`, `schemas/` (including `threat_profile`, `unit_profile`, `owned` consumed from bc-checklist), `tests/` (Python plus Node test runner for JS parity), `docs/`, `.github/workflows/{ci.yml, refresh.yml, pages.yml, keepalive.yml}`.

## 11. Acceptance criteria

1. `make verify` passes from a fresh clone using fixtures only.
2. Python and JavaScript rankings match on the parity suite.
3. Every constant is in `weights.yml`, documented, and adjustable in the UI.
4. Every result screen shows the `heuristic` label, the "not modeled" list and the no-simulation disclaimer.
5. Synthetic known-answer tests and property tests pass.
6. Unparseable stage features produce warnings, never confident output.
7. The benchmark harness exists, and ACCURACY.md states honestly that it is unfilled or reports its result.
8. Every README number comes from `make claims`.
9. Released as `v0.x` with the beta label until a human has filled and reviewed the benchmark.

## Stage 1 stop conditions

NO-GO if any of these holds after you have actually tried:
- Real bc-dataset tables (stages, stage_spawns, enemies, units, unit_form_abilities) or the released bc-calc library are not available in docs/inputs/. Do not build against synthetic stand-ins. Recommend waiting.
- Lineup size and stage restriction rules cannot be sourced.

GO WITH CHANGES if:
- Stage spawn data is partial: support only the stages that parse cleanly and show a warning on the others.

Also report which stage features (restrictions, triggers, special mechanics) the data can represent, and which it cannot.

## Inputs from sibling repos

Copy from the finished bc-dataset into `docs/inputs/bc-dataset/`: docs/ID_SCHEME.md, registry/columns.yml, real tables or release links with hashes for stages, stage_spawns, enemies, units, unit_form_abilities. Copy from the finished bc-calc into `docs/inputs/bc-calc/`: docs/FORMULAS.md, docs/LIMITATIONS.md and the tagged release reference. Optionally copy bc-checklist's schemas/owned.schema.json into `docs/inputs/bc-checklist/`. The model may only use mechanics bc-calc supports; anything else goes in the "not modeled" list.
