Status: STAGE 2 IN PROGRESS
# Progress

Session handoff state (CLAUDE.md section 0).

## Stage and milestone

Stage 2 (build), milestone M1 (contracts) done on 2026-11-02. Stage 1 verdict was GO WITH CHANGES; Andrew's decisions of 2026-11-02 are in docs/DECISIONS.md. Per decision 1 this session ran M1 only. M2 waits for bc-dataset's increment.

## Done in M1

- Schemas: 8 written by `tools/gen_schemas.py` (threat profiles, unit profiles, lineup result, weights, golden case, benchmark, fixture provenance, site provenance), all at 0.1.0 (D-13); bc-checklist's `owned.schema.json` vendored byte for byte (D-14). `docs/DATA_DICTIONARY.md` regenerated.
- Real fixture: `fixtures/bc-dataset-en-14.7.0-subset/` cut byte for byte from the dev-only en zip of bc-dataset 04eb5bc by `tools/cut_dataset_fixture.py`, with PROVENANCE.json (D-15). The full zip loads too (5,025 stages, 49,043 spawn lines; dev-only test).
- Package `src/bc_counters/`: hash-checked stage-table loader (D-16), owned.json reader (hand check agreeing with the schema), benchmark overlap arithmetic, empty-but-valid site data build (D-18), CLI with `check-inputs` and `check-owned` (D-21). No runtime dependencies.
- Harness: `tools/golden.py` golden runner with 3 facts (D-17), `tests/golden/` (0 cases), `benchmarks/known_stages.yml` (empty template), `config/weights.yml` (empty), `tests/synthetic.py` (SYNTHETIC release builder in bc-dataset's layout and seeded owned sets), claims producers in `claims/counters.py`, caveat `fixture-partial`, two console examples in docs/MAINTAINING.md.
- `template_demo/` and the demo schema, claim, page and caveat removed.
- Docs: DECISIONS (Andrew's decisions; D-10 to D-23), OPEN_QUESTIONS (OQ-9 answered from the wiki capture: CC BY-SA 4.0), LAUNCH_CHECKLIST (CompaNyan issue draft, site data rebuild, public bc-calc tag), MAINTAINING (this repo's section), NOTICE (sources), CHANGELOG.
- `make verify` passes, also from a fresh clone. `make ship-check` is expected to fail until M4 (skeleton docs; D-10).

## Next

M2, core, once the audited bc-dataset increment is in docs/inputs/bc-dataset/:
1. Read the new inputs; list differences against the M1 schemas in DECISIONS; bump the schemas (minor) where the increment adds fields (restrictions, enemy abilities and immunities, star value, crowns). Recut the fixture from the new release (add a restricted stage and a multi-crown stage).
2. Install bc-calc as a package from the local tag v0.1.0 (06d6b3c; D-12) into the virtual environment; never import it from the folder.
3. Threat profiles and unit profiles through bc-calc; the not-scored list with ability names (decision 3); damage per attack, no DPS, attack cycle lower bound as modeled (decision 4b); warnings that block ranking (decision 4c, D-19).
4. `config/weights.yml` constants; deterministic greedy selection with stable tie-breaks; restriction filter; reasons, coverage, weak points, not-modeled list, sensitivity; `bc-counters stage <id> --owned owned.json`.
5. SYNTHETIC known-answer tests (spec section 8) and property tests, using `tests/synthetic.py`.

Then M3 (site, JS ranking, 100-case parity, refresh, pages and keepalive workflows) and M4 (docs, ACCURACY, HUMAN_VERIFICATION, self-check, ship-check).

## Blockers

- M2 waits for bc-dataset's increment to be audited and copied in (Andrew's decision 1).
- bc-dataset has no published release; bc-calc's tag is local only.
- The wiki is blocked here; the "Needs a browser or a human" items in docs/STAGE1_REPORT.md stay open except the licence (answered).
- Known ship-check failures for M4: skeleton markers in README.md and several docs; a placeholder word inside a quoted BCU comment (OQ-3) in docs/RECON.md, docs/OPEN_QUESTIONS.md and docs/STAGE1_REPORT.md (reword the quote).

## Prompt to resume

"Read CLAUDE.md, docs/SPEC.md, docs/PROGRESS.md, docs/DECISIONS.md and docs/STAGE1_REPORT.md. The bc-dataset increment is audited and copied into docs/inputs/bc-dataset/. Run Stage 2, milestone M2 only, then stop and report."
