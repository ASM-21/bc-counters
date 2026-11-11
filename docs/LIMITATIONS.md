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

- No ranking (a warning instead) for stages with an alien or starred enemy, a time limit, more than one crown, or a cost rule (the cost a unit has in battle is unknown), or where <!-- claim:unmodeled-block-pct -->50<!-- /claim --> percent or more of the threat is witch, eva, colossus, behemoth or sage enemies (<!-- claim:blocked-unmodeled-en -->211<!-- /claim --> en stages; docs/DECISIONS.md D-51).
- For 9 of the 18 stage families bc-dataset cannot link stages to the game's map numbers, so their restrictions and crowns are not checked; those stages are ranked with a warning.
<!-- caveat:late-filler -->Spawn lines that first appear only after 15 minutes or more (and are not bosses) are left out of a stage's enemy list and threat as late filler, the way the wiki's stage pages leave them out; each result names them in its not-modeled list (docs/DECISIONS.md D-59). On <!-- claim:example-stage -->Rich Cat (Easy) (RS-000-00)<!-- /claim --> that is <!-- claim:example-late-filler -->Ms. Sign<!-- /claim -->; <!-- claim:late-filler-stage-count-en -->3541<!-- /claim --> en stages have such a line. A slow, long battle where those enemies do arrive is not modeled.

<!-- caveat:threat-timing -->Apart from that cut-off, threat shares ignore when an enemy first appears: an enemy that spawns after 10 minutes counts as much as one there from the start. This stays until the benchmark can test a time weighting (docs/DECISIONS.md D-52); every result says so in its not-modeled list. Stages where witch, eva, colossus, behemoth or sage enemies are less than half of the threat are still ranked, with a warning, although the abilities that counter them are not scored.

- Rankings are sensitive to the weights, and many slots are near-ties. Results mark close calls (lineups, or slots where a different cat came within `close_call_pct` percent); treat those as equally good options. The 2 percent margin is provisional until the wiki benchmark exists (docs/DECISIONS.md D-57).
- The deploy limit (most cats on the field at once) is shown, not modeled. Boss guards and score stages are not read. Main chapter stages are not in the data.

## Units that are left out

<!-- caveat:summon-only -->Units that only appear when another cat summons them in battle are never put in a lineup. Which units those are comes from Battle Cats Ultimate's rule applied to the game files, one source; battlecatsinfo agrees on all but one of them, a consistency check only, since its formulas came from Battle Cats Ultimate (config/summon_units.yml; <!-- claim:summon-count -->17<!-- /claim --> units in en). bc-dataset does not publish this yet. If an owned list names such a unit, the result says it was left out.

<!-- caveat:nameless-forms -->The "assume I own everything" mode leaves out forms that have no name in the region's name file, because they may not be available in that region; nobody has checked. If your owned.json lists one, it is ranked like any other form.

## Data

- The data is bc-dataset's frozen copy of the game files: en, kr and tw 14.7.0 and jp 15.0.0, about a year behind the live game. Newer cats and stages are missing.
- Levels are rounded down to the nearest computed tier (1, 10, 20, 30, 40, 50); a level above 50 uses tier 50.
