<!-- skeleton -->
# Launch checklist

What Andrew does by hand when the repo is ready to go public (CLAUDE.md section 6). Draft only: nothing here is posted by an AI session.

## Repo settings

The repo description (160 characters or fewer), the topics (up to 20, starting with battle-cats, the-battle-cats, nyanko-daisensou, ponos), the social preview image upload, and the labels the issue forms use (wrong-value).

## Before announcing

Who to coordinate with first: the maintainers of the upstream projects this tool depends on.

Items added during Stage 2 (each is a human task; nothing is posted by an AI session):

1. Rebuild `site/data/` from a published bc-dataset release, not the fixture subset: `python tools/build_site_data.py --dataset <release zip>` for each region, then check that `site/data/PROVENANCE.json` names a tag and has `"partial": false` (docs/MAINTAINING.md, caveat fixture-partial).
2. Replace the bc-calc dependency's local tag with the public one: `bc-calc @ git+https://github.com/ASM-21/bc-calc@v0.1.0` must resolve, which needs bc-calc to be public first (docs/DECISIONS.md D-12).
3. Open a friendly issue on Ishidad/Battle-Cats-CompaNyan (https://github.com/Ishidad/Battle-Cats-CompaNyan), whose Party Planner also recommends a party for a stage, so the two tools can link to each other (Andrew's decision 2 of 2026-11-02). Draft, to be posted by Andrew only:

   > Title: Hello from bc-counters, a lineup helper that shows its reasons
   >
   > Hi! I maintain bc-counters (https://github.com/ASM-21/bc-counters), an open, offline tool that suggests Battle Cats lineups for a stage and shows every reason with its source. Your Party Planner does a similar job with a richer model, so I would like to link to CompaNyan from our README, and I would be glad if you linked back. bc-counters is Apache-2.0; nothing of CompaNyan was copied. Happy to hear any feedback.

## Where to announce

The places to post, such as r/battlecats, the Miraheze wiki community pages and Battle Cats Discord servers.

## Draft announcement

One draft of 120 words or fewer, in a plain and non-salesy tone.
