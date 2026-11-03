# Cross-checking a lineup with Battle Cats Ultimate

Not implemented in v1 (spec section 8). This is how a person could check whether a suggested lineup actually clears a stage, using Battle Cats Ultimate (BCU), a fan-made battle emulator.

1. Install BCU from its own project page and load game data for the same region and a version as close as possible to the one bc-counters used (shown at the top of every result).
2. In bc-counters, run the stage with your cats and note lineup 1: unit IDs, forms and the level tier. bc-dataset's unit_id is BCU's unit number (bc-dataset ID_SCHEME.md: "BCU reads unit folder N as unit N").
3. In BCU, build the same lineup at the same levels, with treasures at maximum and no combos, talents or orbs, which is what bc-counters assumes.
4. Run the stage in BCU's battle simulation a few times and note whether it is cleared and how long it takes. Repeat with lineup 2 and 3.
5. Record the result in an issue: stage ID, region, game version, BCU version, lineup, outcome. If a lineup ranked lower clears clearly better, that is a useful counterexample for the model.

Remember that BCU is itself a reimplementation, and that a real player's timing matters more than any score here.
