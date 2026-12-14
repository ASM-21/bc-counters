# Launch checklist

What Andrew does by hand when the repo is ready to go public (CLAUDE.md section 6). Draft only: nothing here is posted by an AI session.

## Repo settings

- Description (133 characters): "Stuck on a Battle Cats stage? Pick the stage and your cats, get ranked lineup suggestions with the reasons. Open, offline, heuristic."
- Topics: battle-cats, the-battle-cats, nyanko-daisensou, ponos, lineup, stage-guide, team-builder, optimizer, heuristic.
- Upload `.github/social-preview.png` as the social preview.
- Labels: `wrong-value` (the issue form) and `pipeline-failure` (the refresh workflow).
- Pages: source "GitHub Actions".
- Tag the first release `v0.1.0` and label it beta in the release notes (spec acceptance criterion 9).

## Before announcing

Who to coordinate with first: the maintainers of the upstream projects this tool depends on.

Items added during Stage 2 (each is a human task; nothing is posted by an AI session):

1. Done 2026-12-14: `site/data/` is rebuilt from the four published bc-dataset releases. How it was done, for the next time: `python tools/build_site_data.py --dataset <release zip>` for each region, then check that `site/data/PROVENANCE.json` names a tag and has `"partial": false` (docs/MAINTAINING.md, caveat fixture-partial).
2. Replace the vendored bc-calc wheel with the public tag (it was not rebuilt when the bc-dataset inputs moved to the live data on 2026-11-19; it is rebuilt from bc-calc's final tag here, docs/DECISIONS.md D-65): in pyproject.toml set `[tool.uv.sources] bc-calc = { git = "https://github.com/ASM-21/bc-calc", tag = "v0.1.0" }`, run `uv lock`, delete `vendor/bc-calc/`, and run `make verify`. This needs bc-calc to be public first (docs/DECISIONS.md D-24).
3. Open a friendly issue on Ishidad/Battle-Cats-CompaNyan (https://github.com/Ishidad/Battle-Cats-CompaNyan), whose Party Planner also recommends a party for a stage, so the two tools can link to each other (Andrew's decision 2 of 2026-11-02). Draft, to be posted by Andrew only:

   > Title: Hello from bc-counters, a lineup helper that shows its reasons
   >
   > Hi! I maintain bc-counters (https://github.com/ASM-21/bc-counters), an open, offline tool that suggests Battle Cats lineups for a stage and shows every reason with its source. Your Party Planner does a similar job with a richer model, so I would like to link to CompaNyan from our README, and I would be glad if you linked back. bc-counters is Apache-2.0; nothing of CompaNyan was copied. Happy to hear any feedback.

4. Act on the open items in docs/AUDIT.md before announcing widely. Delta audit 3 (the top section, before going public) lists them; first among them the held-out benchmark entries (E-10), now filled from the wiki reading of 2026-11-30 (benchmarks/held_out_stages.yml, docs/DECISIONS.md D-79) and not yet audited; a delta audit should check them before announcing, as delta audit 3 asked. Delta audit 2's E-1, E-8, E-9, E-11 and E-12 were changed on Andrew's decisions of 2026-11-26 (D-71 to D-74) and checked by delta audit 3. Fill and review the benchmark (docs/BENCHMARKS.md); until it has at least 20 reviewed stages, say "beta" everywhere.
5. Data credit and the summon list (docs/DECISIONS.md D-66, D-67): on the published site and in a CLI result, check that the footer and the last line give the BCData credit ("game data sourced from BCData (https://git.battlecatsmodding.org/fieryhenry/BCData) which is hosted by fieryhenry (https://codeberg.org/fieryhenry)"), and put it in the release notes. Where BCData's live host can be reached, rerun `tools/summon_units.py` on the release's own version folders, so the summon list no longer rests on readings carried over from 14.7.0 and 15.0.0.
6. Coordinate with the maintainers of the projects this tool reads (bc-dataset and bc-calc in this suite; Battle Cats Ultimate and battlecatsinfo as sources read for understanding) and with the CompaNyan issue above.

## Where to announce

- r/battlecats (a single text post, using the draft below).
- The Battle Cats Wiki community pages on Miraheze (ask before linking from articles).
- Battle Cats Discord servers, in their tools or resources channels, following each server's rules.

## Draft announcement

> bc-counters is a free, open tool that suggests lineups for a Battle Cats stage from the cats you own, and shows why: damage numbers, trait coverage, weak points and what it cannot model. It is not a simulator and it is in beta. Stages with aliens, crowns or time limits, or mostly enemies whose counters it cannot score, get a warning instead of a ranking. Your cat list never leaves your browser, and it never asks for transfer codes. It covers en, jp, kr and tw data from the newest game files in BCData, credited on the site and in the CLI. Feedback and wiki-based checks are very welcome: the repo explains how to report a wrong value.
