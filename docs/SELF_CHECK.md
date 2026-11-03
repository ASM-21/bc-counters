# Stage 2 self-check (5 records)

<!-- caveat:self-check-not-audit -->This is the builder's 5-record self-check (CLAUDE.md A12), run on 2026-11-03. It is not the Stage 3 audit, which a fresh session runs and which has not been run.

Each record was re-derived by hand from the raw sources, with a short script that does not import bc-counters, and compared with the committed `site/data/en/` files (built from bc-dataset 5b30c99, en 14.7.0).

| # | Record | Re-derived from | Result |
|---|---|---|---|
| 1 | RS-000-00 (Rich Cat (Easy)): every spawn entry (spawn lines, limited count, unlimited flag, boss, highest magnification) and "ranked, no warnings" | bc-dataset `stage_spawns.csv` rows for the stage, summed by hand; the stage's map has one crown and no rule | match |
| 2 | RS-130-00 (Tiny Meows (Deadly)): combined restrictions (rarity mask 6, one rule) | bc-dataset `stage_restrictions.csv`: one rule at crown 1, rarity mask 6, no other limit | match |
| 3 | Unit 2 form 2 (Dark Cat), hit points at tier lv30 (base level 20, plus 10): 6800 | The wiki's Level-up formula, floor(round(base hp x (30 + 4) / 5) x 2.5), from docs/inputs/WIKI_CAPTURE_2026-10-23.md, with base hp 400 from `unit_form_stats.csv` (growth 20 in every block used) | match |
| 4 | Unit 2 form 2, damage per attack at lv30: 850 against no trait, 1275 against red | The same formula on base attack, then x1.5 for Strong Against (wiki Special Abilities page, same capture), truncated | match |
| 5 | Unit 825 is summon-only, summoned by unit 824 forms 0 to 2 | BCData `14.7.0en/DataLocal/unit825.csv` at ce139aac (the file of unit_id 824): index 110 is 825 on all three lines | match |

Limits of this check: record 3 counts plus levels like base levels, which the wiki pages read did not cover (bc-calc's sources do); record 4 does not test fruit treasures or critical hits; the ranking itself (a heuristic) has no ground truth to check against.
