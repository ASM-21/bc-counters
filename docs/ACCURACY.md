# Accuracy

How far each part of bc-counters can be trusted (CLAUDE.md A3). Nothing here has been checked against the game yet. The independent audit (Stage 3) re-derived a sample of profile values from the raw game files and fixed the defects it found; its findings, including the open ones, are in docs/AUDIT.md.

## What the statuses mean

- **verified-in-game**: matches what a person saw in the game, stored as a golden case in tests/golden/.
- **cross-checked**: two independent sources agree.
- **cross-checked\***: two sources agree, but they have not been shown to be independent of each other (suite rule of 2026-10-31). Battle Cats Ultimate (BCU) and battlecatsinfo no longer count as two sources: battlecatsinfo's main developer said its formulas were referenced from BCU early on (https://github.com/battlecatsinfo/battlecatsinfo.github.io/issues/50; docs/DECISIONS.md D-55), so agreement between them is one source. The rows below that are cross-checked\* rest on wiki revisions plus BCU or battlecatsinfo (the lineup size, D-62, and the rarity names, D-64), not on BCU plus battlecatsinfo.
- **single-source**: one source so far.
- **unverified**: no source. Such an item would ship disabled.
- **modeled**: a choice of this tool's model (a weight, a setting, an assumption), not a game fact. It can be changed or switched off.

Basis: **source** (read from an input), **derived** (computed from sources), **modeled** (a heuristic).

## Status table

The README counts these rows.

<!-- status-table -->
| Item | Basis | Status | Source |
|---|---|---|---|
| Stage spawn lines: enemy, count, magnification, boss, triggers | source | single-source | bc-dataset `stage_spawns` (BCU's reading; battlecatsinfo agrees but is not a second source, D-55) |
| Enemy base stats: hit points, range, speed | source | single-source | bc-dataset `enemy_stats` |
| Enemy star code (starred aliens and others) | source | single-source | bc-dataset `enemies.star_code` |
| Restriction values (rarity, deploy limit, first row, cost, unit groups) | source | single-source | bc-dataset `stage_restrictions`, `unit_groups` |
| How restrictions combine at a crown level | derived | single-source | BCU Limit.combine, as bc-dataset ID_SCHEME.md describes it; battlecatsinfo's stage.js ports that function line by line, so it is not a second source (Stage 3 audit) |
| Unit stats: cost, recharge, range, hit points at level 1 | source | single-source | bc-dataset `unit_form_stats` |
| Unit rarity code and level caps | source | single-source | bc-dataset `units` |
| Cat hit points at a level (treasures 300) | derived | single-source | bc-calc `cat_hp`: its level and treasure formulas rest on BCU and the Battle Cats Wiki, but the result takes the weakest status of its steps, and its round-half-up step rests on BCU alone |
| Enemy hit points under magnification | derived | single-source | bc-calc `enemy_hp` (null where its readings disagree) |
| Frame rate, 30 per second | source | single-source | bc-calc `frames.py` (formula frame_rate) |
| Summon-only units known in 14.7.0 (16 of the 17) | derived | single-source | BCU rule (stat index 110) on BCData unit files of en, kr and tw 14.7.0 and jp 15.0.0, carried over to the newer data (the live host cannot be read from here); battlecatsinfo `cat.tsv` agrees, a consistency check only (D-40, D-55, D-66) |
| Stage family code | source | single-source | bc-dataset `stages` |
| Stage time limit | source | single-source | bc-dataset `stages` |
| Damage per attack against a trait | derived | single-source | bc-calc `burst` (multiplier order from BCU only, bc-calc D23) |
| Attack cycle lower bound | derived | single-source | bc-calc `attack_interval` with no backswing; a lower bound |
| Enemy traits | source | single-source | bc-dataset `enemies.trait_*` |
| Unit target traits | source | single-source | bc-dataset `unit_form_stats.targets_*` |
| Enemy abilities and immunities | source | single-source | bc-dataset `enemy_abilities` |
| Unit abilities and their chance | source | single-source | bc-dataset `unit_form_abilities` |
| Map link: which stages have restrictions and crowns | derived | single-source | bc-dataset D-44 and D-67 (battlecatsinfo alone; <!-- claim:site-linked-family-count -->10<!-- /claim --> of <!-- claim:site-family-count -->18<!-- /claim --> families since RND was added) |
| Crown count of a map | source | single-source | bc-dataset `stage_maps.star_count` (value and map link each rest on one source). Wiki check of 2026-11-30 (D-80): three changed maps agree (RS-380, RC-087, RND-005); RS-343 does not (page 1, data 2; open, OQ-20) |
| Lineup size: 2 rows of 5 | source | cross-checked\* | BCU `battle/LineUp.java` line 27 (`Form[2][5]`) and Battle Cats Wiki revisions (Underground_Labyrinth 510178: 10 units; Cat_Combo 516958: top row of 5); golden cases G0006, G0007; the wiki is not shown to be independent of BCU (D-62) |
| One form of a unit per lineup | source | single-source | BCU `battle/LineUp.java` lines 165 to 175 |
| Freeze, slow and knockback reach only enemies with a target trait of the cat | source | single-source | BCU `battle/entity/Entity.java` processProcs and traitCompatible, lines 1889 to 1891 and 2341 to 2353 (Stage 3 audit) |
| Summon-only unit 825 | derived | single-source | BCU rule only; battlecatsinfo is silent; the wiki's Cat Release Order (oldid 514398) calls it Summon 17 (2026-11-09, HUMAN_VERIFICATION step 6), recorded as evidence, status unchanged |
| Summon-only units added since 14.7.0 (838, 839, 855, 860, 875, 876) | derived | single-source | battlecatsinfo `cat.tsv` marks them, and every form has a stored cost of 0 in bc-dataset (a consistency check); their summoners are UNKNOWN (D-66). The wiki's Cat Release Order (oldid 514398) also calls all six summons (2026-11-30, D-80); recorded as evidence, status unchanged |
| Summon-only unit 887 (new in 16.0.0) | derived | single-source | listed on bc-dataset's stored costs alone: its one form costs 0 and recharges in 0 frames with 100 hit points, the same profile as the spirit units 838 and 876; battlecatsinfo (4baf8c1b and its main of 2026-12-14) gives it no obtain text and no name, and the wiki could not be reached from the build environment. Its summoner is UNKNOWN (D-82). A wiki check is still open |
| Stage family labels | source | single-source | bc-dataset `stage_families` (battlecatsinfo's community labels) |
| Stage and unit names | source | single-source | bc-dataset `names` |
| Ranking score and selection | modeled | modeled | docs/HOW_IT_WORKS.md |
| Model weights | modeled | modeled | config/weights.yml, docs/WEIGHTS.md |
| Wallet setting | modeled | modeled | an abstract 1 to 10 knob (D-34; OQ-8) |
| Treasures at maximum, no fruit | modeled | modeled | bc-calc's default (D-30) |
| Threat weights (hit points times count, boss weight) | modeled | modeled | D-28; uses the unrounded product, not a game number |
| Level tiers 1 to 50 | modeled | modeled | D-30 |
| Late filler left out (first spawn at 15 minutes or later, not a boss) | modeled | modeled | D-59; matches five wiki stage pages (golden cases G0001 to G0005) |
| No ranking at 50% or more unmodeled-trait threat | modeled | modeled | docs/DECISIONS.md D-51 (audit finding A-5) |
| Rarity names of codes 0 to 5 (Normal, Special, Rare, Super Rare, Uber Rare, Legend Rare) | source | cross-checked\* | wiki unit page titles, one unit per code (D-64), and battlecatsinfo's code order; independence not shown |
| Typical collection (Normal to Super Rare; benchmark and an owned-set mode) | modeled | modeled | an assumption about what players own, D-63 |
| Close-call margin (near-ties) | modeled | modeled | config/weights.yml `close_call_pct` (A-6), D-53 |
| Fill with the next best: slots past the role limit take the best cats left, marked | modeled | modeled | D-71 (delta audit 2, E-1) |
| No ranking when a stage's rules allow only cats with no name in the region | modeled | modeled | D-72 (delta audit 2, E-8); the names are bc-dataset's, single-source |
<!-- /status-table -->

## Unverified items

None ships. Two open guesses are handled by leaving things out, not by using them:
- Forms with no name in a region may not be available there (OQ-18). The own-everything mode leaves them out.
- The cost a unit has in battle is unknown (OQ-15). Stages with a cost rule are not ranked.

## Demand and ground truth

<!-- caveat:demand-inferred -->Demand for this tool is inferred from how players of tower-defense games ask "what beats this stage"; no request thread was retrieved (spec section 2, OQ-12). There is no ground truth for the best lineup without simulating the battle.

<!-- caveat:benchmark-unfilled -->The benchmark (benchmarks/known_stages.yml) lists <!-- claim:benchmark-stage-count -->20<!-- /claim --> stages, read from wiki revisions on 2026-11-09 by a script (the cats linked in each page's Strategy section), not chosen by a person. With every form owned, lineup 1 holds <!-- claim:benchmark-matched -->1<!-- /claim --> of the <!-- claim:benchmark-recommended -->91<!-- /claim --> recommended units (<!-- claim:benchmark-share-pct -->1<!-- /claim -->%): the wiki recommends cheap, common cats a new player owns, while the own-everything ranking picks the strongest units in the data. Of the recommended units the tool can score, the median sits in the top <!-- claim:benchmark-median-percentile -->23<!-- /claim -->% of scored units. With a typical collection instead (Normal to Super Rare, an assumption, D-63), lineup 1 holds <!-- claim:benchmark-typical-matched -->9<!-- /claim --> of 91 (<!-- claim:benchmark-typical-share-pct -->10<!-- /claim -->%), above a chance level of about <!-- claim:typical-chance-baseline -->2.4<!-- /claim -->. With Uber Rare cats added to the typical collection it holds <!-- claim:benchmark-uber-matched -->1<!-- /claim -->, about chance (<!-- claim:benchmark-uber-chance -->1.7<!-- /claim -->). So on these stages the scoring leans the same way as the pages when the collection is like the one they assume, but the typical collection was defined after looking at them; a held-out set of new stages is scored separately (<!-- claim:benchmark-heldout-summary -->on 20 stages (20 ranked), the typical collection puts 14 of 147 recommended cats in lineup 1 (chance about 3.2), every form owned 10 (chance 2.7), and the typical collection plus Uber Rare cats 10 (chance 2.7)<!-- /claim -->). On the held-out stages every mode is above its chance level and the typical collection leads the other two by only a few cats, so the typical collection is not shown to be the reason for the overlap (docs/BENCHMARKS.md, D-79). The benchmark does not show that the lineups are good; it has not been reviewed by a person, and releases stay v0.x and labeled beta (docs/BENCHMARKS.md, docs/DECISIONS.md D-60, D-75).

## Known limits

The full list is in docs/LIMITATIONS.md. The largest:
- In the own-everything example in the README, <!-- claim:example-not-scored -->882<!-- /claim --> forms are not scored because bc-calc refuses an ability they have; strong cats with waves, surges or killer abilities are therefore never suggested, only listed.
- Stages with aliens, starred enemies, time limits, several crowns or cost rules, or with half or more of the threat in witch, eva, colossus, behemoth or sage enemies, get a warning instead of a ranking.
- The data is bc-dataset's copy of the newest game files in BCData (en, kr and tw 15.6.1, jp 15.7.2; docs/DECISIONS.md D-65). The wiki dates version 15.7 in the English game to 2026-10-27, so en, kr and tw can be a version behind the live game.
- Enemy fields that bc-dataset does not read are invisible here: a villain trait and a delay ability that newer files hold, and new cells in unit files whose meaning is unknown. Enemies or cats with them are scored as if they lacked them (docs/DECISIONS.md D-70, OQ-19).
