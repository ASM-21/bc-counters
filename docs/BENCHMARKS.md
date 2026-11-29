# Benchmarks

There is no ground truth for the best lineup without simulating the battle, so the tool is compared with what players recommend on the wiki (spec section 8).

## The harness

Two files in the same format (schema: schemas/benchmark.schema.json) list stages, each with a permanent wiki revision link (with `oldid`) and the units that revision recommends, as bc-dataset unit IDs (a form only when the page names one). No wiki text is stored.
- `benchmarks/known_stages.yml`, the **first set**: <!-- claim:benchmark-stage-count -->20<!-- /claim --> stages read on 2026-11-09. The typical collection was defined after the own-everything result on these stages (docs/DECISIONS.md D-60, D-63), so they cannot test that choice.
- `benchmarks/held_out_stages.yml`, the **held-out set**: stages that played no part in defining the typical collection (docs/DECISIONS.md D-75). Which stages may enter it was fixed before any page was read, in `benchmarks/held_out_candidates.yml` (docs/DECISIONS.md D-78): <!-- claim:benchmark-heldout-candidate-count -->80<!-- /claim --> candidates, the en stages the tool ranks that have a name and are not in the first set, in the stage index's file order, shuffled with Python's `random.Random(20261126)`. The set is the first 20 candidates, in that order, whose wiki stage page is found by the stage's name, shows the same enemy base hit points and stage width, and has a Strategy section that links at least one cat page; every candidate passed over is recorded there with its reason (no page, no match, no Strategy section, no cat link). The recommended cats are the Strategy section's cat links only, as in the first set. The file lists <!-- claim:benchmark-heldout-stage-count -->0<!-- /claim --> stages so far: its entries come from people reading the wiki pages, and the tool never adds or guesses one. A test checks the candidates against a fresh draw, and the tool stops if the held-out file breaks their order.

`python tools/benchmark.py` ranks each stage in every mode below, takes the first `top_k` forms of lineup 1 and reports how many recommended units are among them, per stage (`--verbose`) and overall, for each set on its own. It stops if a stage is in both files. Each mode also gets a chance level: the recommended units expected among 10 random distinct units of the mode's scored units, summed over the stages.

## Owned sets (modes)

The benchmark ranks each stage three times, with three assumed collections; the ranking logic is the same in all.
- **own-everything**: every deployable, named form (as `bc-counters stage --all`).
- **typical** (docs/DECISIONS.md D-63): every deployable, named form of rarity Normal, Special, Rare or Super Rare, and no Uber Rare or Legend Rare (as `bc-counters stage --typical`, and "Assume a typical collection" on the site). It stands for the players the wiki's strategy pages are written for: those pages mostly name cats that any player can unlock or roll without luck on rare draws. It is an assumption, not a fact about any player. The names of the rarity codes come from the wiki's unit page titles, one unit per code, and agree with battlecatsinfo's code order (cross-checked\*, docs/DECISIONS.md D-64).
- **typical-plus-uber**: the typical collection plus every Uber Rare form (rarity codes 0 to 4). It is reported because the delta audit found the typical result does not survive adding Uber Rare cats (docs/AUDIT.md, E-10); it is a benchmark variant only, not a mode of the CLI or the site.

## Result: first set

<!-- caveat:benchmark-status -->First run on 2026-11-09, both modes on 2026-11-11 (docs/DECISIONS.md D-60, D-63), rerun on the live data on 2026-11-19 (D-69) and after the fill-with-the-next-best change on 2026-11-26 (D-71, D-76). The file lists <!-- claim:benchmark-stage-count -->20<!-- /claim --> en stages. Their `recommended` lists are the cats linked in each wiki page's Strategy section, read by a script and mapped to unit IDs through bc-dataset's names table; nobody chose them, and they have not been reviewed by a person. Five "Growing" stages exist as identical RS, RB and EX copies; the RS copy is used. The pages describe the current game; the data is en 15.6.1 (it was 14.7.0 until 2026-11-19).

| Mode | Recommended units in lineup 1 (top 10) | Recommended units scored in the mode | Median rank of those among scored units |
|---|---|---|---|
| own-everything | <!-- claim:benchmark-matched -->1<!-- /claim --> of <!-- claim:benchmark-recommended -->91<!-- /claim --> (<!-- claim:benchmark-share-pct -->1<!-- /claim -->%) | <!-- claim:benchmark-scored-recommended -->75<!-- /claim --> (<!-- claim:benchmark-not-scored -->16<!-- /claim --> not scored) | top <!-- claim:benchmark-median-percentile -->23<!-- /claim -->% |
| typical | <!-- claim:benchmark-typical-matched -->9<!-- /claim --> of 91 (<!-- claim:benchmark-typical-share-pct -->10<!-- /claim -->%) | <!-- claim:benchmark-typical-scored -->72<!-- /claim --> (<!-- claim:benchmark-typical-not-in -->19<!-- /claim --> not scored or Uber and Legend Rare) | top <!-- claim:benchmark-typical-median-percentile -->13<!-- /claim -->% |
| typical-plus-uber | <!-- claim:benchmark-uber-matched -->1<!-- /claim --> of 91 (<!-- claim:benchmark-uber-share-pct -->1<!-- /claim -->%) | see the console output below | see below |

Chance levels: <!-- claim:benchmark-own-chance -->1.7<!-- /claim --> with every form owned, <!-- claim:typical-chance-baseline -->2.4<!-- /claim --> for the typical collection and <!-- claim:benchmark-uber-chance -->1.7<!-- /claim --> for the typical collection plus Uber Rare cats. <!-- claim:benchmark-ranked-stage-count -->19<!-- /claim --> of the stages are ranked; the other one gets a warning instead and holds no lineup.

What the typical number shows: with a collection like the one the pages assume, lineup 1 holds about one recommended cat in ten, against about <!-- claim:typical-chance-baseline -->2.4<!-- /claim --> of 91 expected if 10 of the <!-- claim:typical-pool-units -->295<!-- /claim --> scored typical units were picked at random; and recommended cats sit high in the tool's scores (median in the top tenth to sixth). So the scoring leans the same way as the pages, more than chance, on these stages. With Uber Rare cats added, lineup 1 holds about as many recommended cats as chance would: the strong Uber Rare cats crowd out the common cats the pages name. And the typical collection was chosen after looking at this set, so the held-out set below is the fairer test.

What changed with the live data (docs/DECISIONS.md D-69): on en 14.7.0 the typical mode held 9 of 91 and the own-everything mode 1. One stage, RND-005-02, now gets a warning instead of a ranking, because its map gained a link and has two crowns; it held the one recommended cat lost. On the 19 stages ranked with both data versions the result is unchanged (8 of 85 in the typical mode). Lineup 1 changed on 12 of 20 stages with every form owned and 8 of 20 in the typical mode, mostly through cats added since 14.7.0.

What changed with fill with the next best (docs/DECISIONS.md D-71, D-76): lineups that stopped short because every cat left was over the role limit now take the best cats left. On RA-036-03 that adds one recommended cat, so the typical mode holds 9 of 91 instead of 8; nothing else moved.

## Result: held-out set

<!-- caveat:benchmark-heldout -->The held-out set exists to test the typical collection on stages that played no part in choosing it (docs/DECISIONS.md D-75, D-78). The set is fixed and not read yet. Result: <!-- claim:benchmark-heldout-summary -->fixed in advance but not read yet: 80 candidate stages drawn with seed 20261126 before any page was read (benchmarks/held_out_candidates.yml); the set will be the first 20 of them, in that order, that pass the selection rule<!-- /claim -->. Until it has entries, the first set's numbers above are the only benchmark, with the caveats said there.

What it does not show: that the lineups are good. Most recommended cats are still not picked; the wiki lists are links read by a script, not a person's choice of the best team; one 10-cat lineup is compared with lists of 1 to 11 cats; 20 stages is a small sample; and the typical collection is an assumption. The own-everything mode answers a different question (what the strongest units are), so its low overlap is expected.

```console example timeout=180
$ python tools/benchmark.py
benchmark first set, own-everything: 20 stage(s), 19 ranked: 1 of 91 recommended unit(s) in the top 10 (1%); chance about 1.7 from 10 random of 451 scored units
benchmark first set, own-everything: recommended units in the owned set and scored: 75, median rank in the top 23% of scored units; 16 not scored or not in the set
benchmark first set, typical: 20 stage(s), 19 ranked: 9 of 91 recommended unit(s) in the top 10 (10%); chance about 2.4 from 10 random of 295 scored units
benchmark first set, typical: recommended units in the owned set and scored: 72, median rank in the top 13% of scored units; 19 not scored or not in the set
benchmark first set, typical-plus-uber: 20 stage(s), 19 ranked: 1 of 91 recommended unit(s) in the top 10 (1%); chance about 1.7 from 10 random of 440 scored units
benchmark first set, typical-plus-uber: recommended units in the owned set and scored: 75, median rank in the top 22% of scored units; 16 not scored or not in the set
benchmark held-out set: 0 stage(s) listed; nothing to compare yet (docs/BENCHMARKS.md)
```
