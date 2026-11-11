Status: STAGE 3 COMPLETE
# Progress

Session handoff state (CLAUDE.md section 0).

## Stage 3 (audit), 2026-11-04

The independent audit ran on 2026-11-03 and 2026-11-04 (UTC) and is in docs/AUDIT.md. Verdict: ship after the listed fixes, as v0.x beta, once the launch gates in docs/LAUNCH_CHECKLIST.md are done. Findings: 0 blocker, 7 major (3 fixed, 4 open), 11 minor (4 fixed, 7 open). Fix commits: 6c3134c, 58ad00f, 454bbb4, 0f4b4d3, f6d6389, ed7c6a3. `make verify` (also with CI=true) and `make ship-check` pass from a fresh clone of ed7c6a3.

Corrections to the Stage 2 record below: acceptance criteria 3 and 6 are partly met, not met (docs/AUDIT.md step 2), and the status counts are now cross-checked\* 11, single-source 16 (docs/ACCURACY.md).

Post-audit changes (2026-11-04), on Andrew's gate 2 decisions: A-5 stages with half or more of the threat in unmodeled traits are not ranked; A-4 no model change, the timing caveat is on every result; A-6 close calls are marked (weight `close_call_pct`). Details: docs/DECISIONS.md D-51 to D-54 and "Post-audit changes" at the end of docs/AUDIT.md. Commit c91caf1 and the docs commit after it.

Relabel (2026-11-05, D-55, D-56): battlecatsinfo is not a second source; every former BCU-plus-battlecatsinfo status is single-source (cross-checked\* 0, single-source 27); inputs bc-dataset b584f08 and bc-calc fb48e7f; wheel, fixture and site data rebuilt.

Delta audit (2026-11-05 to 2026-11-09) of 00449fe..3558bcc, top section of docs/AUDIT.md: ship after the listed fixes, as v0.x beta. Findings: 0 blocker, 0 major, 6 minor (4 fixed in e98fd8e, 6e92cf4, 318ffe4, a9cc04f; 2 open: C-5 close calls on most slots, a design choice for Andrew, and C-6). `make verify` (also with CI=true) and `make ship-check` pass from a fresh clone after the fixes.

After the delta audit (2026-11-09): C-5 resolved by Andrew's decision (D-57: runner-ups are other cats; 379 of 750 sampled slots flagged, was 550) and C-6 fixed (D-58).

Wiki checks recorded (2026-11-11, from the 2026-11-09 checks): seven wiki golden cases pass; late filler rule (D-59, proposal for Andrew with the default applied); benchmark filled, 1 of 91 recommended units in the own-everything top 10, median recommended unit in the top 22% of scored units (D-60); close-call margin kept at 2% (D-61); lineup size cross-checked* (D-62). Andrew answered D-59, D-60 and D-61 on 2026-11-11 (see below).

Andrew's answers (2026-11-11): D-59 kept, D-60 done as the typical collection (D-63; benchmark 9 of 91 recommended cats in lineup 1, chance about 2.5), D-61 margin kept at 2% and revisited with the typical results (still no clear case).

Next: the human checks under "Needs a browser or a human" in docs/AUDIT.md (above all the benchmark), then the launch checklist.

Prompt to resume: "Read CLAUDE.md, docs/SPEC.md, docs/PROGRESS.md and docs/AUDIT.md. Stage 3 and the post-audit changes are done; continue with the launch checklist."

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
