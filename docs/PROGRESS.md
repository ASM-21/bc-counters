Status: STAGE 1 COMPLETE
# Progress

Session handoff state (CLAUDE.md section 0).

## Stage and milestone

Stage 1 (recon) complete on 2026-11-01. Verdict: GO WITH CHANGES (docs/STAGE1_REPORT.md). Stage 2 has not started and waits for Andrew's decisions.

## Done

- docs/RECON.md: inputs checked against the spec (all hashes match), real-data scan of the dev-only bc-dataset zips, what bc-calc 53f5284 supports, reachability, upstream facts (lineup size, restrictions, spawns, magnification, immunities, wallet), existing tools and name search, licences. Commit cdcef4f.
- docs/OPEN_QUESTIONS.md (OQ-1 to OQ-13) and docs/DECISIONS.md (D-1 to D-9, input differences I-1 to I-9). Commit 6c9e197.
- docs/STAGE1_REPORT.md and this file: the commit that adds them.

## Next

1. Andrew answers the eight decisions in docs/STAGE1_REPORT.md.
2. If decision 1 is the default: open a bc-dataset increment (restrictions with map-ID link, enemy abilities and immunities, star value, crowns); tag bc-calc v0.1.0 (decision 2).
3. Stage 2, M1 (contracts and harness), which does not depend on the increment.

## Blockers

- Decisions from Andrew (STAGE1_REPORT.md).
- bc-calc has no tag; bc-dataset has no published release.
- The Miraheze wiki is blocked here; six items wait under "Needs a browser or a human" in STAGE1_REPORT.md.

## Prompt to resume

"Read CLAUDE.md, docs/SPEC.md, docs/PROGRESS.md and docs/STAGE1_REPORT.md. Andrew's decisions on Stage 1 are: <answers>. Run Stage 2, milestone M1 only, then stop and report."
