# bc-counters

Stuck on a Battle Cats stage? bc-counters takes the stage and the cats you own and suggests up to three lineups, with every reason shown in plain words, for the en, jp, kr and tw versions of The Battle Cats (Nyanko Daisensou). It is a transparent scoring tool for players and content creators, not a battle simulator, and it is in beta.

> Warning: bc-counters never asks for, stores or sends transfer codes, confirmation codes or any account data. Never paste them anywhere. Your list of cats stays on your device.

## Use it in 30 seconds

In a browser: open <https://asm-21.github.io/bc-counters/>, search for a stage by name or ID, choose "Assume I own everything" or import the `owned.json` that bc-checklist exports, and press "Suggest lineups".

![The site's first suggested lineup for one stage, assuming a typical collection: ten cats with the role each fills, then which cat covers each enemy trait.](docs/img/site-lineup.png)

From a clone, with Python 3.12 or later and [uv](https://docs.astral.sh/uv/), set up once:

```sh
git clone https://github.com/ASM-21/bc-counters
cd bc-counters
uv sync
source .venv/bin/activate
```

On Windows the last line is `.venv\Scripts\activate`; or skip it and put `uv run` in front of each command below. Then:

```console example
$ python -m bc_counters stage RS-000-00 --all --data site/data --region en
RS-000-00 Rich Cat (Easy): en 16.0.0
Suggestions, not guarantees. This does not simulate the battle. Status: heuristic, basis: modeled, beta.
Cats: assumed you own every deployable form with a name in this region (1945 forms; an assumption, not your collection).

Lineup 1 (score 9.205, close call: the next lineup is within the margin)
  row 1 slot 1: unit 731 form 1 Dawnbringer Izanagi [damage, long range, anti-trait]
...
```

`--typical` assumes a typical collection instead: every Normal, Special, Rare and Super Rare cat, no Uber or Legend Rare (an assumption, docs/DECISIONS.md D-63). With your own cats, use `--owned owned.json`. The file below is a SYNTHETIC two-line list used for testing (the Cat, forms 0 and 1, level 30 plus 5):

```console example
$ python -m bc_counters stage RS-000-00 --owned tests/fixtures/owned/valid/SYNTHETIC_owned_two_forms.json --data site/data
RS-000-00 Rich Cat (Easy): en 16.0.0
Suggestions, not guarantees. This does not simulate the battle. Status: heuristic, basis: modeled, beta.
Cats: the 2 forms in your list.

Lineup 1 (score 0.292)
  row 1 slot 1: unit 0 form 0 Cat [economy]
      Level 35 (from your list); tier lv30 used.
...
```

## Example output

For <!-- claim:example-stage -->Rich Cat (Easy) (RS-000-00)<!-- /claim --> on <!-- claim:example-data -->en 16.0.0<!-- /claim -->, assuming every form is owned, at level 30 and the default weights, lineup 1 scores <!-- claim:example-score -->9.20<!-- /claim -->:
<!-- claim:example-lineup -->
| Row | Slot | Cat | unit/form | Roles |
|---|---|---|---|---|
| 1 | 1 | Dawnbringer Izanagi | 731/1 | damage, long range, anti-trait |
| 1 | 2 | Diabolic Gao | 333/1 | long range, anti-trait |
| 1 | 3 | Cat God the Golden | 437/2 | long range, crowd control |
| 1 | 4 | Ultralan Pasalan | 34/2 | long range, crowd control |
| 1 | 5 | Betrothed Pasalan | 711/1 | long range, crowd control |
| 2 | 1 | Slug Jockey Cat | 343/0 | crowd control |
| 2 | 2 | Healer CC | 120/1 | crowd control |
| 2 | 3 | Ken | 517/0 | crowd control, anti-trait |
| 2 | 4 | Samba Saki CC | 393/2 | crowd control |
| 2 | 5 | Stone Cat | 581/0 | frontline |
<!-- /claim -->
The reasons shown for slot 1, <!-- claim:example-first-cat -->Dawnbringer Izanagi (731/1)<!-- /claim -->:
<!-- claim:example-first-reasons -->
- Level 30 (the default); tier lv30 used.
- About 338243 damage per attack against this stage's enemies, weighted by their share of the threat.
- Deals 459000 per attack to floating enemies, against 91800 to others; floating enemies are 67% of the threat.
- 125800 hit points for a stored cost of 3000.
- Range 350: longer than 100% of the threat.
- Stored cost 3000, recharge 133.3 s.
- At least 7.3 s between attacks (a modeled lower bound).
<!-- /claim -->
Coverage of the stage's enemy traits: <!-- claim:example-coverage -->floating 67% (covered by Dawnbringer Izanagi, Ken); traitless 33% (covered by Diabolic Gao)<!-- /claim -->. In this mode <!-- claim:example-not-scored -->882<!-- /claim --> forms are listed as not scored, because bc-calc gives no number for an ability they have. Every result also lists its weak points, the closest single swaps, and what the model does not model. Near-ties are marked as close calls: here <!-- claim:example-close-call-lineups -->1<!-- /claim --> of the three lineups score within <!-- claim:close-call-default -->2.0<!-- /claim --> percent of the next one, and <!-- claim:example-close-call-slot-pct -->23<!-- /claim --> percent of slots had another cat within that margin (another form of the same cat never counts, because a lineup holds one form per cat; docs/DECISIONS.md D-57), so read the order below the first slots as a list of good options, not a strict ranking.

## What it is not

- Not a battle simulator. It never plays the battle; it scores cats against what the stage spawns. For full battles see Battle Cats Ultimate; docs/CROSSCHECK_BCU.md says how a person could compare the two.
- Not the wiki. For what a stage, unit or ability is, read [The Battle Cats Wiki](https://battlecats.miraheze.org/) on Miraheze.
- Not complete. Waves, surges, barriers, killers and slayers, combos, talents, orbs, crowns above the first and timed stages are not modeled; stages with alien, starred, timed, multi-crown or cost-limited content, rules that allow only cats with no name in the region's data, or a threat that is mostly witch, eva, colossus, behemoth or sage enemies, get a warning instead of a ranking (docs/LIMITATIONS.md). Threat shares do not use when an enemy first appears.
- Not a data source. Stage and unit data come from the sibling tool bc-dataset, and every damage and hit point number from bc-calc. Other suite tools: bc-events, bc-changes and bc-checklist (which exports your owned list).
- Not a save editor. It never touches an account.

## How accurate it is

<!-- caveat:readme-heuristic -->The ranking is a heuristic: there is no ground truth for "the best lineup" without simulating the battle. No suggestion has been checked against the game, and on a first benchmark of <!-- claim:benchmark-stage-count -->20<!-- /claim --> stages with wiki-recommended cats, the first lineup holds <!-- claim:benchmark-typical-matched -->9<!-- /claim --> of the <!-- claim:benchmark-recommended -->91<!-- /claim --> recommended cats with a typical collection (about <!-- claim:typical-chance-baseline -->2.4<!-- /claim --> by chance), <!-- claim:benchmark-uber-matched -->1<!-- /claim --> when Uber Rare cats are added to that collection (about <!-- claim:benchmark-uber-chance -->1.7<!-- /claim --> by chance) and <!-- claim:benchmark-matched -->1<!-- /claim --> when every cat is owned (docs/BENCHMARKS.md). The typical collection was defined after looking at those stages, so a held-out set of <!-- claim:benchmark-heldout-stage-count -->20<!-- /claim --> new stages, drawn before any page was read, is scored apart: <!-- claim:benchmark-heldout-summary -->on 20 stages (20 ranked), the typical collection puts 14 of 147 recommended cats in lineup 1 (chance about 3.2), every form owned 10 (chance 2.7), and the typical collection plus Uber Rare cats 10 (chance 2.7)<!-- /claim -->. On those new stages every mode beats chance and the typical collection leads by only a few cats, so the benchmark shows the scoring leans the same way as the wiki pages, not that its lineups are good. A stage-blind list of the cats the wiki links most often does better on the same held-out stages (<!-- claim:benchmark-heldout-popularity-typical -->26<!-- /claim --> of <!-- claim:benchmark-heldout-recommended -->147<!-- /claim --> against the tool's <!-- claim:benchmark-heldout-typical-matched -->14<!-- /claim -->), so treat the lineups as a starting point with reasons you can check, not as proven picks. The tool is in beta.

Statuses of the facts and rules it uses (details and sources in [docs/ACCURACY.md](docs/ACCURACY.md)):

| Status | Items | Meaning |
|---|---|---|
| verified-in-game | <!-- claim:accuracy-verified -->0<!-- /claim --> | Matches what a person saw in the game. |
| cross-checked | <!-- claim:accuracy-cross-checked -->0<!-- /claim --> | Two independent sources agree. |
| cross-checked\* | <!-- claim:accuracy-cross-checked-star -->2<!-- /claim --> | Two sources agree, but they have not been shown to be independent. |
| single-source | <!-- claim:accuracy-single-source -->28<!-- /claim --> | One source so far. |
| unverified | <!-- claim:accuracy-unverified -->0<!-- /claim --> | No source; would ship disabled. |
| modeled | <!-- claim:accuracy-modeled -->12<!-- /claim --> | A choice of the model (weights, wallet, treasures), not a game fact. |

The data is bc-dataset's copy of the newest game files in fieryhenry's BCData; the live game can already be a version ahead (docs/ACCURACY.md).
<!-- claim:region-table -->
| Region | Game version | Stages | Ranked | Forms | Scored |
|---|---|---|---|---|---|
| en | 16.0.0 | 5521 | 2892 | 2180 | 1234 |
| jp | 16.1.0 | 5577 | 2950 | 2174 | 1232 |
| kr | 16.0.0 | 5521 | 2892 | 2182 | 1236 |
| tw | 16.0.0 | 5521 | 2892 | 2179 | 1233 |
<!-- /claim -->
## Install and usage

Install from a git tag (no PyPI):

```sh
pip install git+https://github.com/ASM-21/bc-counters@v0.1.0
bc-counters --help
```

`--data site/data` reads the profiles that come with a clone; after a pip install there is no site/data folder, so pass a bc-dataset release zip with `--dataset` instead (the profiles are then computed with bc-calc, which takes longer).

Commands, each with `--help` and examples: `bc-counters stage` (rank lineups; `--owned`, `--all`, `--data` or `--dataset`, `--level UNIT=LEVEL`, `--default-tier`, `--wallet`, `--weights`, `--json`), `bc-counters check-inputs` and `bc-counters check-owned`. Exit codes: 0 ok, 2 wrong command line, 3 an input is missing or not valid (the message says what to do).

```console example
$ python -m bc_counters stage RR-000-00 --all --data site/data
RR-000-00 Crimson Trial: en 16.0.0
Suggestions, not guarantees. This does not simulate the battle. Status: heuristic, basis: modeled, beta.
Cats: assumed you own every deployable form with a name in this region (1945 forms; an assumption, not your collection).
warning: An enemy has no name in this region's name file.
warning: This stage has a time limit; its triggers count damage, not percent. It is not ranked.
...
```

How the score works, step by step with real numbers: [docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md). Every constant: [docs/WEIGHTS.md](docs/WEIGHTS.md). Words: [docs/GLOSSARY.md](docs/GLOSSARY.md).

## Data dictionary

Every field of every file, with units: [docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md), generated from the JSON Schemas in `schemas/`.

## FAQ

**Why does my strongest uber say "not scored"?** It has an ability bc-calc does not model yet (for example waves, surges or a killer ability), and bc-calc gives no number rather than one that leaves it out. The result lists those cats with the ability names so you can judge them yourself.

**Why is there no ranking for this stage?** It has an alien or starred enemy, a time limit, more than one crown, or a cost limit, its rules allow only cats that have no name in this region's data (they may not be in this version of the game), or <!-- claim:unmodeled-block-pct -->50<!-- /claim --> percent or more of its threat is witch, eva, colossus, behemoth or sage enemies, whose counters are not scored (<!-- claim:blocked-unmodeled-en -->200<!-- /claim --> en stages). The model cannot represent those honestly, so it shows the warning instead.

**What does "over the role limit" mean?** A lineup gives at most `max_same_role` slots to cats whose strongest part of the score is the same (the diversity rule). When every cat left would break that rule, the remaining slots still take the best cats left, and each of those slots says so (docs/HOW_IT_WORKS.md, step 4). Every result also says which cats it assumed: all of them, a typical collection, or your list.

**What is a close call?** Two lineups, or two different cats for one slot, whose scores are within a small margin (the `close_call_pct` weight, <!-- claim:close-call-default -->2.0<!-- /claim --> percent for now; the wiki benchmark gave no clear case for another margin, docs/DECISIONS.md D-69). The order between them says little; pick by what you know about the stage.

**What does "restrictions and crowns not checked" mean?** bc-dataset links <!-- claim:site-linked-family-count -->10<!-- /claim --> of its <!-- claim:site-family-count -->18<!-- /claim --> stage groups to the game's map numbers; for the others the stage's lineup rules and crowns are unknown, so check the stage yourself.

**Is this DPS?** No. No source has the attack animation length, so the score uses damage per attack, and the time between attacks is shown only as a lower bound.

**Can I change how it scores?** Yes: every constant is a slider on the site and an entry in `config/weights.yml`; `--weights` reads your own file.

**Does it use my levels?** If your owned.json has levels, yes: the nearest computed level tier at or below yours (<!-- claim:level-tier-list -->1, 10, 20, 30, 40, 50<!-- /claim -->).

## Report a wrong value or contribute

Use the "Report a wrong value" issue form with the game version, region, what the game or wiki shows, what this tool shows, and evidence. Things a player can check in a few minutes are in [docs/HUMAN_VERIFICATION.md](docs/HUMAN_VERIFICATION.md), including the benchmark. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Credits, license and non-affiliation

Built on bc-dataset and bc-calc (this suite). Data credit: game data sourced from BCData (https://git.battlecatsmodding.org/fieryhenry/BCData) which is hosted by fieryhenry (https://codeberg.org/fieryhenry). bc-dataset reads the game files from there; the suite also reads [Battle Cats Ultimate](https://github.com/battlecatsultimate/BCU_java_util_common) (read for understanding; no licence found, no code copied) and [battlecatsinfo](https://github.com/battlecatsinfo/battlecatsinfo.github.io) (中文網, MIT; used as a consistency check, not a second source, because its formulas were referenced from Battle Cats Ultimate). Links point to [The Battle Cats Wiki](https://battlecats.miraheze.org/) (CC BY-SA 4.0); no wiki text is copied. A tool with a similar job is the Party Planner in [Battle Cats CompaNyan](https://github.com/Ishidad/Battle-Cats-CompaNyan).

Code and docs are under the Apache License 2.0 ([LICENSE](LICENSE), [NOTICE](NOTICE)). Takedown requests: [docs/TAKEDOWN.md](docs/TAKEDOWN.md).

Unofficial fan project. Not affiliated with or endorsed by PONOS Corp. The Battle Cats, its names and its game data are the property of PONOS.
