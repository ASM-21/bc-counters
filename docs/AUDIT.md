# Delta audit 4: bb48e01..HEAD (the held-out read)

Independent audit, 2026-12-01, by a session that did not build the repo, of the five commits after bb48e01: 28db0f3 (copy the 2026-11-30 readings; skip records may carry a note), 651fb76 (fill the held-out set, `tools/held_out_read.py`), beb01fc (score it, claims and docs), 50b85bc (wiki checks as evidence, D-79, D-80) and f496ac1 (PROGRESS). Every "done", "verified" and "agrees" in those commits was treated as unverified and rechecked from the inputs. No network was used; the wiki pages themselves could not be read.

## Summary

**Verdict: ship as v0.x beta after the listed fix d4-1 (a wording and claims change that needs Andrew's or the orchestrator's decision).** The held-out set and its skip list are exactly what the 2026-11-30 reading and the pre-registered rule give, the capture is the original byte for byte, and every held-out number in README, ACCURACY, BENCHMARKS, CHANGELOG, D-79 and PROGRESS follows from the code. The headline ("every mode beats chance; the typical collection leads by only a few cats; this shows the scoring leans the way the pages do, not that the lineups are good") holds under every variation tried. What it leaves out: a list of the cats the wiki links most often, with no stage information at all, recovers about twice as many of the held-out cats as any mode of the tool (d4-1).

| Severity | Found | Fixed here | Left open |
|---|---|---|---|
| blocker | 0 | 0 | 0 |
| major | 0 | 0 | 0 |
| minor | 2 | 0 | 2 |
| info | 4 | 0 | 4 |

No code defect was found, so no fix commit was made; the only commit of this audit adds this section and updates docs/PROGRESS.md.

## Checks and results

| Check | Result |
|---|---|
| `make verify` and `make ship-check` (with PYTHONPATH=src and a Python that has the vendored bc-calc wheel), in the working tree and in a fresh clone of f496ac1 | all pass: ruff clean, 441 passed, 3 skipped, node 6 pass, schemas 14 and 109 files, data dictionary current, claims 146 markers and 13 caveats (two unused producers, warnings only, as before), 6 examples, site offline, social preview; "ship-check: ok, ready to ship" |
| (c) Capture identical to the original | `cmp` of benchmarks/captures/2026-11-30-heldout-read.json against the suite orchestrator's original captures/2026-11-30-heldout-read.json: identical; both sha256 f1c7d563...256ff, as benchmarks/captures/README.md states; the suite folder's git log shows 6f0603d as the commit of that file. docs/inputs/WIKI_CHECKS_2026-11-30.md is also identical to the suite's 2026-11-30-wiki-checks.md |
| Candidates untouched | benchmarks/held_out_candidates.yml up to `skipped:` is byte-identical to bb48e01; only the `skipped` list grew |
| (a) Order | Own script (no repo tool imported, no randomness, so no seed): the 61 records cover exactly candidates 1 to 61 of the committed order, each once; the passed and skipped lists are each in draw order; the 20th pass is candidate 61, the last one read; nothing past it is recorded |
| (b) Entries and skips | The same script rebuilt every entry and skip from the capture alone: held_out_stages.yml's 20 entries equal the 20 passes in order; every page title equals the stage name in the candidates file; each of the 147 cat titles maps to exactly one unit by first-form name and rarity (split at the last `_(`, a different parser from the tool's regex), and no title's name also matches another unit or form; every `wiki_url` equals the title and revision encoded; every skip's reason, link (null when the record has no page) and date equal the capture. 27 no_page, 13 no_cat_link, 1 no_match, 0 no_strategy_section. Nothing is invented: the only text not in the capture is the fixed `checked_by`, `notes` and RA-067-06's note, all of which say what they are |
| Hand re-derivation, 20 of 20 entries | Each entry printed with the en first-form name and rarity code of every unit ID and read against the capture's titles (for example RS-152-02: 149 Mer-Cat 2, 41 Salon Cat 2, 152 Figure Skating Cats 3, 50 Bishop Cat 2, 52 Shaman Cat 2, 33 Kotatsu Cat 3; RS-217-00 includes 491 Rei Ayanami (???) 3 and 67 Li'l Gau 2; RS-138-00 includes 622 Jagando Jr. 1; RS-153-00: 1 Tank Cat 0, 41 Salon Cat 2). All match |
| (d) Numbers | Own overlap and chance arithmetic over the engine's lineups (the ranking engine is the thing under test and was not reimplemented): own everything 10 of 147, typical 14, typical plus Uber 10; stages with at least one 7, 9, 8; chance 2.71, 3.19, 2.70; recommended units scored 122, 94, 119 (not 25, 53, 28); median rank top 39.1, 25.1, 39.5 percent; three longest lists 25 + 23 + 23 = 71. All equal the docs. D-79's tail probabilities checked exactly (per-stage hypergeometric, convolved): P(>= 14) = 2.4e-6 typical, P(>= 10) = 3.3e-4 for the other two |
| Commit identities | all five commits: author and committer Andrew Morrissey, 77601626+ASM-21@users.noreply.github.com |
| Legal and content | No binary or asset in the delta. The capture holds page titles, revision numbers and cat page titles only; WIKI_CHECKS_2026-11-30.md holds short facts (crown counts, "Summon 18 ... Spirit of ...", version numbers, "Japanese exclusive") and jp stage names, no prose. No wiki text in the benchmark files |
| D-79, D-80, PROGRESS | Each statement checked: counts, order, mapping, encoding of `&`, the RA-067-06 gap, the results and their reading, the tail probabilities; star_count 2 and the multi_crown warning for RS-343-00, RS-380-00, RC-087-00 and RND-005-02 in site data; 838, 839, 855, 860 and 875 in config/summon_units.yml. PROGRESS's "not audited" and its open items are accurate. D-79's "the same mapping as the first set" was not rechecked (the first set stores no titles) |

## Trying to break the headline claim

Script: the engine's lineup 1 per stage and mode, with my own counting. Seed 4 for the bootstrap and the null simulation.

| Analyst choice | Variation | Result | Changes the conclusion? |
|---|---|---|---|
| Stop at 20 | First 10, 15, 19 entries | typical 7, 10, 14; own 5, 7, 10; uber 5, 7, 10 | No: same order, all above chance |
| Any single stage | Leave one stage out, each of 20 | typical still leads both other modes every time | No |
| Lead of typical over own everything | Bootstrap over stages, 5,000 resamples | typical ahead in 87% | Consistent with the docs: 20 stages cannot separate the modes |
| Chance method | Random 10 from the units the model can field on that stage (restrictions applied) instead of all scored units | 3.04, 3.33, 3.03 (was 2.71, 3.19, 2.70); simulated tail P <= 0.0005 in every mode | No |
| Skip reasons | RA-067-06 (no_match, no recorded page) passed instead | RS-153-00 would leave the set; it holds 0 hits in every mode, so the result moves only by RA-067-06's unknown list | Not checkable; small |
| Skip reasons | The 27 no_page and 13 no_cat_link calls | Not checkable from here; they decide which stages are in the set | Unknown (d4-2) |
| Title to unit matching | Any-form name match, other parser | identical IDs | No |
| Duplicate stage names | Same name, base hit points and width elsewhere in the index | EX-054-00 (3 others), RS-217-00, RS-096-00, RB-010-00 (1 each): profiles identical, none in the first set | No (d4-i2) |
| Baseline | The 10 cats linked most often on the first set's pages, restricted to those the model can field on the stage | 26 of 147 in every mode; leave-one-out counts from the held-out pages themselves: 27 to 28 | **Yes, for how the result reads** (d4-1) |

## Findings

**d4-1, minor, closed 2026-12-04 by D-81 (the baseline is reported and README and BENCHMARKS say the tool trails it; not re-audited).** A fixed list of commonly linked cats beats every mode of the tool on the held-out set. Evidence: ranking units by how many first-set pages link them (benchmarks/known_stages.yml, which played no part in the held-out pages), dropping units the model cannot field on the stage, and taking the first 10, gives 26 of the 147 held-out recommended cats in "lineup 1", against the tool's 14 (typical), 10 and 10. BENCHMARKS says plainly that "no stronger baseline ... has been tested", which was true and is honest, and the headline only claims the scoring leans the way the pages do. But a reader who sees "beats chance, several times the chance level" will likely take the tool to be adding stage-specific value; on this benchmark it recovers about half what a stage-blind popularity list does. Reproduce: for each held-out entry, the eligible set is `{c["unit"]["unit_id"] for c in model._candidates(...)[0]}` with the benchmark's settings and mode; rank first-set link counts (ties by unit ID), keep eligible units, take 10, count recommended IDs among them. Not fixed: adding a baseline is a new benchmark mode with new claims (scope), and how to word it is Andrew's call. Recommended before going public: add the popularity baseline to tools/benchmark.py with a claim, and say in README and BENCHMARKS that the tool's lineup 1 recovers fewer wiki-linked cats than a list of the most commonly linked ones.

**d4-2, minor, open (needs a human with a browser).** The held-out composition rests on page facts the repo cannot check: 27 no_page and 13 no_cat_link calls, the base hit points and width match of every pass (the reading records the outcome only), and each Strategy section's cat links. The reading is internally consistent and the tool refuses any disagreement with the candidate list, but nobody has compared it with the pages. Two candidates hint at the name rule's limits: RA-067-06 "Intro to Raft-Making" and RS-392-01 "Memories of Summer" each share their name with another stage of different hit points or width, so the page found may be the other stage's (RA-067-06 is no_match, consistent with that; RS-392-01 is no_cat_link, where no_match may be the truer reason; either way the stage is skipped, so the set does not change). Suggested: open five revision links at random (with a recorded seed) from the entries and five no_page candidates by name, compare, and record the result; and get RA-067-06's title and revision from the reader.

**d4-i1, info.** tools/held_out_read.py says TITLE_SAFE holds the characters MediaWiki's wfUrlencode leaves unencoded, and includes `'`; MediaWiki percent-encodes `'` as %27. No committed stage link contains an apostrophe, and either form opens the same page, so nothing changes.

**d4-i2, info.** The draw population counts reruns of one stage as separate stages (EX-054-00 has three identical copies elsewhere), so such stages are more likely to be drawn. No copy is in the first set, so the held-out property holds.

**d4-i3, info.** The skip-record invariant "null link with a page found means a note says why" is stated in the schema description but not enforced by the schema or `preregistration_problems`; for this reading it is enforced by `held_out_read.py`'s equality check (a hand edit of the skips fails `make verify`).

**d4-i4, info.** `test_a_reading_is_written_once` runs `--write` against the committed files and relies on the guard to refuse; if the guard broke, the test would rewrite the working tree before failing. Harmless today.

## Needs a human

1. d4-1: decide whether to add the popularity baseline and how the README should word the benchmark (Andrew).
2. d4-2: spot-check the reading against the pages; ask the reader for RA-067-06's title and revision.
3. OQ-20 (RS-343-00 crowns, in game), unchanged by this audit.

# Delta audit 3: d4e3bb8..HEAD, before going public

Independent audit of the two commits after delta audit 2's head d4e3bb8: e22c9a9 (fill with the next best, no-name allow-lists, owned mode, JSON credit, late-only blocks, held-out benchmark plumbing, schemas 0.5.0, site data rebuilt) and a7da6c1 (D-59 addendum, D-71 to D-77, docs). They follow Andrew's decisions of 2026-11-26 (E-1, E-10) and the orchestrator's defaults (E-8, E-9, E-11, E-12). Run on 2026-11-27 (UTC) by a Claude Code subagent that did not build or audit this repo; every "done" and "passes" was treated as unverified, and docs/DECISIONS.md was read after the checks. Plus a public-readiness sweep of the whole repo. Scratch work is in the audit's scratch folder outside the repo (`audit3-bc-counters/`): `scripts/hand.py` (a hand ranking from the zip rows), `scripts/rederive3.py`, `scripts/stages_hand.py`, `scripts/check_units.py`, `scripts/tool_scan.py`, `scripts/site_check.cjs`, outputs in `out/`.

## Summary

**Verdict: push public after the held-out read.** The fixes below are committed; nothing in d4e3bb8..HEAD is wrong in what a player sees. The fill rule, the no-name block, the mode line, the late-only block and the JSON credit do what D-59 and D-71 to D-74 say, in Python, JavaScript, the CLI, JSON and the site, and 29 of 29 re-derived outputs match a hand ranking built from the zip rows. The defects were in public-readiness (build-machine paths, a quick start a stranger could not run, a stale launch checklist), one stale sentence in HOW_IT_WORKS and two statements in the decision log. The held-out benchmark set is still empty, as it should be until the wiki pages are read; the launch gates in docs/LAUNCH_CHECKLIST.md (published bc-dataset and bc-calc, site data rebuilt from them, the wheel rebuilt) still apply.

| Severity | Found | Fixed here | Left open |
|---|---|---|---|
| blocker | 0 | 0 | 0 |
| major | 0 | 0 | 0 |
| minor | 6 | 5 | 1 |

## Checks and results

| Check | Result |
|---|---|
| Fresh clone of a7da6c1: `make verify`, `CI=true make verify`, `make ship-check` | all pass: ruff clean, 419 passed, 3 skipped (two bc-template-only ship-check tests, the dev-zip test), node 6 pass, schemas 13 and 108 files, data dictionary current, claims 105 markers and 13 caveats, 6 examples, site offline, social preview; "ship-check: ok, ready to ship". With `BC_DATASET_RELEASE_ZIP` set to the en zip, the dev-zip test passes |
| site/data against the four f48d1eb zips | `tools/build_site_data.py --check` with all four: 87 of 87 files current. Against d4e3bb8, every stage profile in every region is identical except the new `no_named_unit_allowed` warning (en 27, kr 27, tw 22, jp 0) |
| Unit profiles by hand | hp and damage at every tier (7,361 tiers), traits, crowd control, cost, range, target traits, deployable flag and name of all 1,230 scored en forms match the hand implementation from the zip rows |
| Fill with the next best (D-71) | Every lineup of every ranked stage in all four regions, both modes (tool scan): no lineup holds a unit twice; over-limit slots always come after the within-limit ones. en: 29 stages short in each mode, exactly the stages whose rules leave fewer than 10 eligible named, scored units (hand count from the zips), each lineup holding all of them; 674 (own everything) and 1,464 (typical) slots over the limit, as D-71 says. Each over-limit pick in the re-derived sample is the highest gain (score plus coverage bonus) among all cats left. The over mark is in JSON (`over_role_limit`, required by the schema), the CLI (a line under the slot) and the site (the slot summary and its first lines); the weak point counts the slots. Without the fallback the Python tests, the parity test and the JS test fail |
| No-name allow-lists (D-72) | By hand from the zips: 27 en stages leave no named deployable unit (RC-078, RC-179 to RC-182, RC-203); 22 are blocked by it alone; en ranked stages 2,879 (hand and tool, also the README table). The allow-lists are 249 to 256, 434 and 567 (RC-078), 626 to 628, and 701 to 704; none has an en name |
| Owned mode (D-73) | The "Cats:" line is the third line of every CLI text result, `owned.mode` is in every JSON result (schema enum, required), and the site prints the line after the heading, also for a result opened from a shared link (the link carries the mode). Saved results are the JSON (`--json`); the site has no save |
| Late-only blocks (D-59 addendum, E-11) | 0 stages in any region have an alien or starred enemy only in late filler (hand); no stage's warnings changed except D-72's. `test_late_only_alien_still_blocks_the_stage` fails without the change |
| JSON credit (D-74) | `data_credit` equals fieryhenry's sentence as bc-dataset D-57 records it, required and `const` in the schema, in every result (CLI JSON and the site's result object) |
| Held-out benchmark (D-75) | The empty file prints "0 stage(s) listed; nothing to compare yet" and the claim producer gives "not scored yet: the held-out file lists 0 stages" in README, ACCURACY and BENCHMARKS; nothing is invented. A SYNTHETIC held-out file is scored in three modes with chance levels; a file repeating the first set stops the tool with exit 2. First set: typical 9 of 91 (RA-036-03 gains one recommended cat, every other stage unchanged against d4e3bb8), own everything 1, typical plus Uber Rare 1 |
| Site, headless Chromium, 360 and 1280 px, light and dark | RH-008-00 with the typical collection (keyboard only: search, Tab, Enter, arrow key to the mode, Enter): the mode line and 4 slots marked "(over the role limit)" at 16 px, contrast 14.1 to 17.4; opening a slot by keyboard shows "Over the role limit: ..." among its first lines; 3 px focus outline on every control and on the slot summary; no horizontal scroll with RH-008-00, with RC-179-00 (the new warning, no lineup) or before; a shared link reruns with the mode line and 12 marks; 23 requests, all to the page's own origin; no console errors |
| Commit identities | all 56 commits up to a7da6c1, and the audit's: Andrew Morrissey, 77601626+ASM-21@users.noreply.github.com |
| Public text | non-affiliation sentence verbatim in README, NOTICE and the site footer; docs/TAKEDOWN.md plain and reachable from the README; fieryhenry's credit in README, NOTICE, the site footer (both links), the CLI's last line and JSON; no secrets, personal data beyond the identity block, or employer. Build-machine paths: d3-1 |

## Re-derived outputs

Seed **20261127**, `scripts/rederive3.py`: the ranked en stages shuffled with the seed; the first five whose lineup 1 holds over-limit slots in each mode, RH-008-00 (D-71's test stage), three of the 22 no-name stages and two of the 29 short stages drawn with the same generator. The hand side reads only the f48d1eb en zip's CSV rows (stages, spawns, enemies and their abilities, maps, restrictions, unit groups, units, form stats and abilities, names) and implements bc-calc's documented rules (level multiplier 0.8 plus each level's growth over 100, round half up, treasure factor 2.5 truncated, Strong 1.5, Massive 3, Insane 5 truncated after each, Metal hits 1) and HOW_IT_WORKS steps 2 to 4 and 6 (late filler, threat shares, the five score parts against the fixed references, the role rule, fill with the next best, alternatives, lineup values, the blocks). The only tool-side input is bc-calc's per-form `scored` flag. For each ranked stage it compares lineup 1 slot by slot with the over flags, the three lineups' members and over flags, lineup 1's value, the weak points, no repeated unit, and that every over-limit pick had the highest gain left; then one over-limit slot's tier, roles, reasons and numbers.

**Result: 29 of 29 match.** (`*` marks a slot over the role limit.)

| # | Output | Hand result | Match |
|---|---|---|---|
| 1 | RA-060-08, own everything, lineup 1 | 731/1, 275/2, 437/2, 468/2, 614/1, 673/0, 92/2, 685/1, 1/2, 188/2*; value 7.958 | yes |
| 2 | RA-060-08 slot 10, 188/2 Savior Mystica CC | hp 25500, damage 40083.64, cost 3800, range 690 over 100%, anti-black | yes |
| 3 | RA-063-05, own everything | 333/1, 844/1, 437/2, 505/2, 466/1, 673/0, 92/2, 1/2, 700/1, 462/2*; 8.664 | yes |
| 4 | RA-063-05 slot 10, 462/2 Metafilibuster | hp 34000, damage 33984.39, cost 2500, range 575 over 100% | yes |
| 5 | RS-327-05, own everything | 318/1, 439/2, 711/1, 721/1, 13/0, 343/0, 141/0, 138/2, 604/0*, 183/2*; 16.613 | yes |
| 6 | RS-327-05 slot 10, 183/2 Cat Kart P | hp 6630, damage 3.00 (metal), cost 340, range 320 over 100% | yes |
| 7 | RS-210-02, own everything | 844/1, 34/2, 711/1, 731/1, 35/2, 437/2, 343/0, 120/1, 673/0, 168/1*; 10.335 | yes |
| 8 | RS-210-02 slot 10, 168/1 Asilan Pasalan | hp 18700, damage 5660.00, cost 3000, range 750 over 100% | yes |
| 9 | RA-057-12, own everything | 731/1, 861/1, 326/1, 844/1, 517/0, 120/1, 581/0, 673/0, 437/2*, 439/2*; 11.033 | yes |
| 10 | RA-057-12 slot 10, 439/2 Almighty Chronos | hp 51000, damage 39081.00, cost 2700, range 450 over 100% | yes |
| 11 | RA-060-08, typical | 151/2, 437/2, 127/2, 834/1, 92/2, 685/1, 1/2, 656/0, 343/0*, 679/0*; 7.221 | yes |
| 12 | RA-060-08 slot 9, 343/0 Slug Jockey Cat | hp 10200, damage 1020.00, cost 420, range 210 over 98.5% | yes |
| 13 | RA-046-08, typical | 442/2, 437/2, 35/2, 141/0, 239/1, 343/0, 120/1, 462/2*, 122/2*, 172/2*; 10.128 | yes |
| 14 | RA-046-08 slot 10, 172/2 Schoolbus Nyandam | hp 27200, damage 23460.00, cost 2900, range 551 over 100% | yes |
| 15 | RA-063-05, typical | 442/2, 437/2, 462/2, 343/0, 92/2, 1/2, 700/1, 716/1, 35/2*, 120/1*; 7.868 | yes |
| 16 | RA-063-05 slot 10, 120/1 Healer CC | hp 3060, damage 16.99, cost 200, range 160 over 100% | yes |
| 17 | RS-327-05, typical | 13/0, 604/0, 183/2, 191/2, 343/0, 141/0, 689/0, 172/2, 132/1*, 10/1*; 14.371 | yes |
| 18 | RS-327-05 slot 10, 10/1 Drunken Master Cat | hp 15300, damage 3.00, cost 1500, range 300 over 100% | yes |
| 19 | RS-210-02, typical | 678/0, 35/2, 437/2, 141/0, 239/1, 343/0, 120/1, 689/0*, 172/2*, 39/2*; 9.742 | yes |
| 20 | RS-210-02 slot 10, 39/2 iCat | hp 20400, damage 6630.00, cost 550, range 180 over 82.6% | yes |
| 21 | RH-008-00, typical (6 cats at d4e3bb8, value 5.936) | 545/2, 343/0, 437/2, 141/0, 120/1, 581/0, 689/0*, 329/2*, 808/1*, 35/2*; 9.872 | yes |
| 22 | RH-008-00 slot 8, 329/2 Easter Egg Cat | hp 6460, damage 566.32, cost 380, range 250 over 100% | yes |
| 23 | RC-203-02 (E-8) | not ranked: `no_named_unit_allowed` only, 0 eligible named units; no lineup | yes |
| 24 | RC-203-01 (E-8) | same | yes |
| 25 | RC-181-01 (E-8) | same | yes |
| 26 | RS-331-01, typical (short) | 651/0, 696/0, 650/0, 735/0, 652/0*: the stage's 5 eligible units; "Only 5 of 10" | yes |
| 27 | RS-331-01 slot 5, 652/0 Chalkboard Eraser Cat | hp 4250, damage 35.00, cost 100, range 110 over 33.3% | yes |
| 28 | RS-332-00, typical (short) | 735/0, 696/0, 651/0, 650/0, 652/0*; 3.879 | yes |
| 29 | RS-332-00 slot 5, 652/0 Chalkboard Eraser Cat | range 110 over 86.4% | yes |

## Findings

### Minor

**d3-1. Build-machine paths in tracked files. Fixed in 41890fd.** docs/inputs/bc-dataset/PROVENANCE.json named the four dev-only zips by absolute scratch paths; docs/inputs/bc-calc/PROVENANCE.json and vendor/bc-calc/PROVENANCE.json named the local suite folder by path; RECON, STAGE1_REPORT and three earlier sections of this file named scratch folders by path (in this file only those paths changed). bc-calc, bc-dataset and bc-changes had already removed theirs. Now file names and "a scratch folder outside the repo". Tests: tests/test_public_ready.py `test_no_tracked_file_names_a_path_or_session_of_the_build_machine`, `test_dev_only_zips_are_named_by_file_name_only` (both failed before). Git history keeps the old paths (Andrew's decision of 2026-11-26).

**d3-2. The README quick start failed for a stranger. Fixed in 7d232cd.** It said "`uv sync` once" and then `python -m bc_counters ...`; in a fresh clone that runs the person's own Python: "No module named bc_counters". No clone command was given, and the install section's example used `--data site/data`, which a pip install does not bring. Now a setup block (clone, cd, uv sync, activate; Windows and `uv run` named) and a line saying a pip install passes a release zip with `--dataset` (checked: 18 s for RR-000-00 with the en zip). Test: `test_readme_quick_start_sets_up_the_environment_before_the_first_command` (failed before).

**d3-3. docs/LAUNCH_CHECKLIST.md did not match the state. Fixed in 54eb204.** Item 4 still said delta audit 2 "lists E-1 and E-8 to E-12 as open" and did not name the held-out set. Test: `test_launch_checklist_matches_the_audit_state` (failed before).

**d3-4. HOW_IT_WORKS named the wrong trait in the worked example. Fixed in 38d10f3.** "Its large bonus against traitless enemies, which are most of this stage's threat": on RS-000-00 the threat is floating 67 percent and traitless 33, and Dawnbringer Izanagi's bonus is against floating (459000 against 91800, the README's own reasons). Written for the Stage 2 example (Dark Lord Zeus) and left when the example changed; outside d4e3bb8..HEAD, found by the sweep. Trait and share are now claim markers. Test: `test_worked_example_names_the_trait_the_first_pick_covers` (failed before).

**d3-5. Two statements in the decision log. Fixed in c8e65a6 (correction lines).** D-71: "Lineup values ... are unchanged" holds for the rule, not for the values of lineups that were short (RH-008-00 typical: 5.936 to 9.872). D-72: RC-078's allow-list is 249 to 256, 434 and 567, not 249 to 254. Tests pin the corrected statements (docs only; they pass before and after).

**d3-6. The held-out sample cannot be reproduced from the repo. Resolved after this audit (DECISIONS D-78; see "Post-audit changes" below).** D-75, BENCHMARKS and the held-out file name the seed (20261126) and the population ("en stages the tool ranks, not in the first set") but not the drawing method or the 20 drawn stage IDs, so nobody can check that the entries are the seeded draw and not a choice made after seeing results, which is the point of a held-out set. Recommendation, before the wiki read: commit the 20 drawn stage IDs (or the draw: population order, generator, sample size) and a test that every held-out entry is one of them. Not fixed here: the draw belongs to whoever reads the pages, and a second draw here could disagree with it.

Observations, not findings: an alternative lineup that leaves out a unit of lineup 1 on a stage with exactly 10 eligible units says "Only 9 of 10 slots could be filled from your cats" (the left-out cat counts as unavailable; worded so before d4e3bb8); the `no_named_unit_allowed` message assumes the cause is names, and a stage that allowed only named summon-only cats would get the same text (0 stages in any region); jp has 51 short first lineups per mode (not claimed anywhere); the claims tool warns that the `example-weak-points` and `golden-schema-json` producers are unused (before d4e3bb8 too).

## Fixes made in this delta audit

| Commit | Finding | Test |
|---|---|---|
| 41890fd | d3-1 | tests/test_public_ready.py `test_no_tracked_file_names_a_path_or_session_of_the_build_machine`, `test_dev_only_zips_are_named_by_file_name_only` |
| 7d232cd | d3-2 | tests/test_public_ready.py `test_readme_quick_start_sets_up_the_environment_before_the_first_command` |
| 54eb204 | d3-3 | tests/test_public_ready.py `test_launch_checklist_matches_the_audit_state` |
| 38d10f3 | d3-4 | tests/test_contracts.py `test_worked_example_names_the_trait_the_first_pick_covers` |
| c8e65a6 | d3-5 | tests/test_model.py `test_role_cap_then_fill_with_the_next_best`, `test_allow_lists_with_no_named_unit_in_the_real_data` |

No ranking, score, site data file or benchmark number changed. `make verify` (also with CI=true) and `make ship-check` pass from a fresh clone of the head that adds this report.

## Open items

- E-10: the 20 held-out entries stay open until the wiki read (benchmarks/held_out_stages.yml); then `make claims`, and only then cite the typical-collection comparison as more than in-sample. Do d3-6 first.
- d3-6: commit the held-out draw before reading the pages.
- Unchanged from earlier audits and D-77: A-6, A-7, H-8, B-5 to B-8, B-10, and the launch gates (published bc-dataset and bc-calc, site data rebuilt from them, the wheel from bc-calc's final tag, the v0.1.0 tag the README's pip line names).
- Needs a person: everything under "Needs a browser or a human" in delta audit 2 below, and a look at RH-008-00's filled lineup against its wiki page (D-71 now fills it with four over-limit cats).

## Post-audit changes

After delta audit 3. Its last audited head is a0a90cb (the commit that added the report above). Not audited: the commits below were made by the build session on the orchestrator's requests of 2026-11-27 (before the wiki read) and 2026-11-30 (the read and the wiki checks).

| Finding | Decision | Change | Commit |
|---|---|---|---|
| d3-6 | Pre-register the held-out set (orchestrator, for Andrew) | benchmarks/held_out_candidates.yml: the 80 candidates drawn with seed 20261126 (reproduced 80 of 80 from the committed stage index), the draw and selection rules in words, the index's sha256, and an empty `skipped` list; schema held_out_candidates.schema.json; `tools/benchmark.py` gains `draw_candidates`, `--write-candidates` (writes once) and a gate that refuses held-out entries outside the draw or out of order; tests for the fresh draw, the order rules and the gate; README, ACCURACY and BENCHMARKS say the set is fixed and not read yet (D-78) | the commit that adds this table |

| E-10 | The wiki read of the candidates (orchestrator, 2026-11-30) | benchmarks/held_out_stages.yml: 20 entries; benchmarks/held_out_candidates.yml: 41 skips; the reading copied into benchmarks/captures/ with its provenance; `tools/held_out_read.py` derives both and checks them (tests/test_held_out_read.py); skip records may carry a `note` (RA-067-06 has no recorded revision); `make claims` fills the held-out result; BENCHMARKS says what it shows and does not (D-79) | the commits from 28db0f3 to the one that adds this row |
| HUMAN_VERIFICATION 11, 12; delta audit 2 "Needs a browser" items 2 and 3 | Record the wiki checks of 2026-11-30 as evidence (orchestrator) | docs/inputs/WIKI_CHECKS_2026-11-30.md; HUMAN_VERIFICATION steps 11 and 12, ACCURACY source column, OQ-17 and new OQ-20 (RS-343-00: page 1 crown, data 2); no data or ranking change (D-80) | the commit that adds this row |

Open after this: OQ-20 (RS-343-00's crowns, in game), the RA-067-06 revision the reading did not record, and the items listed above. A delta audit should check that the candidates equal a fresh draw, that the gate refuses an out-of-order or foreign entry, and that every candidate before the last entry is either an entry or a recorded skip with a reason the page supports: from this sandbox only the copied reading could be checked against the candidate list (it agrees in full), not the pages themselves.

# Delta audit 2: 8141947..HEAD (live data)

Independent audit of the commits after the last audited head 8141947 (d2e3a4b, 75db059, 91fe829, f777050, aab0679, 786d354, 376114b, 310e2e2, d5ff207): close calls between different cats only, typical-collection mode, the late filler rule, the wiki golden cases and 20-stage benchmark, Andrew's answers on D-59 to D-61, and the rebuild on bc-dataset f48d1eb (en, kr, tw 15.6.1, jp 15.7.2; D-65 to D-70). Run on 2026-11-25 and 2026-11-26 (UTC) by a Claude Code subagent that did not build or audit this repo. Every "done", "verified", "matches" and "passes" was treated as unverified; docs/DECISIONS.md and docs/PROGRESS.md were read only after the checks. The earlier audit text follows this section unchanged.

Scratch work is in a scratch folder outside the repo (`delta-bc-counters/`): `scripts/rederive.py` (seeded re-derivation from the zips), `scripts/bench_analysis.py` (benchmark recount, baselines, variations), `scripts/late_block.py` (late filler against blocking warnings), `scripts/short_lineups.py` and `scripts/nolineup.py` (lineup sizes), `scripts/build_nolate.py` and `scripts/example_vary.py` (late filler switched off), `scripts/site_check.cjs` (Chromium), outputs in `out/`.

## Summary

**Verdict: ship after the listed fixes**, as v0.x beta, behind the launch gates already in docs/LAUNCH_CHECKLIST.md (published bc-dataset and bc-calc, site data rebuilt from them, the bc-calc wheel rebuilt from its final tag). The fixes are committed. The rebuild is clean: site/data is byte-identical to a fresh build of the four f48d1eb zips, the fixture recuts identically, the golden cases kept their meaning, and 32 of 32 re-derived outputs match. What the delta adds that a player sees was mostly right; the defects were in what the results and docs say about themselves.

| Severity | Found | Fixed here | Left open |
|---|---|---|---|
| blocker | 0 | 0 | 0 |
| major | 1 | 0 (its wrong text fixed; the behaviour is open) | 1 |
| minor | 11 | 6 | 5 |

Top risks:
1. **Lineups with empty slots (E-1).** On 405 of 2,879 en stages with a lineup (own everything) and 596 (typical collection), lineup 1 holds fewer than 10 cats although hundreds of eligible cats are left: almost every candidate's main role is "long range", and `max_same_role` (4) caps it. Players were told their collection ran out; that text is fixed, the empty slots are a model choice for Andrew.
2. **The benchmark's "more than chance" rests on the typical-collection definition (E-10).** 8 of 91 holds against every weight moved by 20 percent, other level tiers and wallets, leaving out any one stage, switching the late filler rule off (6 of 91) and a stricter stage-by-stage chance level (2.30, P = 0.002). It does not hold if Uber Rare cats are in the collection (1 of 91, chance 1.68). The mode was defined after the own-everything result on the same 20 stages, and nobody has reviewed the entries.
3. **Still nothing checked in the game.** verified-in-game 0; the golden cases and the benchmark are wiki readings through the orchestrator; the summon list for 15.6.1 rests on 14.7.0 files carried over and on battlecatsinfo alone for 838, 839, 855, 860, 875 (jp also 876).

## Checks and results

| Check | Result |
|---|---|
| Fresh clone of d5ff207: `make verify`, `CI=true make verify`, `make ship-check` | all pass: ruff clean, 402 passed, 3 skipped (two bc-template-only ship-check tests and the dev-zip test), node 5 pass, schemas 13 and 106 files, claims 83 markers and 12 caveats, 6 examples, site offline, social preview; "ship-check: ok" |
| Dev-only zips | sha256 of all four equal docs/inputs/bc-dataset/PROVENANCE.json and each SHA256SUMS. The dev-zip test passes with the en zip (5,473 stages, 54,013 spawn lines, fixture recut identical); it is written for en only, so jp, kr and tw fail its en counts by design |
| site/data against the four zips | `tools/build_site_data.py --check` with all four: 87 of 87 current; a real build into scratch and `diff -r` against site/data: identical |
| Fixture recut | the 14.7.0 cut (at 8141947) and the 15.6.1 cut have equal rows in all 15 tables except three names (enemy 51 Gory Black to Gory Dark; unit 16 forms 1 and 2 MONEKO to Moneko), as D-65 says |
| Golden cases | 7 of 7 pass on the fixture and on the full en 15.6.1 zip. No case changed meaning when re-pinned: the five stages' spawn rows are the same in both cuts and the expected values did not change. The new guard works: a version mismatch or a stage missing from the fixture is "skipped", and the test fails on any skip. One note was false (E-5) |
| Late filler (D-59) | 3,808 en stages have a line left out (D-69 says 3,808); 3,814 of the 3,830 late lines start at exactly 27,000 frames, 3,727 of them enemy 21. In all four regions, 0 stages lose an alien or starred block through the rule (E-11) |
| Changed with the live data | RND-005-02, RS-343-00 and RS-380-00 were ranked at 8141947 and are multi-crown (2 crowns, 100 and 150 or 120 percent) now, in the zips' stage_maps and in the tool |
| Summon list (D-66) | config/summon_units.yml matches D-66; ACCURACY labels the carried-over units and the battlecatsinfo-only units single-source with the right sources; the line players see on every result did not (E-2) |
| Credit (D-67) | the sentence is exact in README, NOTICE, the rendered site footer (both URLs linked), the last line of every CLI text result, and the notes of site/data/PROVENANCE.json and the fixture's PROVENANCE.json. `--json` results carry `source_name` and `source_repo` only, as D-67 records (E-12) |
| Fresh clone of c435e82 (after the code fixes) | all three pass: 410 passed, 3 skipped, node 6 pass, claims 88 markers and 12 caveats |

**Python and JavaScript.** The runner-up change (D-57) was traced by hand for the orderings that could break it (a better form of the current best's unit, a new best of another unit, ties): the runner-up is always the best gain among other units. The parity suite passes after each fix here, and both new JS tests fail without the change.

**Site.** A fresh clone of 8c1adfa served locally, headless Chromium at 360 and 1280 px, light and dark: `lang="en"`; no horizontal scroll before results, with a typical-collection result for RS-000-00 and with the blocked RC-081-01; every control in tab order shows the 3 px focus outline, and the three footer links show Chromium's default focus ring (checked in a screenshot); a keyboard-only flow (type in search, Tab to the stage, Enter, run) works; 12 requests, all to the page's own origin; no console errors; disclaimer, "heuristic", the not-modeled list (with the corrected summoning line) on ranked and blocked results; credit and non-affiliation text in the footer.

**CLI.** `--help` on every command has at least two examples and the exit codes; unknown stage, missing data folder, no owned cats (now naming `--typical`), bad region and no command print what, why and what to do with exit 3 or 2. `--typical` (or `--all`) together with `--owned` silently ranked the assumed collection (E-3, fixed).

**Docs and decisions.** Every post-audit change has a DECISIONS entry with its basis (D-57 to D-70); Andrew's answers on D-59 to D-61 are recorded (2026-11-11); open choices name their default (D-59 threshold, D-61 margin, D-66 summon list, D-65 wheel). docs/LAUNCH_CHECKLIST.md matches the state after E-7. Status counts (verified-in-game 0, cross-checked 0, cross-checked\* 2, single-source 27, unverified 0, modeled 10) match the table; the two cross-checked\* rows cite their wiki revisions and say independence is unproven. The README's first lines, "beta", "Suggestions, not guarantees" and every scoped word ("Not complete", "an assumption") hold.

## Re-derived outputs

Seed **20261125**, `scripts/rederive.py`: 10 stages drawn from the ranked en stages and 4 from all en stages, plus RND-005-02 and RS-343-00 (changed with the live data) and RS-000-00 (the README example); for each stage with a lineup, one random slot of lineup 1 (own everything, or the typical collection on every third stage); and two units first seen in 15.6.1. The hand side reads only the f48d1eb en zip's CSVs and implements bc-calc's documented rules itself (level multiplier 0.8 plus each level's growth over 100; round half up; treasure factor 2.5, truncated; Strong 1.5, Massive 3, Insane 5, truncated after each; Metal non-critical hits 1; burst is the sum of hits; attack cycle lower bound = last foreswing + time between attacks - 1) and the threat model of HOW_IT_WORKS (hit points x highest magnification / 100 x (limited spawns + 10 if unlimited), boss x 2, late filler left out; blocks for alien, starred, timed, multi-crown, cost rule and 50 percent unmodeled). It never calls bc-counters' model or bc-calc.

**Result: 32 of 32 match** (ranked or not, the blocking warnings, every trait share; weighted damage, hit points, cost, range share, recharge, attack cycle and anti-trait numbers of each pick; hit points and damage at lv1, lv30 and lv50 of the new units).

| # | Output | Hand result | Match |
|---|---|---|---|
| 1 | EX-042-00 threat (own everything) | ranked; aku 76.3% | yes |
| 2 | EX-042-00 slot 8, 581/0 Stone Cat | hp 340000, damage 4760.00, range 140 over 25.5% | yes |
| 3 | RC-108-02 threat (typical) | ranked; traitless 74.1, red 25.9 | yes |
| 4 | RC-108-02 slot 1, 442/2 Tourist Cat | hp 17000, damage 5100.00, range 300 over 27.1% | yes |
| 5 | RCA-019-08 threat | ranked; traitless 48.1, aku 34.3, angel 17.7 | yes |
| 6 | RCA-019-08 slot 10, 106/2 Divine Kai | hp 193800, damage 118830.00, range 175 over 51.9% | yes |
| 7 | RS-131-00 threat | ranked; traitless 82.6, black 9.9, floating 7.5 | yes |
| 8 | RS-131-00 slot 5, 172/2 Schoolbus Nyandam | hp 27200, damage 23460.00, range 551 over 100% | yes |
| 9 | RA-071-06 threat (typical) | ranked; traitless 100 | yes |
| 10 | RA-071-06 slot 1, 442/2 Tourist Cat | hp 17000, damage 5100.00, range over 61.0% | yes |
| 11 | G-004-01 threat | ranked; red 87.4, traitless 3.9 | yes |
| 12 | G-004-01 slot 1, 731/1 Dawnbringer Izanagi | hp 125800, damage 412760.39, anti-red line | yes |
| 13 | RS-001-02 threat | ranked; traitless 95.1, red 4.9 | yes |
| 14 | RS-001-02 slot 10, 471/0 Heracrist | hp 102000, damage 153000.00, range 360 over 34.6% | yes |
| 15 | RCA-005-06 threat (typical) | ranked; floating 66.1, traitless 33.9 | yes |
| 16 | RCA-005-06 slot 5, 437/2 Cat God the Golden | hp 25755, damage 52020.00 | yes |
| 17 | RA-048-06 threat | ranked; floating 75.0, black 18.7, traitless 6.3 | yes |
| 18 | RA-048-06 slot 10, 581/0 Stone Cat | hp 340000, range 140 over 25.0% | yes |
| 19 | RS-363-00 threat | ranked; traitless 82.1, metal 17.9 | yes |
| 20 | RS-363-00 slot 3, 466/1 Dark Lord Zeus | hp 76500, damage 174553.75 (Metal hits 1), anti-traitless line | yes |
| 21 | RS-026-03 threat (typical) | not ranked: multi_crown | yes |
| 22 | RA-045-17 threat | ranked; black 76.3, traitless 23.7 | yes |
| 23 | RA-045-17 slot 10, 92/2 Manic Eraser Cat | hp 18995, damage 102.00, range over 0% | yes |
| 24 | RCA-002-10 threat (typical) | ranked; traitless 70.8, black 29.2 | yes |
| 25 | RCA-002-10 slot 2, 437/2 Cat God the Golden | range 350 over 92.9% | yes |
| 26 | RSR-008-04 threat | not ranked: multi_crown (behemoth 37.0% unmodeled) | yes |
| 27 | RND-005-02 threat (changed: ranked at 8141947) | not ranked: multi_crown (2 crowns, 100 and 120%) | yes |
| 28 | RS-343-00 threat (changed: ranked at 8141947) | not ranked: multi_crown (100 and 150%) | yes |
| 29 | RS-000-00 threat (README example) | ranked; floating 67.1, traitless 32.9 | yes |
| 30 | RS-000-00 slot 4, 34/2 Ultralan Pasalan | hp 20400, damage 34000.00, range 650 over 100% | yes |
| 31 | unit 834/0 Goggles Cat (new in 15.6.1) | lv1 hp 1250 dmg 425; lv30 8500, 2890; lv50 13500, 4590; cost 800, range 350 | yes |
| 32 | unit 847/0 Li'l Sakonji Urokodaki (new in 15.6.1) | lv1 hp 4700 dmg 600; lv30 31960, 4080; lv50 50760, 6480; cost 730, range 150 | yes |

## Headline claims under other analyst choices

| Claim (README or ACCURACY) | Choice varied | Survives? |
|---|---|---|
| Example lineup 1 on RS-000-00 starts with Dawnbringer Izanagi, score 9.20 | late filler rule off (Ms. Sign back in) | **No:** 8 of 10 cats change, Diabolic Gao first, score 8.46. The rule is D-59, kept by Andrew; the README states default settings |
| Coverage floating 67%, traitless 33% | late filler rule off | **No:** floating 9%, traitless 91% |
| 1 of 3 lineups and 23% of slots are close calls | margin 0, 1, 5, 10% | definitional: 0 and 0%; 1 and 20%; 1 and 40%; 2 and 77%. Labels only; the README names the margin |
| en: 2,901 of 5,473 stages ranked | which stages count as ranked | definitional, but 22 of them can never get a lineup in en (E-8): 2,879 have one with every named form owned |
| Status counts 0 / 0 / 2 / 27 / 0 / 10 | labelling rules | yes, after E-6 (the legend contradicted them) |
| Typical collection: 8 of 91 recommended cats in lineup 1, above a chance level of 2.4 | each weight x0.8 and x1.2 | yes: 6 to 12 of 91, every P <= 0.03 |
| same | level tier lv10, lv20, lv50; wallet 1, 10 | yes: 7, 8, 10; 7, 10 |
| same | leave any one stage out | yes: 7 or 8, P <= 0.007 |
| same | late filler rule off | yes: 6 of 91, P = 0.029 |
| same | chance from each stage's own eligible pool and slot count (restrictions applied, the blocked stage at 0) instead of 10 of 295 everywhere | yes: 2.30 instead of 2.44; P(X >= 8) = 0.002 |
| same | typical = codes 0 to 2 (no Super Rare); 0, 2, 3; 1 to 3; 0 to 3 plus Legend Rare | yes: 6 (P 0.02), 7 (P 0.01), 7 (P 0.003), 6 (P 0.03) |
| same | typical = codes 2 and 3 only; or 0 to 4 (Uber Rare in) | **No:** 4 of 91 (P 0.12); 1 of 91 (chance 1.68, P 0.82) |
| Own everything: 1 of 91 | stage-by-stage chance | at chance (1.68, P 0.82); the docs already say this mode answers another question |
| Median recommended unit in the top 13% (typical) and 23% of scored units | leave out RND-005-02, which the tool does not rank | 12% and 22% |

How "8 of 91" is computed was checked independently: per stage, the set of unit_ids in the first 10 slots of lineup 1 intersected with the recommended unit_ids (no entry names a form), summed; one match on each of 8 stages (RS-000-00, RS-130-00, EX-005-00, RC-012-01, RS-099-02, RS-098-00, RS-240-00, RS-099-00). The chance level is computed exactly as docs/BENCHMARKS.md states (10 random distinct units of the 295 scored typical units, for every stage, the recommended units in that pool counted). Not varied here: which "Growing" copy is used (RS, RB, EX; D-60 says their spawns are identical) and the wiki's choice of linked cats (only a person can review that).

## Findings

### Blocker

None.

### Major

**E-1. Lineups with empty slots on hundreds of stages, explained as a missing collection. Text fixed in bc5bb63; behaviour open (a model choice for Andrew).**
Evidence: greedy skips a unit only when it is already picked, is the banned unit of an alternative, or its main role already holds `max_same_role` (4) slots. On stages where the range term dominates, almost every candidate's main role is "long range": on RH-008-00 with the typical collection, 696 of 700 candidate forms (294 of 296 units) are "long range", so lineup 1 stops at 6 cats. Over the 2,879 en stages with a lineup, lineup 1 is short on 405 with every form owned and 596 with the typical collection (D-69's 187 and 182 slots on 19 benchmark stages are the same effect). The weak point said "Only 6 of 10 slots could be filled from your cats", which is false there. Pre-existing since Stage 2; the typical mode makes it more common.
Reproduce: `python -m bc_counters stage RH-008-00 --typical --data site/data` at d5ff207.
Fix: the weak point now says "Only 6 of 10 slots are filled: every other cat you could bring has a main role that already holds 4 slots here (the diversity rule, max_same_role in docs/WEIGHTS.md)" when eligible cats are left, and keeps the old text when the cats ran out (model.py and model.js, parity passes). Tests: `test_short_lineup_names_the_diversity_rule_when_cats_are_left` and the JS test "a short lineup names the diversity rule when cats are left" (both failed before). HOW_IT_WORKS and CHANGELOG updated.
Open, for Andrew: whether lineups should be filled when only the role cap stops them (for example, fill the remaining slots by gain once no other role is left, or base the main role on terms other than range). Changing it moves rankings and the benchmark, so it is a design decision, not a defect fix.

### Minor

**E-2. The summoning line overstated its source. Fixed in 8c1adfa.** Every result's not-modeled list said summon-only units are left out by "Battle Cats Ultimate's rule on the game files". For the live data that rule was read on the 14.7.0 and jp 15.0.0 files and carried over, and 838, 839, 855, 860, 875 (jp also 876) rest on battlecatsinfo plus a stored cost of 0 (D-66); 855 and 875 are scored forms a player could list. The line now says both; it also names the typical mode as leaving out nameless forms. site/data rebuilt from the four zips with `tools/build_site_data.py`: only messages.json and PROVENANCE.json changed. Test: `test_every_result_names_both_readings_behind_the_summon_list`.

**E-3. `--typical` or `--all` silently replaced `--owned`. Fixed in b46d8cd.** `bc-counters stage RS-000-00 --typical --owned owned.json` ranked the typical collection, and the result does not say which set was used (E-9). The three options are now mutually exclusive (exit 2). Test: `test_cli_refuses_two_sources_of_cats`.

**E-4. README numbers outside claim markers. Fixed in c435e82.** The heuristic caveat said "a first 20-stage benchmark" and "about one in ten ... almost none"; the close-call FAQ said "2 percent for now". They now use the existing producers (20; 8 of 91; 1; 2.0), so `make claims` keeps them current. Test: `test_readme_numbers_outside_claim_markers_are_only_the_known_inputs` (allows only the input and name numbers the Stage 3 audit listed).

**E-5. Golden notes called pre-14.7.0 revisions recent. Fixed in 89e5e4f.** D-68's note on every case said the revision "is closer to 15.6.1 than to 14.7.0". G0004's revision 271565 was last edited on 27 Sep 2025 (the capture), before en 14.7.0 (21 Oct 2025, Game_Updates 516670); G0005's 254148 is older still; G0001's date is not recorded. Verdicts are unaffected (the stages' rows are equal in both cuts). Notes and a correction line under D-68. Test: `test_golden_notes_claim_a_recent_revision_only_when_it_is_dated_so` (revision 506799, dated 5 Oct 2026 in the capture, is the anchor).

**E-6. ACCURACY's legend said no row is cross-checked\*. Fixed in b8527d8.** D-55's sentence survived D-62 and D-64, which added two such rows (the README counts 2). Test: `test_accuracy_legend_agrees_with_the_cross_checked_star_rows`.

**E-7. The draft announcement said the data is "credited on every result". Fixed in the commit that adds this report.** JSON results do not carry the sentence (E-12); it now says "credited on the site and in the CLI" (118 words). LAUNCH_CHECKLIST item 4 also names this audit.

**E-8. 22 en stages count as ranked but can never get a lineup in en. Open.** RC-179-00 to RC-182-07 and RC-203-00 to RC-203-04 allow only units 626 to 628, which have no en name, so every named form is excluded; the result shows the exclusions, no lineup and no warning saying why. In jp the same stages are ranked with those units. Pre-existing (rankable at 8141947). Recommendation: a warning when the allow-list leaves no named unit, or count such stages as not ranked; either changes outputs and the README region table.

**E-9. A result does not say which collection it assumed. Open.** With `--typical` or `--all`, neither the text nor the JSON result records the assumption (the site shows the chosen option; the CLI flag's help labels it). A copied result loses it. Recommendation: one line and one JSON field naming the owned-set mode; a schema addition.

**E-10. The benchmark's "more than chance" depends on the typical definition, in sample. Open (wording is honest; for Andrew).** See the claims table: robust to weights, settings, stage sample, late filler and a stricter chance level, not to putting Uber Rare cats in. The typical mode was defined (D-60, D-63) after the own-everything result on the same 20 stages, the entries are script reads not reviewed by a person, and the percentile view also scores RND-005-02, which the tool does not rank (13% becomes 12% without it). ACCURACY and BENCHMARKS already call the mode an assumption and say the benchmark does not show the lineups are good. Recommendation: score new stages that were not used to choose the mode before citing the comparison more strongly.

**E-11. The late filler rule can also drop a blocking warning. Open.** `alien_enemy` and `starred_enemy` are computed from the counted lines only, so an alien or starred enemy that appears only as late filler would no longer block the stage. 0 stages in any region today (`scripts/late_block.py`); no test pins either behaviour, and D-59 does not say which is intended.

**E-12. `--json` results do not carry the BCData credit sentence. Open (Andrew).** D-67 records the choice: JSON names `source_name` "BCData (fieryhenry), Forgejo" and `source_repo`, but not "hosted by fieryhenry (https://codeberg.org/fieryhenry)". Whether that meets the maintainer's request for JSON output is for Andrew.

Observations, not findings: the dev-zip test checks en only; benchmark entries keep `game_version` "14.7.0" (the names table they were mapped with) while the comparison runs on 15.6.1, as BENCHMARKS explains; the late filler threshold sits exactly on the 27,000-frame value that 3,814 of 3,830 late lines use, so "at or after" versus "after" decides the rule (D-59 says "or later").

## Fixes made in this delta audit

| Commit | Finding | Test |
|---|---|---|
| b8527d8 | E-6 | tests/test_fixtures_honest.py `test_accuracy_legend_agrees_with_the_cross_checked_star_rows` |
| 89e5e4f | E-5 | tests/test_harness.py `test_golden_notes_claim_a_recent_revision_only_when_it_is_dated_so` |
| bc5bb63 | E-1 (text) | tests/test_model.py `test_short_lineup_names_the_diversity_rule_when_cats_are_left`; tests/js/format.test.mjs; parity |
| 8c1adfa | E-2 | tests/test_summons.py `test_every_result_names_both_readings_behind_the_summon_list` |
| b46d8cd | E-3 | tests/test_owned.py `test_cli_refuses_two_sources_of_cats` |
| c435e82 | E-4 | tests/test_contracts.py `test_readme_numbers_outside_claim_markers_are_only_the_known_inputs` |
| the commit that adds this report | E-7 | docs only |

Each new test was run without its fix and failed. No headline number changed: the README values under E-4 are the same; E-1 and E-2 change result text only; the ranking, scores and benchmark are unchanged.

## Open items and decisions for Andrew

- E-1: fill slots that only the role cap leaves empty, or keep empty slots with the corrected explanation (default: keep).
- E-8, E-9: a warning for allow-lists with no named unit, and a mode line on results (default: neither; both change outputs).
- E-10: keep the current wording until held-out stages are scored (default: keep).
- E-11: should a late-only alien or starred enemy still block the stage (default: no block, as the code does now)?
- E-12: add the credit sentence to `--json` results (default: D-67, source repo only).
- Unchanged from earlier audits: A-6 (weight sensitivity), A-7 and H-8 (launch gates), B-5 to B-8, B-10, B-11.

## Needs a browser or a human

The wiki, codeberg.org and git.battlecatsmodding.org are blocked from this sandbox; nothing here was checked in the game.
1. In game (en): the lineup screen, 2 rows of 5 and one form per unit (HUMAN_VERIFICATION step 1); still the only path to verified-in-game.
2. Wiki or game: RND-005-02, RS-343-00 and RS-380-00 have 2 crowns in 15.6.1 (they are now unranked because of it).
3. Wiki or game: units 855 and 875 are summoned, not deployed, in en (they rest on battlecatsinfo alone and are scored forms); and whether RC-179 to RC-182 and RC-203 exist in the en game (E-8).
4. A person reviews the 20 benchmark entries (the cats linked in each Strategy section are not a judgment of the best team), then adds stages that were not used to define the typical mode (E-10).
5. RH-008-00 (6-cat lineup, E-1): read the wiki page and say whether the suggested cats are reasonable for a full lineup.
6. A first GitHub Actions run (FIRST_RUN_CHECKLIST), not possible here.

## Post-audit changes

After delta audit 2. Its last audited head is d4e3bb8 (the commit that added the report above). Not audited: the commits below were made by the build session on Andrew's decisions of 2026-11-26 and the orchestrator's requests of the same day (docs/DECISIONS.md D-59 addendum and D-71 to D-77). A delta audit of d4e3bb8..HEAD is the next step (resume prompt in docs/PROGRESS.md).

| Finding | Decision | Change | Commit |
|---|---|---|---|
| E-1 | Fill with the next best (Andrew) | After the role rule, remaining slots take the best cats left regardless of role, each marked `over_role_limit` (JSON) and "Over the role limit" (CLI, site), with a weak point counting them; "Only N of 10" now means the cats ran out. en: short first lineups 405 to 29 (own everything) and 596 to 29 (typical). model.py and model.js, parity-tested; tests on synthetic cats, the fixture and RH-008-00 (D-71) | e22c9a9 |
| E-8 | Count such stages as not ranked | Blocking warning `no_named_unit_allowed` when a stage's rules leave no unit with a name in the region: 27 en stages carry it, 22 of them newly not ranked (RC-179 to RC-182, RC-203); en ranked 2,901 to 2,879 (D-72) | e22c9a9 |
| E-9 | Name the owned set | `owned.mode` in every result and a "Cats:" line in the CLI and the site (D-73) | e22c9a9 |
| E-11 | Late-only alien or starred enemies still block | Warnings taken from every spawn line; 0 stages change today; pinned by a test (D-59 addendum) | e22c9a9 |
| E-12 | Full credit in JSON (Andrew, as for bc-calc) | `data_credit` in every result (D-74) | e22c9a9 |
| E-10 | Held-out stages (Andrew) | benchmarks/held_out_stages.yml (empty until the orchestrator reads 20 wiki pages, seed 20261126); tools/benchmark.py scores it apart from the first set in three modes with chance levels, including the Uber Rare variant; README, ACCURACY and BENCHMARKS state both sets through claim markers; first set now typical 9 of 91 (was 8, through E-1) (D-75) | e22c9a9 and the commit that adds this table |
| B-11 and stale text | Clear defects | Empty icon, no /favicon.ico request; "to be reviewed once the benchmark exists" removed where the margin was already reviewed (D-77) | e22c9a9 and the commit that adds this table |
| (schemas) | | Schemas 0.5.0; site/data rebuilt from the four f48d1eb zips; fixture and summon list rewritten by their tools (D-76) | e22c9a9 and the commit that adds this table |

Left open, with reasons in D-77: A-6, A-7, H-8, B-5 to B-8, B-10; and E-10 until the held-out entries exist. What a delta audit should check first: the fill rule against the short-lineup counts (405 and 596 before, 29 after), that `no_named_unit_allowed` matches the allow-lists and the region's names, the owned mode on CLI, JSON and site results, and the held-out plumbing with a real set once it is filled. `make verify` (also with CI=true) and `make ship-check` pass from a fresh clone of the head (docs/PROGRESS.md).

# Delta audit: post-audit changes

Independent audit of the changes made after the Stage 3 audit, 00449fe..3558bcc (c91caf1, 95639bd, 78c33d1, 813cf3d, 3558bcc), run on 2026-11-05, 2026-11-06 and 2026-11-09 (UTC) by a Claude Code subagent that did not build or audit this repo. Every claim about those changes was treated as unverified. docs/DECISIONS.md and docs/PROGRESS.md were read only after the checks below. The earlier audit text follows this section unchanged.

Scratch work is in a scratch folder outside the repo (`delta-bc-counters/`): `scripts/hand_share.py` and `scripts/check_close2.py` (block rule and close calls), `scripts/all_regions.py` (block rule in every region), `scripts/rederive.py` (profiles against the tables), `scripts/js_sample.py` (Python and JavaScript), `scripts/site_check.py` and `scripts/site_slider.py` (site), `scripts/cmp_data.py` (site data before and after the relabel).

## Summary

**Verdict: ship after the listed fixes**, as v0.x beta, behind the same launch gates as before (published bc-dataset and bc-calc, site data rebuilt from them, the benchmark). The fixes are committed. The three post-audit changes do what DECISIONS D-51 to D-53 say, in the CLI, the JSON and the site, with Python and JavaScript identical; the relabel (D-55) is consistent across ACCURACY, the README, the site data labels and the inputs.

| Severity | Found | Fixed in this delta audit | Left open |
|---|---|---|---|
| blocker | 0 | 0 | 0 |
| major | 0 | 0 | 0 |
| minor | 6 | 4 | 2 |

Top risks:
1. **Close calls are on most slots.** At the default margin of 2 percent, 550 of 750 slots (73 percent) on 25 sampled en stages are marked close calls in own-everything mode; 311 of those 550 have another form of the same cat as runner-up (C-5, open). The label is honest after fix C-1, but it says little when it is on almost every slot.
2. **The unmodeled-trait block depends on the threat model.** It uses the same threat shares as the ranking, so it inherits their known gaps (spawn time is ignored, A-4) and moves with `boss_weight` and `unlimited_spawn_count`; the stage search marks stages at the default weights only (documented in HOW_IT_WORKS).
3. **Still nothing checked against the game.** verified-in-game 0, benchmark 0 stages; after the relabel, cross-checked\* 0 and single-source 27, so every game fact now rests on one source.

## Checks and results

| Check | Result |
|---|---|
| Fresh clone of 3558bcc: `make verify`, `CI=true make verify`, `make ship-check` | all pass: ruff clean, 391 passed, 3 skipped (two bc-template-only ship-check tests and the dev-zip test), node tests pass, claims 59 markers and 11 caveats, 6 examples |
| Dev-zip test with `BC_DATASET_RELEASE_ZIP` = b584f08 en zip | pass; all four zips match the sha256 in docs/inputs/bc-dataset/PROVENANCE.json |
| site/data from the four b584f08 zips (`tools/build_site_data.py`) at 3558bcc and at a9cc04f | 0 of 87 files changed: the committed data is a fresh build |
| Relabel kept the data (3558bcc against 95639bd) | of 87 site data files, 76 changed only `inputs` and `labels`, 8 only `inputs`; messages.json changed only the not-modeled text; no profile value changed |
| Vendored bc-calc wheel | rebuilt by `uv build --wheel` from a clean clone of bc-calc tag v0.1.0 (fb48e7f): same sha256 25a8725f... as vendor/bc-calc/PROVENANCE.json and uv.lock |
| Fresh clone of a9cc04f (after the fixes): the same three commands | all pass: 394 passed, 3 skipped |

**A-5, no ranking at 50 percent or more unmodeled-trait threat (D-51).** Recomputed by hand for every stage of every region from bc-dataset b584f08's CSV tables (`stage_spawns`, `enemies` trait flags, `enemy_stats` hit points), with the documented threat weight (hit points x highest magnification / 100 x counted spawns, unlimited lines as 10, boss x 2) and none of bc-counters' code. en: 5025 stages, 2872 rankable before the rule, 2662 after, 210 newly blocked; jp 2926, 2715, 211; kr and tw as en. Mismatches between the hand decision and `stage_index.json`: 0 of 20,177 stages. The 71 en stages between 45 and 50 or 50 and 55 percent all fall on the right side (closest: RA-038-11 at 50.12 percent blocked, RA-038-12 at 49.55 percent ranked). Seeded sample (seed **20261105**, 24 en stages, 12 from all rankable and 12 with an unmodeled trait): hand decision, `bc-counters stage --json` (`ranked`, warning `unmodeled_trait_majority`) and the index agree on all 24; 7 blocked. The CLI and the site show the warning and the disclaimer and no lineup (RC-081-01); JSON results validate against schemas/lineup_result.schema.json. A weights file without `close_call_pct` now fails with a plain message, exit 3.

**A-6, close calls (D-53).** On 25 en stages drawn with seed **20261106** (own everything, level 30, default weights), an independent greedy run from the model's candidate scores reproduced all 75 lineups slot by slot and gave the same `close_call` on all 75 lineups (31 flagged; each checked as score minus next score at most 2 percent of the score) and all 750 slots (550 flagged; gain minus best other gain at most 2 percent of the gain), and every `runner_up` had the best other gain. Changing `close_call_pct` to 0, 2 and 20 in the site changes only the labels (5, 13 and 30 slot flags on RS-000-00; same cats and scores). Finding C-1 below.

**A-4, spawn-time line on every result (D-52, D-56).** Present in the not-modeled list of every CLI, JSON and site result checked, ranked and blocked; it now explains the effect in players' words and points to D-52. Test: `test_every_result_carries_the_timing_caveat`.

**Python and JavaScript.** Besides the parity suite (120 cases, random weights including `close_call_pct`, at least 3 blocked and 10 close-call slots asserted): 72 more cases (seed 20261106; 24 en stages at default weights, at `boss_weight` 1 with `close_call_pct` 0, and at `close_call_pct` 20) gave identical JSON from model.py and model.js.

**Profiles against the inputs.** For every en stage, the spawn aggregates in site/data (enemy set, limited count, unlimited, boss, highest magnification, line count) match the b584f08 `stage_spawns` table: 0 mismatches over 5025 stages; cost, range and recharge of all 2062 forms match `unit_form_stats`; hit points, range and speed of every enemy match `enemy_stats`.

**Labels (D-55).** Every site data label is single-source (no cross-checked\* left). ACCURACY: 27 single-source and 8 modeled rows, matching the README claims. bc-dataset b584f08's columns.yml lists 282 columns, all single-source. bc-calc fb48e7f's formulas.json: the 7 formulas still cross-checked (independence unproven) are level multiplier, truncation, treasure factor, cat hit points, cat attack, critical hit and metal hit, as D-55 says; cat hit points at a level are single-source in ACCURACY because bc-calc gives a result the weakest status of its steps (its ACCURACY.md line 21). Remaining "cross-checked\*" in docs and the site are the status legend only.

**Site at phone width.** A fresh copy served locally, headless Chromium at 375 x 740, light and dark: no horizontal scroll with a ranked (RS-000-00) or blocked (RC-081-01) result; 12 requests, none to another origin; no console errors; the close-call slider is in "Model weights"; no text names who decided anything.

**Docs and decisions.** D-51 to D-56 record every post-audit change with its basis; ACCURACY's two new modeled rows cite them. README numbers: `tools/claims.py --lint-numbers` finds only the items the earlier audit left outside markers on purpose (the "30 seconds" heading, the SYNTHETIC fixture's description, ordinals, exit codes, licence versions) and the "level 30" setting of the example, an input, not an output.

## Findings

### Blocker

None.

### Major

None.

### Minor

**C-1. A close call against another form of the same cat read as another cat. Fixed in e98fd8e.**
Evidence: D-53 and HOW_IT_WORKS say a slot's `runner_up` may be another form of the same cat, but the CLI and the site printed "Close call: Filibuster Cat (unit 53 form 1) was almost as good for this slot." under Evangelist Cat (53/0), and the README's own example showed "Macho Cat" under the Cat. config/weights.yml, WEIGHTS.md and the README spoke of "the best other cat" and "another cat within that margin". In the C-5 sample, 311 of 550 flagged slots are of this kind.
Reproduce: at 3558bcc, `python -m bc_counters stage RS-000-00 --all --data site/data`.
Fix: one text function in model.py and model.js (`close_call_text`, `closeCallText`) used by the CLI and the site: "Close call: another form of this cat, Macho Cat (form 1), ..." or "Close call: another cat, ... (unit 168, form 2), ...". Weight description, WEIGHTS.md and README corrected; site/data/weights.json rebuilt from the b584f08 zips (only it and PROVENANCE changed). Tests: `test_close_call_text_says_when_the_runner_up_is_the_same_cat`, `test_cli_close_call_line_names_another_form_of_the_same_cat`, and the same cases in tests/js/format.test.mjs; all failed before the fix.

**C-2. Player docs named who decided. Fixed in 6e92cf4.**
Evidence: the CLI line was already fixed in 3558bcc (D-56; checked), but HOW_IT_WORKS (three places), LIMITATIONS (two), ACCURACY (one row) and the `unmodeled_block_pct` schema description (so DATA_DICTIONARY) said "Andrew's decision of 2026-11-04"; two older schema descriptions said "Andrew's decision 3".
Fix: each now cites the DECISIONS entry (D-31, D-51, D-52, D-53). Test: `test_player_facing_text_points_to_decisions_not_to_who_decided` (CLI and site messages, README, player docs, site files, schemas); it failed before the fix.

**C-3. Launch checklist, golden template and changelog behind the repo. Fixed in 318ffe4.**
Evidence: LAUNCH_CHECKLIST item 4 named only the Stage 3 audit; the draft announcement listed aliens, crowns and time limits as the only reasons for no ranking (D-51 adds a fourth); HUMAN_VERIFICATION's golden template said schema 0.2.0 (valid by pattern, but the schemas are 0.3.0); the CHANGELOG did not say that a `--weights` file must now set `close_call_pct`.
Fix: all four updated; the announcement is 110 words.

**C-4. OPEN_QUESTIONS OQ-5 still called the star code cross-checked\*. Fixed in a9cc04f.** It is single-source after D-55.

**C-5. Close calls mark most slots. Resolved by Andrew's decision of 2026-11-09 (DECISIONS D-57).**
Evidence: the A-6 sample above: 550 of 750 slots flagged at the default 2 percent; 311 of them against another form of the same cat; 379 of 750 slots have a different cat within 2 percent. On the README example, 13 of 30 slots and 2 of 3 lineups.
Why not fixed: which runner-ups count and the default margin are D-53 choices. Recommendation for Andrew: leave other forms of the picked cat out of `runner_up` (the game allows one form per unit in a lineup, single-source), and review the default margin once the benchmark exists.
Resolution: runner-ups are now always a different cat, in model.py and model.js (D-57); the 2 percent margin stays until the benchmark exists. Re-measured on the same sample (seed 20261106, 25 en stages, own everything, 750 slots): 379 of 750 slots flagged (51 percent), down from 550 of 750 (73 percent); none against another form of the same cat.

**C-6. config/summon_units.yml still says schema_version 0.2.0. Fixed after the delta audit (DECISIONS D-58).** The schemas are 0.3.0; the file validates (the field is checked by pattern) and its structure did not change. `tools/summon_units.py` writes the current version only for a new file; it will update when the list is next regenerated. Fix: the tool now always writes the current version; regenerating all four regions changed only that line (0.3.0).

## Fixes made in this delta audit

| Commit | Finding | Test |
|---|---|---|
| e98fd8e | C-1 | tests/test_model.py (two tests), tests/js/format.test.mjs |
| 6e92cf4 | C-2 | tests/test_contracts.py `test_player_facing_text_points_to_decisions_not_to_who_decided` |
| 318ffe4 | C-3 | docs only; `make verify` (claims, examples) |
| a9cc04f | C-4 | docs only |

## Open items and human tasks

- C-5 and C-6 above: both closed after the delta audit (D-57, D-58).
- Unchanged from the Stage 3 audit: A-6 (rankings sensitive to the weights), A-7 (nothing verified in game; inputs unpublished), B-5 to B-8, B-10, B-11, and the human tasks H-1 to H-8 below. H-5 (RC-081-01) now decides whether the 50 percent block is right: read the stage's wiki page and say whether players need witch killers there.
- Not checked here: a real GitHub Actions run (FIRST_RUN_CHECKLIST) and the wiki (blocked from this sandbox).

## Post-audit changes

After the delta audit. Its last audited head is 8141947 (the commit that added the report above; its fixes end at a9cc04f). Not audited: every commit below was made by the build session or the orchestrator, on Andrew's decisions or as defaults recorded in docs/DECISIONS.md. A delta audit of 8141947..HEAD is the next step (resume prompt in docs/PROGRESS.md).

| Commit | Date (UTC) | Change | Decisions |
|---|---|---|---|
| d2e3a4b | 2026-11-09 | C-6: config/summon_units.yml at schema 0.3.0; `tools/summon_units.py` always writes the current version | D-58 |
| 75db059 | 2026-11-09 | C-5: a slot's runner-up is always another cat (model.py and model.js, parity-tested) | D-57 |
| 91fe829 | 2026-11-11 | Wiki checks of 2026-11-09: golden cases G0001 to G0007, the late filler rule, the 20-stage benchmark, the margin review, lineup size cross-checked\* | D-59 to D-62 |
| f777050 | 2026-11-11 | Typical-collection benchmark mode (`--typical`, site option); Andrew's answers on D-59 to D-61 | D-60, D-63 |
| aab0679 | 2026-11-11 | Rarity names for all six codes from wiki unit pages (cross-checked\*) | D-64 |
| 786d354 | 2026-11-19 | By the orchestrator: docs/inputs/bc-dataset/ replaced by a snapshot of bc-dataset f48d1eb (live data: en, kr and tw 15.6.1, jp 15.7.2) | none here |
| 376114b | 2026-11-19 | Rebuild on the live data: site/data from the four f48d1eb zips; fixture recut as fixtures/bc-dataset-en-15.6.1-subset; summon list for the new versions through `tools/summon_units.py --data`; BCData credit in the CLI, site, PROVENANCE notes, README and NOTICE; golden cases re-pinned to 15.6.1 with a test against skipped cases; claims and examples rewritten | D-65 to D-68 |
| 310e2e2 | 2026-11-20 | Decisions and docs for the live data; benchmark, late filler and margin review rerun; gaps reported (villain trait, delay ability, new unit cells, RPR) | D-65 to D-70 |
| the commit that adds this table | 2026-11-20 | This table and docs/PROGRESS.md | none |

What a delta audit should check first: the summon list's carry-over (D-66: 17 units read on 14.7.0 and 15.0.0 files, newer ones on battlecatsinfo alone); that site/data is a fresh build of the four f48d1eb zips (`tools/build_site_data.py --check` with all four); the new crown counts on RC-087, RS-343 and RS-380 and the RND stages now blocked (D-65); the benchmark and margin numbers of D-69; and that the credit sentence is exact where D-67 says it appears. `make verify` (also with CI=true) and `make ship-check` pass from a fresh clone of the head (docs/PROGRESS.md).

# Stage 3 audit

Independent audit of bc-counters, run on 2026-11-03 and 2026-11-04 (UTC) by a Claude Code subagent that did not build the repo (CLAUDE.md section 0 and A12). It started from commit 1f0e948 ("Stage 2 complete") and ends at the commit that adds this file. Every "done", "verified" and "passes" claim in the repo was treated as unverified until re-checked here. docs/DECISIONS.md and docs/PROGRESS.md were read only at step 6.

Numbers in this file are measurements on the commit named next to them, kept as an audit record. They are not claim markers and `make claims` does not refresh them.

Scratch work (clones, scripts, outputs) is in a scratch folder outside the repo (`audit-bc-counters/`): `scripts/sample20.py` (step 3), `scripts/perturb.py` (step 4), `scripts/five.py` and `scripts/unmodeled_share.py` (spec section 8), `scripts/site_check.py` (step 8).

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
  Wiki check 2026-11-09: golden cases G0006 (10 slots, Underground_Labyrinth 510178) and G0007 (2 rows, with Cat_Combo 516958); now cross-checked\* (D-62). The in-game check stays open.
- H-2. **Benchmark.** Fill benchmarks/known_stages.yml with at least 20 stages from Miraheze strategy pages (revision links), then run `tools/benchmark.py`. Start with RS-000-00, L-000-00, EX-029-01 and RC-081-01.
  Filled on 2026-11-09 with 20 stages (Strategy-section links read by a script): 1 of 91 recommended units in the own-everything top 10; see docs/BENCHMARKS.md and D-60.
- H-3. **Crowd control and target traits (A-2).** Special Abilities page, Freeze, Slow and Knockback sections: confirm they affect only enemies with the cat's target trait. Then compare in game: a cat that freezes only red enemies against a traitless enemy.
- H-4. **RS-000-00 timing (A-4).** In game or on the stage's wiki page: confirm Ms. Sign appears only after about 15 minutes, and compare the wiki's suggested cats with the README lineup.
  Wiki check 2026-11-09: the stage page (Rich_Cat_(Easy), 433156) lists no Ms. Sign; the wiki leaves out such late lines. The tool now leaves out non-boss lines first spawning at 15 minutes or later (D-59); RS-000-00's lineup no longer leans on Ms. Sign.
- H-5. **RC-081-01 (A-5).** Read the stage's wiki page: which abilities do players use against the Nutcracker Witch? If witch killers dominate, block rankings on such stages.
  Wiki check 2026-11-09: The_Nutcracker_Witch_(Merciless) (509336) says the collab Ubers' Witch Killer helps a lot, with weaken and knockback immunity: the stage turns on Witch Killer, which the tool does not score, so the 50% block (D-51) is right there. It also says Li'l Homura may not be deployed, matching the deny group (units 289 and 300).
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
| (wiki checks) | Record the 2026-11-09 wiki checks and run the benchmark | Seven wiki golden cases (G0001 to G0007, all pass); late filler rule (D-59, proposal for Andrew, default applied); benchmark filled with 20 stages: 1 of 91 in the top 10 (D-60); close-call margin reviewed, 2 percent kept (D-61); lineup size cross-checked\* (D-62); notes on H-1, H-2, H-4, H-5 | see git log, 2026-11-11 |

Acceptance criterion 6 is now met for stages dominated by unmodeled traits; unlinked families stay ranked with a warning (D-25). Criterion 3 stays partly met (B-5). `make verify` (also with CI=true) and `make ship-check` pass from a fresh clone after these changes.

Changes after the delta audit (8141947 onward, including the move to the live data) are listed under "Post-audit changes" in the delta audit section at the top of this file.
