# Stage 1 report

bc-counters recon, run on 2026-11-01 (UTC). Details and citations are in docs/RECON.md; unknowns in docs/OPEN_QUESTIONS.md; choices in docs/DECISIONS.md.

## Verdict

**GO WITH CHANGES.**

Neither NO-GO stop condition holds after trying:
- Real bc-dataset tables exist (four dev-only zips from bc-dataset 04eb5bc, hashes checked, every table hash matches `_versions`), and the bc-calc library exists at an audited commit (53f5284) with its docs and contracts in docs/inputs/bc-calc/. It has no tag yet; that is a pre-Stage-2 condition, not a NO-GO (DECISIONS D-6).
- Lineup size is sourced (single-source: BCU `Form[2][5]`), and the meaning of the stage restriction types is sourced (cross-checked\*: BCU, battlecatsinfo and the raw file's own header agree).

The GO WITH CHANGES rule applies because the inputs are partial, and more than the spec anticipated. The spawn data is complete for the 18 published stage families, but the inputs do not carry per-stage restrictions, enemy abilities and immunities, enemy star values or crown multipliers, and bc-calc cannot give DPS or any number for 38% of forms. Built as specified today, every stage would carry a "restrictions not checked" warning, and every threat profile would leave out enemy abilities. Recommendation: start M1 now; hold M2 until bc-dataset publishes restrictions, enemy abilities and immunities, and star values (decision 1).

An existing tool already does the same job: Ishidad/Battle-Cats-CompaNyan's Party Planner recommends a party for a stage from owned cats. It has no licence and its scoring is hand-tuned and unexplained. bc-counters is still worth building only as the transparent, sourced version; Andrew decides (decision 7).

## Evidence table

Statuses: cross-checked, cross-checked\* (two sources agree, independence not shown), single-source, unverified. verified-in-game is impossible here.

| Upstream fact | Source | Result | Status |
|---|---|---|---|
| bc-dataset tables stages, stage_spawns, enemies, units, unit_form_abilities exist as real output | docs/inputs/bc-dataset/PROVENANCE.json; dev-only zips in a scratch folder outside the repo | Present for en, kr, tw 14.7.0 and jp 15.0.0; zip and table hashes match; not published (`asset_url: null`) | Input (real, unpublished) |
| bc-calc library available | docs/inputs/bc-calc/ at 53f5284; scratch clone of the local repo | Present; untagged (`tag: null`, planned v0.1.0) | Input (real, untagged) |
| Lineup is 10 slots in 2 rows of 5 | BCU `battle/LineUp.java` line 27 at 8920447e | `Form[2][5]` | single-source |
| A row-limit restriction exists | `Stage_option.csv` header at BCData ce139aac; BCU `ELineUp.java` line 32; battlecatsinfo `template/js/stage.js` line 1261 at 4baf8c1b | All three agree | cross-checked\* |
| Restriction types: rarity, deploy-count limit, cost range, unit group (allow or deny) | Same three sources; BCU `util/stage/Limit.java` lines 18-43, 131-139 | Agree on fields and order | cross-checked\* |
| Unit group type 3 | BCU `pack/PackData.java` lines 118-128 (a comment there says type 3 is not yet worked out) | Unknown | unverified (OQ-3) |
| Special rules (max money, cost and cooldown multipliers, combo bans and more) | BCU `util/stage/StageLimit.java` lines 45-63; `SpecialRulesMap.json` exists upstream | BCU only | single-source |
| Per-stage restriction data available to bc-counters | bc-dataset ID_SCHEME.md feature table | Not published; map-ID link unresolved (bc-dataset D-33) | not available (OQ-2) |
| Spawn timing, counts, base-HP and cat-deaths triggers, boss flags, enemy-base stand-ins | bc-dataset `stage_spawns`, `stages` | Present; no orphan enemy IDs | cross-checked\* (bc-dataset's labels) |
| First spawn counted from the trigger; time limit; lane layers | bc-dataset | Present | single-source |
| Spawn-line magnification (HP and attack) | bc-dataset | Present | cross-checked\* |
| Enemy HP and attack under magnification | bc-calc `enemy_hp`, `enemy_attack` | Supported only with a stated star value, non-alien, crown 100%, and where the two readings agree | cross-checked\* (formula); refused for every dataset enemy as shipped |
| Crown multipliers | `Map_option.csv` header (S1); BCU `MapColc.java` lines 104-115; battlecatsinfo `map.tsv` `stars` | Exist upstream; not in bc-dataset; combination open (bc-calc Q5) | not available (OQ-6) |
| Enemy abilities and immunities | BCU `DataEnemy.java` lines 91-208; battlecatsinfo `enemy.tsv` header | Exist upstream; not in bc-dataset | not available (OQ-4) |
| Enemy star value | BCU `DataEnemy.java` line 131; battlecatsinfo `enemy.tsv` | Not in bc-dataset | not available (OQ-5) |
| Cat damage per hit and burst vs traits | bc-calc FORMULAS.md | Supported for 1,273 of 2,062 en forms | cross-checked\* or single-source per formula |
| Cat DPS and attack interval | bc-calc `timing.py` | Refused: no animation length in any input | not available (OQ-7) |
| Wallet capacity and income | BCU `Treasure.java` lines 501-514 | Depends on player upgrades | single-source (OQ-8) |
| Battle cost of a unit | bc-dataset `cost_eoc1_raw`; BCU `Limit.java` line 132 | Raw cost only; displayed cost unknown | cross-checked\* (raw); single-source (multiplier) |
| Owned-cats input | bc-checklist `owned.schema.json` | `unit_id`, `form`, optional `level`, `plus_level`; carries its own `game_version` | Input |
| Wiki stage and strategy pages | Miraheze | Blocked | unverified |

## What failed or is unverified

- Hosts blocked (CONNECT 403, 2026-11-01 19:24 UTC): battlecats.miraheze.org, battle-cats.fandom.com, git.battlecatsmodding.org, codeberg.org, gitlab.com, bc.godfat.org, battlecatsinfo.github.io, repos.ecosyste.ms. github.com web pages answer 403 inside the tunnel. WebFetch of a Miraheze page was not answered; not retried.
- Nothing about the wiki could be read: no strategy pages, no licence, no lineup page.
- Lineup size is single-source.
- The data is about a year behind the live game (en 14.7.0, jp 15.0.0).
- Demand is still inferred; no request thread was retrieved.

### Needs a browser or a human

Each item: page, what to look for. Treat each fact as unverified until recorded.

1. The Miraheze page that describes the battle lineup (find it from the Main Page or the wiki search; no page title was confirmed here): how many slots, and how many per row or page. Upgrades OQ-1.
2. The Miraheze page on stage restrictions (https://battlecats.miraheze.org/wiki/Stage_Restrictions was tried through WebFetch and not answered; the page may not exist under that title): the list of restriction types, and what the "group" restriction types mean, including any third type. OQ-2, OQ-3.
3. The Miraheze wiki's footer or copyright page: the text licence. OQ-9.
4. Stage pages for five real stages from bc-dataset en 14.7.0, to see what players treat as relevant and to seed `benchmarks/known_stages.yml`: RS-000-00 "Rich Cat (Easy)", RN-000-00 "Earthshaker", L-000-00 "Underground B1F", RR-000-00 "Crimson Trial" (timed), RNA-046-05 "Neverending Footsteps" (cat-deaths trigger). For each: the page URL, whether it lists restrictions, crowns, enemy abilities, and recommended units. Do not copy strategy text.
5. Any Miraheze page that shows wallet or worker-cat levels and the cost multiplier between chapters. OQ-8.
6. The Fandom wiki's "up to date until version 13.6" note on a non-unit page, to settle the CLAUDE.md claim that it is stale.

## Proposed scope changes

1. **Sequence the work.** M1 (schemas, harness, golden loader, synthetic known-answer tests, a loader for `stages` and `stage_spawns`) does not depend on the missing features and can start now. M2 should wait for a bc-dataset increment that publishes, each with two readings (BCU and battlecatsinfo): (a) stage restrictions with a sourced link from map ID to stage_id; (b) enemy abilities and immunities; (c) enemy star value; (d) crown multipliers; (e) family labels if a counted source names them.
2. **Stage scope.** Only the 18 published families; no main chapters. Search by stage name, stage ID and family code, not "chapter".
3. **Warn instead of rank** on any stage with an alien or starred enemy (913 en stages), any stage whose restrictions are unknown, any timed stage (base-HP trigger means damage there), and any stage with more than one crown.
4. **No DPS.** Unit damage is per-attack burst from bc-calc against a hypothetical enemy carrying the threat group's traits (a mode bc-calc supports), plus time between attacks shown as a modeled lower bound on the attack cycle. Never call bc-calc with `--plain-enemy` for a real enemy.
5. **Forms bc-calc refuses** (789 of 2,062 en): not scored for damage, listed on every result as "not scored: has abilities bc-calc does not model", with the ability names (decision 3).
6. **Crowd-control credit** (knockback, freeze, slow) can be counted from cat abilities, but the immunity test in spec section 8 runs on SYNTHETIC data only until enemy immunities exist in the inputs.
7. **Wallet** is a user setting labeled `modeled`; no wallet formula is shipped as a game fact.
8. **Witch, EVA, colossus, behemoth, sage** threat groups are shown and listed under "not modeled" (bc-calc does not model their killers and slayers).

## Licence and terms findings

- Suite inputs (bc-dataset, bc-calc, bc-checklist): Apache-2.0 under the suite rule.
- BCData (GitHub copy): no licence file (top level at ce139aac; bc-dataset found none in any commit). Used only through bc-dataset.
- Battle Cats Ultimate: no licence at 8920447e. Read for understanding only; no code copied.
- battlecatsinfo: MIT ("Copyright (c) 2026 battlecatsinfo"). Read for understanding.
- Ishidad/Battle-Cats-CompaNyan, nlormsby/Battle-Cats-Loadout-Suggester, sinsuirakv0/KBCS, TMZ-429/bcc: none found. Kyokkei/the-battle-cat-companion: CC BY-NC-SA 4.0. omochikaeri15/battle-cats-complete: PolyForm Noncommercial 1.0.0. None reused.
- Miraheze wiki: licence UNKNOWN (blocked). Link only; never copy text.
- Closed fan sites (My Gamatoto and others): not used. The Loadout Suggester scrapes My Gamatoto, which is one more reason not to build on it.
- PONOS terms of service: not read (unreachable). Policy stays facts only, no assets, takedown on request.

## Name collision result

No collision. GitHub repository search run here on 2026-11-01: `bc-counters` 16 results, none related to Battle Cats; `bc-lineups` and `bc-stagehelp` 0; all three 0 with `in:name`. The orchestrator's capture of 2026-10-22 agrees. ASM-21/bc-counters is not public yet. Keep `bc-counters`; alternates `bc-lineups` and `bc-stagehelp` are also free.

## Decisions I need from Andrew

1. **Build now or wait for bc-dataset?** Default: start M1 now; open a bc-dataset increment for restrictions (with the map-ID link), enemy abilities and immunities, star values and crowns; start M2 when it is audited. If you decline the increment, Stage 2 ships with a banner and per-stage warning "lineup restrictions and enemy abilities are not checked".
2. **bc-calc release reference.** Default: tag bc-calc v0.1.0 at 53f5284 (locally is enough for now) before Stage 2, and bc-counters pins that tag, installed as a package in development, never imported from the folder (DECISIONS D-6).
3. **Forms with abilities bc-calc does not model (38%).** Default: not scored, listed on every result. Alternative: score them on base hits only as a labeled lower bound. The default is honest but will under-rate many strong units; the alternative is more useful but goes against bc-calc's "no number rather than one that leaves it out".
4. **No DPS.** Default: rank on burst damage per attack, cost, recharge and range, with time between attacks shown as a modeled lower bound on the cycle; add DPS only if a source for animation length appears.
5. **Alien, starred, timed and multi-crown stages.** Default: warning instead of a ranking.
6. **Lineup size.** Default: 10 slots in 2 rows of 5, labeled single-source, until the wiki check (human task 1).
7. **Overlap with CompaNyan.** Default: build bc-counters as the transparent version, and before launch tell CompaNyan's maintainer (an issue on their repo) so the two can link to each other. Contributing code is not possible without a licence on their side.
8. **Name.** Default: keep `bc-counters`.

## Stage 2 estimate

| Milestone | Work | Sessions |
|---|---|---|
| M1 contracts | schemas (`threat_profile`, `unit_profile`, `owned` from bc-checklist, result), stage-table loader with hash checks, golden loader, claims, `SYNTHETIC_` known-answer and property test harness, small real fixtures cut from the dev zips | 1 |
| M2 core | threat and unit profiles through bc-calc, deterministic greedy selection with tie-breaks, restriction filter (if the increment lands), reasons, coverage, weak points, not-modeled list, sensitivity, CLI | 2 to 3 |
| M3 delivery | static site, JS ranking, 100-case Python and JS parity suite, refresh, pages and keepalive workflows | 2 |
| M4 docs and handoff | README, HOW_IT_WORKS with a real worked example, LIMITATIONS, WEIGHTS, GLOSSARY, BENCHMARKS, ACCURACY, HUMAN_VERIFICATION, checklists, 5-record self-check | 1 |

About 6 to 7 sessions here, plus 2 to 3 sessions in bc-dataset for the increment. M1 alone can run while the increment is built.
