# Stage 3 audit

Independent audit of bc-counters, run on 2026-11-03 and 2026-11-04 (UTC) by a Claude Code subagent that did not build the repo (CLAUDE.md section 0 and A12). It started from commit 1f0e948 ("Stage 2 complete") and ends at the commit that adds this file. Every "done", "verified" and "passes" claim in the repo was treated as unverified until re-checked here. docs/DECISIONS.md and docs/PROGRESS.md were read only at step 6.

Numbers in this file are measurements on the commit named next to them, kept as an audit record. They are not claim markers and `make claims` does not refresh them.

Scratch work (clones, scripts, outputs) is in `/home/claude/scratch/audit-bc-counters/`, outside the repo: `scripts/sample20.py` (step 3), `scripts/perturb.py` (step 4), `scripts/five.py` and `scripts/unmodeled_share.py` (spec section 8), `scripts/site_check.py` (step 8).

## Summary

**Verdict: ship after the listed fixes**, as v0.x beta, once the launch gates already in docs/LAUNCH_CHECKLIST.md are done (published bc-dataset and bc-calc, site data rebuilt from them). The fixes are committed. No blocker remains in the code. The ranking is a heuristic whose results move a lot with its own constants and with two modelling choices (spawn timing, unmodeled traits); that is now stated in docs/LIMITATIONS.md, and the benchmark that would measure it is still empty.

| Severity | Found | Fixed in this audit | Left open |
|---|---|---|---|
| blocker | 0 | 0 | 0 |
| major | 7 | 3 | 4 (one partly, by a caveat) |
| minor | 11 | 4 | 7 |

Top risks:
1. **Rankings are fragile.** Moving one weight by 20 percent changes lineup 1 on a large share of sampled stages (finding A-6). Below the first slot or two, lineups are close to arbitrary among similar cats.
2. **Threat shares ignore spawn time.** On 449 of 2,872 ranked en stages, at least half of the modeled threat comes from enemies that first appear after 5 minutes. The README example is one: Ms. Sign appears after 15 minutes and is 87 percent of the threat (A-4).
3. **Unmodeled traits still get a ranking.** On 210 ranked en stages at least half the threat is witch, eva, colossus, behemoth or sage enemies, whose counters are not scored; 31 are at 90 percent or more (A-5).
4. **Nothing is checked against the game or the wiki.** verified-in-game 0, the benchmark is empty, and the data is a year-old unpublished snapshot (A-7).

Needs a human: see "Needs a browser or a human" at the end.

## Step 1. Fresh clone: make verify and make ship-check

| Commit | Command | Result |
|---|---|---|
| 1f0e948 (start) | `make verify` | pass: ruff clean, 379 passed, 3 skipped, node 3 passed, schemas, dictionary, claims (45 markers, 9 caveats), examples (6), site offline, social preview |
| 1f0e948 | `CI=true make verify` | pass, same counts; the parity test ran (node 22 present) |
| 1f0e948 | `make ship-check` | "ship-check: ok, ready to ship" |
| 1f0e948 | dev-only test with `BC_DATASET_RELEASE_ZIP=.../bc-dataset-en-14.7.0.zip` | pass; zip sha256 matches its SHA256SUMS |
| ed7c6a3 (after fixes) | `make verify`, `CI=true make verify`, `make ship-check` | all pass: 385 passed, 3 skipped |

Skipped tests: two ship-check tests that run only in bc-template, and the dev-zip test (run by hand above). No failure, so no finding here.

## Step 2. Acceptance criteria (spec section 11)

| # | Criterion | Audit result | Evidence |
|---|---|---|---|
| 1 | `make verify` passes from a fresh clone using fixtures only | met | step 1; nothing needs the network or the zips |
| 2 | Python and JavaScript rankings match on the parity suite | met | tests/test_parity.py: 120 generated cases, all four regions, exact JSON equality, run with node; re-run after both model fixes |
| 3 | Every constant in weights.yml, documented, adjustable in the UI | partly met | the 11 weights are in config/weights.yml, docs/WEIGHTS.md and the site sliders. Constants outside it: the wallet mapping `(11 - wallet) / 10`, the economy mean of two ratios, a null chance counted as 100 percent, treasures at 300, the level tiers (finding B-5) |
| 4 | Every result screen shows heuristic, not-modeled list, disclaimer | met | CLI `print_result`; site `renderResult` checked in Chromium for a ranked and a blocked stage; `--json` carries `status`, `disclaimer`, `not_modeled` |
| 5 | Synthetic known-answer and property tests pass | met | tests/test_model.py; two crowd-control tests adapted and one added in ed7c6a3 (same assertions, cats now target the enemies' trait) |
| 6 | Unparseable stage features produce warnings, never confident output | partly met | alien, starred, timed, multi-crown and cost-limited stages are blocked. Stages whose threat is mostly a trait with unmodeled counters, and unlinked families, are ranked with a warning only (A-5; D-25 records Andrew's decision for unlinked families) |
| 7 | Benchmark harness exists; ACCURACY states it is unfilled | met | tools/benchmark.py, benchmarks/known_stages.yml with 0 stages, docs/ACCURACY.md caveat `benchmark-unfilled` |
| 8 | Every README number comes from `make claims` | met after fix | `tools/claims.py --lint-numbers` found "9 of its 18" and the level tiers outside markers (B-4, fixed in 0f4b4d3). Left outside markers on purpose: the heading "30 seconds", ordinals ("lineup 1", "slot 1"), the SYNTHETIC fixture's description, exit codes 0, 2, 3 and licence names (4.0, 2.0), which are not outputs |
| 9 | Released as v0.x with the beta label | partly met | version 0.1.0 and "beta" everywhere; no tag yet (a launch task) |

## Step 3. Twenty outputs re-derived from raw sources

Seed **20261103**, `scripts/sample20.py`, over `site/data/en/` at 1f0e948: 8 unit-tier records, 7 stage spawn entries, 3 enemies, 2 stage restrictions. Each was re-derived from BCData's raw files at ce139aac (`DataLocal/unitNNN.csv`, `unitbuy.csv`, `unitlevel.csv`, `t_unit.csv`, `stageXXNNN_NN.csv`, `Stage_option.csv`) using rules read in Battle Cats Ultimate at 8920447e (UnitLevel.getMult; Entity and AtkModelEntity for `floor(round(stat x level multiplier) x 2.5)`; Treasure getGOODATK, getMASSIVEATK, getMASSIVESATK for 1.5, 3 and 5; Stage.java for spawn columns, the x2 frame rule and the magnification swap; DataEnemy for enemy columns; MapColc idmap and Stage_option.csv for restrictions). bc-dataset and bc-calc were not used for the re-derivation.

**Result: 20 of 20 match.** The fixes in this audit change the ranking only, not these profile values.

| # | Output | Fields compared | Match |
|---|---|---|---|
| 1 | unit 47/1 Thor Cat, lv1 | hp 1912, damage 225, red 337 (strong), cost 350, range 140, recharge 380, caps 50+80, rarity 2 | yes |
| 2 | unit 76/3 Ultimate Thundia, lv1 | hp 9500, damage 15187 (two hits), red 45561 (massive) and the rest | yes |
| 3 | unit 87/0 Raiden, lv20 | hp 36000, damage 18180 | yes |
| 4 | unit 87/1 Dragonslayer Raiden, lv30 | hp 51000, damage 25755 | yes |
| 5 | unit 107/0 Coppermine, lv1 | hp 3175, damage 2650 | yes |
| 6 | unit 457/1 Novice Mage Shirou Cat, lv10 | hp 5250, damage 910, black 1365 | yes |
| 7 | unit 451/0 Ushiwakamaru, lv10 | hp 6930, damage 3990, angel 19950 (insane) | yes |
| 8 | unit 713/0 Ancient Egg: N203, lv50 | hp 2700, damage 55 | yes |
| 9 | RA-029-09, enemy 552 | 1 line, 5 spawns, magnification 400, hp 18000 | yes |
| 10 | RA-001-10, enemy 51 | 2 lines, 5 spawns, magnification 180, hp 72000 | yes |
| 11 | RN-029-01, enemy 46 | 2 lines, unlimited, boss, magnification 800, hp 40000 | yes |
| 12 | RC-001-01, enemy 60 | 3 spawns, hp 2000 | yes |
| 13 | RN-030-00, enemy 50 | boss, magnification 200, hp 1555554 | yes |
| 14 | RS-212-01, enemy 16 | unlimited, magnification 1000, hp 5500 | yes |
| 15 | RS-065-03, enemy 0 | unlimited, magnification 300, hp 270 | yes |
| 16 | enemy 719 Killer Gross Cat | hp 4000, range 700, speed 10, knockbacks 1, black | yes |
| 17 | enemy 520 (no name) | hp 600000, range 180, angel | yes |
| 18 | enemy 117 Wall Doge | hp 30000, range 110, traitless | yes |
| 19 | RA-025-09 restrictions | deploy limit 10, nothing else: Stage_option.csv line 287 `24025,0,-1,0,10,0,0,0,0` | yes |
| 20 | RA-050-09 restrictions | deploy limit 10: line 372 `24050,0,-1,0,10,0,0,0,0` | yes |

Also checked by hand: the README example's "about 197705 damage per attack" for Dark Lord Zeus on RS-000-00 equals (104900 x 212500 + 10000 x 42500) / 114900 = 197704.53, rounded half up. Records 19 and 20 also give a second reading of the RA map link: BCU's idmap maps "RA" to collection 24, which agrees with bc-dataset's battlecatsinfo link for that family.

## Step 4. Headline claims under different analyst choices

| README claim | Choices it depends on | Survives? |
|---|---|---|
| Example lineup 1 for RS-000-00 (cats, roles, score 8.58) | default weights, level 30, wallet 5, own-everything, threat weights | **No.** See below |
| Coverage "floating 9%, traitless 91%" | `unlimited_spawn_count` 10, `boss_weight` 2, spawn time ignored | **No.** Dropping enemies that first spawn after 5 minutes gives floating 67%, traitless 33% |
| 806 forms not scored in own-everything mode | which abilities bc-calc refuses; nameless and summon-only forms left out | yes: it does not depend on weights or settings |
| Region table: 2872 of 5025 en stages ranked | which warnings block a ranking | **Definitional.** 2009 if unlinked families also blocked; 2429 if unmodeled traits also blocked |
| Status counts (verified-in-game 0, cross-checked 0, cross-checked\* 11, single-source 16, modeled 6) | labelling rules | yes after fixes; were 12 and 13 (B-3) and changed again when the crowd-control rule was added (A-2) |
| "9 of its 18 stage groups" linked | bc-dataset D-44 | yes: same in all four regions |

Each weight moved by 20 percent, one at a time (integer weights rounded: `max_same_role` 3 and 5, `unlimited_spawn_count` 8 and 12, `weak_share_pct` 16 and 24). Columns: does the README example's lineup 1 change (set of cats; first cat); over 300 rankable en stages drawn with seed 20261103, own-everything at level 30, on how many does lineup 1 change, and on how many does its first slot change. Measured at ed7c6a3 (after the fixes); the 1f0e948 figures are in parentheses where they differ.

| Weight | x | Example set changes | Example first cat changes | Lineup 1 changes (of 300) | First slot changes (of 300) |
|---|---|---|---|---|---|
| `boss_weight` | 0.8 | yes | yes | 68 (63) | 12 (18) |
| `boss_weight` | 1.2 | yes | yes | 59 (53) | 4 (7) |
| `coverage` | 0.8 | no | no | 9 (10) | 3 (4) |
| `coverage` | 1.2 | no | no | 17 (13) | 3 (6) |
| `crowd_control` | 0.8 | yes | yes | 201 (187) | 21 (35) |
| `crowd_control` | 1.2 | no | no | 286 (283) | 64 (47) |
| `economy` | 0.8 | no | no | 20 (0) | 0 |
| `economy` | 1.2 | no | no | 47 (1) | 1 (0) |
| `max_same_role` | 0.8 | yes | no | 294 (295) | 1 |
| `max_same_role` | 1.2 | yes | no | 292 (293) | 1 (2) |
| `offense` | 0.8 | yes | yes | 163 (153) | 60 (66) |
| `offense` | 1.2 | no | no | 150 (137) | 22 (29) |
| `range` | 0.8 | no | no | 288 (286) | 33 (19) |
| `range` | 1.2 | yes | yes | 180 (176) | 3 (6) |
| `role_threshold` | 0.8 | no | no | 0 | 0 |
| `role_threshold` | 1.2 | no | no | 0 | 0 |
| `survivability` | 0.8 | no | no | 18 (23) | 0 (1) |
| `survivability` | 1.2 | no | no | 26 (17) | 0 |
| `unlimited_spawn_count` | 0.8 | no | no | 47 (39) | 5 (8) |
| `unlimited_spawn_count` | 1.2 | yes | yes | 48 (37) | 9 (5) |
| `weak_share_pct` | 0.8 | no | no | 0 | 0 |
| `weak_share_pct` | 1.2 | no | no | 0 | 0 |

Other choices for the README example (ed7c6a3): default level tier lv1, lv10 or lv50 changes lineup 1; wallet 1 or 10 does not change it on this stage. Leaving out enemies whose first spawn is after 5 minutes (9000 frames) turns the coverage into floating 67%, traitless 33% and puts Dawnbringer Izanagi (731/1) first; over the 300 sampled stages the same cut changes lineup 1 on 220 (217).

Reading: `role_threshold` and `weak_share_pct` change only labels and weak points, as WEIGHTS.md says. Crowd control, range and `max_same_role` reshuffle the lower slots of most lineups. The first slot moves on up to 64 of 300 stages (crowd control x1.2) and 60 (offense x0.8). Before A-1 the economy weight changed 0 and 1 of 300 lineups; now 20 and 47.

Not a game fact, so not a finding by itself, but a reader should know: the README example is one point in a space where nearby, equally reasonable settings give different cats. The README already says "default weights"; LIMITATIONS now says why the example leans on anti-traitless cats.

## Step 5. Legal and content sweep

| Check | Result |
|---|---|
| Commit author on every commit | all 21 commits at the start, and every audit commit: `Andrew Morrissey <77601626+ASM-21@users.noreply.github.com>` |
| Assets | one image, `.github/social-preview.png`: text and flat shapes only (viewed). One `.whl`: bc-calc built from its tag; its source files equal `git archive v0.1.0 src` of bc-calc, sha256 matches vendor/bc-calc/PROVENANCE.json |
| Raw data dumps | none. `site/data/` (about 49 MB) holds derived per-stage and per-form profiles from the unpublished bc-dataset 5b30c99 zips: names and numbers only, no game files (D-42, a decision already flagged for Andrew). Fixtures are byte-for-byte subsets with hashes |
| Secrets | none; only test strings built at run time in tests/tools/test_ship_check.py |
| Personal data | none (no employer, school or address strings) |
| Non-affiliation text | verbatim in README, NOTICE and the site footer |
| docs/TAKEDOWN.md | present, plain, names the issue tracker and the GitHub profile |
| NOTICE upstream licences | BCData none found, BCU none found, battlecatsinfo MIT, wiki CC BY-SA 4.0 (supported by docs/inputs/WIKI_CAPTURE_2026-10-23.md), bc-checklist and bc-calc Apache-2.0. The bc-dataset row named the wrong commit (B-2, fixed) |
| Copied code | none found. Compared the three most complex functions: `model._candidates` and `greedy` with CompaNyan's `src/lib/party/recommend.ts` at 31f283d8 (hand-tuned `score +=` constants and role quotas; no shared structure), and `profiles.combined_restrictions` with BCU `Limit.combine` and battlecatsinfo `Limit.combine` (same rules, written independently in Python with None for "no limit" and per-group checks instead of a merged group) |

## Step 6. Statuses against evidence

After reading docs/DECISIONS.md and docs/PROGRESS.md:
- verified-in-game: 0 rows, and tests/golden/ holds only README.md. Consistent; no finding.
- cross-checked\* rows: "How restrictions combine" cited BCU and battlecatsinfo, but battlecatsinfo's `Limit.combine` (template/js/stage.js lines 654 to 669) ports BCU's line by line; bc-dataset's ID_SCHEME.md says so itself. Same origin, so single-source (B-3, fixed). Its allow-plus-deny group merge also differs from BCU's (it keeps the denied units), which no en, jp, kr or tw stage uses today.
- "Stage time limit and family" was labeled cross-checked\* while its source text said the time limit is single-source (B-3, fixed: split).
- The other cross-checked\* rows rest on BCU plus battlecatsinfo readings of the same game files, labeled with the asterisk under the suite rule of 2026-10-31. Not re-labeled.
- PROGRESS.md said acceptance criteria 3 and 6 were met; this audit finds them partly met (step 2).

## Step 7. Docs

- Console examples: 6 commands, all run by `make examples` (updated twice for the model fixes).
- `pip install git+https://github.com/ASM-21/bc-counters@v0.1.0` cannot run before launch (no public repo, no tag). It also could not have worked after launch: see A-3, fixed.
- Words such as accurate, complete, verified and guarantee appear only in scoped statements ("Not complete", "Suggestions, not guarantees", status names, "Assumed, not verified from this sandbox").
- `tools/claims.py --lint-numbers` reports many loose numbers in docs/ (dates, IDs, section numbers, decision records). Only the README was in scope for this check (step 2, criterion 8).

## Step 8. CLI and site

CLI: `--help` on every command shows at least two examples and the exit codes. Error paths: no command, no stage, both or neither of `--data` and `--dataset`, an unknown stage, a missing data folder, a missing or non-JSON owned file, `--level` above the cap or malformed, `--wallet 11`, `--default-tier lv99`, a non-YAML weights file, a non-zip dataset: all print what, why and what to do, with exit 2 or 3. **A missing `--weights` file, a folder as `--weights`, and a folder for `check-owned` printed a stack trace** (B-1, fixed).

Site, served from a fresh clone and loaded in headless Chromium at 375 x 740, light and dark: `lang="en"`; scroll width 375 (no horizontal scroll) before and after results; visible 3 px focus outline on every control in tab order; a keyboard-only flow (type in search, Tab to the result, Enter, choose own-everything, Enter on "Suggest lineups") ranks the stage; a blocked stage (RR-000-00) shows the disclaimer and warnings and no ranking; 33 requests, **none to another origin**; no console errors except one 404 for `/favicon.ico` (the page links none; same origin). Without JavaScript the page shows its text and a note pointing to the CLI. Lineup 1 on the site scores 8.580, equal to the CLI.

## Spec section 8: adversarial reading of five stages (after fixes)

- RS-000-00 Rich Cat (Easy): lineup 1 starts with Dark Lord Zeus for its traitless bonus. Trace: Ms. Sign (traitless, 10000 hit points, unlimited, so counted as 10 spawns) is 87 percent of the threat, yet its first spawn is at frame 27000 (15 minutes). The boss Mooth (floating) is 9 percent. A skeptical player would read this lineup as aimed at an enemy they rarely meet. This is the clearest wrong-looking top lineup found (A-4).
- RN-000-00 Earthshaker: blocked (multi-crown). Correct per decision 4c.
- L-000-00 Underground B1F: all traitless; ranked with "restrictions and crowns not checked". Plausible.
- EX-029-01 4th Round: Dusk (Veteran): red, floating and black, all covered. Plausible.
- RC-081-01 The Nutcracker Witch (Merciless): 92 percent of the threat is a witch boss with weaken, knockback and base destroyer; witch killers are not scored, so the lineup is built against the 8 percent that is modeled, with one warning (A-5).

Stage features that cannot be parsed or modeled: alien and starred stats, crowns above one, time-limit triggers, cost rules (battle cost unknown), restrictions and crowns for 9 of 18 families, every enemy ability other than freeze, slow and knockback immunity, killer and slayer traits, boss guard, score stages, main chapters, DPS.

## Findings

### Blocker

None.

### Major

**A-1. Economy weight and wallet setting had almost no effect. Fixed in 58ad00f.**
Evidence: the fixed references (best damage, best hit points per cost, lowest cost, lowest recharge) included summon-only forms, whose stored cost and recharge are 0 (units 732, 734, 739 and others in en). The lowest recharge was then 1 frame, so the economy term was about 0.0015 for the median deployable form. At 1f0e948, economy x0.8 changed lineup 1 on 0 of 300 sampled stages and x1.2 on 1; wallet 1 and 10 gave the same README lineup.
Reproduce: at 1f0e948, `scripts/perturb.py` (economy rows), or compare lineup 1 for economy 2.0 and wallet 1 against the defaults on RS-000-00 (`test_summon_only_forms_are_not_score_references` fails there). After the fix the economy weight changes 20 and 47 of 300 lineups; wallet 1 and 10 still leave the README example unchanged, because economy is a small part of that stage's scores.
Fix: references use scored forms a lineup can hold, in model.py and model.js. Test: `test_summon_only_forms_are_not_score_references`. README score 8.28 to 8.43 (same cats).

**A-2. Crowd-control credit counted enemies the cat cannot affect. Fixed in ed7c6a3.**
Evidence: the model credited freeze, slow and knockback against every enemy not immune. No source was cited for that. BCU `Entity.processProcs` returns before applying any proc unless the target is `traitCompatible` with the attacker's target traits (battle/entity/Entity.java lines 1889 to 1891, 2341 to 2353). Ultima Galaxy Cosmo (targets floating and angel) was credited on 100 percent of RS-000-00's threat and labeled "crowd control"; floating enemies are 9 percent.
Fix: credit only enemies with one of the form's target traits (model.py, model.js; parity passes); reason text and HOW_IT_WORKS, LIMITATIONS updated; new ACCURACY row, single-source. Tests: `test_crowd_control_needs_a_target_trait`; the two older crowd-control tests now give their cats the enemies' trait, with unchanged assertions. README lineup and score 8.43 to 8.58 regenerated by `make claims`. Needs a human check (H-3).

**A-3. The documented pip install could not work, and invited dependency confusion. Fixed in 454bbb4.**
Evidence: `dependencies = ["bc-calc==0.1.0", ...]`; the vendored wheel is wired only through `[tool.uv.sources]`, which pip ignores. `https://pypi.org/pypi/bc-calc/json` answered 404 on 2026-11-03, so `pip install git+...bc-counters@v0.1.0` would fail, and would install a stranger's package if anyone registered the name. LAUNCH_CHECKLIST step 2 changed only the uv source.
Fix: `bc-calc @ git+https://github.com/ASM-21/bc-calc@v0.1.0` with hatchling `allow-direct-references`. uv.lock unchanged; a wheel built in scratch carries the git requirement and runs from a clean venv. Test: `test_bc_calc_is_never_resolved_from_a_package_index`.

**A-4. Threat shares ignore when enemies appear. Open (model choice); caveat added in f6d6389.**
Evidence: `threat_shares` uses hit points x magnification x counted spawns x boss weight; `earliest_spawn_frames` is computed but unused. On 449 of 2,872 ranked en stages at least half of the threat first spawns after 5 minutes (9000 frames). Excluding those spawns changes lineup 1 on 220 of 300 sampled stages (at ed7c6a3; 217 at 1f0e948). README example: see step 4.
Why not fixed: changing the threat model is a design change with its own constants, outside "clear defects". Recommendation for Andrew: weight spawns by time (for example a cut-off or decay as a new weight), then re-run the benchmark.

**A-5. Stages dominated by unmodeled traits get a ranking with only a warning. Open; caveat added in f6d6389.**
Evidence: `unmodeled_trait` is not blocking. 210 ranked en stages have at least 50 percent of the threat in witch, eva, colossus, behemoth or sage enemies; 31 have 90 percent or more (RC-081-01: 92 percent). Acceptance criterion 6 is only partly met.
Why not fixed: whether to block (and above what share) is a scope decision; D-19 left it to M2 and nobody decided. Recommendation: block, or show "no ranking" above a share threshold.

**A-6. Rankings are very sensitive to the weights. Open (inherent to the heuristic).**
Evidence: step 4 table. Crowd control, range and max_same_role move lineup 1 on most sampled stages; the first slot is more stable.
Why not fixed: no ground truth to tune against until the benchmark is filled. Recommendation: fill the benchmark (H-2) before any claim that the defaults are good, and consider showing "near-ties" in the UI.

**A-7. Nothing is verified against the game; inputs are unpublished. Open (launch gates, human).**
Evidence: verified-in-game 0; benchmark 0 stages; site/data from dev-only bc-dataset zips at 5b30c99 (en, kr, tw 14.7.0; jp 15.0.0); bc-calc from a vendored wheel. Already listed in LAUNCH_CHECKLIST and PROGRESS "Blockers for launch".

### Minor

**B-1. Stack traces on unreadable input paths. Fixed in 6c3134c.** A missing `--weights` file (FileNotFoundError), a folder as `--weights` or as owned.json (IsADirectoryError). Now exit 3 with what, why and what to do. Test: `test_cli_unreadable_paths_exit_3_without_traceback`.

**B-2. NOTICE named the wrong bc-dataset commit. Fixed in 0f4b4d3.** It said 04eb5bc and that site/data was built from the fixture; both come from 5b30c99, site/data from the four zips. Test: `test_notice_names_the_bc_dataset_commit_behind_fixture_and_site_data`.

**B-3. Two ACCURACY labels too strong. Fixed in 0f4b4d3.** See step 6. Test: `test_accuracy_rows_carry_one_status_and_no_ported_second_source`.

**B-4. README data numbers outside claim markers. Fixed in 0f4b4d3.** "9 of its 18" and the level tiers.

**B-5. Model constants outside weights.yml. Open.** `(11 - wallet) / 10`, the economy mean, null chance as 100 percent, treasures at 300 and the level tiers are fixed in code; treasures and tiers are labeled modeled in ACCURACY. Criterion 3 partly met. Moving them is a feature change.

**B-6. Economy's cost half is still near zero. Open.** After A-1 the lowest stored cost is 1, from unit 673 (en name "ネコチーター", recharge 19998 frames). Whether that unit is a normal deployable cat is UNKNOWN (H-6).

**B-7. Site quick-list level above the cap is a warning, not an error. Open.** Spec section 9 says an override above the cap is an error; the CLI `--level` errors, the site's `unit/form=level` lines warn (same path as owned.json, D-37). DECISIONS I-8 proposed refusing it in the site.

**B-8. A user weights file is checked against its own min and max only. Open.** `weights.parse` compares each value with the file's own range, not the schema's. Local input only; low risk.

**B-9. weights.yml descriptions say "relative to the best scored form in the data". Open.** After A-1 the reference is the best scored deployable form. Changing the text means regenerating site/data/weights.json and its PROVENANCE hash from the full zips; left for the next site-data rebuild.

**B-10. CI does not install node. Open.** The parity test fails in CI without node (not silent). It relies on the runner image; FIRST_RUN_CHECKLIST item 1 already asks a human to confirm.

**B-11. No favicon. Open.** The browser's automatic `/favicon.ico` request returns 404 (same origin; harmless).

## Fixes made in this audit

| Commit | Finding | Test |
|---|---|---|
| 6c3134c | B-1 | tests/test_owned.py |
| 58ad00f | A-1 | tests/test_model.py `test_summon_only_forms_are_not_score_references` |
| 454bbb4 | A-3 | tests/test_contracts.py `test_bc_calc_is_never_resolved_from_a_package_index` |
| 0f4b4d3 | B-2, B-3, B-4 | tests/test_fixtures_honest.py (two tests); claims check |
| f6d6389 | caveat for A-4 and A-5 | caveat `threat-timing` in caveats.txt (deleting it fails `make claims`) |
| ed7c6a3 | A-2 | tests/test_model.py `test_crowd_control_needs_a_target_trait` |

Every fix was checked to fail its test without the code change, and `make verify` (also with `CI=true`) and `make ship-check` pass from a fresh clone of ed7c6a3.

## Needs a browser or a human

The wiki (battlecats.miraheze.org) is blocked from this sandbox. Ordered by impact; docs/HUMAN_VERIFICATION.md has the step-by-step format.

- H-1. **Lineup size.** Wiki page on lineups or the in-game Equip screen: confirm 2 rows of 5 slots and one form per unit. Record as golden cases `lineup_slots`, `lineup_rows`.
- H-2. **Benchmark.** Fill benchmarks/known_stages.yml with at least 20 stages from Miraheze strategy pages (revision links), then run `tools/benchmark.py`. Start with RS-000-00, L-000-00, EX-029-01 and RC-081-01.
- H-3. **Crowd control and target traits (A-2).** Special Abilities page, Freeze, Slow and Knockback sections: confirm they affect only enemies with the cat's target trait. Then compare in game: a cat that freezes only red enemies against a traitless enemy.
- H-4. **RS-000-00 timing (A-4).** In game or on the stage's wiki page: confirm Ms. Sign appears only after about 15 minutes, and compare the wiki's suggested cats with the README lineup.
- H-5. **RC-081-01 (A-5).** Read the stage's wiki page: which abilities do players use against the Nutcracker Witch? If witch killers dominate, block rankings on such stages.
- H-6. **Unit 673 (B-6).** Wiki unit page: is it a normal deployable cat with cost 1 and a very long recharge? If not, it should not set the cost reference.
- H-7. **RA restrictions.** In game, RA-025-09 and RA-050-09: confirm the "at most 10 cats on the field" rule (Stage_option.csv deploy limit 10).
- H-8. **Launch gates.** Publish bc-dataset and bc-calc, rebuild site/data from the published releases, switch `[tool.uv.sources]` to the bc-calc tag (LAUNCH_CHECKLIST step 2), and check the README pip install from a clean machine.


## Post-audit changes

After gate 2 (Andrew, 2026-11-04). Not part of the audit itself; made by the build session on Andrew's decisions.

| Finding | Decision | Change | Commit |
|---|---|---|---|
| A-5 | Block stages with 50% or more of the threat in unmodeled traits | Blocking warning `unmodeled_trait_majority` in model.py and model.js; stage index at default weights; en ranked stages 2,872 to 2,662; tests in tests/test_model.py and the parity suite (DECISIONS D-51) | c91caf1 |
| A-4 | No model change; keep the caveat until the benchmark can test a time weighting | The timing line is now in every result's not-modeled list, besides LIMITATIONS and HOW_IT_WORKS (D-52) | c91caf1 |
| A-6 | Mark near-ties | `close_call` on lineups and slots with `runner_up`, from the modeled weight `close_call_pct` (2.0) in config/weights.yml; CLI, JSON and site; labels only (D-53) | c91caf1 |
| B-9 | (with the rebuild) | Weight descriptions corrected; site/data rebuilt; schemas 0.3.0 (D-54) | c91caf1 |

| (relabel) | battlecatsinfo is not a second source (its developer, https://github.com/battlecatsinfo/battlecatsinfo.github.io/issues/50) | Inputs bc-dataset b584f08 and bc-calc fb48e7f; wheel rebuilt from the moved v0.1.0 tag; fixture recut and site/data rebuilt; every BCU-plus-battlecatsinfo status single-source (cross-checked\* 0, single-source 27); NOTICE and README credit battlecatsinfo (中文網) as a consistency check (D-55) | see git log, 2026-11-06 |
| (minor) | Plain words on results | The spawn-time line in "Not modeled" explains the effect for players and points to docs/DECISIONS.md (D-56) | same |

Acceptance criterion 6 is now met for stages dominated by unmodeled traits; unlinked families stay ranked with a warning (D-25). Criterion 3 stays partly met (B-5). `make verify` (also with CI=true) and `make ship-check` pass from a fresh clone after these changes.
