# Limitations

What bc-counters does not model, in plain words. Every result also lists these under "Not modeled". Decisions behind each item are in docs/DECISIONS.md.

## Units that are left out

<!-- caveat:summon-only -->Units that only appear when another cat summons them in battle are never put in a lineup. Which units those are comes from Battle Cats Ultimate's rule applied to the game files, checked against battlecatsinfo (config/summon_units.yml; one of the units rests on the first source alone). bc-dataset does not publish this yet. If an owned list names such a unit, the result says it was left out.

<!-- caveat:nameless-forms -->The "assume I own everything" mode leaves out forms that have no name in the region's name file, because they may not be available in that region; nobody has checked. If your owned.json lists one, it is ranked like any other form.
