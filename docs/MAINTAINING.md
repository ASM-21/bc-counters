# Maintaining

How the shared machinery from bc-template works, and how to keep it working with almost no effort. The sections up to "Removing the template demo" come from the template and stay true in every repo; the last section is this repo's own.

## Make targets

| Target | What it does |
|---|---|
| `make verify` | `lint`, `test`, schema validation, data dictionary check, claims check, console examples, site offline check, social preview check. Must pass from a fresh clone. |
| `make lint` | `ruff check .` with the settings in pyproject.toml. |
| `make test` | `pytest`, then `node --test`. If node is missing it is skipped with a note, unless JavaScript tests exist, in which case it fails. |
| `make claims` | Rewrites every claim marker from its producer, then lists numbers outside claim markers (warnings only). |
| `make examples` | Runs every `console example` block in README.md and docs/. |
| `make dictionary` | Regenerates docs/DATA_DICTIONARY.md from the schemas. |
| `make social-preview` | Regenerates .github/social-preview.png from project.json. |
| `make ship-check` | The final gate. Fails on the untouched template by design. |

Python runs through `uv run --frozen`, so every command uses the versions pinned in uv.lock. `make verify PY=python3` uses another interpreter that already has the packages.

## Claims and caveats

A number in README.md or docs/ that comes from an output sits inside a claim marker, written as `<!-- claim:some-id -->42<!-- /claim -->`. A producer in `claims/*.py` returns the text, through a module-level `CLAIMS: dict[str, Callable[[], str]]`. `make claims` rewrites the markers; `make verify` fails, showing the expected and the found text, when a marker is stale. Markers inside code spans and code blocks are treated as examples and ignored, and docs/inputs/ is never scanned.

A caveat paragraph starts with `<!-- caveat:some-id -->`. Every ID in caveats.txt must appear exactly once in README.md or docs/, so deleting a caveat fails the build.

`python tools/claims.py --lint-numbers` lists numbers outside claim markers. It ignores versions, years, section and step numbers, numbered list items, headings, URLs and console examples. Treat each line it prints as a question: should this number come from an output?

## Console examples

A fenced block with the info string `console example` is run by `make examples`. Lines starting with `$ ` are commands, run through the shell from the repo root with a timeout (60 seconds unless `timeout=N` is given). The lines after a command are its expected output, stdout and stderr together. A line that is exactly `...` matches any number of lines. Every command must exit 0, except that `exit=N` in the info string sets the expected exit code of the last command in the block.

Example commands must not modify tracked files. In a git checkout the runner compares the working tree before and after and fails if a tracked file changed. Write scratch output to a temporary or ignored location.

## Schemas and the data dictionary

Every output has a JSON Schema (Draft 2020-12) in `schemas/` with a `schema_version` property. `schemas/MAP.yml` maps glob patterns of data files to schemas; `tools/validate_schemas.py` checks JSON, JSONL and YAML files and prints the file, the path inside it and the rule broken.

Every property needs `description`, `x-unit` (a string, or null when there is no unit) and `examples`. `tools/data_dictionary.py` writes docs/DATA_DICTIONARY.md from the schemas and lists every field that lacks one of these. `make verify` fails if the committed dictionary is stale; run `make dictionary` and commit.

## Outputs, fetching and failures

- Write outputs with `tools/stable_json.py` (`write_if_changed`, `write_jsonl_if_changed`). Keys are sorted, the format is fixed, and a file is only rewritten when its bytes change, so a workflow can commit only when output changed.
- Fetch with `tools/polite_http.py`. Create one `PoliteClient` per run. It sends a User-Agent with the repo URL, uses ETag and Last-Modified with a cache in `.cache/http/`, retries only network errors and 5xx with capped exponential backoff, stops at once on 403 or 429, and refuses a second fetch of the same URL in one run. `BC_OFFLINE=1` serves fixtures only.
- When a pipeline gate fails, keep the last good output and call `tools/gh_issue.py` with a stable failure key. It keeps exactly one issue per key, found by a hidden marker in the issue body: it updates the open one, reopens the newest closed one, or creates one. The workflow job needs `permissions: issues: write` and `GITHUB_TOKEN` in its environment. `--dry-run` makes no network calls.

## Static site

If the repo has a `site/` folder, `tools/site_offline_check.py` fails on any load from another origin in HTML, SVG, CSS or JS. Plain `<a href>` links are allowed. Namespace URIs that browsers never fetch go in tools/site_offline_allow.txt. Vendor third-party files into `site/` instead, and record their licence in NOTICE.

## Social preview

`make social-preview` draws the 1280x640 image from `repo_name`, `description` and `repo_url` in project.json, with flat shapes and Pillow's embedded Aileron font (licence in NOTICE). `make verify` fails when the committed image no longer matches project.json. Upload the image in the repo settings by hand; it is listed in docs/LAUNCH_CHECKLIST.md.

## Scheduled workflows and the keepalive

The rule, from the GitHub documentation source (repository github/docs at commit 497671ebee089b38c8dc13ee9d09422405556ef3, read through raw.githubusercontent.com on 2026-10-19):

- data/reusables/actions/scheduled-workflows-disabled.md: "In a public repository, scheduled workflows are automatically disabled when no repository activity has occurred in 60 days."
- content/actions/reference/workflows-and-actions/events-that-trigger-workflows.md, section `schedule`: scheduled workflows run only on the default branch, with `GITHUB_SHA` the last commit on the default branch and `GITHUB_REF` the default branch. The same page says a deactivated scheduled workflow is reactivated when a user with write permission commits a change to its `cron` schedule.
- data/reusables/actions/schedule-delay.md: scheduled runs can be delayed at busy times, including the start of every hour, so the cron minute here is 17.
- content/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows.md: how to re-enable a disabled workflow by hand (Actions tab, or `gh workflow enable`).

`.github/workflows/keepalive.yml` runs weekly. `tools/keepalive.py` checks the committer date of the newest commit and, only if it is more than 45 days old, rewrites `.github/keepalive.txt` and commits it as `github-actions[bot]`; the workflow then pushes. With a weekly run the commit lands between day 45 and day 52, before day 60. Do not change it to commit daily. Not stated in the pages above, and so unverified: that a push made with the workflow's GITHUB_TOKEN counts as "repository activity". This is in docs/FIRST_RUN_CHECKLIST.md.

## CI and when ship-check runs

`.github/workflows/ci.yml` runs `make verify` on every push and pull request. Its last step runs `make ship-check` only when the folder `template_demo/` does not exist. The step is a shell test (`if [ -d template_demo ]`), so the template and a repo still in M1 stay green, and from the moment M1 deletes the demo every push is held to the ship rules. Checkout uses `fetch-depth: 0` because ship-check reads every commit author.

## What ship-check enforces

Settings live in tools/ship_check.toml; change them only with a line in docs/DECISIONS.md.

- Placeholder words and leftover skeleton markers in any text file, except CLAUDE.md, docs/SPEC.md, tools/ship_check.py and tests/tools/. The word list is in tools/ship_check.py.
- Template leftovers: `template_demo/`, any other path with template_demo in its name, TEMPLATE_README.md, project.json still naming the template, and CITATION.cff whose title or repository-code does not match project.json.
- Em dashes and en dashes in docs: Markdown, text, CFF and HTML files, NOTICE and the issue forms.
- Image, audio, video and archive files, except `.github/social-preview.png`.
- Data files over 256 KB outside folders named fixtures, samples or data.
- Loads from other origins in `site/`.
- Secret patterns (GitHub, AWS, Slack and Google keys, private keys, long quoted values assigned to names like api_key or password).
- Commit authors other than the noreply address in CLAUDE.md section 1 and the GitHub Actions bot.
- Workflow lines marked `# SHA UNVERIFIED`.

## Pinned actions

Each third-party action is pinned to a full commit SHA with the tag in a comment. They were checked on 2026-10-19 with `git ls-remote --tags` against the action's own repository (each tag is a lightweight tag that points straight at the commit), and the action.yml at each SHA was read to confirm the inputs used.

| Action | Tag | Commit |
|---|---|---|
| actions/checkout | v7.0.1 | 3d3c42e5aac5ba805825da76410c181273ba90b1 |
| actions/setup-python | v7.0.0 | 5fda3b95a4ea91299a34e894583c3862153e4b97 |
| astral-sh/setup-uv | v10.3.0 | 1c37ad07a6a961277cf70c0d37d6f313000f5884 |
| actions/configure-pages | v6.0.0 | 45bfe0192ca1faeb007ade9deae92b16b8254a0d |
| actions/upload-pages-artifact | v5.0.0 | fc324d3547104276b827a68afc52ff2a11cc49c9 |
| actions/deploy-pages | v5.0.1 | 368f82528645a54fb793d4d04e342629a3f51346 |

The three Pages actions were added for this repo on 2026-11-03 the same way: `git ls-remote --tags` (lightweight tags), and their action.yml read at each SHA through raw.githubusercontent.com (`path` is the only input used).

To update one: run `git ls-remote --tags https://github.com/OWNER/ACTION`, take the commit for the new tag (for an annotated tag, the line ending in `^{}`), read its action.yml, and change the SHA and the comment together. If a SHA cannot be checked, mark the line `# SHA UNVERIFIED` and add it to docs/FIRST_RUN_CHECKLIST.md; ship-check will refuse to pass until it is checked.

## Dependencies and the lockfile

The lockfile is uv.lock, made with uv 0.11.32; CI installs the same uv version. The tools' packages are in the `tools` dependency group and pytest and ruff in `dev`; a tool's own runtime dependencies go in `[project] dependencies`. `exclude-newer` in pyproject.toml makes uv ignore releases newer than a fixed date, so a lock never picks up a package released days earlier. To refresh: move that date to about two weeks before today, run `uv lock --upgrade`, run `make verify`, and commit pyproject.toml and uv.lock together.

## Removing the template demo

In M1, once the repo has its first real schema, output, claim and console example, delete all of these, then run `make dictionary` and `make verify`:

- the folder `template_demo/`
- `schemas/template_demo_output.schema.json` and its line in `schemas/MAP.yml`
- `claims/template_demo.py`
- `docs/TEMPLATE_DEMO.md` and the `template-demo-synthetic` line in caveats.txt

`make verify` names anything left behind (a MAP.yml line pointing at a deleted schema, a caveat ID with no marker), and `make ship-check` names any leftover file.

## This repo's pipelines

Each workflow this repo adds: what it fetches, its schedule, its sanity gates, its failure keys, and how to rerun it by hand. The refresh and pages workflows arrive in milestone M3; until then this section describes the inputs, the data build and the test harness from milestone M1.

### Inputs and the real fixture

bc-counters reads bc-dataset's tables (spec section 4). bc-calc's loader does not read the stage tables, so `src/bc_counters/stage_data.py` reads `stages`, `stage_spawns`, `enemies`, `enemy_stats` and `names` itself (docs/DECISIONS.md I-6), from a release zip, an extracted release or a fixture folder. It fails closed: a table with the row count `_versions` lists must have the listed SHA-256; a table with fewer rows is accepted only when the folder's PROVENANCE.json lists that file's own hash; a missing column, a mixed region, a repeated key or a spawn line naming an unknown stage or enemy stops it. Exit code 3, with what to do.

<!-- caveat:fixture-partial -->The committed fixture is a small real subset of a release, not the whole release. `fixtures/bc-dataset-en-15.6.1-subset/` holds <!-- claim:fixture-stage-count -->18<!-- /claim --> of the <!-- claim:fixture-release-stage-count -->5473<!-- /claim --> stages of bc-dataset <!-- claim:fixture-region-version -->en 15.6.1<!-- /claim --> (the published release en-15.6.1; its inputs were copied from bc-dataset commit <!-- claim:fixture-dataset-commit -->820541e<!-- /claim -->), with <!-- claim:fixture-spawn-line-count -->265<!-- /claim --> spawn lines, the <!-- claim:fixture-enemy-count -->70<!-- /claim --> enemies they spawn and <!-- claim:fixture-unit-count -->25<!-- /claim --> units. Every line is copied byte for byte; the selection and the reason for each stage and unit are in its PROVENANCE.json. That data is en 15.6.1; the live game can be a version ahead. Tests run on this subset; the committed site data in `site/data/` is built from the four published release zips (en-15.6.1, jp-15.7.2, kr-15.6.1, tw-15.6.1), and its PROVENANCE.json names each release tag. The weekly refresh rebuilds it when bc-dataset publishes a newer release.

To recut the fixture from the en release zip (never commit the zip): `python tools/cut_dataset_fixture.py --zip <path to bc-dataset-en-15.6.1.zip>`. With `--check` it compares instead of writing. The test `test_full_release_zip_and_fixture_cut` runs this check and loads the full zip when the environment variable `BC_DATASET_RELEASE_ZIP` names the zip; otherwise it is skipped.

```console example
$ python -m bc_counters check-inputs fixtures/bc-dataset-en-15.6.1-subset
ok: bc-dataset en 15.6.1 (bc-dataset-en-15.6.1-subset), a partial subset
  18 stages (17 with a name), 265 spawn lines, 70 enemies
  hashes: full tables match _versions; subset tables match the fixture's PROVENANCE.json
```

### Schemas and site data

bc-counters' own schemas are written by `tools/gen_schemas.py` (edit it, run it, commit; a test fails when a committed schema is stale). There are <!-- claim:schema-count -->14<!-- /claim --> schemas; `schemas/owned.schema.json` is bc-checklist's, vendored byte for byte, and a test compares it with docs/inputs/bc-checklist/. Their version is 0.x while the tool is in beta (docs/DECISIONS.md D-13).

`python tools/build_site_data.py --dataset <release or fixture>` (repeat `--dataset` per region) writes, per region, `site/data/<region>/stage_index.json`, `enemies.json`, `units.json` and one `stages/<FAMILY>.json` per stage family, plus `site/data/weights.json` and `site/data/PROVENANCE.json`. Data files are one compact canonical line each; a file is rewritten only when its bytes change, and files a build no longer makes are removed. The committed site data currently holds <!-- claim:site-stage-count -->5521<!-- /claim --> en stages, <!-- claim:site-rankable-count -->2892<!-- /claim --> of them ranked, and <!-- claim:site-form-count -->2180<!-- /claim --> forms, <!-- claim:site-scored-count -->1234<!-- /claim --> of them scored. A test fails when the committed files differ from a fresh build.

### Golden cases, benchmark and synthetic data

- Golden cases (tests/golden/, schemas/golden_case.schema.json) record what a person saw in the game or on a wiki revision. `python tools/golden.py` checks each one against what bc-counters uses (the lineup size of <!-- claim:lineup-slot-count -->10<!-- /claim --> slots, or a stage's enemies). A bad case file stops the run; a failing case fails `make test`. There are <!-- claim:golden-case-count -->7<!-- /claim --> cases so far.
- The benchmark has two sets in the same format: benchmarks/known_stages.yml, the first <!-- claim:benchmark-stage-count -->20<!-- /claim --> stages, and benchmarks/held_out_stages.yml, stages that played no part in defining the typical collection (<!-- claim:benchmark-heldout-stage-count -->20<!-- /claim --> so far; docs/DECISIONS.md D-75). Filling them is a human task; never add an entry the wiki was not read for. The held-out set may only take the pre-registered candidates of benchmarks/held_out_candidates.yml, in their order, recording every candidate passed over under `skipped` with its reason (D-78); `tools/benchmark.py --write-candidates` writes that file once and refuses to redraw it. `tools/benchmark.py` scores each set on its own in three modes, with a chance level each, and stops if a stage is in both files; the top-K overlap arithmetic is in `src/bc_counters/benchmark.py`. The held-out set was filled on 2026-11-30 (D-79) from a wiki reading copied into benchmarks/captures/; `python tools/held_out_read.py` derives the entries and skips from that reading and checks the committed files against it (a test runs it), and stops at the first candidate where the reading and the list disagree. After any change to either set, run `make claims`: the README, ACCURACY and BENCHMARKS sentences that state its result are claim markers.
- `tests/synthetic.py` writes SYNTHETIC releases in bc-dataset's layout for known-answer tests, and seeded owned sets for property tests. Synthetic files are named `SYNTHETIC_` and never appear in docs as game data.

```console example
$ python tools/golden.py
golden: 7 case(s): 7 pass, 0 fail, 0 skipped
```

### Workflows

| Workflow | When | What it does | Failure keys |
|---|---|---|---|
| `ci.yml` | every push and pull request | `make verify` (includes the 120-case Python and JavaScript parity test, which fails in CI if node is missing), then `make ship-check` | none (a red run) |
| `refresh.yml` | Tuesdays 06:23 UTC and by hand | `tools/refresh.py`: reads bc-dataset's LATEST.json, downloads each published zip once, checks its sha256, builds into a temporary folder, runs the gates (schemas; stage and form counts may drop at most 10%; at most 50% of stage profiles may change), writes only if all pass, then `make verify`, then commits as github-actions[bot] only if site/data changed | `refresh:latest-json`, `refresh:<region>-download`, `refresh:<region>-sha256`, `refresh:build`, `refresh:schema`, `refresh:<region>-stages-drop`, `refresh:<region>-forms-drop`, `refresh:<region>-large-change` |
| `pages.yml` | pushes that touch site/ and by hand | publishes `site/` to GitHub Pages | none |
| `keepalive.yml` | weekly | the template's keepalive | none |

While bc-dataset has no published release, `refresh.yml` ends with "nothing to do" and changes nothing. To accept a large but correct change, run `python tools/refresh.py --accept-large` locally after checking a sample, and commit. To rebuild from local zips (as was done for the committed data): `make site-data BC_DATASET=<zip>` for one region, or `python tools/build_site_data.py --dataset <zip> ...` with one `--dataset` per region.

The summon-only list (config/summon_units.yml, D-40) is rederived for a new game version with `python tools/summon_units.py` (its `--help` shows the arguments); the build stops until it fits the data. It needs a clone of BCData (read with git, read only) and of battlecatsinfo. When the clone has the new version's folder, point `--folder` at it. When it does not (BCData's live host was blocked from the sandbox that made the current list), add `--data <the new release zip>`: the tool carries over the reading of the older folder and lists newer units that battlecatsinfo marks and that cost 0 in every form, with unknown summoners (docs/DECISIONS.md D-66). A newer unit that only one of the two marks stops it; check that unit on the wiki before changing anything. A newer unit that costs 0 in every form and that battlecatsinfo is silent about can be listed with `--release-only UNIT` (D-82; 887 since 16.0.0). When the list moves to a new game version, the earlier list stays under `history`, so the fixture keeps validating. The refresh also copies docs/inputs/bc-dataset/ (samples, data dictionary, tags) from the same zips and rewrites claims before `make verify`.

### The site

`site/` is plain HTML, CSS and ES modules with no build step: `index.html`, `app/main.js` (the page), `app/model.js` (the ranking, a line-by-line copy of `src/bc_counters/model.py`) and `app/style.css`. It loads only `site/data/`. When `model.py` changes, change `model.js` the same way; `tests/test_parity.py` fails until they agree. To look at it locally: `python -m http.server -d site` and open http://127.0.0.1:8000/.

### CI and ship-check

CI runs `make verify`, then `make ship-check` (the template demo is gone). Both pass from a fresh clone since M4. CI can only pass once node is on the runner (the parity test) and while bc-calc's public tag can be fetched from GitHub (uv.lock pins it, D-83).
