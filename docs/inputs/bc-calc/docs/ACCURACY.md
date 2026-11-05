# Accuracy

How far each output of bc-calc can be trusted (CLAUDE.md A3). The status of every formula is set in one place, `src/bc_calc/formulas.json`, and every number on this page comes from `make claims` or from `tools/formula_docs.py`.

Short version: no formula has been checked against the game yet. The level, treasure, critical and Metal formulas agree between Battle Cats Ultimate and the Battle Cats Wiki, but the wiki is not shown to be independent of Battle Cats Ultimate, so they are `cross-checked*` (D40). Everything else rests on Battle Cats Ultimate alone and is `single-source`: battlecatsinfo agrees with it, but its main developer said its formulas were at first mostly taken from Battle Cats Ultimate, so it is not a second source (D43). Where the sources disagree, bc-calc gives no number.

## Status counts

Formulas in the registry: <!-- claim:formulas-total -->31<!-- /claim -->.

| Status | Formulas | What it means |
|---|---|---|
| verified-in-game | <!-- claim:formulas-verified-in-game -->0<!-- /claim --> | Matches a value a person saw in the game, stored in tests/golden/. |
| cross-checked | <!-- claim:formulas-cross-checked -->0<!-- /claim --> | Two sources agree and are shown to be independent. None is, yet. |
| cross-checked* | <!-- claim:formulas-cross-checked-star -->7<!-- /claim --> | Battle Cats Ultimate and the Battle Cats Wiki agree, but the wiki is not shown to be independent of Battle Cats Ultimate. |
| single-source | <!-- claim:formulas-single-source -->24<!-- /claim --> | Only one source supports it so far (Battle Cats Ultimate, or the caller's own number). |
| unverified | <!-- claim:formulas-unverified -->0<!-- /claim --> | Plausible, no source. These would ship disabled; there are none. |

<!-- caveat:cross-checked-asterisk -->`cross-checked*` means two sources agree, Battle Cats Ultimate and the Battle Cats Wiki, but nobody has shown that the wiki worked its formulas out independently of Battle Cats Ultimate (docs/DECISIONS.md D40). If it did not, those formulas are really single-source. An in-game golden case, or evidence that the source worked independently, would settle each one. JSON results say this with `"status": "cross-checked"` and `"independence_unproven": true`.

A result's status is the weakest status of the formulas its steps used. So every full calculation is `single-source` now: even health and attack use `level_total` and `rule_round_half_up`, which rest on Battle Cats Ultimate alone (the wiki does not cover plus levels or say how a value ending in .5 rounds). Hit damage, burst damage and DPS also rest on Battle Cats Ultimate alone for the order of the damage multipliers, the truncation after each one, and the attack interval.

Basis of each output:

- `source`: read directly from an input, for example an attack interval the caller supplied.
- `derived`: computed step by step from sourced inputs and formulas. Almost every result.
- `modeled`: an average over chance-based abilities (the expected value with critical hits). Always shown next to the guaranteed value, never instead of it.

## Per formula

Status and the number of test cases in each tier that use the formula. Formula pages: [FORMULAS.md](FORMULAS.md).

<!-- generated:formula-table begin (tools/formula_docs.py) -->
| Formula | Status | Golden | Reference | Wiki | Regression |
|---|---|---|---|---|---|
| [`frame_rate`](formulas/frame_rate.md) | `single-source` | 0 | 0 | 0 | 0 |
| [`level_total`](formulas/level_total.md) | `single-source` | 0 | 25 | 21 | 179 |
| [`level_multiplier`](formulas/level_multiplier.md) | `cross-checked*` | 0 | 25 | 21 | 179 |
| [`rule_round_half_up`](formulas/rule_round_half_up.md) | `single-source` | 0 | 21 | 21 | 179 |
| [`rule_truncate`](formulas/rule_truncate.md) | `cross-checked*` | 0 | 21 | 21 | 179 |
| [`treasure_factor`](formulas/treasure_factor.md) | `cross-checked*` | 0 | 21 | 21 | 179 |
| [`cat_hp`](formulas/cat_hp.md) | `cross-checked*` | 0 | 7 | 16 | 80 |
| [`cat_attack`](formulas/cat_attack.md) | `cross-checked*` | 0 | 14 | 5 | 99 |
| [`enemy_magnification`](formulas/enemy_magnification.md) | `single-source` | 0 | 0 | 0 | 0 |
| [`enemy_hp`](formulas/enemy_hp.md) | `single-source` | 0 | 0 | 0 | 0 |
| [`enemy_attack`](formulas/enemy_attack.md) | `single-source` | 0 | 0 | 0 | 0 |
| [`fruit_value`](formulas/fruit_value.md) | `single-source` | 0 | 0 | 0 | 6 |
| [`strong_attack`](formulas/strong_attack.md) | `single-source` | 0 | 0 | 0 | 6 |
| [`massive_attack`](formulas/massive_attack.md) | `single-source` | 0 | 0 | 0 | 0 |
| [`insane_attack`](formulas/insane_attack.md) | `single-source` | 0 | 0 | 0 | 0 |
| [`strong_defense`](formulas/strong_defense.md) | `single-source` | 0 | 0 | 0 | 0 |
| [`resistant_defense`](formulas/resistant_defense.md) | `single-source` | 0 | 0 | 0 | 0 |
| [`insanely_tough_defense`](formulas/insanely_tough_defense.md) | `single-source` | 0 | 0 | 0 | 0 |
| [`damage_multiplier_step`](formulas/damage_multiplier_step.md) | `single-source` | 0 | 0 | 0 | 6 |
| [`critical_hit`](formulas/critical_hit.md) | `cross-checked*` | 0 | 0 | 0 | 0 |
| [`metal_hit`](formulas/metal_hit.md) | `cross-checked*` | 0 | 0 | 0 | 0 |
| [`hit_damage`](formulas/hit_damage.md) | `single-source` | 0 | 0 | 0 | 19 |
| [`hit_timing`](formulas/hit_timing.md) | `single-source` | 0 | 12 | 0 | 19 |
| [`burst_damage`](formulas/burst_damage.md) | `single-source` | 0 | 0 | 0 | 19 |
| [`expected_critical`](formulas/expected_critical.md) | `single-source` | 0 | 0 | 0 | 0 |
| [`attack_interval_supplied`](formulas/attack_interval_supplied.md) | `single-source` | 0 | 0 | 0 | 0 |
| [`backswing`](formulas/backswing.md) | `single-source` | 0 | 12 | 0 | 0 |
| [`attack_interval`](formulas/attack_interval.md) | `single-source` | 0 | 12 | 0 | 0 |
| [`tba_frames`](formulas/tba_frames.md) | `single-source` | 0 | 0 | 0 | 0 |
| [`dps`](formulas/dps.md) | `single-source` | 0 | 0 | 0 | 0 |
| [`damage_taken`](formulas/damage_taken.md) | `single-source` | 0 | 0 | 0 | 0 |
<!-- generated:formula-table end -->

## Test tiers

| Tier | Cases | What it proves |
|---|---|---|
| golden (`tests/golden/`) | <!-- claim:cases-golden -->0<!-- /claim --> | A person saw this value in the game. The only tier that can make a formula verified-in-game. There are none yet; tests/golden/CANDIDATES.md lists 30 cases to observe. |
| reference (`tests/reference/`) | <!-- claim:cases-reference -->37<!-- /claim --> | battlecatsinfo gives the same value for the same inputs. These are consistency and regression checks, not independent evidence: battlecatsinfo took most of its formulas from Battle Cats Ultimate (D43). They catch a bc-calc mistake in following those formulas; they say nothing about the game. |
| wiki (`tests/wiki/`) | <!-- claim:cases-wiki -->21<!-- /claim --> | A worked example on a Battle Cats Wiki page revision gives the same value. Agreement with the wiki's own arithmetic, not with the game. |
| regression (`tests/regression/`) | <!-- claim:cases-regression -->200<!-- /claim --> | bc-calc gave this value before. Nothing more. |

<!-- caveat:reference-partly-circular -->Of the reference cases, the <!-- claim:cases-reference-attack-interval -->12<!-- /claim --> for the attack interval (R0026 to R0037) are partly circular: their attack animation length is worked back from battlecatsinfo's own backswing column, and their inputs come from its current-version table, so they check the rule last foreswing + max(time between attacks - 1, backswing) on battlecatsinfo's data, not an independent interval. Each file says so in `inputs_from` (audit finding mi8).

<!-- caveat:regression-proves-nothing -->Regression cases are bc-calc's own earlier outputs. They catch accidental changes between versions. They prove nothing about the game, and a formula never gains status from them.

All <!-- claim:cases-vectors -->258<!-- /claim --> cases are also exported, with their tier, to `tests/vectors/vectors.json` for ports to other languages (docs/PORTING.md).

The formula registry is stored as canonical JSON. This check is run by `make examples`:

```console example
$ python tools/stable_json.py --check src/bc_calc/formulas.json
ok: 1 file(s) already canonical
```

## How often bc-calc refuses on real data

`tools/readings_scan.py` ran over every form in the four bc-dataset releases (dev-only dry-run builds of bc-dataset 04eb5bc, not yet published; each summary in `docs/scans/` records its zip's SHA-256, and the counts are the same as from the earlier 17e5326 builds). It computed health and the attack of every hit at every level from 1 to the form's maximum, with treasures 0 and 300. Summaries are in `docs/scans/`.

| Region and version | Forms | Stat calculations | Readings disagree | Share | Forms with burst damage |
|---|---|---|---|---|---|
| en <!-- claim:scan-en-version -->14.7.0<!-- /claim --> | <!-- claim:scan-en-forms -->2,062<!-- /claim --> | <!-- claim:scan-en-stat-calculations -->896,150<!-- /claim --> | <!-- claim:scan-en-stat-readings-disagree -->7,924<!-- /claim --> | <!-- claim:scan-en-share -->0.9%<!-- /claim --> | <!-- claim:scan-en-burst-answered -->1,201<!-- /claim --> |
| jp <!-- claim:scan-jp-version -->15.0.0<!-- /claim --> | <!-- claim:scan-jp-forms -->2,080<!-- /claim --> | <!-- claim:scan-jp-stat-calculations -->902,950<!-- /claim --> | <!-- claim:scan-jp-stat-readings-disagree -->7,910<!-- /claim --> | <!-- claim:scan-jp-share -->0.9%<!-- /claim --> | <!-- claim:scan-jp-burst-answered -->1,228<!-- /claim --> |
| kr <!-- claim:scan-kr-version -->14.7.0<!-- /claim --> | <!-- claim:scan-kr-forms -->2,063<!-- /claim --> | <!-- claim:scan-kr-stat-calculations -->895,890<!-- /claim --> | <!-- claim:scan-kr-stat-readings-disagree -->7,918<!-- /claim --> | <!-- claim:scan-kr-share -->0.9%<!-- /claim --> | <!-- claim:scan-kr-burst-answered -->1,201<!-- /claim --> |
| tw <!-- claim:scan-tw-version -->14.7.0<!-- /claim --> | <!-- claim:scan-tw-forms -->2,062<!-- /claim --> | <!-- claim:scan-tw-stat-calculations -->895,150<!-- /claim --> | <!-- claim:scan-tw-stat-readings-disagree -->7,910<!-- /claim --> | <!-- claim:scan-tw-share -->0.9%<!-- /claim --> | <!-- claim:scan-tw-burst-answered -->1,201<!-- /claim --> |

"Readings disagree" means Battle Cats Ultimate's 32-bit arithmetic, battlecatsinfo's 64-bit arithmetic and exact arithmetic give different whole numbers, almost always at a .5 rounding boundary (Q9). bc-calc raises `ReadingsDisagree` there instead of picking one. These points are the best golden cases, because one in-game look settles which reading the game uses.

Burst damage at the form's maximum level, against an enemy with the form's own target traits, is refused for the other forms: in en, <!-- claim:scan-en-burst-unmodeled-ability -->750<!-- /claim --> have an ability bc-calc does not model, and <!-- claim:scan-en-burst-needs-ability-hits -->111<!-- /claim --> have critical, which needs the per-hit ability flags bc-dataset does not publish (the caller can state them with `--ability-hits`).

## The input data

bc-calc computes from bc-dataset's tables; it does not check them. bc-dataset labels its own columns (bc-dataset b584f08; its D-53 makes every column `single-source`, for the same reason as D43). Of the <!-- claim:input-columns-total -->61<!-- /claim --> columns bc-calc reads: <!-- claim:input-columns-cross-checked-star -->0<!-- /claim --> are `cross-checked*`, <!-- claim:input-columns-cross-checked -->0<!-- /claim --> plain `cross-checked`, <!-- claim:input-columns-single-source -->61<!-- /claim --> `single-source` and <!-- claim:input-columns-other -->0<!-- /claim --> with another label. Every result from a dataset carries those labels in `input_source.column_status`, with `input_source.column_independence_unproven` read from bc-dataset's own per-column `independence_unproven` field (D41). The data is from BCData's GitHub copy at en, kr and tw 14.7.0 and jp 15.0.0, about a year behind the live game (docs/OPEN_QUESTIONS.md Q14). bc-dataset's own audit had not finished when bc-calc's inputs were copied.

## Unverified items

No formula is `unverified`. Things the sources do not settle are not shipped as numbers at all; bc-calc raises instead:

- Witch and EVA Angel Killer: not modeled in v1 by decision (D38). The sources now agree once a BCU regression is accounted for (Q6, D39).
- Enemy stats with crowns, aliens or starred enemies (Q4, Q5, Q22).
- Resistant and Insanely Tough at partial fruit treasure (Q17).
- Any rounding boundary where the readings disagree (Q9).
- Attack interval without an animation length or interval from the caller (Q3).

The full list, with what happens in each case, is in docs/LIMITATIONS.md.

## Known limits

<!-- caveat:no-golden-cases -->There are no golden cases yet. No number from bc-calc has been compared with the game. Agreement with battlecatsinfo shows that bc-calc follows the same formulas, which mostly came from Battle Cats Ultimate; it is not evidence about the game. docs/HUMAN_VERIFICATION.md lists what a player can check.

<!-- caveat:dps-is-uninterrupted -->DPS here is the damage of one full attack divided by the attack interval, with the cat attacking without interruption. Walking, knockback, the time before the first attack, waves, surges and every other battle event are left out on purpose.

## Self-check

The Stage 2 self-check of 5 records, redone by hand from the raw rows, is in docs/SELF_CHECK.md. It is not the independent audit (CLAUDE.md A12); that audit has not been run.
