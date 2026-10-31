# Command line

`bc-calc` has five commands. Each has `--help` with two copy-paste examples. The examples on this page run against the small real sample that ships with the repo (`fixtures/bc-dataset-sample-en`); for every unit and enemy, pass a bc-dataset release zip to `--dataset` (docs/DATASET.md).

bc-calc never asks for, stores or sends transfer codes, confirmation codes or any account data.

```console example
$ bc-calc --help
usage: bc-calc [-h] [--version] COMMAND ...

Battle Cats stats, damage and DPS with every step explained and every formula labeled by how well
it is verified. bc-calc never asks for, stores or sends transfer codes, confirmation codes or any
account data.

positional arguments:
  COMMAND
    stats     cat health and attack at a level, with treasures
    dps       sustained damage per second against an enemy
    burst     damage of one full attack against an enemy
    explain   run a JSON query and print every step
    formulas  list every formula with its status

options:
  -h, --help  show this help message and exit
  --version   show program's version number and exit

Exit codes: 0 ok; 2 bad input; 3 dataset missing or damaged; 4 no number on purpose (unsupported
mechanic, unpublished value, or sources disagree). Docs: docs/CLI.md.
```

## Commands

| Command | What it gives |
|---|---|
| `bc-calc stats` | Cat health and the attack of each hit at a level, with treasures. |
| `bc-calc burst` | Damage of one full attack (all hits) against an enemy. |
| `bc-calc dps` | Damage per second against an enemy, attacking without interruption. Needs `--interval` or `--animation-frames`. |
| `bc-calc explain` | Runs a JSON query file (schemas/query.schema.json) and prints every step. |
| `bc-calc formulas` | Lists every formula with its verification status. |

## Options for stats, burst and dps

| Option | Meaning |
|---|---|
| `--dataset PATH` | bc-dataset release zip, extracted release folder, or folder of table CSVs. |
| `--unit ID`, `--form N` | bc-dataset `unit_id` (0 is the Cat) and form (0 normal, 1 evolved, 2 true, 3 ultra). |
| `--level N`, `--plus N` | Base level and plus level. Checked against the unit's `max_level` and `max_plus_level`. |
| `--attack-treasure N`, `--health-treasure N` | 0 to 300. Default 300, always printed in the output. |
| `--fruit TRAIT=N` | Fruit treasure for a trait, 0 to 300, repeatable: `--fruit red=300`. Default 0 for every trait; printed in the output whenever an enemy is involved. |
| `--ability-hits LIST` | Hits (from 0) the form's abilities apply to. bc-dataset does not publish this; needed for critical. |
| `--enemy ID` | An enemy from the dataset. Its abilities and star are unknown, so add `--plain-enemy` after checking it on the wiki. |
| `--enemy-traits LIST` | A hypothetical enemy with only these traits (burst and DPS do not use enemy health). |
| `--plain-enemy` | You state that the `--enemy` has no star and no ability bc-calc does not model. Recorded in the result. |
| `--interval FRAMES` | Attack interval from another tool, used as given (dps only). |
| `--animation-frames FRAMES` | Attack animation length; bc-calc computes the interval from it (dps only). |
| `--query FILE` | Read the whole query from JSON instead; `-` reads standard input. |
| `--json` | Print the result as JSON (schemas/result.schema.json). |
| `--explain` | Print every step. |
| `--print-query` | Print the JSON query instead of running it, to save, edit and rerun with `bc-calc explain`. |

Trait names are bc-dataset's: red, floating, black, metal, traitless, angel, alien, zombie, relic, aku, witch, eva, colossus, behemoth, sage.

## A burst against a dataset enemy

```console example
$ bc-calc burst --dataset fixtures/bc-dataset-sample-en --unit 2 --form 0 --level 20 \
>     --enemy 4 --plain-enemy
unit 2 form 0: level 20 (base 20, plus 0); treasures attack 300, health 300, fruit 0 for every trait
against Pigge (traits: red)
input: bc-dataset en 14.7.0 (from bc-dataset-sample-en; upstream BCData (fieryhenry), GitHub copy at ce139aac2d64); partial tables (a sample)

result        value  unit    status         basis
burst damage    450  damage  single-source  derived

single-source: Only one source supports it so far.
note: Stated by the caller: enemy 4 has no star and no ability bc-calc does not model (bc-dataset does not publish these).
Run with --explain to see every step.
```

## Errors and exit codes

| Exit code | Meaning |
|---|---|
| 0 | OK. |
| 2 | Bad arguments or input, for example a level above the unit's maximum. |
| 3 | The dataset is missing, damaged, or in a format this bc-calc does not read. |
| 4 | No number on purpose: the calculation needs a mechanic bc-calc does not model, a value bc-dataset does not publish, or the sources disagree. |

Every error says what happened, why, and what to do, with no stack trace:

```console example exit=2
$ bc-calc stats --dataset fixtures/bc-dataset-sample-en --unit 0 --form 0 --level 21
bc-calc: input problem: base level 21 is above the maximum of 20 for unit 0 form 0; the maximum comes from the unit's max_level (bc-dataset units.max_level, unitbuy.csv) as supplied. What to do: use a base level from 1 to 20; plus levels go in the plus level.
```

```console example exit=3
$ bc-calc stats --dataset no-such-file.zip --unit 0 --form 0 --level 1
bc-calc: dataset problem: dataset path no-such-file.zip does not exist. Why: bc-calc reads bc-dataset's tables from a release zip or a folder. What to do: download a bc-dataset release zip (docs/DATASET.md) and pass its path
```

You can also run the command line as `python -m bc_calc`.
