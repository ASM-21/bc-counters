# bc-calc

bc-calc is an open Battle Cats calculator for cat stats, damage and DPS, as a small Python library and command line, for people who build calculator sites and spreadsheets, theorycrafters and wiki editors.
Every answer comes with the steps that produced it, and every formula says where it comes from and how well it is verified.
It reads unit and enemy data from bc-dataset for the en, jp, kr and tw versions of The Battle Cats (Nyanko Daisensou).

> Warning: bc-calc never asks for, stores or sends transfer codes, confirmation codes or any account data. Never paste them anywhere.

## Use it in 30 seconds

Install from a git tag (no PyPI; Python 3.12 or later):

```sh
pip install git+https://github.com/ASM-21/bc-calc@v0.1.0
```

From a clone of this repo, the commands below run against a small real sample of bc-dataset that ships with the repo. For every unit and enemy you need a bc-dataset release zip, passed to `--dataset` (docs/DATASET.md).

<!-- caveat:readme-no-dataset-release -->bc-dataset has not published a release yet, so for now only the shipped sample (the first few units and enemies of en 14.7.0) works. Until it does, bc-calc is useful for the formulas and their sources, not for looking up arbitrary units.

DPS of unit 0 (the Cat, in bc-dataset's ID scheme) at level 10 against a traitless enemy, with the attack interval of <!-- claim:readme-dps-interval-frames -->37<!-- /claim --> frames that battlecatsinfo gives for this form (tests/reference/R0026.json):

```console example
$ bc-calc dps --dataset fixtures/bc-dataset-sample-en \
>     --unit 0 --form 0 --level 10 \
>     --enemy-traits traitless --interval 37
unit 0 form 0: level 10 (base 10, plus 0); treasures attack 300, health 300, fruit 0 for every trait
against a hypothetical enemy with traitless trait(s) (traits: traitless)
input: bc-dataset en 14.7.0 (from bc-dataset-sample-en; upstream BCData (fieryhenry), GitHub copy at ce139aac2d64); partial tables (a sample)

result  value  unit            status         basis
DPS     44.59  damage_per_sec  single-source  derived

single-source: Only one source supports it so far.
note: The attack interval was supplied by the caller; the DPS is only as good as that number.
note: DPS assumes the cat attacks without interruption: no walking, knockback, waves, surges or other battle events.
note: Stated by the caller: the enemy is hypothetical: only its traits are used; it has no abilities.
Run with --explain to see every step.
```

The attack interval has to come from you, because no data source bc-calc reads publishes the attack animation length it depends on (docs/OPEN_QUESTIONS.md Q3).

## Example output

Health and attack at a level, with the steps behind them. Every number below is checked by `make examples` against the real output.

```console example
$ bc-calc stats --dataset fixtures/bc-dataset-sample-en --unit 0 --form 0 --level 10
unit 0 form 0: level 10 (base 10, plus 0); treasures attack 300, health 300
input: bc-dataset en 14.7.0 (from bc-dataset-sample-en; upstream BCData (fieryhenry), GitHub copy at ce139aac2d64); partial tables (a sample)

result         value  unit    status         basis
health           700  hp      single-source  derived
attack, hit 0     55  damage  single-source  derived

single-source: One source: Battle Cats Ultimate. battlecatsinfo agrees, but it took most of its formulas from Battle Cats Ultimate, so it is not a second source (docs/DECISIONS.md D43).
Run with --explain to see every step.
```

```console example
$ bc-calc explain --query fixtures/SYNTHETIC_cat_hp_query.json
cat_hp: 700 hp
status: single-source (One source: Battle Cats Ultimate. battlecatsinfo agrees, but it took most of its formulas from Battle Cats Ultimate, so it is not a second source (docs/DECISIONS.md D43).)
basis: derived
steps:
1. Level used for scaling [level_total]: base_level = 10, plus_level = 0 -> 10
2. Level multiplier [level_multiplier]: level = 10, growth_pct = 20,20,20,20,20,20,10,10,10,10,10,10,10,10,10,10,10,10,10,10 -> 2.8
3. Base hp times level multiplier, rounded half up [rule_round_half_up]: base_hp = 100, level_multiplier = 2.8, product = 280 -> 280
   note: readings agree: exact, BCU 32-bit, battlecatsinfo 64-bit
4. Health treasure factor [treasure_factor]: treasure = 300 -> 2.5
5. Hp times treasure factor, truncated [rule_truncate]: level_hp = 280, treasure_factor = 2.5, product = 700 -> 700
   note: readings agree: exact, BCU 32-bit, battlecatsinfo 64-bit
6. Cat health [cat_hp]: hp = 700 -> 700
```

The second example uses a SYNTHETIC query file (plumbing test data, not game data).

When the sources do not settle something, bc-calc gives no number and says why (exit code 4):

```console example exit=4
$ bc-calc dps --dataset fixtures/bc-dataset-sample-en --unit 0 --form 0 --level 10 --enemy 0 --interval 37
bc-calc: no number on purpose: Doge: its abilities are unknown. bc-dataset does not publish enemy abilities, and some (barrier, shield, dodge and others) would change the damage (docs/OPEN_QUESTIONS.md Q23). What to do: check the enemy on the wiki; if it has none of them, state that with --plain-enemy (CLI) or set enemy.abilities to [].
```

## What it is not

- Not a wiki. For what a unit or ability does, read the [Battle Cats Wiki on Miraheze](https://battlecats.miraheze.org/wiki/Special_Abilities), for example its pages on [level-up](https://battlecats.miraheze.org/wiki/Level-up) and [treasures](https://battlecats.miraheze.org/wiki/Treasure). The wiki also has a [Cat Stats Tool](https://battlecats.miraheze.org/wiki/Cat_Stats_Tool).
- Not a battle simulator. DPS assumes the cat attacks without interruption. For full battles, see Battle Cats Ultimate.
- Not complete. Combos, talents, orbs, waves, surges, barriers, most abilities and enemy stats with crowns or aliens are not modeled; bc-calc raises an error instead of guessing (docs/LIMITATIONS.md).
- Not a data source. Unit and enemy data come from bc-dataset, a sibling tool in this suite. Other suite tools: bc-events, bc-changes, bc-checklist and bc-counters.
- Not a save editor and never touches an account.

## How accurate it is

No number from bc-calc has been checked against the game yet. Statuses (details in [docs/ACCURACY.md](docs/ACCURACY.md)):

| Status | Formulas | Meaning |
|---|---|---|
| verified-in-game | <!-- claim:formulas-verified-in-game -->0<!-- /claim --> | Matches a value a person saw in the game. |
| cross-checked | <!-- claim:formulas-cross-checked -->0<!-- /claim --> | Two sources agree and are shown to be independent. None is, yet. |
| cross-checked* | <!-- claim:formulas-cross-checked-star -->7<!-- /claim --> | Battle Cats Ultimate and the Battle Cats Wiki agree; the wiki is not shown to be independent of it. |
| single-source | <!-- claim:formulas-single-source -->24<!-- /claim --> | One source so far. Includes everything where only battlecatsinfo agrees with Battle Cats Ultimate, since battlecatsinfo took most of its formulas from it. |
| unverified | <!-- claim:formulas-unverified -->0<!-- /claim --> | No source. Would ship disabled. |

Each result shows the weakest status of the formulas it used, and its basis: `source` (read from an input), `derived` (computed from sources) or `modeled` (an average over chance-based abilities such as critical hits, always shown next to the guaranteed value). Test cases: <!-- claim:cases-golden -->0<!-- /claim --> golden (in-game), <!-- claim:cases-reference -->37<!-- /claim --> reference (battlecatsinfo agrees: a consistency and regression check, not a second source), <!-- claim:cases-regression -->200<!-- /claim --> regression (bc-calc's own earlier output, which proves nothing about the game). Every formula has a page in [docs/FORMULAS.md](docs/FORMULAS.md).

The data is from BCData's GitHub copy through bc-dataset: en, kr and tw 14.7.0 and jp 15.0.0, about a year behind the live game.

## Install and usage

```sh
pip install git+https://github.com/ASM-21/bc-calc@v0.1.0
bc-calc --help
```

Commands, each with `--help` and two examples: `bc-calc stats`, `bc-calc dps`, `bc-calc burst`, `bc-calc explain`, `bc-calc formulas`. Add `--json` for machine output, `--explain` for every step, `--print-query` to save a query you can edit and rerun with `bc-calc explain --query FILE`. Exit codes and every option: [docs/CLI.md](docs/CLI.md).

As a library:

```python
from bc_calc.dataset import Dataset
from bc_calc.query import evaluate

ds = Dataset.open("bc-dataset-en-14.7.0.zip")
result = evaluate({"schema_version": "1.0.0", "quantity": "cat_hp", "cat": ds.cat(0, 0),
                   "levels": {"base": 10, "plus": 0}, "treasures": {"attack": 300, "health": 300}})
print(result.explain())
```

The library has no dependencies outside the Python standard library. Porting it to another language: [docs/PORTING.md](docs/PORTING.md).

## Data dictionary

Every query and result field, with units: [docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md), generated from the JSON Schemas in `schemas/`. Words used in this repo: [docs/GLOSSARY.md](docs/GLOSSARY.md).

## FAQ

**Why does it say "no number on purpose"?** The calculation needs something bc-calc does not model, or a value bc-dataset does not publish, or the sources disagree. The message says which, and what you can do.

**Why do I have to give the attack interval for DPS?** The interval depends on the attack animation length, which is in the game's animation files. No data source bc-calc reads publishes it yet.

**What is `--plain-enemy`?** bc-dataset does not publish enemy abilities or the star value of an enemy. With `--plain-enemy` you state that you checked the enemy on the wiki and it has none that bc-calc does not model. The result records that you said so.

**Is the treasure setting maxed?** For attack and health, yes by default: <!-- claim:cli-default-treasure -->300<!-- /claim -->, and the output always prints it. Use `--attack-treasure` and `--health-treasure` to change it. Fruit treasures, which raise Strong Against and the other trait abilities, default to <!-- claim:cli-default-fruit -->0<!-- /claim -->; the output prints them whenever an enemy is involved. Set them with `--fruit`, for example `--fruit red=300`.

**Why does it disagree with another calculator by one point?** Often because of rounding at a .5 boundary. Where the sourced readings of the arithmetic give different whole numbers there, bc-calc refuses (`ReadingsDisagree`) instead of picking one. Where they agree, it rounds a .5 up, as both programs it follows do; nobody has checked that rule in the game yet, so another calculator that rounds differently can be one point apart. If you can check such a value in the game, please submit a golden case.

## Report a wrong value or contribute

Use the "Report a wrong value" issue form, or "Submit a golden case" for a value you saw in the game ([docs/CONTRIBUTING_GOLDEN.md](docs/CONTRIBUTING_GOLDEN.md)). Things a player can check in a few minutes: [docs/HUMAN_VERIFICATION.md](docs/HUMAN_VERIFICATION.md). Code and docs: [CONTRIBUTING.md](CONTRIBUTING.md).

## Credits, license and non-affiliation

bc-calc learned its formulas by reading [Battle Cats Ultimate](https://github.com/battlecatsultimate/BCU_java_util_common) (no licence found, so no code was copied) and [battlecatsinfo](https://github.com/battlecatsinfo/battlecatsinfo.github.io) (MIT; its main developer confirmed its early formulas mostly came from Battle Cats Ultimate, so a small sample of its numbers is used as consistency test cases, not as a second source). Its data comes from bc-dataset, built from [BCData by fieryhenry](https://github.com/fieryhenry/BCData). The [Battle Cats Wiki on Miraheze](https://battlecats.miraheze.org/wiki/Special_Abilities) is the community reference. Details and licences: [NOTICE](NOTICE).

Code and docs are under the Apache License 2.0 ([LICENSE](LICENSE), [NOTICE](NOTICE)). Takedown requests: [docs/TAKEDOWN.md](docs/TAKEDOWN.md).

Unofficial fan project. Not affiliated with or endorsed by PONOS Corp. The Battle Cats, its names and its game data are the property of PONOS.
