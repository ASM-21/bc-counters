# Data: bc-dataset

bc-calc computes from bc-dataset's tables (https://github.com/ASM-21/bc-dataset), a sibling tool in this suite that turns BCData's game files into clean, documented tables per region and game version. bc-calc never reads game files itself.

## Getting the data

bc-dataset publishes one zip per region and game version as a GitHub release asset, named like `bc-dataset-en-14.7.0.zip`. Download the one you want from bc-dataset's Releases page and pass its path to `--dataset`, or extract it and pass the folder. Its `LATEST.json` lists the newest release per region.

<!-- caveat:dataset-not-yet-published -->At the time of writing bc-dataset has not published any release yet (its `LATEST.json` has no asset URLs), and its own independent audit had not finished. Until it does, the only data that ships with bc-calc is the small real sample in `fixtures/bc-dataset-sample-en/`: the first 20 rows of each en 14.7.0 table, copied from bc-dataset's committed samples, with a PROVENANCE.json. Results from it are labeled `partial`.

## What the loader reads and checks

- Tables, as CSV (`csv/` in the zip): `_versions`, `units`, `unit_form_stats`, `unit_form_abilities`, `enemies`, `enemy_stats`, and if present `_columns`, `names`, `unit_forms`. Parquet and JSON copies in the zip are not read.
- Every table must be listed in `_versions` with its row count and SHA-256. A table with the listed row count must have the listed hash. A table with fewer rows is a partial sample and every result says so. A table with more rows, a wrong hash, a missing column, mixed regions or versions, or a table schema other than 1.x stops bc-calc with exit code 3.
- The zip's own hash is not checked: bc-dataset's zips embed their build time, so the hash changes on every rebuild while the tables do not (docs/DECISIONS.md I12).

Every result computed from the dataset carries `input_source`: the dataset, region, game version, upstream source and commit, the file it came from, whether it was partial, the hash of each table read, and bc-dataset's own verification label for each column used (`column_status`), with `column_independence_unproven` taken from bc-dataset's per-column `independence_unproven` field (table schema 1.2.0 and later). For older inputs without that field, every `cross-checked` column counts as unproven (docs/DECISIONS.md D41). The loader ignores the `stages` and `stage_spawns` tables that bc-dataset 1.2.0 adds.

## How rows become inputs

| bc-dataset | bc-calc query |
|---|---|
| `unit_form_stats.hp` | `cat.hp` |
| `attack_1_damage` to `attack_3_damage` with `foreswing_frames`, `attack_2_foreswing_frames`, `attack_3_foreswing_frames` | `cat.hits`: a hit counts when its damage is not 0 (Battle Cats Ultimate's rule) |
| `time_between_attacks_frames` (already doubled by bc-dataset) | `cat.time_between_attacks_frames` |
| `targets_<trait>` | `cat.target_traits` |
| `unit_form_abilities` rows | `cat.abilities` (name and chance) |
| `units.growth_pct_lv001_010` to `growth_pct_lv191_200` | `cat.growth_pct` (20 values in order) |
| `units.max_level`, `units.max_plus_level` | `cat.max_level`, `cat.max_plus_level` |
| `enemy_stats.hp`, `attack_1_damage` to `attack_3_damage` | `enemy.hp`, `enemy.hits` |
| `enemies.trait_<trait>` | `enemy.traits` |
| `names` | display names only, never used in a calculation |

Not published by bc-dataset, so left unknown: the per-hit ability flags, enemy abilities, enemy star values and the attack animation length. docs/LIMITATIONS.md says what happens and what you can state instead.

## In your own code

```python
from bc_calc.dataset import Dataset

ds = Dataset.open("bc-dataset-en-14.7.0.zip")
cat = ds.cat(0, 0)          # the query's "cat" block
enemy = ds.enemy(0)         # star and abilities are None (unknown)
source = ds.input_source()  # provenance for the query's "input_source"
```
