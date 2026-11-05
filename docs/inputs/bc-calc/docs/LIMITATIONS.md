# Limitations

What bc-calc does not model, and why. Anything on this page makes bc-calc raise `UnsupportedMechanic` (or its subclass `ReadingsDisagree`) instead of returning a number. A missing number is on purpose: bc-calc never returns a plausible value for something it does not model.

Sources, statuses and open questions are in `src/bc_calc/formulas.json` and docs/OPEN_QUESTIONS.md. On the command line, a refusal exits with code 4 and says what to do (docs/CLI.md).

## Not modeled in v1 (UnsupportedMechanic)

| Mechanic | What happens | Why |
|---|---|---|
| Combos | Not an input. | Not v1 (spec section 4). The two sources also disagree on the rounding of the combo attack step (Q12). |
| Talents | Not an input. | Moved to v1.1 (Andrew's decision 7, D9). Not read in Stage 1 (Q13). |
| Orbs | Not an input. | Not v1 (spec section 4). |
| Waves, mini-waves, surges, mini-surges, explosions | Any such ability on the cat raises. | Not v1 (spec section 4). |
| Barriers, shields and other enemy defenses | Any enemy ability other than knockback, freeze or slow raises. | Not v1 (spec section 4). |
| Witch, EVA Angel, Colossus, Behemoth and Sage killers or slayers | Any such ability raises. | Not v1. The sources now agree on Witch and EVA Angel Killer (x5; 1/10 and 1/5 damage taken): BCU's different values are a regression from 2026-03-31 (Q6, Q7, D39). They stay out of v1 by decision (D38). |
| Savage blow, base destroyer, other abilities | Any ability name bc-calc does not know raises. | Not sourced for v1. |
| Crown multipliers other than 100% | Enemy stats raise. | The two sources combine crowns and magnification differently (Q5). |
| Alien and starred-alien enemies | Their magnified stats raise. | Their treasure factor enters the two sources' rounding at different points (Q4, Q5). |
| Attack interval without an animation length | DPS and attack interval raise unless the caller supplies the animation length or the interval. | No reachable data source has the attack animation length yet (Q3, Andrew's decision 3). |
| Full battle simulation | Not attempted. | DPS assumes the cat attacks without interruption: no walking, knockback, waves, surges or other battle events. |
| Plus levels in the level multiplier | Computed (base plus plus level), but only BCU says so (battlecatsinfo agrees but took most formulas from BCU, D43). | The wiki pages read did not cover plus levels. |
| Talent orbs, combos and Cat Base upgrades on stats | Not inputs. | Not v1. |

## Values bc-dataset does not publish (raise until you state them)

| Value | What happens | What to do |
|---|---|---|
| Attack animation length | DPS and attack interval raise. | Pass `--interval` (an attack interval from another tool) or `--animation-frames`. Q3. |
| Per-hit ability flags | Burst and DPS raise for a form with critical. | Pass `--ability-hits`, for example `0`, after checking which hits the form's abilities apply to. Q21. |
| Enemy abilities | Every damage calculation against a dataset enemy raises. | Check the enemy on the wiki; if it has no ability bc-calc does not model, pass `--plain-enemy`. Q23. |
| Enemy star value | Enemy health and attack raise for a dataset enemy. | The same `--plain-enemy`, if the enemy is not starred. Q22. |
| Stage magnification | Not part of bc-dataset's v1. | Give it in a JSON query (`magnification`). |

Anything you state is copied into the result's notes, so a reader can see what the number rests on.

## Answered only where the sources agree (ReadingsDisagree)

| Case | When it raises | Open question |
|---|---|---|
| Level multiplier when the first growth value is not 20 | Always, for such a unit. | Q8 |
| A level-scaled or treasure-scaled stat at a rounding boundary | When 32-bit (BCU), 64-bit (battlecatsinfo) and exact arithmetic give different whole numbers. In a scratch scan of real base stats at levels 1 to 130 this was about one calculation in a hundred. | Q9 |
| Enemy health under magnification | When base health times magnification has a fractional part of one half or more (BCU truncates, battlecatsinfo rounds). | Q4 |
| A critical hit (and a critical hit on a Metal enemy) | When BCU's double arithmetic, (int)(damage x 0.01 x 200), gives one less than exactly double: damage values such as 29, 58, 116 and 205, about 2% of values from 1 to 2,000,000. The wiki only says "2x damage". | Q9 |
| Strong Against and Resistant damage taken at full fruit treasure | When the exact product is a whole number: BCU's 32-bit factors are just under 0.4 and 0.2, so BCU gets one less. That is every enemy hit divisible by 5. | Q9 |
| Resistant and Insanely Tough with fruit treasure other than 0 or 300 | Always. | Q17 |
| A cat with more than one of Strong, Massive and Insane Damage (or of Strong, Resistant and Insanely Tough) | When a trait is shared. | Q18 |

## Recognised but ignored for damage

Knockback, freeze and slow, on a cat or an enemy, do not enter the damage or attack-interval code bc-calc follows (BCU `EEnemy.getDamage`, `Entity.critCalc`, `DefaultData.getItv`). bc-calc ignores them and adds a note to the result, because they still change how a real battle goes.

The same holds for cat abilities that only protect the cat or give money: the immunities (wave, knockback, freeze, slow, weaken, warp, curse, toxic, surge, explosion, boss wave), wave block, extra money and survive (D33).

## The data itself

bc-calc's real data is bc-dataset's: en, kr and tw 14.7.0 and jp 15.0.0, built from BCData's GitHub copy, about a year behind the live game (Q14). A unit added or changed since then is missing or out of date. bc-calc does not check bc-dataset's values; bc-dataset's own column labels travel with each result.
