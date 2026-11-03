Status: STAGE 2 IN PROGRESS
# Progress

Session handoff state (CLAUDE.md section 0).

## Stage and milestone

Stage 2 (build). M1 (contracts) done 2026-11-02. M2 (core) done 2026-11-03 on bc-dataset 5b30c99 and bc-calc v0.1.0. Next: M3 (delivery), then M4.

## Done in M2

- bc-calc v0.1.0 installed as a package from a reproducible wheel built from the tag (vendor/bc-calc/, D-24).
- Loader reads bc-dataset 1.3.0 (restrictions, maps, groups, enemy abilities, star codes, unit tables); fixture recut from 5b30c99 with 18 stages chosen for each feature.
- `src/bc_counters/profiles.py` (threat and unit profiles through bc-calc), `model.py` (ranking), `service.py`, `bc-counters stage` command, `config/weights.yml`, `tools/benchmark.py`.
- Schemas 0.2.0 for the site files; tests for known answers, properties, restrictions, warnings and spec section 9 edge cases.
- Decisions D-24 to D-39 and I-10; OQ-4, OQ-5 and OQ-10 answered; OQ-14 to OQ-16 opened.

## Next

M3: static site in `site/` (plain HTML, CSS, ES modules) with `site/app/model.js` mirroring `model.py`; 100-case Python and JavaScript parity test; site data for all four regions from the dev zips; refresh, pages and keepalive workflows. Then M4: README, HOW_IT_WORKS (worked example), LIMITATIONS, WEIGHTS, GLOSSARY, BENCHMARKS, CROSSCHECK_BCU, ACCURACY, HUMAN_VERIFICATION, checklists, the 5-record self-check, ship-check.

## Blockers

- bc-dataset and bc-calc are not published; site data comes from dev-only zips (D-7, D-24).
- The wiki is blocked here; human tasks wait in STAGE1_REPORT.md.

## Prompt to resume

"Read CLAUDE.md, docs/SPEC.md, docs/PROGRESS.md and docs/DECISIONS.md. Continue Stage 2 from the next milestone listed above, then stop and report."
