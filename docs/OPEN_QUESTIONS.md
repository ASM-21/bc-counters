# Open questions

Every fact this tool needs that could not be sourced, marked UNKNOWN (CLAUDE.md A1 and A4). Each entry: the question, why it matters, what was tried, and who or what could answer it. Opened in Stage 1 on 2026-11-01. Section numbers refer to docs/RECON.md.

## Open

| # | Question | Why it matters | What was tried (2026-11-01) | Who or what could answer |
|---|---|---|---|---|
| OQ-1 | Is the lineup 10 slots in 2 rows of 5? | Lineup selection picks "up to the sourced lineup size" (spec section 5). | BCU `battle/LineUp.java` line 27 `Form[2][5]` (S2). Stage_option.csv names a slot-limit column but no count (S1). battlecatsinfo shows "first page only" (S2). Single-source. Wiki blocked. | A wiki page on lineups or the battle screen; a human looking at the game. |
| OQ-2 | Per-stage restrictions (rarity, deploy-count limit, row limit, cost range, unit group, special rules) | A lineup that breaks a restriction cannot be used; the spec requires restrictions are never violated. | Semantics: S1 header, BCU and battlecatsinfo agree on the basic five (section 4b). Data: Stage_option.csv, Charagroup.csv and SpecialRulesMap*.json exist upstream, but bc-dataset does not publish them, and their map IDs are not linked to bc-dataset's stage_id (bc-dataset D-33). | A bc-dataset release that publishes a restrictions table with a sourced map-ID link. |
| OQ-3 | Charagroup group type 3 | Groups with type 3 cannot be interpreted. | BCU `pack/PackData.java` lines 118-128: `type % 3` with "FIXME figure out what type 3 is". | battlecatsinfo `formatGroup`, the wiki, or a human. |
| OQ-4 | Enemy abilities and immunities per enemy | Threat profiles need them; crowd-control credit must drop when enemies are immune (spec section 5 and the synthetic test in section 8). bc-calc refuses damage against a dataset enemy without them. | Not published by bc-dataset. BCU DataEnemy reads them (S2, lines 91-208); battlecatsinfo enemy.tsv has `immunity` and `ability` columns. | A bc-dataset release that publishes them with two readings. |
| OQ-5 | Enemy star value | Starred aliens get a treasure factor; their effective HP is unknown without it. bc-calc raises without it (bc-calc Q22). | Not published by bc-dataset. BCU reads `t_unit.csv` index 69 (S2). battlecatsinfo enemy.tsv has a `star` column. | bc-dataset. |
| OQ-6 | Crown (star) multipliers per map and how they combine with magnification | 2 to 4 crown stages have different enemy stats. bc-calc supports only 100%. | Map_option.csv has crown multiplier columns (S1 header); BCU and battlecatsinfo read them; combination rule open (bc-calc Q5). | bc-dataset for the multipliers; golden cases for the combination. |
| OQ-7 | Attack animation length per form (attack interval, DPS) | "Effective damage" over time needs it. | Not in any input (bc-calc Q3). | A source that publishes animation length; until then DPS is unavailable. |
| OQ-8 | Wallet capacity, income and the battle cost of a unit | The spec's "cost and cooldown economics at a wallet level the user sets". | BCU `Treasure.java` lines 501-514 and `Limit.java` line 132 (S2, single-source); depend on the player's Cat Base upgrades and treasures. Displayed cost UNKNOWN (bc-dataset OQ-3). | The wiki; a human. Until then the wallet level is a user setting, labeled modeled. |
| OQ-10 | Which in-game menu each stage family code belongs to | UI "chapter" search; players do not know codes like RNA. | bc-dataset does not name families (ID_SCHEME.md). battlecatsinfo `data/stage_scheme.json` has category names (S2), and bc-dataset paired families with its categories. | bc-dataset publishing family labels with sources. |
| OQ-11 | Main chapter stages | Many stuck players are in main chapters. | Not published by bc-dataset. | bc-dataset. |
| OQ-12 | Is there demand for this tool? | Spec section 2: demand is inferred. | No request thread retrieved (Reddit and Discord not reachable). | Andrew; community posts. |
| OQ-13 | Current live game versions | Inputs are en, kr, tw 14.7.0 and jp 15.0.0, about a year behind (bc-calc Q14). | No new evidence. | A human look at the game. |

## Answered

| # | Question | Answer | Source and status | Answered |
|---|---|---|---|---|
| OQ-9 | Licence of the Miraheze wiki's text | Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0). bc-counters stores only revision links and bc-dataset IDs from the wiki, never its text (docs/DECISIONS.md D-20). | The wiki's own siteinfo (`rightsinfo`), read through Andrew's browser by the orchestrator on 2026-10-23: docs/inputs/WIKI_CAPTURE_2026-10-23.md, section 1. single-source. | 2026-11-02 (M1) |
