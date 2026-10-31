# GitHub repository searches for the suite, 2026-10-22

How these were made: by the recon runner in the private repo ASM-21/bc-suite-wip, run 39859381455 on GitHub Actions (2026-10-22 21:42 UTC), through the GitHub REST search API, one request per query, 3 seconds apart. Raw responses: branch main of that repo, captures/gh-name-*.json and captures/gh-overlap-*.json (commit e548e1a). Summarized by the orchestrator on 2026-10-23. Search results are a snapshot; GitHub search is not exhaustive (the API returns at most the first page per query here).

## Name collisions (query = the exact name)

No repository related to Battle Cats uses any of the suite's names or alternates. Repo names are per owner, so the planned ASM-21/<name> repos do not clash with these; the counts matter only for findability.

| Name | Results | Repos with exactly this name | Battle Cats related |
|---|---|---|---|
| bc-events | 75 | 2 (ayoubch16/BC-Events, IntuitiveWebSolutions/bc-events) | none |
| bc-calendar | 45 | 3 (djfduffy/bc-calendar, TTomasik/BC-calendar, pppzlt/bc-calendar) | none |
| bc-schedule | 66 | 1 (bel-caylor/bc-schedule) | none |
| bc-dataset | 156 | 0 | none |
| bc-tables | 19 | 2 (wdrdres3qew5ts21/bc-tables, rjrow/bc-tables) | none |
| bc-opendata | 6 | 0 | none |
| bc-calc | 514 | 5 (Shaktam/bc-calc, vishwajit2/bc-calc, rupakbajgain/BC-Calc, and 2 more) | none |
| bc-math | 117 | 1 (lubos1236/BC-math) | none |
| bc-mechanics | 11 | 0 | none |
| bc-changes | 2 | 0 | none |
| bc-diff | 62 | 0 | none |
| bc-patchnotes | 0 | 0 | none |
| bc-checklist | 10 | 0 | none |
| bc-tracker | 311 | 8 | none |
| bc-collection | 57 | 0 | none |
| bc-counters | 0 | 0 | none |
| bc-lineups | 0 | 0 | none |
| bc-stagehelp | 0 | 0 | none |

## Battle Cats projects found by the overlap queries (104 distinct repos; the relevant ones)

Queries: battle cats calculator, calendar, checklist, damage, data, dataset, diff, event, ics, lineup, tracker; battlecats; nyanko daisensou; topics battle-cats, battlecats, the-battle-cats. Stars and last push as reported by the API on 2026-10-22. Licence fields were empty in these search results (not checked further).

| Repo | Stars | Last push | Description (as given) | Relevant to |
|---|---|---|---|---|
| fieryhenry/BCSFE-Python | 272 | 2026-08-19 | Mirror of the Codeberg save editor | none (save editor; outside the suite's lane) |
| battlecatsinfo/battlecatsinfo.github.io | 56 | 2026-10-16 | The Battle Cats Information Website | bc-dataset, bc-calc (already a known source) |
| omochikaeri15/battle-cats-complete | 15 | 2026-10-21 | "An all-in-one desktop toolkit for The Battle Cats. Load raw game data, load modd..." | bc-dataset, bc-calc, bc-counters: new lead, check overlap |
| fieryhenry/BCData | 14 | 2026-06-18 | A collection of game data for The Battle Cats | bc-dataset, bc-changes (known source) |
| fieryhenry/tbcml | 13 | 2025-08-18 | Points to Codeberg | known |
| omochikaeri15/nyanko | 1 | 2026-10-04 | "Pure stateless library for handling game quirks, animations, and data from The Battle Cats" | the nyanko library Andrew set aside as a source |
| TMZ-429/bcc | 3 | 2024-01-14 | "Battle Cats Compendium -- a program to view data regarding stages schematics and..." | bc-dataset stages, bc-counters: lead |
| theusaf/battlecats-enemy-data | 1 | 2026-06-05 | "Database of The Battle Cats Enemies (scraped from various websites)" | bc-dataset: scraped, not a source |
| theusaf/battlecats-seed-tracker-util | 4 | 2025-09-12 | user script for optimal pulls | none |
| IliyanGavrilov/NekoOptimizer | 1 | 2026-10-20 | gacha planner | none |
| xirba13/battle-cats-gacha-explorer | 1 | 2026-10-05 | gacha pull paths | none |
| EduHoff/battle-cats-normal-rolls | 1 | 2026-08-04 | seed tracking server | none |
| Bouncer011/BCU-Web | 1 | 2024-10-02 | browser version of Battle Cats Ultimate | bc-calc: BCU-derived |
| fengfeng114514-114514/the-battle-cats-dps_calculator | 0 | 2026-09-09 | (no description) | bc-calc: overlap lead |
| dukart913/BattleCatsStatCalculator | 0 | 2021-09-01 | A battle cats stat calculator | bc-calc: old |
| Andrerg01/The-Battle-Cats-Leveling-Calculator | 0 | 2024-01-16 | maximize User Rank for given XP | none |
| cintagram/BattleCatsIdBot | 2 | 2024-04-16 | cat id search Discord bot | none |
| piggecutlet/battlecats-assets, piggecutlet/battlecats-cryptor | 1, 3 | 2026 | (no description) | none (assets and crypto; outside the suite's lane) |

Save editors, mailbox hacks and cheat repos also appeared (for example jamestiotio/CITM, thomas950321/BattleCats-Web-Editor, xirba13/The-Battle-Cats-Unite-Editor); they are outside the suite's lane and not sources.
