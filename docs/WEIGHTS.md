# Weights

Every constant of the ranking model, from config/weights.yml. Each is a slider on the site and can be changed with `bc-counters stage --weights FILE`. None is a game fact (basis modeled); they are this tool's choices, set by judgment, and have not been tuned against the benchmark because the benchmark is still empty (docs/ACCURACY.md).
<!-- claim:weights-table -->
| Constant | Default | Slider range | Unit | What it does | Raising it |
|---|---|---|---|---|---|
| `boss_weight` | 2.0 | 1.0 to 5.0 (step 0.5) | none | Multiplies the threat weight of an enemy that appears as a boss. | Raising it makes the stage's bosses count for more in shares and coverage. |
| `close_call_pct` | 2.0 | 0.0 to 20.0 (step 0.5) | pct | A lineup whose value, or a slot whose pick gain, is within this percent of the next lineup or of the best other cat for that slot is marked a close call (a near-tie). Other forms of the picked cat never count, because a lineup holds one form per cat (single-source; docs/DECISIONS.md D-57). Labels only; it does not change the ranking. | Raising it marks more close calls; 0 marks only exact ties. |
| `coverage` | 1.0 | 0.0 to 3.0 (step 0.1) | none | Bonus for each trait group a lineup covers, times that group's share of the threat. | Raising it favors lineups that answer every enemy trait over raw strength. |
| `crowd_control` | 0.5 | 0.0 to 2.0 (step 0.1) | none | Weight of the share of the threat a cat can freeze, slow or knock back (enemies immune to it do not count). | Raising it favors crowd-control cats. |
| `economy` | 0.5 | 0.0 to 2.0 (step 0.1) | none | Weight of low stored cost and short recharge, scaled down as the wallet level rises. | Raising it favors cheap, fast-recharging cats. |
| `max_same_role` | 4 | 1 to 10 (step 1) | slots | Most slots one lineup gives to cats with the same main role (the diversity rule) before the remaining slots take the best cats left regardless of role, each marked as over the role limit (docs/DECISIONS.md D-71). | Lowering it puts more varied cats first; slots past the limit are still filled. |
| `offense` | 1.0 | 0.0 to 3.0 (step 0.1) | none | Weight of damage per attack against the stage's enemies, relative to the best scored form a lineup can hold (summon-only forms excluded). | Raising it favors hard hitters. |
| `range` | 0.5 | 0.0 to 2.0 (step 0.1) | none | Weight of the share of the threat whose standing range is shorter than the cat's. | Raising it favors long-range cats. |
| `role_threshold` | 0.5 | 0.1 to 1.0 (step 0.05) | none | A cat gets a role label when its value for that part of the score is at least this (0 to 1). | Changes only the role labels and the main role used by the diversity rule. |
| `survivability` | 0.5 | 0.0 to 2.0 (step 0.1) | none | Weight of hit points per unit of stored cost, relative to the best scored form a lineup can hold (summon-only forms excluded). | Raising it favors sturdy, cheap meat shields. |
| `unlimited_spawn_count` | 10 | 1 to 50 (step 1) | spawns | How many spawns a spawn line with no limit counts as when weighing the threat. | Raising it makes endlessly spawning enemies count for more. |
| `weak_share_pct` | 20 | 0 to 100 (step 5) | pct | A trait group with at least this share of the threat that no cat covers is listed as a weak point. | Lowering it lists more weak points. |
<!-- /claim -->
## How changing them moves results

- The five score weights (offense, survivability, range, economy, crowd_control) trade off against each other; only their ratios matter for the order of single forms, while `coverage` decides how much the lineup favors answering every trait.
- `max_same_role` is the diversity rule: at 10 it is off. Once every cat left is over it, the remaining slots still take the best of them, each marked as over the role limit (docs/DECISIONS.md D-71), so lowering it changes which cats come first, not how many fit.
- `close_call_pct` changes only the close-call labels. A slot's runner-up is always a different cat, never another form of the picked one, since a lineup holds one form per cat (single-source; docs/DECISIONS.md D-57). The 2 percent default was reviewed on the wiki benchmark and is kept for now (docs/DECISIONS.md D-61, D-69).
- `boss_weight` and `unlimited_spawn_count` change the threat shares, and so which traits count as the stage's main threat.
- `role_threshold` changes only labels and the main role used by the diversity rule.
- `weak_share_pct` changes only which weak points are listed.

The Stage 3 audit is asked to perturb each weight by 20 percent and list which stage results flip (spec section 8); that has not been done.
