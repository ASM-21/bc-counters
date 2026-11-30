# Human verification

Checks only a person can do, most important first (CLAUDE.md A8). Each takes a player who has never seen this repo under five minutes. You need the game on a phone, or a browser for the wiki steps. Never share transfer codes or account details; none of these steps needs them.

## How to record a result

- A golden case is one YAML file in `tests/golden/`, named `G0001.yml`, `G0002.yml` and so on (the next free number), checked against `schemas/golden_case.schema.json`. Copy this and fill it in:

```yaml
schema_version: "0.5.0"
id: G0001
fact: lineup_slots        # lineup_slots, lineup_rows or stage_enemy_ids
kind: in-game             # in-game, or wiki for a wiki revision
region: en
game_version: "15.6.0"    # the version shown on the game's title screen
key: {}                   # {} for lineup facts; {stage_id: RS-000-00} for a stage
expected: 10              # what you saw: a number, or a list of enemy_ids
evidence: "Screenshot in issue #12 of the lineup screen"
observed_by: your-github-name
observed_on: "2026-11-03"
```

- Run `make test` (or `python tools/golden.py --verbose`). A case that disagrees with the tool fails the build, which is the point: open an issue or a pull request with the file.
- For things golden cases cannot hold yet, open an issue with the "Report a wrong value" form and the same details.

## Steps

1. **Lineup size (decides every lineup).** In the game, open the lineup (Equip) screen. Count the slots in one row and the number of rows (switch rows with the arrow if there is one). Record two golden cases: `fact: lineup_slots`, `expected:` the total; and `fact: lineup_rows`, `expected:` the rows. The tool uses 10 and 2 (single-source).
2. **One form per unit.** On the same screen, try to put two forms of one cat (for example the Cat and its evolved form) into the lineup at once. Record in an issue whether the game allows it. The tool assumes it does not (single-source).
3. **Benchmark: wiki-recommended units (the only quality check of the ranking).** Pick a stage you know. Find its page on [The Battle Cats Wiki](https://battlecats.miraheze.org/), open "View history", and copy the link of the newest revision (it contains `oldid=`). Note the cats the page recommends. Find each cat's unit ID by running `bc-counters stage <stage_id> --all --data site/data --json` and searching for the name, or from bc-dataset's names table. Add an entry to `benchmarks/known_stages.yml` (the format is in the comment at the top of the file); store only the link and the IDs, never wiki text. Then run `python tools/benchmark.py --verbose`. The goal is 20 stages across several families.
   Done for 20 stages on 2026-11-09 (wiki revisions read by the suite orchestrator; `recommended` = Strategy-section links read by a script). Result and what it means: docs/BENCHMARKS.md. Held-out set done on 2026-11-30 (docs/DECISIONS.md D-79): <!-- claim:benchmark-heldout-stage-count -->20<!-- /claim --> entries in `benchmarks/held_out_stages.yml` and <!-- claim:benchmark-heldout-skipped-count -->41<!-- /claim --> skips recorded, from the suite orchestrator's reading of the first <!-- claim:benchmark-heldout-read-count -->61<!-- /claim --> candidates (benchmarks/captures/). Still needed: a person's review of the entries of both sets, and the title and revision of the RA-067-06 page the reading found but did not record. For a later held-out set, the rule was: Take them only from `benchmarks/held_out_candidates.yml`, in its order: for each candidate, find its wiki stage page by name and check that the page's enemy base hit points and stage width equal `enemy_base_hp` and `stage_width`, and that its Strategy section links at least one cat page. If so, add an entry with the cats that section links (only those); if not, add a `skipped` record to the candidates file with the reason (`no_page`, `no_match`, `no_strategy_section` or `no_cat_link`), the revision link if there is a page, and the date. Stop at 20 entries (docs/DECISIONS.md D-75, D-78). The tool scores that file on its own and stops if the order is broken.
4. **Enemies of five stages.** For each of RS-000-00 (Rich Cat (Easy)), RN-000-00 (Earthshaker), L-000-00 (Underground B1F), RR-000-00 (Crimson Trial) and RNA-046-05 (Neverending Footsteps): open the stage in the game (or its wiki page, then use `kind: wiki` and the revision link) and list the enemies. Compare with the `enemy_id`s in `site/data/en/stages/<FAMILY>.json` for that stage (names are in `site/data/en/enemies.json`). Record a golden case with `fact: stage_enemy_ids`, `key: {stage_id: ...}` and `expected:` the list of enemy_ids you saw.
   Done on 2026-11-09 from wiki revisions (golden cases G0001 to G0005, all pass). The wiki leaves out non-boss lines that first spawn after 15 minutes (Ms. Sign); the tool now does the same (docs/DECISIONS.md D-59). An in-game check would make them verified-in-game.
5. **A stage restriction.** Open RS-130-00 (Tiny Meows (Deadly)) in the game and read its restriction line. The tool says only rarity codes 1 and 2 may be deployed (rarity mask 6, single-source map link). Report in an issue whether the game agrees and what the rarities are called.
   Wiki check 2026-11-09: Tiny_Meows_(Deadly) (oldid 511450) shows "Rarity: Only Special and Rare", so mask 6 allows rarity codes 1 (Special) and 2 (Rare), as the tool reads it. The in-game check stays open.
6. **Summon-only unit 825.** On the wiki, look up the cat with unit ID 824 (Sorceress Sidmi in en) and check whether it summons another unit in battle. The tool treats unit 825 as that summon on Battle Cats Ultimate's rule alone; battlecatsinfo is silent. Report the result in an issue.
   Done on 2026-11-09: the Cat Release Order (oldid 514398) lists 825 as "Summon 17", obtained as the Spirit of Sorceress Sidmi (824). The summon rule holds.
7. **Forms with no name.** Units 54, 89 and 90 have no English name in the en data. Check on the wiki whether they exist in the English version of the game. The own-everything mode leaves such forms out (OQ-18); report what you find in an issue.
   Done on 2026-11-09: the pages of units 54, 89 and 90 (oldid 516107, 516212, 516213) carry the wiki's "exclusive to the Japanese version" banner, so leaving them out of en is right (OQ-18).
8. **Cost in battle.** In any normal stage, read the deploy cost of the Cat on the battle screen and compare with its stored cost, 50 (bc-dataset `cost_eoc1_raw`). Report both numbers in an issue (OQ-15).
9. **Crowns.** Open a stage of map RN-000 (Earthshaker) in the game and count its crown levels. The tool says 4 (single-source link). Report in an issue.
10. **Wiki lineup page.** Find a wiki page that describes the battle lineup and note its revision link and what it says about rows and slots. Record it as two golden cases with `kind: wiki`, as in step 1.
   Done on 2026-11-09: Underground_Labyrinth (oldid 510178) says 10 units are equipped; Cat_Combo (oldid 516958) calls the first 5 entries the top row. Golden cases G0006 (10 slots) and G0007 (2 rows, combining the two pages). Step 1 in the game stays the authority.
11. **Summon-only units added since 14.7.0.** On the wiki's Cat Release Order page, find unit numbers 838, 839, 855, 860 and 875 (and 876, so far only in jp). The tool treats each as a unit another cat summons, on battlecatsinfo's marking and a stored cost of 0 (docs/DECISIONS.md D-66). Note for each whether the page calls it a summon and which cat it belongs to, with the revision link, in an issue. One that is not a summon would need a fix to config/summon_units.yml.
   Done on 2026-11-30 (docs/inputs/WIKI_CHECKS_2026-11-30.md, docs/DECISIONS.md D-80): the Cat Release Order (oldid 514398) lists 838, 839, 855, 860, 875 and 876 as Summons 18 to 23, each the Spirit of another cat (838 and 839 under Squire Luno's page, 855 Master of Selection Darvin, 860 Lone Moon Lunos, 875 Pegasa, 876 Akechi Mitsuhide). All six are summons, as battlecatsinfo marks them; config/summon_units.yml needs no fix. The owner pages could later fill `summoned_by`, which stays empty (UNKNOWN) for now.
12. **Crowns on three changed maps.** In the game or on the wiki, open Groom in the Sewers (RS-343-00), Dark Country Roads (RS-380-00) and Consumed by Shadow (Veteran) (RC-087-00) and count the crown levels. The data says 2 (100 and 150 percent) where the 14.7.0 files said 1, so the tool no longer ranks them. Report in an issue.
   Wiki check on 2026-11-30 (docs/inputs/WIKI_CHECKS_2026-11-30.md, D-80): Dark_Country_Roads (oldid 448770) and Consumed_by_Shadow_(Veteran) (oldid 502718) show 2 crowns, as the data does, and so does Ominous_Fin_Alert (RND-005-02, oldid 511173). Groom_in_the_Sewers (RS-343-00, oldid 438973, last edited 13 June 2026) shows 1 where the data says 2: still open, and only a look at the stage in the en game settles it (OQ-20). Either way the tool leaves the stage unranked, so if the page is right the cost is one stage that could have been ranked.
13. **Villain trait and delay ability.** Find a wiki page that lists enemies with the villain trait or the delay ability (the names are how Battle Cats Ultimate reads two newer enemy fields; the wiki may use other words; bc-dataset does not read them yet, OQ-19). Note the revision link and two or three enemies in an issue, so a later version can test how the tool treats them.
