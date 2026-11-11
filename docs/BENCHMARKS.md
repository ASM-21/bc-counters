# Benchmarks

There is no ground truth for the best lineup without simulating the battle, so the tool is compared with what players recommend on the wiki (spec section 8).

## The harness

`benchmarks/known_stages.yml` (schema: schemas/benchmark.schema.json) lists stages, each with a permanent wiki revision link (with `oldid`) and the units that revision recommends, as bc-dataset unit IDs (a form only when the page names one). No wiki text is stored. `python tools/benchmark.py` ranks each stage as if every form were owned, takes the first `top_k` forms of lineup 1 and reports how many recommended units are among them, per stage (`--verbose`) and overall.

## Result

<!-- caveat:benchmark-status -->First run on 2026-11-09 (docs/DECISIONS.md D-60). The file lists <!-- claim:benchmark-stage-count -->20<!-- /claim --> en stages. Their `recommended` lists are the cats linked in each wiki page's Strategy section, read by a script and mapped to unit IDs through bc-dataset's names table; nobody chose them, and they have not been reviewed by a person. Five "Growing" stages exist as identical RS, RB and EX copies; the RS copy is used. The pages describe the current game; the data is en 14.7.0.

- Top-10 overlap, every form owned: <!-- claim:benchmark-matched -->1<!-- /claim --> of <!-- claim:benchmark-recommended -->91<!-- /claim --> recommended units (<!-- claim:benchmark-share-pct -->1<!-- /claim -->%).
- Second view, the rank of each recommended unit among all units the tool scores on that stage: <!-- claim:benchmark-scored-recommended -->75<!-- /claim --> can be scored, and their median sits in the top <!-- claim:benchmark-median-percentile -->22<!-- /claim -->% of scored units; <!-- claim:benchmark-not-scored -->16<!-- /claim --> are not scored (an ability bc-calc does not model).

What it says: the wiki recommends cheap, common cats (Titan Cat, Bahamut Cat, Salon Cat) that a new player owns, while the own-everything ranking fills the lineup with the strongest units in the data. The two answer different questions, so the low overlap says more about the benchmark's design than about errors, but it also means the benchmark gives no support yet for the model's defaults. A fairer comparison needs an owned set like the players the pages are written for (D-60 proposes one). The overlap is a plain count, and the wiki's list is an opinion too.

```console example timeout=120
$ python tools/benchmark.py
benchmark: 20 stage(s): 1 of 91 recommended unit(s) in the top 10 (1%)
benchmark: scored recommended units: 75, median rank in the top 22% of scored units; 16 not scored
```
