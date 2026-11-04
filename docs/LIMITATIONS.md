# Limitations

What bc-counters does not model, in plain words. Every result also lists these under "Not modeled". Decisions behind each item are in docs/DECISIONS.md.

## The battle

- It does not simulate the battle: no timing, walking, knockback, lanes, cooldown management or player skill. It scores cats against the list of enemies a stage spawns.
- No damage over time (DPS): no source has the attack animation length. The score uses damage per attack; the time between attacks is shown as a lower bound only.
- Money, the wallet and worker cat levels are not modeled; the wallet setting is an abstract knob.
- Treasures are assumed at maximum for attack and health, with no fruit treasures. Combos, talents and orbs are not inputs.

## Abilities

- bc-calc does not model waves, surges, explosions, barrier breaking, killers and slayers (witch, EVA, zombie, colossus, behemoth, sage), savage blow, weaken, curse, critical hits without per-hit data, and others. A form with one of these is not scored and is listed with the ability names. These include many strong cats.
- Enemy abilities other than immunity to freeze, slow and knockback (barriers, shields, waves, surges, revives and others) are listed as not modeled for the stage.
- Crowd control counts its chance, the cat's target traits and the enemies' immunities, but not how long it lasts.

## Stages

- No ranking (a warning instead) for stages with an alien or starred enemy, a time limit, more than one crown, or a cost rule (the cost a unit has in battle is unknown).
- For 9 of the 18 stage families bc-dataset cannot link stages to the game's map numbers, so their restrictions and crowns are not checked; those stages are ranked with a warning.
<!-- caveat:threat-timing -->Threat shares ignore when an enemy first appears. An enemy that spawns only after many minutes counts as much as one there from the start; on <!-- claim:example-stage -->Rich Cat (Easy) (RS-000-00)<!-- /claim -->, <!-- claim:example-biggest-threat -->Ms. Sign<!-- /claim --> first appears after <!-- claim:example-biggest-threat-minutes -->15<!-- /claim --> minutes yet is most of the threat, which is why the README example leans on cats strong against traitless enemies. Stages whose threat is mostly witch, eva, colossus, behemoth or sage enemies are still ranked, with a warning, although the abilities that counter them are not scored. Read those rankings with care.

- The deploy limit (most cats on the field at once) is shown, not modeled. Boss guards and score stages are not read. Main chapter stages are not in the data.

## Units that are left out

<!-- caveat:summon-only -->Units that only appear when another cat summons them in battle are never put in a lineup. Which units those are comes from Battle Cats Ultimate's rule applied to the game files, checked against battlecatsinfo (config/summon_units.yml; <!-- claim:summon-count -->17<!-- /claim --> units in en, one of them on the first source alone). bc-dataset does not publish this yet. If an owned list names such a unit, the result says it was left out.

<!-- caveat:nameless-forms -->The "assume I own everything" mode leaves out forms that have no name in the region's name file, because they may not be available in that region; nobody has checked. If your owned.json lists one, it is ranked like any other form.

## Data

- The data is bc-dataset's frozen copy of the game files: en, kr and tw 14.7.0 and jp 15.0.0, about a year behind the live game. Newer cats and stages are missing.
- Levels are rounded down to the nearest computed tier (1, 10, 20, 30, 40, 50); a level above 50 uses tier 50.
