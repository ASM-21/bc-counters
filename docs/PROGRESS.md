Status: STAGE 2 IN PROGRESS
# Progress

Session handoff state (CLAUDE.md section 0).

## Stage and milestone

Stage 2 (build). M1 done 2026-11-02. M2 done 2026-11-03. Fix for summon-only units (orchestrator spot check) done 2026-11-03 (D-40, D-41). M3 (delivery) done 2026-11-03. Next: M4.

## Done in M3

- `site/` (index.html, app/main.js, app/model.js, app/style.css): stage search by name, ID and family label; region; owned.json import, quick list, own-everything; level tier; wallet; weight sliders; share link; results with reasons, coverage, weak points, swaps, not scored, not modeled, disclaimer and labels.
- `site/data/` for en, jp, kr and tw from the dev-only 5b30c99 zips (D-42); messages.json shares the contract with the browser.
- Parity: `tests/test_parity.py` (120 cases, exact) and `tests/js/` (node --test).
- `tools/refresh.py` with gates and tests; `.github/workflows/refresh.yml` and `pages.yml` (action SHAs checked).
- Decisions D-40 to D-47.

## Next

M4: README to the section 5 standard with a real example from `make claims`; docs/HOW_IT_WORKS.md (worked example from real data), LIMITATIONS (started), WEIGHTS, GLOSSARY, BENCHMARKS, CROSSCHECK_BCU, ACCURACY (status table), HUMAN_VERIFICATION, FIRST_RUN_CHECKLIST, LAUNCH_CHECKLIST, TAKEDOWN, CONTRIBUTING; reword the quoted placeholder word in Stage 1 docs; 5-record self-check; `make verify` and `make ship-check` from a fresh clone.

## Blockers

- bc-dataset and bc-calc are not published; site data comes from dev-only zips (D-7, D-24).
- The wiki is blocked here; human tasks wait in STAGE1_REPORT.md.

## Prompt to resume

"Read CLAUDE.md, docs/SPEC.md, docs/PROGRESS.md and docs/DECISIONS.md. Continue Stage 2 from the next milestone listed above, then stop and report."
