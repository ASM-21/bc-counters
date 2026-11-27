# How it works

bc-counters ranks lineups with a fixed scoring rule over precomputed profiles. It is a heuristic (basis modeled, status heuristic), not a simulation. The Python reference is `src/bc_counters/model.py`; the site runs a line-by-line copy, `site/app/model.js`, and a test requires both to give identical results. Constants are in config/weights.yml (docs/WEIGHTS.md). Decisions behind each step are in docs/DECISIONS.md (D-24 to D-47).

## 1. Profiles, computed offline

- **Stage (threat profile)**: from bc-dataset, every enemy the stage spawns, merged over its spawn lines: how many it spawns (0 means no limit), the highest magnification, whether it is a boss, and its triggers. bc-calc gives its hit points under magnification where its sources agree. Warnings are set here (step 6).
- **Unit form (unit profile)**: from bc-dataset, stored cost, recharge, range, target traits, abilities and their chance. From bc-calc v0.1.0, at level tiers 1, 10, 20, 30, 40 and 50 (split into base and plus levels within the caps) with treasures at 300 and no fruit: hit points, and the damage of one full attack against a hypothetical enemy with no trait and with each single trait. A form bc-calc refuses is "not scored" and listed with the ability names. Units another cat summons are marked not deployable (D-40).

## 2. Threat shares

Late filler is left out first: a non-boss spawn line whose first spawn, counted from the start of the battle, is at 27,000 frames (15 minutes) or later is not in the enemy list or the threat, and the result names it (docs/DECISIONS.md D-59). The wiki's stage pages leave such lines out too.

<!-- caveat:threat-timing-how -->Otherwise threat shares do not use when an enemy first appears: an enemy that spawns after several minutes counts as much as one there from the start. This model stays, with a line on every result, until the benchmark can test a time weighting (docs/DECISIONS.md D-52).

Each enemy on the stage gets a weight: hit points at 100% times its magnification divided by 100, times its counted spawns (a line with no limit counts as `unlimited_spawn_count`), times `boss_weight` for a boss. The weight is a modeled size, not a game number, and is not rounded. Its share is the weight divided by the sum. Trait groups add up the shares of the enemies that have each trait (an enemy with two traits counts in both).

## 3. Score of one form

For a form at its level tier (the owned level if given, else the default tier, rounded down to a computed tier):
- **damage**: the share-weighted damage per attack against the stage's enemies. Against an enemy with traits, the best of the form's per-trait damage; metal enemies use the metal value.
- **frontline**: hit points per stored cost.
- **long range**: the share of the threat whose range is shorter than the form's.
- **economy**: the mean of (lowest stored cost / this cost) and (lowest recharge / this recharge).
- **crowd control**: for each enemy that has one of the form's target traits, the best chance among the form's freeze, slow and knockback that the enemy is not immune to, times its share (Battle Cats Ultimate applies these only to targeted traits; single-source).

Damage and frontline are divided by the best value of any scored form a lineup can hold (summon-only forms are left out) at its highest tier, and the economy's lowest cost and recharge come from the same forms, so a form's score does not depend on what else you own. The score is `offense * damage + survivability * frontline + range * long range + economy * (11 - wallet) / 10 * economy + crowd_control * crowd control`. Roles are the parts at or above `role_threshold`, plus "anti-trait" for a form with a damage or defense bonus against a trait the stage has. The main role is the part with the largest weighted value.

## 4. Lineups

Greedy selection: add the form with the highest gain (its score, plus `coverage` times the share of each trait group it covers that no chosen form covers yet), until the lineup is full (10 slots in 2 rows of 5, or 5 when the stage allows only the first row). Rules: one form per unit; at most `max_same_role` forms with the same main role (the diversity rule); ties go to the lower unit_id, then form. When every form left has a main role that already holds `max_same_role` slots, the remaining slots take the best forms left regardless of role, each marked as over the role limit (fill with the next best, docs/DECISIONS.md D-71), so a lineup is full wherever enough eligible cats exist. The stage's restrictions (rarity, unit groups) and the summon-only list remove forms first. Alternatives leave out one unit of lineup 1 at a time; the three best distinct lineups are ranked by their value (the sum of scores plus the coverage bonus). Sensitivity lists the three best single swaps of lineup 1 with another owned unit.

Close calls (docs/DECISIONS.md D-53): a lineup is a close call when the next-ranked lineup's value is within `close_call_pct` percent of its own (the last lineup never is). A slot is a close call when, at the step that picked it, the best eligible form of a different cat (its `runner_up`) had a gain within `close_call_pct` percent of the picked form's gain. Other forms of the picked cat never count: a lineup holds one form per cat (single-source: Battle Cats Ultimate, battle/LineUp.java lines 165 to 175), so they are not an alternative for that slot (docs/DECISIONS.md D-57). Close calls are labels only: they never change the ranking. The margin is a modeled constant, 2 percent by default; the wiki benchmark gave no clear case for another one, so it is kept for now (docs/DECISIONS.md D-61, D-69).

## 5. Reasons, weak points and the not-modeled list

Each slot's reasons are fixed templates filled with the numbers above. Weak points: trait groups with at least `weak_share_pct` of the threat that no chosen form covers, trait groups whose counters are not modeled, enemies that reach at least the lineup's longest range, how many slots were filled over the role limit, and empty slots, which happen only when the cats you can deploy on the stage ran out. Every result also names the owned set it assumed (every form, a typical collection, or your list; docs/DECISIONS.md D-73). The not-modeled list is the same short list on every result, plus what this stage adds (enemy abilities the model ignores, deploy limits, an unlinked stage family).

## 6. Warnings

A warning replaces the ranking on stages with an alien or starred enemy (also one that comes only as late filler, D-59), a time limit, more than one crown, a cost rule, or rules that allow only cats with no name in the region's data (docs/DECISIONS.md D-72), and on stages where <!-- claim:unmodeled-block-pct -->50<!-- /claim --> percent or more of the threat (step 2) comes from enemies with a witch, eva, colossus, behemoth or sage trait, whose killers and slayers are not scored (docs/DECISIONS.md D-51). That last rule uses the threat shares, so it follows the `boss_weight` and `unlimited_spawn_count` weights; the stage search marks stages at the default weights. Other warnings (restrictions and crowns not checked, unnamed enemies, an enemy standing in for the base, cat-deaths triggers, traits whose killers are not modeled, a summon-only form in your list, a level above the cap) are shown with the ranking.

## Worked example

<!-- caveat:worked-example -->Real data: bc-dataset en 15.6.1, default weights, wallet 5, level 30, every deployable named form owned. Numbers come from `make claims`.

The stage is <!-- claim:example-stage -->Rich Cat (Easy) (RS-000-00)<!-- /claim -->. Its threat shares (step 2):
<!-- claim:how-enemies -->
| Enemy | Traits | Hit points at 100% | Magnification | Counted spawns | Boss | Share of the threat |
|---|---|---|---|---|---|---|
| Doge | traitless | 90 | 100% | 10 (no limit) | no | 6.0% |
| Snache | traitless | 100 | 100% | 10 (no limit) | no | 6.7% |
| Those Guys | traitless | 200 | 100% | 10 (no limit) | no | 13.4% |
| Hippoe | traitless | 1000 | 100% | 1 | no | 6.7% |
| Mooth | floating | 5000 | 100% | 1 | yes | 67.1% |
<!-- /claim -->
The first pick, <!-- claim:example-first-cat -->Dawnbringer Izanagi (731/1)<!-- /claim -->, at tier <!-- claim:how-tier -->lv30<!-- /claim --> (step 3): share-weighted damage per attack <!-- claim:how-offense -->338243<!-- /claim -->, hit points per stored cost <!-- claim:how-survival -->41.93<!-- /claim -->, outranged share <!-- claim:how-range -->1.00<!-- /claim -->, crowd-control share <!-- claim:how-cc -->0.00<!-- /claim -->, score <!-- claim:how-score -->1.14<!-- /claim -->, roles <!-- claim:how-roles -->damage, long range, anti-trait<!-- /claim -->. Its large bonus against <!-- claim:how-bonus-trait -->floating<!-- /claim --> enemies, <!-- claim:how-bonus-share -->67<!-- /claim -->% of this stage's threat, also earns the coverage bonus, so it is picked first. The full lineup and its reasons are in the README.

To recompute any of this: `bc-counters stage RS-000-00 --all --data site/data --json` prints the full result, and `site/data/en/stages/RS.json`, `enemies.json` and `units.json` hold every input number.
