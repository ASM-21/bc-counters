# Wiki checks, 2026-11-30

Read by the suite orchestrator in Andrew's Chrome, read only, plain /wiki/ pages on https://battlecats.miraheze.org (no history, oldid, Special:, ?action= or /w/ fetches). Revision numbers are the wgRevisionId each page served at read time; a permanent link is `https://battlecats.miraheze.org/w/index.php?title=PAGE&oldid=REV` (built, not fetched). No wiki text is copied beyond the short facts below.

## bc-changes HUMAN_VERIFICATION step 8 (D73, D74)

| Unit | Page (revision) | What the page states | Bears on |
|---|---|---|---|
| 222 HUGE HERMIT | HUGE_HERMIT_(Uber_Rare_Cat) (518339) | True Form added in BCJP 13.1 and BCEN 13.7 | EN 13.7.0 report lists the True Form as new in 13.7.0: agrees |
| 223 JUPITER KING | JUPITER_KING_(Uber_Rare_Cat) (518340) | True Form added in BCJP 13.1 and BCEN 13.7 | same: agrees |
| 224 DONALD MORDEN | DONALD_MORDEN_(Uber_Rare_Cat) (518341) | True Form added in BCJP 13.1 and BCEN 13.7 | same: agrees |
| 225 HI-DO | HI-DO_(Uber_Rare_Cat) (518342) | True Form added in BCJP 13.1 and BCEN 13.7 | same: agrees |
| 810 Agent Staal | Agent_Staal_(Uber_Rare_Cat) (518913); Cat_Release_Order (514398) row 810 | Added to BCTW and BCKR in 14.4, BCEN in 14.6, BCJP in 15.0 | JP 15.0.0 report lists 810 as a new unit: agrees |

The four Metal Slug pages state the rule outright ("True Form added in Version ..."), so each counts as a source under D48/D54/D56.

## bc-counters HUMAN_VERIFICATION step 11 (summon units, D-66)

Cat_Release_Order (514398), rows read by unit number:

| Unit | Row says | Owner page linked |
|---|---|---|
| 838 | Summon 18, Spirit of Squire Luno | Squire_Luno_(Uber_Rare_Cat) |
| 839 | Summon 19, Spirit of Lunos the Luminous | Squire_Luno_(Uber_Rare_Cat) |
| 855 | Summon 20, Spirit of Master of Selection Darvin | Master_of_Selection_Darvin_(Special_Cat) |
| 860 | Summon 21, Spirit of Lone Moon Lunos | Lone_Moon_Lunos_(Uber_Rare_Cat) |
| 875 | Summon 22, Spirit of Divine Pegasa ν | Pegasa_(Uber_Rare_Cat) |
| 876 | Summon 23, Spirit of Immortal Mitsuhide | Akechi_Mitsuhide_(Uber_Rare_Cat) |

All six are summons on the wiki, matching battlecatsinfo's marking. config/summon_units.yml needs no fix.

## bc-counters HUMAN_VERIFICATION step 12 and AUDIT row (crown counts)

| Stage | Page (revision, last edit) | Max crowns on page | Data (15.6.1) | Result |
|---|---|---|---|---|
| RS-343-00 Groom in the Sewers | Groom_in_the_Sewers (438973, 13 Jun 2026) | 1 | 2 (100, 150%) | **disagrees** |
| RS-380-00 Dark Country Roads | Dark_Country_Roads (448770, 29 Jun 2026) | 2 | 2 (100, 150%) | agrees |
| RC-087-00 Consumed by Shadow (Veteran) | Consumed_by_Shadow_(Veteran) (502718, 28 Sep 2026) | 2 | 2 | agrees |
| RND-005-02 Ominous Fin Alert | Ominous_Fin_Alert (511173) | 2 | 2 (100, 120%) | agrees |

Groom in the Sewers is the one open point. The page was last edited in June 2026 and may predate the change; only an in-game look in EN settles it. Either way the tool's handling is the cautious one: a multi-crown map is left unranked, so if the page is right the cost is one stage that could have been ranked and was not.

## bc-counters AUDIT row (no-name stages RC-179 to RC-182, RC-203)

These stages have no en name in the en 15.6.1 zip; their jp names (jp 15.7.2 zip) match pages on the wiki's Collaboration_Events list:

| Stage | jp name in data | Wiki page (revision) | Wiki says |
|---|---|---|---|
| RC-179-00 | 牝馬三冠レースの最終戦 | The_Final_Race_Of_The_Triple_Crown_of_Mares (267959), in JRA_Collaboration_Event (509220) | Japanese exclusive |
| RC-180 to RC-182 | クラシック三冠の締めくくり, 古馬最高の栄誉, ファン投票で出走馬を決める | JRA_Collaboration_Event (509220) lists The_Highest_Honor_For_an_Old_Horse and Decide_On_a_Racehorse_by_Fan_Voting | Japanese exclusive |
| RC-203-00 | 自由を守るヒーロー見参！ | Come_and_See_A_Hero's_Visit_to_Defend_Freedom! (372991), in Shin_Japan_Heroes_Universe_Collaboration_Event (373179) | Japanese exclusive |

So these are jp collaboration stages whose files ship in the en data but are not played in EN. The tool already leaves them unranked (no named unit allowed); the wiki gives the reason.

## Not done here

- bc-changes step 7 (unit 545 form 2, attack at level 1 from 210 to 580 in jp 14.2.0): the wiki's stat table shows current values at its own levels, and its history is off limits under the browsing rules, so this stays an in-game check for Andrew.
