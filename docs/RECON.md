# Recon

Stage 1 recon for bc-counters, run by a Claude Code subagent in a cloud sandbox behind an egress proxy on 2026-11-01 (UTC). A usage-limit stop happened before any commit; the stage was restarted from the beginning. Scratch clones and extracted tables live in `/home/claude/scratch/recon-bc-counters/`, outside the repo. Nothing from them is committed. No product code was written.

Evidence labels used below (CLAUDE.md A1):
- **S1**: a file in an upstream repo at a pinned commit, read verbatim with git.
- **S2**: source code of an independent implementation, read for understanding only. Nothing copied.
- **Input**: a sibling suite repo's output, as copied into `docs/inputs/` with a PROVENANCE.json, or a dev-only release zip it points to.
- **Lead**: read through WebFetch or WebSearch (a summarizing tool), or a third-party consumer of the data. Never evidence by itself; no exact value is taken from a lead.

## 1. What is in docs/inputs/ versus what the spec expects

Every file hash in the three PROVENANCE.json files was recomputed on 2026-11-01 and matched (bc-dataset 93 files, bc-calc 11 files, bc-checklist 2 files). The four dev-only bc-dataset zips exist at the paths PROVENANCE.json gives, and each zip's SHA-256 matches. Inside each zip, every table's row count and SHA-256 match its `_versions.csv` row.

| Spec expects ("Inputs from sibling repos") | Found | Gap |
|---|---|---|
| bc-dataset `docs/ID_SCHEME.md` | `docs/inputs/bc-dataset/ID_SCHEME.md` (bc-dataset 04eb5bc) | none |
| bc-dataset `registry/columns.yml` | `docs/inputs/bc-dataset/columns.yml` | none |
| real tables or release links with hashes for stages, stage_spawns, enemies, units, unit_form_abilities | 20-row samples per region in `samples/`; full tables in four dev-only zips (`en-14.7.0`, `jp-15.0.0`, `kr-14.7.0`, `tw-14.7.0`) listed with path and SHA-256 in PROVENANCE.json | The zips are not published release assets: `LATEST.json` has `asset_url: null` and `published: false` for every region. They are real output of bc-dataset's own pipeline from BCData's GitHub copy at ce139aac. |
| bc-calc `docs/FORMULAS.md`, `docs/LIMITATIONS.md` | present | none |
| bc-calc "tagged release reference" | PROVENANCE.json: `tag: null`, `planned_tag: v0.1.0`, `source_commit` 53f5284 (refreshed 2026-11-01 from db4f8ad; only ACCURACY.md, DATASET.md and DATA_DICTIONARY.md changed) | No tag exists. The reference is a commit of the local repo. See section 2. |
| bc-checklist `schemas/owned.schema.json` (optional) | present, plus `docs/DATA_MODEL.md` | none |
| `docs/inputs/RECON_SEEDS.md` | present | Treated as hypotheses (section 7). |
| (extra) `docs/inputs/GITHUB_SEARCH_2026-10-22.md` | present | The orchestrator's capture, 10 days old at the time of this recon. Rechecked live in section 8. |

### 1a. What the real bc-dataset tables hold (scratch scan of the dev-only zips, 2026-11-01)

| Measure | en 14.7.0 | jp 15.0.0 | kr 14.7.0 | tw 14.7.0 |
|---|---|---|---|---|
| stages | 5,025 | 5,102 | 5,025 | 5,025 |
| stage families | 18 | 18 | 18 | 18 |
| stages with a name row | 4,552 | 4,962 | 4,530 | 4,576 |
| stage_spawns lines | 49,043 | 49,821 | 49,043 | 49,043 |
| stages with no spawn line | 0 | 0 | 0 | 0 |
| spawn lines whose enemy is missing from `enemies` | 0 | 0 | 0 | 0 |
| spawn lines whose enemy has no name row | 2,582 | 1,989 | 2,583 | 2,614 |
| stages with at least one base-HP trigger below 100 | 3,102 | 3,128 | 3,102 | 3,102 |
| stages with a boss line (boss_code 1 or 2) | 4,346 | 4,396 | 4,346 | 4,346 |
| timed stages (time_limit_min above 0) | 40 | 42 | 40 | 40 |
| stages with an enemy standing in for the base | 294 | 296 | 294 | 294 |
| spawn lines with a cat-deaths trigger | 38 | 38 | 38 | 38 |
| spawn lines with first_spawn_after_trigger | 1,538 | 1,639 | 1,538 | 1,538 |
| enemies | 750 | 760 | 750 | 750 |
| alien enemies (trait_alien) | 52 | 52 | 52 | 52 |
| stages with at least one alien spawn | 913 | 928 | 913 | 913 |
| unit forms | 2,062 | 2,080 | (not scanned) | (not scanned) |

Main chapter stages are not in the tables (bc-dataset ID_SCHEME.md, "Not published"). Family codes are not named by bc-dataset: which in-game menu a family belongs to is not stated by a counted source.

## 2. bc-calc: what the pinned library supports

Read at 53f5284 in a scratch clone of `/home/claude/bc-suite/bc-calc` (`git diff db4f8ad 53f5284 -- src/` changes only `dataset.py`'s reading of the per-column `independence_unproven` field). Not imported from that folder.

| Capability bc-counters needs | bc-calc at 53f5284 | Evidence |
|---|---|---|
| Cat health and attack at a level with treasures | yes, cross-checked\* | `src/bc_calc/stats.py`; docs/inputs/bc-calc/docs/FORMULAS.md |
| Damage per hit and burst against an enemy's traits (Strong, Massive, Insane, Resistant, Insanely Tough, critical, Metal) | yes, when every ability of the form is modeled or ignored | `src/bc_calc/damage.py` lines 47-64; `model.py` lines 31-46 (`MODELED_CAT_ABILITIES`, `IGNORED_FOR_DAMAGE`, `IGNORED_CAT_ONLY`) |
| Damage against a dataset enemy | **raises** unless the caller states the enemy has no unmodeled abilities (`--plain-enemy` / `abilities: []`) | `damage.py` `check_enemy_abilities` lines 67-88: "bc-dataset does not publish enemy abilities" |
| Damage against a hypothetical enemy given only its traits | yes | README "against a hypothetical enemy with traitless trait(s)" example; `model.Enemy` |
| Enemy health and attack under stage magnification | **raises** for every dataset enemy unless its star value is stated; raises for aliens, starred enemies and any crown other than 100% | `src/bc_calc/enemy.py` `check_supported` lines 32-52 |
| DPS and attack interval | **raises** unless the caller supplies the animation length or the interval; no input publishes it | `src/bc_calc/timing.py` lines 1-13 and `attack_interval`; LIMITATIONS.md |
| Waves, surges, explosions, slayers, killers, barrier breaker, savage blow, weaken, curse, strengthen and other abilities | **raises** for the whole calculation if the form has one | LIMITATIONS.md "Not modeled in v1"; `damage.py` lines 47-64 |
| Knockback, freeze, slow | ignored for damage, with a note | `model.py` line 35 |
| Combos, talents, orbs | not inputs | LIMITATIONS.md |
| Stages, spawns, restrictions | not read: bc-calc's loader reads units, unit_form_stats, unit_form_abilities, enemies, enemy_stats, names, unit_forms | docs/inputs/bc-calc/docs/DATASET.md |

How much of the real unit list bc-calc can score (scratch scan, en 14.7.0): of 2,062 forms, 1,273 have no ability bc-calc raises on (275 have no abilities at all; 72 of the 1,273 have critical, which also needs per-hit flags bc-dataset does not publish, bc-calc Q21). 789 forms (38%) carry at least one ability that makes bc-calc raise. The most common: zombie_killer 199, weaken 184, barrier_breaker 79, wave 63, strengthen 58, colossus_slayer 50, surge 50, savage_blow 46, dodge 45, shield_pierce 42, behemoth_slayer 39, curse 38, mini_wave 37, eva_killer 34. jp 15.0.0 is similar (1,298 of 2,080).

Does a local commit satisfy the stop condition "the released bc-calc library"? See docs/DECISIONS.md D-6: yes for Stage 2 development, with a pre-Stage-2 condition.

## 3. Network reachability (A10)

One request per host, User-Agent `bc-counters-recon/0.1 (+https://github.com/ASM-21/bc-counters)`. No 403 was retried. The proxy's status endpoint gave the reason for each failure: "gateway answered 403 to CONNECT".

| Host or URL | Result | Time (UTC) |
|---|---|---|
| https://battlecats.miraheze.org/wiki/Main_Page (shell) | **blocked**, CONNECT 403 | 2026-11-01 19:24 |
| https://battlecats.miraheze.org/wiki/Stage_Restrictions (WebFetch) | **not reachable**: the permission request was not answered in time; not retried | 2026-11-01 |
| https://battle-cats.fandom.com/ (shell) | **blocked**, CONNECT 403 | 2026-11-01 19:24 |
| https://git.battlecatsmodding.org/ | **blocked**, CONNECT 403 | 2026-11-01 19:24 |
| https://codeberg.org/ | **blocked**, CONNECT 403 | 2026-11-01 19:24 |
| https://gitlab.com/godfat/battle-cats-rolls | **blocked**, CONNECT 403 | 2026-11-01 19:24 |
| https://bc.godfat.org/ | **blocked**, CONNECT 403 | 2026-11-01 19:24 |
| https://battlecatsinfo.github.io/ | **blocked**, CONNECT 403 | 2026-11-01 19:24 |
| https://repos.ecosyste.ms/ | **blocked**, CONNECT 403 | 2026-11-01 19:24 |
| https://github.com/battlecatsultimate (web page) | HTTP 403 inside the tunnel | 2026-11-01 19:24 |
| https://raw.githubusercontent.com/fieryhenry/BCData/main/README.md | **ok**, HTTP 200 | 2026-11-01 19:24 |
| github.com git smart HTTP (ls-remote, clone) | **ok** for public repos; private or missing repos ask for credentials | 2026-11-01 19:24-19:40 |
| api.github.com `search/repositories` through `gh api` | **ok** (this differs from orchestrator note 2 and from bc-dataset's recon of 2026-10-21, where it answered 403) | 2026-11-01 19:25-19:27 |
| WebSearch | ok; returned only Fandom pages and unrelated sites for a Miraheze query | 2026-11-01 |

## 4. Upstream facts the spec says to verify

### 4a. Lineup size

- **S2, Battle Cats Ultimate** (`battlecatsultimate/BCU_java_util_common` at `8920447e73bea56289a2da5a2a9294e24ff08c67`, the pin bc-dataset and bc-calc use): `battle/LineUp.java` line 27 declares the lineup as `Form[2][5]`, and `arrange()` (lines 60-70) walks 10 positions. `battle/ELineUp.java` lines 20-45 loops 2 rows of 5. So BCU models 2 rows of 5 slots.
- **S1, the game data's own header**: `14.7.0en/DataLocal/Stage_option.csv` in BCData's GitHub copy at `ce139aac2d644ecca895e90fc1151f8f1729ae74`, line 1, names a column `スロット編成数制限` (my reading: "limit on the number of lineup slots used"). It confirms a slot-based lineup but gives no count.
- **S2, battlecatsinfo** (`battlecatsinfo/battlecatsinfo.github.io` at `4baf8c1b468230a14f9350d646f60d888e3fe75d`, MIT): `template/js/stage.js` line 1261 shows that restriction as "出陣列表：僅限第1頁" (deploy list: first page only). That supports "pages" (rows) but not the count of 5 per page.
- **Lead**: Ishidad/Battle-Cats-CompaNyan at `31f283d8` sets `PARTY_SIZE = 10` in `src/lib/data/combos.ts` line 300. A consumer with no licence; not counted.
- Status: **single-source** (BCU only) for "10 slots in 2 rows of 5". The wiki would make it cross-checked (Needs a browser, docs/STAGE1_REPORT.md).

### 4b. Stage restriction types

- **S1**: `Stage_option.csv` header at ce139aac: `//mapID,対応★,stageID,レア度制限,出撃制限数,スロット編成数制限,生産コスト制限条件下限,上限,groupID` (map ID, crown it applies to, stage ID, rarity restriction, deploy-count limit, slot limit, cost lower bound, upper bound, group ID; translation mine). 577 lines in en. `Charagroup.csv` header: `//group_id,text_id,group_type,chara_id`. Also present: `SpecialRulesMap.json`, `SpecialRulesMapOption.json`.
- **S2, BCU** at 8920447e: `util/stage/Limit.java` lines 18-43 read the nine fields in that order (`star, sid, rare, num, line, min, max, group`); lines 131-139 apply them (cost range against `price * (1 + chapter * 0.5)`, rarity as a bitmask, group allow or deny); `battle/ELineUp.java` line 32 disables row 2 when `line == 1`; `battle/StageBasis.java` lines 148-158 use `num` as the most cats on the field (50 when unset). `pack/PackData.java` lines 118-128 read Charagroup.csv, with a comment saying what type 3 means is not yet worked out. `util/stage/StageLimit.java` lines 45-63 hold further rules (max money, global cooldown, global cost, per-rarity cost and cooldown multipliers, per-rarity deploy limits, combo bans, speed overrides), read from SpecialRulesMap data in `util/stage/MapColc.java` around lines 437-457.
- **S2, battlecatsinfo** at 4baf8c1b: `data/map.tsv` has `limit`, `costmulti`, `invalid_combo` and `specialcond` columns; `template/js/stage.js` lines 1240-1280 combine limits by crown and stage and show rarity, deploy-count, cost range, first-page-only and allowed or forbidden group restrictions, the same fields BCU reads.
- Linking a restriction to a bc-dataset stage: restrictions are keyed by the game's numeric map ID (BCU `DefMapColc.getMap`: collection = mid / 1000, map = mid % 1000, `MapColc.java` lines 37-43). bc-dataset does not publish that ID; its link to file families rests on BCU folder names not in BCU's repository (bc-dataset ID_SCHEME.md, decision D-33).
- **bc-dataset does not publish restrictions** (ID_SCHEME.md, "Which stage features are in the tables": "Restrictions (rarity, cost, deploy limits): no").
- Status: the meaning of the five basic restriction types is **cross-checked\*** (BCU and battlecatsinfo agree; the S1 header agrees). Group type 3 and the special rules are **single-source** or unknown. The per-stage restriction data is **not available in the inputs**.

### 4c. How enemies spawn

All from bc-dataset's `stage_spawns` and `stages` (docs/inputs/bc-dataset/ID_SCHEME.md, "How a stage file is read" and the feature table; DATA_DICTIONARY.md). Counts in section 1a.

| Feature | In inputs | Status (bc-dataset's label) |
|---|---|---|
| enemy, count (0 = no limit), first spawn, respawn min and max, in frames | yes | cross-checked\* |
| base-HP trigger (percent; damage dealt in timed stages per BCU) | yes | cross-checked\* |
| first spawn counted from the trigger | yes | single-source |
| cat-deaths trigger | yes | cross-checked\* |
| boss flag (0, 1, 2 with shockwave) | yes | cross-checked\* |
| enemy standing in for the base | yes | cross-checked\* |
| max enemies on field, stage width, base HP | yes | cross-checked\* |
| time limit | yes | single-source |
| lane layers | yes | single-source |
| boss guard (barrier until bosses fall) | no | BCU only |
| score values, enemy production interval | no | not published |

### 4d. How magnification applies

- Per spawn line: `magnification_hp_pct` and `magnification_atk_pct`, with the swap rule (bc-dataset ID_SCHEME.md rule 3), cross-checked\*.
- bc-calc: `enemy_magnification` single-source; `enemy_hp` and `enemy_attack` cross-checked\*, but they raise when the readings disagree (Q4), for an unknown star value (every dataset enemy), for aliens and starred enemies, and for any crown other than 100% (`src/bc_calc/enemy.py`).
- Crown (star) multipliers per map: **not in the inputs** (bc-dataset: "lives in MapStageData files; not read in v1"). S1: `Map_option.csv` header at ce139aac has `星1倍率` to `星4倍率` (crown 1 to 4 multipliers); BCU `MapColc.java` lines 104-115 reads them into `sm.stars`; battlecatsinfo `map.tsv` has a `stars` column. How crowns combine with magnification is open (bc-calc Q5).

### 4e. Which abilities enemies are immune to, and enemy abilities

- **Not in the inputs.** bc-dataset publishes enemy traits and base stats only; most `t_unit.csv` indices are under `not_published` in columns.yml.
- S2, BCU `battle/data/DataEnemy.java` at 8920447e reads enemy immunities (lines 91-101, 133, 161, 201, 208) and the star value (line 131, `ints[69]`).
- battlecatsinfo `data/enemy.tsv` at 4baf8c1b has `immunity`, `ability` and `star` columns (header only read).
- So a second reading exists for a future bc-dataset release. Status today: **UNKNOWN** in bc-counters.

### 4f. Wallet and cost model

- Cost: bc-dataset `unit_form_stats.cost_eoc1_raw`, cross-checked\* as stored; the cost shown in battle is UNKNOWN (bc-dataset OQ-3). BCU applies `price * (1 + chapter * 0.5)` (`Limit.java` line 132; `ELineUp.java` line 37) and stage-rule multipliers per rarity (`ELineUp.java` lines 41-44). Single-source.
- Wallet capacity and income: BCU `battle/Treasure.java` lines 501-514 (`getMaxMon`, `getMonInc`) depend on the player's Cat Base upgrades (`tech[LV_WALT]`, `tech[LV_WORK]`), treasures and combos; the worker level runs from 1 to 8 (`StageBasis.java` lines 160-196, 435-440). Single-source, and it depends on player state no input holds.
- Status: **single-source**, player-dependent. A wallet level must be a user setting labeled `modeled`.

### 4g. Recharge and unit timing

`unit_form_stats.recharge_frames` (cross-checked\*), `time_between_attacks_frames`, foreswing per hit. Attack interval and DPS need the animation length, which no input publishes (bc-calc Q3).

## 5. Which stage features the data can and cannot represent

| Feature | Representable now? |
|---|---|
| Enemy list, counts, timing, magnification, boss flags, base-HP and cat-deaths triggers, timed stages, enemy-base stand-ins | yes (bc-dataset) |
| Enemy traits | yes (bc-dataset, single-source) |
| Enemy health under magnification through bc-calc | only for non-alien enemies, after stating a star value of 0, at 1 crown |
| Enemy abilities and immunities (waves, surges, barriers, shields, knockback immunity and so on) | **no** |
| Enemy star value (starred aliens) | **no** |
| Crown magnification (2 to 4 crowns) | **no** |
| Lineup restrictions (rarity, cost, deploy limit, row limit, unit groups, special rules) | **no** |
| Boss guard, score stages, special rules | **no** |
| Main chapter stages | **no** (not published) |
| Stage family names (which menu a stage is in) | **no**; codes only |
| Cat DPS | **no** (no animation length) |
| Cat damage for 38% of forms (unmodeled abilities) | **no** |
| Combos, talents, orbs | **no** (bc-calc v1) |

## 6. Wiki pages (spec section 3, third bullet)

Not readable from this environment (section 3). Pages to read are listed under "Needs a browser or a human" in docs/STAGE1_REPORT.md, chosen from real stage IDs with names in bc-dataset en 14.7.0: RS-000-00 "Rich Cat (Easy)", RN-000-00 "Earthshaker", L-000-00 "Underground B1F", RR-000-00 "Crimson Trial" (timed), RNA-046-05 "Neverending Footsteps" (cat-deaths trigger). The WebSearch for a Miraheze lineup or restriction page returned only Fandom pages (search result titles only; not read).

## 7. RECON_SEEDS.md leads

| Lead | Check (2026-11-01) | Result |
|---|---|---|
| nicholas-c-git/battle-cats-ml | shallow clone, HEAD `fa2e64f6` (2026-09-22): event TSVs, gacha prediction scripts | No overlap with bc-counters. |
| Battle-Cats GitHub organization | ls-remote Battle-Cats/seed-tracker ok (`f634bf8b`) | No overlap. |
| Battle Cats Ultimate source | cloned BCU_java_util_common; pin 8920447e exists; HEAD now `07c45ac5` (2026-11-01) | Exists as described; top level at the pin holds only `.gitignore`, `CommonStatic.java`, `README.md` and source folders, no LICENSE (rechecked 2026-11-01). Used as S2 above. |
| BCData | GitHub copy HEAD still `ce139aac`; Stage_option.csv, Charagroup.csv, Map_option.csv and SpecialRulesMap*.json present in 14.7.0en | Confirms a source for restrictions and crowns exists upstream. |
| fieryhenry/battlecats (decompilation) | not opened | Do-not-use list honoured. |
| Others (events, checklist leads) | not relevant to bc-counters | not checked |

## 8. Existing tools and name collisions

### 8a. GitHub search, run here on 2026-11-01 19:25-19:27 UTC

`gh api search/repositories` worked in this session (section 3). Raw output kept in scratch at `gh-search-2026-11-01.txt`, not committed. The orchestrator's capture of 2026-10-22 (`docs/inputs/GITHUB_SEARCH_2026-10-22.md`) agrees on names.

| Query | Results | Battle Cats related |
|---|---|---|
| `bc-counters` | 16 | none (bc-objects-counter, Counter-BC and other unrelated repos) |
| `bc-lineups`, `bc-stagehelp` | 0 each | none |
| `bc-counters in:name`, `bc-lineups in:name`, `bc-stagehelp in:name` | 0 each | none |
| ASM-21/bc-counters, bc-lineups, bc-stagehelp by git ls-remote | asks for credentials (private or missing) | n/a |

Overlap queries: "battle cats lineup", "battle cats team", "battle cats stage", "battle cats counter", "battle cats optimizer", "battle cats strategy", "battle cats recommend", "battle cats simulator", "battlecats lineup", "nyanko lineup", "battle cats loadout", "battle cats deck", "battle cats stage guide", "battle cats team builder", "にゃんこ 編成", "にゃんこ大戦争", "냥코대전쟁", "nyanko daisensou", topics battle-cats, the-battle-cats, battlecats, and "battle cats in:description" (308 results, first 60 read). Search returns only the first page and is not exhaustive.

### 8b. Tools that overlap

| Tool | What it does | Maintained? | Licence | Overlap |
|---|---|---|---|---|
| **Ishidad/Battle-Cats-CompaNyan** (`31f283d8`, 2026-08-29) | Browser app (Vite, TypeScript, IndexedDB, local-first): collection tracker, stat compare, seed tracker, schedules, combos, and a **Party Planner that "recommends a party for a stage" from owned cats** (`src/lib/party/recommend.ts`, 538 lines). Data from battlecatsinfo TSVs, Fandom level-up page and Miraheze strategy text (README "Data sources"). | Last push 2026-08-29 | **none found** (no LICENSE file; package.json has no licence field, `private: true`) | **High.** Same job. Its scorer is hand-tuned constants (for example `score += 55` for Insane Damage, `+40` for slayers, a log of DPS and HP) with role quotas; it reads enemy abilities, waves, surges and barriers, talents, orbs and combos. It does not show sources, statuses, per-slot reasons with numbers, a not-modeled list, a parity-tested reference, a benchmark, or sensitivity. It ships game icons and imports wiki text. |
| nlormsby/Battle-Cats-Loadout-Suggester (`9cee0d32`, 2025-03-04) | Python scripts that scrape mygamatoto.com (Selenium) and rank owned cats for a stage | Not maintained (one snapshot, 2025) | none found | Same idea; built on a closed-site scrape the suite avoids. |
| sinsuirakv0/KBCS (`a3dd523b`, 2026-11-01) | Desktop battle simulator ("本家水準の高精度にゃんこシミュレーター", Japanese), saves lineups | Active | none found at the top level | A simulator, not a recommender. A possible later cross-check target like BCU. |
| battlecatsultimate/BCU-java-PC | Fan-made battle emulator | Active (pushed 2026-11-01 per search) | none (search API) | Simulator; spec already plans docs/CROSSCHECK_BCU.md. |
| Kyokkei/the-battle-cat-companion (`9e4067b9`, 2026-11-01) | Android app: on-screen stage reader listing a stage's enemies, seed tracking, events | Active | CC BY-NC-SA 4.0 (LICENSE) | Low: shows enemies, does not suggest lineups. |
| omochikaeri15/battle-cats-complete (`55b334fc`) | Desktop toolkit over raw game files (needs decryption keys) | Active | PolyForm Noncommercial 1.0.0 (LICENSE first line) | Low: no lineup feature in its README. |
| TMZ-429/bcc (`5d9440a0`, 2024-01-13) | C++ viewer for stage schematics and unit stats | Not maintained | none found | Low. |
| ishload/battlecats-search, Koutsuyo/battle-cats-enemy-search, ufcpp/BattleCatEnemies, Akira0835/NyannkoStage | Find stages by enemy | various | various | None (the reverse question). |
| battlecatsinfo.github.io | Stage pages with restrictions, crowns and enemy stats (JP and TW data) | Active (HEAD `8b2a9024`, 2026-10-27) | MIT | No lineup suggestion found in the files read; a data source. |

Is bc-counters still worth building? Yes, narrowly. CompaNyan already does "suggest a party for a stage" for players who accept a black box; bc-counters' difference is the one the spec states: sourced numbers, visible reasons, a not-modeled list, statuses, determinism and a benchmark. That difference only holds if the inputs carry the stage features players care about (section 5). See docs/STAGE1_REPORT.md.

## 9. Licence and terms evidence

| Upstream | Use in bc-counters | Licence evidence | Terms |
|---|---|---|---|
| bc-dataset (suite) | input tables | Apache-2.0 (suite rule, CLAUDE.md section 1) | Game data property of PONOS; facts only. |
| bc-calc (suite) | library | Apache-2.0 (suite rule; pyproject in docs/inputs) | none |
| bc-checklist (suite) | optional `owned.json` input | Apache-2.0 (suite rule) | Player data stays in the browser. |
| BCData (GitHub copy) | none directly; bc-dataset's source | **none found**: no licence file at the top level of ce139aac (rechecked 2026-11-01; bc-dataset found none in any commit) | none read |
| Battle Cats Ultimate | read for understanding (S2) | **none found** (no LICENSE at 8920447e, rechecked 2026-11-01) | Do not copy code. |
| battlecatsinfo | read for understanding (S2) | MIT (`LICENSE` at 4baf8c1b, "Copyright (c) 2026 battlecatsinfo", rechecked 2026-11-01) | none |
| Ishidad/Battle-Cats-CompaNyan | read for overlap only | **none found** | Do not copy code. |
| Miraheze wiki | links and benchmark URLs | **not read** (blocked) | Licence UNKNOWN (OQ-9). |
| My Gamatoto, battlecats-db, battlecatsstats | none | n/a | Closed fan sites; CLAUDE.md forbids scraping. |
| PONOS | the facts | proprietary | Terms of service not read (unreachable). |
