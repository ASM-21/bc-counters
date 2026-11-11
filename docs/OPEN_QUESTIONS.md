# Open questions

Every fact this tool needs that could not be sourced, marked UNKNOWN (CLAUDE.md A1 and A4). Each entry: the question, why it matters, what was tried, and who or what could answer it. Opened in Stage 1 on 2026-11-01. Section numbers refer to docs/RECON.md.

## Open

| # | Question | Why it matters | What was tried (2026-11-01) | Who or what could answer |
|---|---|---|---|---|
| OQ-1 (partly answered 2026-11-09: wiki revisions agree, golden cases G0006 and G0007, D-62; in-game check open) | Is the lineup 10 slots in 2 rows of 5? | Lineup selection picks "up to the sourced lineup size" (spec section 5). | BCU `battle/LineUp.java` line 27 `Form[2][5]` (S2). Stage_option.csv names a slot-limit column but no count (S1). battlecatsinfo shows "first page only" (S2). Single-source. Wiki blocked. | A wiki page on lineups or the battle screen; a human looking at the game. |
| OQ-2 (partly answered, D-25) | Per-stage restrictions (rarity, deploy-count limit, row limit, cost range, unit group, special rules) | A lineup that breaks a restriction cannot be used; the spec requires restrictions are never violated. | Semantics: S1 header, BCU and battlecatsinfo agree on the basic five (section 4b). Data: Stage_option.csv, Charagroup.csv and SpecialRulesMap*.json exist upstream, but bc-dataset does not publish them, and their map IDs are not linked to bc-dataset's stage_id (bc-dataset D-33). | A bc-dataset release that publishes a restrictions table with a sourced map-ID link. |
| OQ-3 | Charagroup group type 3 | Groups with type 3 cannot be interpreted. | BCU `pack/PackData.java` lines 118-128: `type % 3` with a comment saying what type 3 means is not yet worked out. | battlecatsinfo `formatGroup`, the wiki, or a human. |
| OQ-6 (partly answered, D-26) | Crown (star) multipliers per map and how they combine with magnification | 2 to 4 crown stages have different enemy stats. bc-calc supports only 100%. | Map_option.csv has crown multiplier columns (S1 header); BCU and battlecatsinfo read them; combination rule open (bc-calc Q5). | bc-dataset for the multipliers; golden cases for the combination. |
| OQ-7 | Attack animation length per form (attack interval, DPS) | "Effective damage" over time needs it. | Not in any input (bc-calc Q3). | A source that publishes animation length; until then DPS is unavailable. |
| OQ-8 | Wallet capacity, income and the battle cost of a unit | The spec's "cost and cooldown economics at a wallet level the user sets". | BCU `Treasure.java` lines 501-514 and `Limit.java` line 132 (S2, single-source); depend on the player's Cat Base upgrades and treasures. Displayed cost UNKNOWN (bc-dataset OQ-3). | The wiki; a human. Until then the wallet level is a user setting, labeled modeled. |
| OQ-11 | Main chapter stages | Many stuck players are in main chapters. | Not published by bc-dataset. | bc-dataset. |
| OQ-12 | Is there demand for this tool? | Spec section 2: demand is inferred. | No request thread retrieved (Reddit and Discord not reachable). | Andrew; community posts. |
| OQ-13 | Current live game versions | Inputs are en, kr, tw 14.7.0 and jp 15.0.0, about a year behind (bc-calc Q14). | No new evidence. | A human look at the game. |
| OQ-14 (decided for close calls too, D-57) | May a lineup hold two forms of the same unit? | The model allows one form per unit. | BCU LineUp.java lines 165-175 (S2) remove a same-unit form when one is placed. single-source. | A human looking at the game's lineup screen. |
| OQ-15 | The cost a unit has in battle | Stages with a cost rule are not ranked (D-27); the economy term uses the stored cost. | bc-dataset OQ-3; BCU multiplies by chapter. | A human reading costs in battle; a bc-dataset column. |
| OQ-16 | Restrictions and crowns of the 9 unlinked families | Those stages are ranked with a "not checked" warning (D-25). | bc-dataset OQ-27. | bc-dataset, if a second source for the map link appears. |
| OQ-17 | Which units are summon-only, as a published column | The ranking must not suggest units a player cannot deploy (D-40). | Derived here from BCU's index 110 rule on BCData and battlecatsinfo's obtain text; unit 825 is single-source. | bc-dataset publishing raw index 110 with two readings. |
| OQ-18 (partly answered 2026-11-09: units 54, 89 and 90 are Japanese-version only on the wiki; others unchecked) | Are forms with no name in a region available in that region? | The own-everything mode leaves them out (D-41). | Not checked. | A human comparing a few such units with the game or the wiki. |

## Answered

| # | Question | Answer | Source and status | Answered |
|---|---|---|---|---|
| OQ-4 | Enemy abilities and immunities per enemy | Published by bc-dataset 1.3.0 (`enemy_abilities`, 35 keys). Immunities to freeze, slow and knockback drive the crowd-control credit; other enemy abilities are listed as not modeled. | bc-dataset 5b30c99 ID_SCHEME.md; values single-source per its registry. | 2026-11-03 (M2) |
| OQ-5 | Enemy star value | Published as `enemies.star_code` (0 none, 1 starred alien, 2 to 4 names UNKNOWN). Any code above 0 blocks ranking. | bc-dataset 5b30c99 DATA_DICTIONARY.md; value single-source since the relabel (docs/DECISIONS.md D-55; it was cross-checked\*). | 2026-11-03 (M2) |
| OQ-10 | Which in-game menu each stage family code belongs to | bc-dataset 1.3.0 `stage_families` gives battlecatsinfo's English and Japanese labels per family; shown as community labels. | bc-dataset 5b30c99 (its D-49); single-source. | 2026-11-03 (M2) |
| OQ-9 | Licence of the Miraheze wiki's text | Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0). bc-counters stores only revision links and bc-dataset IDs from the wiki, never its text (docs/DECISIONS.md D-20). | The wiki's own siteinfo (`rightsinfo`), read through Andrew's browser by the orchestrator on 2026-10-23: docs/inputs/WIKI_CAPTURE_2026-10-23.md, section 1. single-source. | 2026-11-02 (M1) |
