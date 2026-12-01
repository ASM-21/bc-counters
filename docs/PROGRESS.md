Status: STAGE 3 COMPLETE
# Progress

Session handoff state (CLAUDE.md section 0).

## Delta audit 4 (2026-12-01), bb48e01..f496ac1

Independent delta audit of the held-out read, top section of docs/AUDIT.md. Verdict: ship as v0.x beta after d4-1 is decided. Findings: 0 blocker, 0 major, 2 minor (both open), 4 info. No code defect, so no fix commit.

- Checked: `make verify` and `make ship-check` pass in the tree and in a fresh clone of f496ac1 (441 passed, 3 skipped). The capture equals the suite original byte for byte (sha256 f1c7d563...256ff). An independent script rebuilt all 20 entries and 41 skips from the capture and the pre-registered order with nothing invented; all 20 entries read by hand against unit names. Every held-out number in README, ACCURACY, BENCHMARKS, D-79 and this file follows from the code. The headline holds under every variation tried (stop point, leave one out, chance method, title matching).
- d4-1 (minor, open, Andrew): a list of the 10 cats the first set's pages link most often, with no stage information, holds 26 of the 147 held-out recommended cats, against the tool's 14, 10 and 10. The docs say no stronger baseline was tested; now one has been. Recommended before going public: add it to the benchmark with a claim and say so in README and BENCHMARKS.
- d4-2 (minor, open, browser): the page facts behind the set (27 no_page, 13 no_cat_link, the hit point and width matches, the cat links) cannot be checked from this sandbox; spot-check a few revision links and get RA-067-06's revision from the reader.

Next: Andrew's decision on d4-1; d4-2 and OQ-20 by a person; then the launch checklist.

Prompt to resume: "Read CLAUDE.md, docs/SPEC.md, docs/PROGRESS.md and the top section of docs/AUDIT.md (delta audit 4). Act on Andrew's decision on d4-1 (popularity baseline in tools/benchmark.py with claims, and the README and BENCHMARKS wording), record any d4-2 page spot-checks as evidence, run make verify and make ship-check, and update PROGRESS. Do not push."

## Held-out read and wiki checks (2026-11-30), audited in delta audit 4

Written before the audit; delta audit 4 (above) checked every statement here and found them accurate. The last audited head before it was a0a90cb (delta audit 3); the commits after it (bb48e01, 28db0f3, 651fb76, beb01fc, 50b85bc and the commit that adds this section) are listed in docs/AUDIT.md, "Post-audit changes" in the delta audit 3 section.

- Held-out benchmark set filled (E-10; docs/DECISIONS.md D-79) from the suite orchestrator's wiki reading of 2026-11-30, copied byte for byte into benchmarks/captures/ with a provenance note. `tools/held_out_read.py` derived 20 entries (benchmarks/held_out_stages.yml) and 41 skips (benchmarks/held_out_candidates.yml: 27 no_page, 13 no_cat_link, 1 no_match) from the first 61 candidates in draw order; the reading and the candidate list agree at every candidate, and each of the 147 cat page titles matched exactly one unit by first-form name and rarity. Gap: RA-067-06 (no_match) has no recorded page revision, so its link is null with a note.
- Result (`make claims`): typical 14 of 147 recommended cats in lineup 1 (chance about 3.2), own everything 10 (2.7), typical plus Uber Rare 10 (2.7); all 20 stages ranked. Every mode beats chance; the typical collection's lead is small (first set: 9, 1, 1 of 91), so the held-out set does not show the typical collection is the reason. README, ACCURACY and BENCHMARKS say what it shows and does not.
- Wiki checks of 2026-11-30 recorded as evidence (D-80; docs/inputs/WIKI_CHECKS_2026-11-30.md): the six newer summon units are summons on the wiki (no list change, statuses unchanged); crowns agree on RS-380-00, RC-087-00 and RND-005-02; RS-343-00's page shows 1 crown, the data 2: open as OQ-20 for an in-game look. No ranking logic, weight or site data changed.
- Checks: `make verify` (also with CI=true) and `make ship-check` pass, run with bc-calc from the vendored wheel unpacked on PYTHONPATH (no install).

Not verified from here: the wiki pages themselves (no wiki access from this sandbox), the base hit points and width each page showed (the reading records only the outcome), and the RA-067-06 page.

Next: a delta audit of a0a90cb..HEAD (the held-out entries and skips against the pages, D-78's checks, the new tool and claims); the RA-067-06 revision from the reader; OQ-20 in game; then the launch checklist.

Prompt to resume: "Read CLAUDE.md, docs/SPEC.md, docs/PROGRESS.md, docs/DECISIONS.md (D-78 to D-80) and the top section of docs/AUDIT.md. Run a delta audit of a0a90cb..HEAD as a session that did not build it: check that the held-out candidates equal a fresh draw, that benchmarks/held_out_stages.yml and the skip list equal benchmarks/captures/2026-11-30-heldout-read.json (python tools/held_out_read.py), that every entry's cats are the Strategy-section links of its revision and every skip's reason is what its page supports (where the wiki can be read), and that the held-out claims in README, ACCURACY and BENCHMARKS do not overclaim. Do not push."

## Stage 3 (audit), 2026-11-04

The independent audit ran on 2026-11-03 and 2026-11-04 (UTC) and is in docs/AUDIT.md. Verdict: ship after the listed fixes, as v0.x beta, once the launch gates in docs/LAUNCH_CHECKLIST.md are done. Findings: 0 blocker, 7 major (3 fixed, 4 open), 11 minor (4 fixed, 7 open). Fix commits: 6c3134c, 58ad00f, 454bbb4, 0f4b4d3, f6d6389, ed7c6a3. `make verify` (also with CI=true) and `make ship-check` pass from a fresh clone of ed7c6a3.

Corrections to the Stage 2 record below: acceptance criteria 3 and 6 are partly met, not met (docs/AUDIT.md step 2), and the status counts are now cross-checked\* 11, single-source 16 (docs/ACCURACY.md).

Post-audit changes (2026-11-04), on Andrew's gate 2 decisions: A-5 stages with half or more of the threat in unmodeled traits are not ranked; A-4 no model change, the timing caveat is on every result; A-6 close calls are marked (weight `close_call_pct`). Details: docs/DECISIONS.md D-51 to D-54 and "Post-audit changes" at the end of docs/AUDIT.md. Commit c91caf1 and the docs commit after it.

Relabel (2026-11-05, D-55, D-56): battlecatsinfo is not a second source; every former BCU-plus-battlecatsinfo status is single-source (cross-checked\* 0, single-source 27); inputs bc-dataset b584f08 and bc-calc fb48e7f; wheel, fixture and site data rebuilt.

Delta audit (2026-11-05 to 2026-11-09) of 00449fe..3558bcc, top section of docs/AUDIT.md: ship after the listed fixes, as v0.x beta. Findings: 0 blocker, 0 major, 6 minor (4 fixed in e98fd8e, 6e92cf4, 318ffe4, a9cc04f; 2 open: C-5 close calls on most slots, a design choice for Andrew, and C-6). `make verify` (also with CI=true) and `make ship-check` pass from a fresh clone after the fixes.

After the delta audit (2026-11-09): C-5 resolved by Andrew's decision (D-57: runner-ups are other cats; 379 of 750 sampled slots flagged, was 550) and C-6 fixed (D-58).

Wiki checks recorded (2026-11-11, from the 2026-11-09 checks): seven wiki golden cases pass; late filler rule (D-59, proposal for Andrew with the default applied); benchmark filled, 1 of 91 recommended units in the own-everything top 10, median recommended unit in the top 22% of scored units (D-60); close-call margin kept at 2% (D-61); lineup size cross-checked* (D-62). Andrew answered D-59, D-60 and D-61 on 2026-11-11 (see below).

Andrew's answers (2026-11-11): D-59 kept, D-60 done as the typical collection (D-63; benchmark 9 of 91 recommended cats in lineup 1, chance about 2.5), D-61 margin kept at 2% and revisited with the typical results (still no clear case).

Live data (2026-11-19 and 2026-11-20, D-65 to D-70): the orchestrator replaced the bc-dataset inputs with f48d1eb (en, kr and tw 15.6.1, jp 15.7.2, from BCData's live host); site/data, the fixture (now fixtures/bc-dataset-en-15.6.1-subset) and the summon list were rebuilt with the repo's own tools; the vendored bc-calc wheel is unchanged until launch (Andrew's decision). en: 5,473 stages, 2,901 ranked (was 5,025 and 2,661); 2,155 forms, 1,230 scored (was 2,062 and 1,201). Golden cases 7 of 7 pass after re-pinning to 15.6.1. Benchmark: own everything 1 of 91 (unchanged), typical 8 of 91 against chance 2.4 (was 9 against 2.5; RND-005-02 is now multi-crown and not ranked; on the 19 stages ranked in both, unchanged). Close-call margin kept at 2 percent. Gaps: the villain trait, the delay ability and new unit-file cells are not published by bc-dataset (OQ-19), the RPR family is missing, and en may be a version behind. `make verify` (also with CI=true) and `make ship-check` pass from a fresh clone of the head.

Delta audit 2 (2026-11-25 and 2026-11-26) of 8141947..d5ff207, top section of docs/AUDIT.md: ship after the listed fixes, as v0.x beta, behind the launch gates. Findings: 0 blocker, 1 major (E-1: lineups with empty slots on 405 to 596 en stages because of `max_same_role`; its wrong explanation fixed, the behaviour open for Andrew), 11 minor (6 fixed: E-2 summoning line, E-3 CLI owned-set options, E-4 README claim markers, E-5 golden notes, E-6 ACCURACY legend, E-7 announcement; 5 open: E-8 to E-12). Re-derived 32 of 32 outputs from the f48d1eb zips (seed 20261125); site/data is byte-identical to a fresh build. Fix commits: b8527d8, 89e5e4f, bc5bb63, 8c1adfa, b46d8cd, c435e82 and the report commit. `make verify` (also with CI=true) and `make ship-check` pass from a fresh clone after the fixes.

Commits audited by delta audit 2 (also listed in docs/AUDIT.md, "Post-audit changes" in the first delta audit section):
- d2e3a4b (2026-11-09) C-6, summon list schema version (D-58)
- 75db059 (2026-11-09) C-5, runner-ups are other cats (D-57)
- 91fe829 (2026-11-11) wiki checks: golden cases, late filler, benchmark, margin review (D-59 to D-62)
- f777050 (2026-11-11) typical collection mode; Andrew's answers (D-60, D-63)
- aab0679 (2026-11-11) rarity names (D-64)
- 786d354 (2026-11-19) orchestrator: bc-dataset inputs f48d1eb
- 376114b (2026-11-19) rebuild on the live data (D-65 to D-68)
- 310e2e2 (2026-11-20) decisions, docs and reruns for the live data (D-65 to D-70)
- the commit that adds this list (2026-11-20): docs/AUDIT.md and docs/PROGRESS.md

Delta audit 2 changes (2026-11-26, D-59 addendum and D-71 to D-77), on Andrew's decisions (E-1 fill with the next best; E-10 held-out stages) and the orchestrator's requests (E-8, E-9, E-11, E-12): lineups fill their remaining slots with the best cats left once the role rule stops them, marked as over the role limit (en short first lineups 405 to 29 with every form owned, 596 to 29 typical); stages whose rules allow only nameless cats are not ranked (en 2,901 to 2,879 ranked); every result names its owned set and JSON results carry BCData's credit; late-only alien or starred enemies still block (0 stages today); the benchmark scores a held-out set apart from the first 20 in three modes with chance levels (the set is empty until the wiki pages are read); schemas 0.5.0, site data rebuilt; favicon request and stale margin text fixed. First set now: typical 9 of 91 (chance 2.4), own everything 1 (chance 1.7), typical plus Uber Rare 1 (chance 1.7). Open minors and reasons: D-77.

Commits after delta audit 2's head d4e3bb8, not yet audited (also in docs/AUDIT.md, "Post-audit changes" in the delta audit 2 section):
- e22c9a9 (2026-11-26) fill with the next best, no-name allow-lists, owned mode, JSON credit, late-only blocks, held-out benchmark plumbing, schemas 0.5.0, site data rebuilt (D-71 to D-76)
- the commit that adds this list (2026-11-26): decisions, docs, the weights description of max_same_role (site/data/weights.json rebuilt), AUDIT and PROGRESS (D-59 addendum, D-71 to D-77)

Delta audit 3 (2026-11-27), of d4e3bb8..a7da6c1 before going public, is the top section of docs/AUDIT.md. Verdict: push public after the held-out read. Findings: 0 blocker, 0 major, 6 minor (5 fixed, 1 open); 29 of 29 re-derived outputs match (seed 20261127). Fix commits: 41890fd (no build-machine paths), 7d232cd (README quick start), 54eb204 (launch checklist), 38d10f3 (HOW_IT_WORKS worked example), c8e65a6 (correction lines under D-71 and D-72). No ranking, score, site data file or benchmark number changed.

Held-out draw pre-registered (2026-11-27, D-78; delta audit 3 d3-6): benchmarks/held_out_candidates.yml holds the 80 candidates the orchestrator drew with seed 20261126, reproduced 80 of 80 here from the committed stage index (rankable, named, not in the first set, file order, `random.Random(20261126).shuffle`), with the selection rule and an empty skip list; the benchmark refuses held-out entries that break the order. Commit after delta audit 3's head a0a90cb, not yet audited: the commit that adds this paragraph (also in docs/AUDIT.md, "Post-audit changes" in the delta audit 3 section).

Next (done 2026-11-30, see the top section): the wiki read of the candidates in order (docs/HUMAN_VERIFICATION.md step 3): entries into benchmarks/held_out_stages.yml, skips with reasons into benchmarks/held_out_candidates.yml, then `make claims`; then the human checks and the launch checklist.

Prompt to resume: "Read CLAUDE.md, docs/SPEC.md, docs/PROGRESS.md, docs/DECISIONS.md (D-75, D-78) and the top section of docs/AUDIT.md. Add the held-out benchmark entries from the orchestrator's wiki readings: candidates in the order of benchmarks/held_out_candidates.yml, each either an entry in benchmarks/held_out_stages.yml (the Strategy section's cat links only) or a `skipped` record with its reason, stopping at 20 entries. Never invent an entry. Then run `make claims` and `make verify`, and update docs/BENCHMARKS.md's held-out paragraph with what the result shows and does not show. Do not push."

## Stage and milestone (Stage 2 record)

Stage 2 (build) complete on 2026-11-03: M1 (2026-11-02), M2, the summon-only fix from the orchestrator's spot check, M3 and M4 (2026-11-03). `make verify` (with CI=true, so the parity test must run) and `make ship-check` pass from a fresh clone of commit 330663e. The Stage 3 audit has not been run; docs/SELF_CHECK.md is only the 5-record self-check.

## Acceptance criteria (spec section 11)

| # | Criterion | Met? |
|---|---|---|
| 1 | `make verify` passes from a fresh clone using fixtures only | Met. Tests use the real fixture and the committed site data; nothing needs the network or the dev-only zips (their test skips without them). |
| 2 | Python and JavaScript rankings match on the parity suite | Met: 120 generated cases over all four regions, exact equality (tests/test_parity.py). |
| 3 | Every constant in weights.yml, documented, adjustable in the UI | Met: 11 constants (docs/WEIGHTS.md), each a slider; wallet and level tier are settings. The lineup size is a sourced fact, not a weight. |
| 4 | Every result shows the heuristic label, the not-modeled list and the disclaimer | Met in the CLI and the site; the result schema requires them. |
| 5 | Synthetic known-answer and property tests pass | Met (tests/test_model.py). |
| 6 | Unparseable stage features produce warnings, never confident output | Met: alien, starred, timed, multi-crown and cost-limited stages get a warning instead of a ranking; unlinked families get a warning. |
| 7 | Benchmark harness exists; ACCURACY states it is unfilled | Met: tools/benchmark.py, empty benchmarks/known_stages.yml, stated in ACCURACY and BENCHMARKS. |
| 8 | Every README number comes from `make claims` | Met (claims/examples.py; command output is checked by `make examples`). |
| 9 | Released as v0.x with the beta label | Version 0.1.0 and "beta" everywhere. No tag was created: tagging and publishing are launch tasks (docs/LAUNCH_CHECKLIST.md). |

## Report (CLAUDE.md section 10)

1. Built: a CLI and a static site that rank up to three lineups for a stage from your cats, with reasons, coverage, weak points, swaps and a not-modeled list. One command: `python -m bc_counters stage RS-000-00 --all --data site/data`.
2. Status table (docs/ACCURACY.md): verified-in-game 0, cross-checked 0, cross-checked\* 12, single-source 13, unverified 0, modeled 6.
3. Not verified: nothing was checked in the game; the wiki is blocked here; lineup size, one form per unit and the map link are single-source; the data is about a year old; the benchmark is empty.
4. Top human tasks (docs/HUMAN_VERIFICATION.md): lineup size golden cases; fill 20 benchmark stages; enemies of five stages; the RS-130-00 restriction and RN-000 crowns; summon unit 825 and nameless forms.
5. Decisions for Andrew: the vendored bc-calc wheel until bc-calc is public (D-24); summon-only units derived here from BCData and battlecatsinfo, or ask bc-dataset to publish them (D-40, OQ-17); leaving nameless forms out of own-everything (D-41); committing site data from the unpublished 5b30c99 snapshot (D-42); the unverified LATEST.json URL (D-43).
6. Name: no collision (Stage 1).
7. The Stage 3 audit has not been run.

## Blockers for launch

- bc-dataset and bc-calc are not published: site data comes from dev-only zips (D-42) and bc-calc from a vendored wheel (D-24).
- Human checks in docs/HUMAN_VERIFICATION.md; the launch steps in docs/LAUNCH_CHECKLIST.md.

## Prompt to resume

"Read CLAUDE.md, docs/SPEC.md, docs/PROGRESS.md and docs/DECISIONS.md. Run Stage 3, the independent audit of bc-counters, as your prompt defines it."
