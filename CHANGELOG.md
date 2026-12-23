# Changelog

All notable changes to this repo are listed here. The format follows
[Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), and versions
follow [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html).
Breaking changes to outputs or schemas happen only in major versions.

## [Unreleased]

### Fixed

- package.json declares `"type": "module"`, as in bc-changes and
  bc-checklist. Without it, node warned (MODULE_TYPELESS_PACKAGE_JSON) and
  parsed `site/app/model.js` twice on every test import. The parity test now
  fails if that warning comes back.

### Changed

- bc-calc is installed from its public tag v0.1.0 on GitHub (commit ceccc84,
  pinned in uv.lock), the same code as the vendored wheel it replaces;
  `vendor/bc-calc/` is gone and the site's provenance note says where bc-calc
  comes from (D-83). No counter pick or number changes.
- The README links the published site and shows one screenshot of it
  (docs/img/site-lineup.png, D-84).

- The site data now comes from bc-dataset's 16.x releases (en, kr and tw
  16.0.0, jp 16.1.0). The summon-only list gains 876 in en, kr and tw and the
  new unit 887 in every region; 887 rests on its release cost alone until a
  wiki check (D-82). The test fixture stays on en-15.6.1; the list keeps each
  region's earlier version under `history` for it.

### Fixed

- The weekly refresh could not land new releases: it stopped at the summon
  gate on the new unit 887, it left docs/inputs/bc-dataset/ on the old
  releases (so `make verify` would fail on the tag check), and it did not
  rewrite claims before verifying. It now copies the inputs from the same
  zips (tools/inputs_copy.py), rewrites claims, and commits both with the
  data. The 2026-12-08 failure (issue #2) came from bc-dataset's releases
  not being public yet.

- bc-calc is now the wheel built from its published v0.1.0 tag (release/0.1,
  ceccc84) instead of a never-published local tag (fb48e7f). Every counter
  pick and number on the site is unchanged; the site data's provenance note
  names the real tag (D-80).
- The site's stage, enemy and unit data now comes from bc-dataset's first
  published releases (en-15.6.1, jp-15.7.2, kr-15.6.1, tw-15.6.1) instead of
  unpublished dev-only zips. The game versions are the same as before, so no
  counter pick changes; what changes is that each region's PROVENANCE.json now
  names a public release anyone can download and check. The test fixture is cut
  from the published en release, and tools/build_site_data.py and
  tools/cut_dataset_fixture.py name a published zip by its tag.

### Fixed

- Accessibility: text boxes and drop-down menus now have borders with at least
  3:1 contrast in light and dark mode (WCAG 2.1 1.4.11), so they can be found on
  the page by people with low vision; the borders were about 1.5:1.

### Changed

- The benchmark reports a stage-blind popularity baseline on the held-out set
  (D-81): the 10 cats the first set links most that the mode can field hold 26
  of 147 recommended cats, more than the tool's lineup 1 in every mode (14, 10,
  10). README and BENCHMARKS now say so plainly.
- The held-out benchmark set is filled (D-79) from the wiki reading of
  2026-11-30, copied into benchmarks/captures/ with its provenance: 20 entries,
  and 41 candidates recorded as skipped with their reasons. `tools/held_out_read.py`
  derives both from the reading and checks the committed files against it.
  Held-out result: the typical collection puts 14 of 147 recommended cats in
  lineup 1 (chance about 3.2), every form owned 10 (2.7), typical plus Uber Rare
  10 (2.7). Every mode beats chance; the typical collection's lead is small, so
  it is not shown to be the reason. README, ACCURACY and BENCHMARKS say so.
  Held-out skip records may carry a `note` (schema unchanged otherwise).
- Wiki checks of 2026-11-30 recorded as evidence (D-80): the six newer summon
  units are summons on the wiki; three changed maps show the crowns the data
  has; RS-343-00 does not (page 1, data 2), an open question for an in-game look
  (OQ-20). No ranking change.
- The held-out benchmark stages are pre-registered (D-78):
  benchmarks/held_out_candidates.yml holds the 80 candidates drawn with seed
  20261126 and the rule that picks the first 20 to read; the benchmark refuses
  held-out entries that do not follow it.
- Fill with the next best (D-71): when every cat left is over the role limit
  (`max_same_role`), the remaining slots take the best cats left and say "Over the
  role limit"; JSON slots gain `over_role_limit`. In en, short first lineups fall
  from 405 to 29 stages with every form owned and from 596 to 29 with the typical
  collection.
- Stages whose rules allow only cats with no name in the region get a warning
  instead of a ranking (`no_named_unit_allowed`, D-72): 22 more en stages are not
  ranked (2,879 of 5,473).
- Every result names the owned set it assumed (`owned.mode` and a "Cats:" line,
  D-73), and JSON results carry BCData's credit sentence (`data_credit`, D-74).
- An alien or starred enemy that comes only as late filler still blocks the
  stage (D-59 addendum); no stage changes today.
- Benchmark (D-75): a held-out set (benchmarks/held_out_stages.yml, empty until
  its wiki pages are read) is scored apart from the first 20 stages; each set is
  reported in three modes, including the typical collection plus Uber Rare cats,
  with a chance level each. First set: typical 9 of 91 (was 8).
- Schemas 0.5.0; site data rebuilt (D-76). The site no longer requests a missing
  favicon (D-77).
- Inputs moved to the live game data (D-65): bc-dataset f48d1eb, en, kr and tw
  15.6.1 and jp 15.7.2 from BCData's live host (were 14.7.0 and jp 15.0.0).
  site/data rebuilt from its four zips; the real fixture recut as
  fixtures/bc-dataset-en-15.6.1-subset. en: 5,473 stages (2,901 ranked) and
  2,155 forms (1,230 scored), from 5,025 (2,661) and 2,062 (1,201). Upstream
  changes carried through: form counts from the picture book file, placeholder
  units left out, crown counts read by header, RND linked (its multi-crown maps
  are no longer ranked). The vendored bc-calc wheel is unchanged until launch.
- config/summon_units.yml written for the new versions (D-66):
  `tools/summon_units.py --data` carries the older BCU reading over and adds
  newer summon-only units from battlecatsinfo where every form costs 0
  (838, 839, 855, 860, 875; jp also 876); schema field `battlecatsinfo_only`.
- The BCData credit is on every CLI text result, the site footer, the
  PROVENANCE.json notes, the README and NOTICE (D-67).
- Wiki golden cases re-pinned to en 15.6.1, all pass; a skipped real case now
  fails the tests (D-68).
- Benchmark rerun (D-69): typical collection 8 of 91 (was 9; one stage is now
  multi-crown), own everything 1 of 91; close-call margin stays 2 percent.

- Late filler (D-59): non-boss spawn lines that first appear at 15 minutes or
  later are left out of the enemy list and threat, and named on each result, as
  the wiki's stage pages do. README example and counts change; schemas 0.4.0.
- Lineup size is cross-checked* with wiki revisions (D-62).
- Close calls (D-57): a slot's runner-up is always a different cat, never another
  form of the picked one, since a lineup holds one form per cat. On a 25-stage
  sample, flagged slots fall from 73 to 51 percent. The 2 percent margin stays
  until the wiki benchmark exists.
- config/summon_units.yml regenerated: schema version 0.3.0, lists unchanged
  (D-58).
- Relabel (2026-11-05): battlecatsinfo is not a second source, so every status
  that rested on Battle Cats Ultimate plus battlecatsinfo is single-source.
  Inputs bc-dataset b584f08 and bc-calc fb48e7f (rebuilt wheel); site data
  rebuilt. The spawn-time line on results is in plain words.
- Post-audit (Andrew, 2026-11-04): stages where half or more of the threat is
  witch, eva, colossus, behemoth or sage enemies get a warning instead of a
  ranking; every result says threat shares ignore when enemies appear; lineups
  and slots that are near-ties are marked as close calls (new weight
  `close_call_pct`). Schemas 0.3.0; site data rebuilt. A weights file given with
  `--weights` must now set `close_call_pct` too (start from config/weights.yml).

### Added

- Rarity names for all six codes cited from wiki unit pages (D-64).
- Typical collection (D-63): every Normal to Super Rare cat, as a benchmark
  mode, `bc-counters stage --typical` and a site option; 20-stage benchmark: 9 of
  91 recommended cats in lineup 1 (1 of 91 when every cat is owned).
- Seven wiki golden cases (G0001 to G0007) and a 20-stage benchmark with a
  second, percentile view (D-60); close-call margin review (D-61).

- Shared tools in `tools/`: claims checker, console example runner, schema
  validator, data dictionary generator, canonical JSON writer, polite HTTP
  client, one-issue-per-failure GitHub issue tool, static site offline check,
  social preview renderer, keepalive and ship check.
- Makefile targets `verify`, `claims`, `examples`, `test`, `lint` and
  `ship-check`.
- CI and keepalive workflows with third-party actions pinned to commit SHAs.
- "Report a wrong value" issue form.
- Documentation skeletons, LICENSE, NOTICE, CITATION.cff, CONTRIBUTING.md and
  ROADMAP.md.
- Milestone M1 (contracts): JSON Schemas for threat profiles, unit profiles,
  lineup results, model weights, golden cases, the benchmark and provenance,
  written by `tools/gen_schemas.py`; bc-checklist's owned.json schema vendored.
- A hash-checked loader for bc-dataset's stage tables and the
  `bc-counters check-inputs` and `check-owned` commands.
- A small real fixture cut byte for byte from bc-dataset en 14.7.0, with
  PROVENANCE.json, and `tools/cut_dataset_fixture.py` to recut it.
- Empty but valid site data files built from the fixture.
- The golden case runner (`tools/golden.py`), the benchmark template and its
  overlap arithmetic, and a SYNTHETIC release builder for known-answer tests.

- Milestone M2 (core, bc-dataset 5b30c99 and bc-calc v0.1.0): threat and unit
  profiles through bc-calc, the ranking model with reasons, coverage, weak
  points, swaps and the not-modeled list, stage restrictions, warnings instead
  of rankings for alien, starred, timed, multi-crown and cost-limited stages,
  `bc-counters stage`, `config/weights.yml` and the benchmark runner.
- Summon-only units are never suggested (`config/summon_units.yml`).
- Milestone M3 (delivery): the static site in `site/` with a JavaScript copy of
  the model checked by a 120-case parity test, site data for en, jp, kr and tw,
  and the refresh and pages workflows.
- Milestone M4 (docs): README, HOW_IT_WORKS, LIMITATIONS, WEIGHTS, GLOSSARY,
  BENCHMARKS, CROSSCHECK_BCU, ACCURACY, HUMAN_VERIFICATION, SELF_CHECK and the
  checklists.

### Removed

- The template demo (`template_demo/` and its schema, claim, page and caveat).

### Fixed

- Delta audit 2: a lineup with empty slots no longer says the slots "could be
  filled from your cats" when other eligible cats were left out by the
  diversity rule (`max_same_role`); it now names that rule. Text only; the
  ranking is unchanged.
- Delta audit 2: the summoning line in every result's not-modeled list says
  the summon list is Battle Cats Ultimate's rule read on older game files and
  carried over, plus newer units battlecatsinfo marks (D-66), instead of
  "Battle Cats Ultimate's rule on the game files".
- Delta audit 2: `bc-counters stage` refuses two sources of cats in one run
  (`--owned`, `--all`, `--typical`; exit 2); before, `--typical` or `--all`
  silently replaced the owned.json given with `--owned`.
- Delta audit: a close call whose runner-up is another form of the same cat
  now says so ("another form of this cat") in the CLI and the site, instead of
  reading as a different cat. Player docs cite docs/DECISIONS.md entries
  instead of naming who decided.
- Stage 3 audit: a missing or unreadable `--weights` file, or a folder given
  as owned.json, now exits 3 with a message instead of a stack trace.
- Stage 3 audit: summon-only forms (stored cost 0, recharge 0) no longer set
  the score references, so the economy weight and the wallet setting change
  results again. The README example's lineup 1 score moved from 8.28 to 8.43;
  its cats are unchanged.
- Stage 3 audit: the bc-calc dependency is a direct git reference to its
  v0.1.0 tag, so `pip install git+https://github.com/ASM-21/bc-counters@...`
  never looks for a package named bc-calc on PyPI (there is none).
- Stage 3 audit: docs/ACCURACY.md labels "how restrictions combine"
  single-source (battlecatsinfo ports BCU's function, so it is not a second
  source) and splits the stage time limit (single-source) from the family code
  (cross-checked\*). README counts: cross-checked\* 11, single-source 15.
- Stage 3 audit: NOTICE names bc-dataset 5b30c99, the commit the fixture and
  site/data come from; the README's family and level-tier numbers are claim
  markers.
- Stage 3 audit: docs/LIMITATIONS.md has a protected caveat that threat
  shares ignore when an enemy first appears, and that stages dominated by
  traits whose counters are not scored are still ranked.
- Stage 3 audit: freeze, slow and knockback earn crowd-control credit only
  against enemies with one of the cat's target traits (Battle Cats Ultimate's
  rule, single-source); before, a cat got credit against every enemy not
  immune. README example: Ultima Galaxy Cosmo loses its crowd-control role and
  moves to row 2, Sniper the Heavy joins row 1, Stone Cat leaves; lineup 1
  score 8.43 to 8.58. docs/ACCURACY.md gains the rule as a single-source row.
