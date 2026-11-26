# Benchmarks

There is no ground truth for the best lineup without simulating the battle, so the tool is compared with what players recommend on the wiki (spec section 8).

## The harness

`benchmarks/known_stages.yml` (schema: schemas/benchmark.schema.json) lists stages, each with a permanent wiki revision link (with `oldid`) and the units that revision recommends, as bc-dataset unit IDs (a form only when the page names one). No wiki text is stored. `python tools/benchmark.py` ranks each stage as if every form were owned, takes the first `top_k` forms of lineup 1 and reports how many recommended units are among them, per stage (`--verbose`) and overall.

## Owned sets (modes)

The benchmark ranks each stage twice, with two assumed collections; the ranking logic is the same in both.
- **own-everything**: every deployable, named form (as `bc-counters stage --all`).
- **typical** (docs/DECISIONS.md D-63): every deployable, named form of rarity Normal, Special, Rare or Super Rare, and no Uber Rare or Legend Rare (as `bc-counters stage --typical`, and "Assume a typical collection" on the site). It stands for the players the wiki's strategy pages are written for: those pages mostly name cats that any player can unlock or roll without luck on rare draws. It is an assumption, not a fact about any player. The names of the rarity codes come from the wiki's unit page titles, one unit per code, and agree with battlecatsinfo's code order (cross-checked\*, docs/DECISIONS.md D-64).

## Result

<!-- caveat:benchmark-status -->First run on 2026-11-09, both modes on 2026-11-11 (docs/DECISIONS.md D-60, D-63), rerun on the live data on 2026-11-19 (D-69). The file lists <!-- claim:benchmark-stage-count -->20<!-- /claim --> en stages. Their `recommended` lists are the cats linked in each wiki page's Strategy section, read by a script and mapped to unit IDs through bc-dataset's names table; nobody chose them, and they have not been reviewed by a person. Five "Growing" stages exist as identical RS, RB and EX copies; the RS copy is used. The pages describe the current game; the data is en 15.6.1 (it was 14.7.0 until 2026-11-19).

| Mode | Recommended units in lineup 1 (top 10) | Recommended units scored in the mode | Median rank of those among scored units |
|---|---|---|---|
| own-everything | <!-- claim:benchmark-matched -->1<!-- /claim --> of <!-- claim:benchmark-recommended -->91<!-- /claim --> (<!-- claim:benchmark-share-pct -->1<!-- /claim -->%) | <!-- claim:benchmark-scored-recommended -->75<!-- /claim --> (<!-- claim:benchmark-not-scored -->16<!-- /claim --> not scored) | top <!-- claim:benchmark-median-percentile -->23<!-- /claim -->% |
| typical | <!-- claim:benchmark-typical-matched -->9<!-- /claim --> of 91 (<!-- claim:benchmark-typical-share-pct -->10<!-- /claim -->%) | <!-- claim:benchmark-typical-scored -->72<!-- /claim --> (<!-- claim:benchmark-typical-not-in -->19<!-- /claim --> not scored or Uber and Legend Rare) | top <!-- claim:benchmark-typical-median-percentile -->13<!-- /claim -->% |

What the typical number shows: with a collection like the one the pages assume, lineup 1 holds a little under one recommended cat in ten, against about <!-- claim:typical-chance-baseline -->2.4<!-- /claim --> of 91 expected if 10 of the <!-- claim:typical-pool-units -->295<!-- /claim --> scored typical units were picked at random; and recommended cats sit high in the tool's scores (median in the top tenth to sixth). So the scoring leans the same way as the pages, more than chance.

What changed with the live data (docs/DECISIONS.md D-69): on en 14.7.0 the typical mode held 9 of 91 and the own-everything mode 1. One stage, RND-005-02, now gets a warning instead of a ranking, because its map gained a link and has two crowns; it held the one recommended cat lost. On the 19 stages ranked with both data versions the result is unchanged (8 of 85 in the typical mode). Lineup 1 changed on 12 of 20 stages with every form owned and 8 of 20 in the typical mode, mostly through cats added since 14.7.0.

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
