# Benchmarks

There is no ground truth for the best lineup without simulating the battle, so the tool is compared with what players recommend on the wiki (spec section 8).

## The harness

`benchmarks/known_stages.yml` (schema: schemas/benchmark.schema.json) lists stages, each with a permanent wiki revision link (with `oldid`) and the units that revision recommends, as bc-dataset unit IDs (a form only when the page names one). No wiki text is stored. `python tools/benchmark.py` ranks each stage as if every form were owned, takes the first `top_k` forms of lineup 1 and reports how many recommended units are among them, per stage (`--verbose`) and overall.

## Result

<!-- caveat:benchmark-status -->Not run: the file lists <!-- claim:benchmark-stage-count -->0<!-- /claim --> stages. Filling at least 20 is a human task (docs/HUMAN_VERIFICATION.md, step 3). The overlap is a plain count, and the wiki's list is an opinion too; a low overlap means "look closer", not "wrong".

```console example
$ python tools/benchmark.py
benchmark: 0 stage(s) listed; nothing to compare (filling it is a human task, docs/HUMAN_VERIFICATION.md)
```
