# Wiki readings behind the held-out benchmark set

`2026-11-30-heldout-read.json` is the reading that `benchmarks/held_out_stages.yml` and the `skipped` records of `benchmarks/held_out_candidates.yml` are made from (docs/DECISIONS.md D-79). It is a byte-for-byte copy of `captures/2026-11-30-heldout-read.json` in the suite orchestrator's folder at commit 6f0603d (sha256 `f1c7d563bf592cd9b1ecf597c52074366046c23f742f79c68b4be457934256ff`).

- Who read it: the suite orchestrator, in Andrew's own Chrome, read only, plain `/wiki/` pages of https://battlecats.miraheze.org (no history, `oldid`, `Special:`, `?action=` or `/w/` fetches).
- When: 2026-11-30 (UTC).
- What: the candidates of `benchmarks/held_out_candidates.yml`, in their committed order, against its `selection_rule` (D-78), stopping at the 20th stage that passed: 61 candidates read, 20 passed, 41 skipped.
- Page revisions: `rev` (passed stages) and the fourth item of a skipped record are the revision number (`wgRevisionId`) each page served when it was read. The permanent links in the benchmark files are built from the title and that number (`https://battlecats.miraheze.org/w/index.php?title=TITLE&oldid=REV`); they were not fetched.
- What it holds: page titles, revision numbers and the titles of the cat pages linked in each Strategy section. No wiki text is copied (the wiki's text is CC BY-SA 4.0, docs/DECISIONS.md D-20).

Not in the reading, and so not checked from this repo: the base hit points and width each page showed (the reader applied the match and recorded only the outcome), and, for RA-067-06 (`no_match`), the page's title and revision.

`python tools/held_out_read.py` turns this file into the benchmark entries and skip records and checks that the committed files equal what it derives; `--help` says how.
