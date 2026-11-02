# Browser captures, Battle Cats Wiki (Miraheze), 2026-10-23

How these were read: by the orchestrator, through Andrew's own Chrome (Claude in Chrome extension), on 2026-10-23 between about 13:38 and 13:52 UTC, with Andrew's approval for read-only use. No sign-in, no edits. Pages were read on the normal /wiki/ paths, which robots.txt allows; one exception is the single siteinfo request to /w/api.php below. Section text came through a page script that returns text in pieces; the extension cut some long pieces short ("[TRUNCATED]") and withheld two pieces of the Level-up section as possible cookie or query-string data. Nothing here was read through a summarizing tool; quoted numbers are exact as shown on the rendered page.

Licence of the wiki text: Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0), from the wiki's own siteinfo (below). Quote only short pieces in any repo, with attribution and the revision link.

Permanent revision links (S3 citations):
- Event Schedule: https://battlecats.miraheze.org/w/index.php?title=Event_Schedule&oldid=512854
- Level-up: https://battlecats.miraheze.org/w/index.php?title=Level-up&oldid=437316
- Treasure: https://battlecats.miraheze.org/w/index.php?title=Treasure&oldid=502488
- Special Abilities: https://battlecats.miraheze.org/w/index.php?title=Special_Abilities&oldid=512855

## 1. Site facts

From https://battlecats.miraheze.org/w/api.php?action=query&meta=siteinfo&siprop=general|rightsinfo&format=json (one request):
- sitename "The Battle Cats Wiki", generator "MediaWiki 1.46.2", wikiid "battlecatswiki", server https://battlecats.miraheze.org
- timezone "UTC", timeoffset 0
- rightsinfo text: "Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)"

robots.txt, https://battlecats.miraheze.org/robots.txt, the rules for all user agents:

```
User-agent: *
Allow: /w/api.php?action=mobileview&
Allow: /w/load.php?
Disallow: /w/
Disallow: /geoip
Disallow: /rest_v1/
Disallow: /*?action=
Disallow: /*?*&action=
Disallow: /*?veaction=
Disallow: /*?*&veaction=
Disallow: /*?mobileaction=
Disallow: /*?*&mobileaction=
Disallow: /*?diff=
Disallow: /*?*&diff=
Disallow: /*?curid=
Disallow: /*?*&curid=
Disallow: /*?oldid=
Disallow: /*?*&oldid=
Disallow: /wiki/Special:
Disallow: /Special:
Disallow: /metawiki/wiki/Special:
```

Also: a list of named crawlers fully disallowed (SemrushBot, AhrefsBot, Bytespider, PetalBot, DotBot, MegaIndex, serpstatbot, Barkrowler, SeekportBot); bingbot gets the same rules plus "Crawl-delay: 20"; "Sitemap: https://battlecats.miraheze.org/sitemap.xml". So a bot may read /wiki/<Title> pages, but not the API (/w/), raw wikitext (?action=raw), history (?action=history) or old revisions (?oldid=).

## 2. What GitHub's servers get

The recon runner in the private repo ASM-21/bc-suite-wip (workflow run 39859381455, 2026-10-22 21:42 UTC, from GitHub Actions) asked https://battlecats.miraheze.org/robots.txt and https://meta.miraheze.org/robots.txt and got HTTP 403 with a 271,519-byte HTML page titled "Checking your connection... | Miraheze", whose visible text is "Enable JavaScript and cookies to continue" (a bot challenge). The runner then skipped every other Miraheze request, as designed. Captured body: branch main of ASM-21/bc-suite-wip, captures/robots_battlecats.miraheze.org.txt (commit e548e1a). The same requests from Andrew's browser on 2026-10-23 returned the normal pages.

## 3. Event Schedule (revision 512854)

- Last edited 22 October 2026, 01:47 (UTC). Page text says: "Event data last updated on October 19, 2026."
- Opening caveat on the page (short quote): "if you are in a location that observes daylight saving time, the listed times may be inaccurate compared to in-game event appearances on the days that it starts and ends."
- Tabs (in order): Current Events, Weekday Events, Item Events, Cyclone Events, Crazed/Maniac Stages, Advent Stages, Awakening Events, Monthly Events, Other Events, Gacha, Special Events, Recurring Events.
- Rendered text is 6,682 characters. 3 tables at the top level ("- Gacha -", "- Special Events -", "- Current -").
- 269 countdown labels such as "Ends in 6 days", "Ends in 01:19", "Starts in 01:19". They are plain text: the elements carry only style attributes, no timestamps or data attributes. The countdowns are computed when the page is parsed.
- Parser transclusion report (from the page's HTML comment): Template:EventClock (19 calls), Template:CurrentEvents (1), Template:Cachebuster_list (20), Template:BC_Navigation, Template:PageImage, Template:Nocomment-perf, Template:Nocomment. So the dates live in Template:CurrentEvents and the templates it calls; reading their source needs ?action=raw, ?action=edit or the API, which robots.txt disallows for bots.

## 4. Level-up (revision 437316), for bc-calc

Last edited 11 June 2026, 02:54. Sections: Explanation, Level Caps (per rarity), Base Upgrades, Calculating Stats, Treasure Bonuses, Higher-Level Cats and Level Reduction Points, Effect on Base Upgrades, Trivia.

Calculating Stats and Treasure Bonuses, as shown (formulas re-typed from the rendered math):
- Simple form: stats at level n = round(Initial Stat x (n + 4) / 5), "accurate in most cases".
- With treasures: stats at level n = floor( round(Initial Stat x (n + 4) / 5) x TB ), with "TB = Treasure Bonus Multiplier = 1.5, 2.0 or 2.5 at 100%, 200% or 300% respectively".
- Higher levels use per-10-level scaling; the page's form: floor( round( Initial x ( (20 + 4)/100 / 20 ... ) ) x TB ) and the "reduction point" method with m (1st reduction point) and p (2nd).
- Two pieces of this section (the reduction-point type table) were withheld by the browser extension and are not captured.

Worked examples on the page (all with TB = 2.5, maximum Legendary Cat Shield):

| Cat | Initial | Level | Page's working | Result |
|---|---|---|---|---|
| Metal Cat HP | 1 | 7 | 1 x (11/5) = 2.2, round 2, x2.5 = 5.0 | 5 HP |
| Metal Cat HP | 1 | 12 | 3.2, round 3, x2.5 = 7.5 | 7 HP |
| Metal Cat HP | 1 | 13 | 3.4, round 3, x2.5 = 7.5 | 7 HP |
| Metal Cat HP | 1 | 18 | 4.4, round 4, x2.5 = 10.0 | 10 HP |
| Metal Cat HP | 1 | 20 | 4.8, round 5, x2.5 = 12.5 | 12 HP |
| Vaulter Cat HP | 450 | 20 | floor(round(450 x 24/5) x 2.5) | 5,400 HP |
| Vaulter Cat HP | 450 | 25 | floor(round(450 x 29/5) x 2.5) | 6,525 HP |
| Vaulter Cat HP | 450 | 40 | floor(round(450 x 44/5) x 2.5) | 9,900 HP |
| Ramen Cat HP (m = 70, p = 90) | 1050 | 25 | floor(round(1050 x 29/5) x 2.5) | 15,225 HP |
| Ramen Cat HP | 1050 | 75 | floor(round(1050 x (74/5 + 5/10)) x 2.5) | 40,162 HP |
| Ramen Cat HP | 1050 | 95 | floor(round(1050 x (74/5 + 20/10 + 5/20)) x 2.5) | 44,757 HP |
| Gacha Cat HP / AP | 1500 / 1 | 20 | floor(round(Initial x 24/5) x 2.5) | 18,000 HP, 12 AP |
| Gacha Cat HP / AP | 1500 / 1 | 21 | + 60% per level after 20 | 20,250 HP, 12 AP |
| Gacha Cat HP / AP | 1500 / 1 | 50 | scaling 20, 60, 120, 180 per 10 levels | 153,000 HP, 102 AP |

Also on the page: "For most cats, at level 10 they will have 7x their initial stats, 12x at level 20, 17x at 30, 22x at 40, 27x at 50 and 32x at 60", and differences of "at most 2" when an initial stat is not a multiple of 5. Bahamut Cat example: level 1, 1,500 HP and 5,000 damage; level 4, 2,400 HP and 8,000 damage (simple form, no treasures).

## 5. Treasure (revision 502488), for bc-calc

Last edited 26 September 2026, 14:49. Each section below was cut short by the extension after about 1,000 characters.
- Treasure Mechanics: a set's activation % = (sum of treasure tier values) / (3 x number of treasures in the set); 100% power does not mean +100%.
- Legendary Cat Shield / Sword: each set at 100% gives up to +50% initial HP / attack; three chapters add up to +150%, so the initial stat x 2.5.
- Anti-unstarred Alien treasures (Aqua Crystal, Plasma Crystal): unstarred Aliens have a default 700% stat magnification on base HP and attack; each fully activated set lowers it by 100%. Example on the page: base 1,000 at 0% treasures gives 7,000.
- Anti-Starred Alien treasures (Stellar Garnet, Phoebe Beryl, Lunar Citrine, Ganymede Topaz, Callisto Amethyst): Starred Aliens have a default 1,600% magnification; each fully activated set lowers it by 100% (additively). Example: base 1,000 gives 16,000 at 0%.
- Fruit treasures at 100% on all fruit: Strong Against 1.5x to 1.8x damage dealt and 0.5x to 0.4x damage taken; Massive Damage 3x to 4x; Insane Damage 5x to 6x; Resistant 1/4 to 1/5 damage taken; Insanely Tough 1/6 to 1/7; Freeze, Slow, Weaken, Curse and Dodge durations +20%; Knockback distance +30%.

## 6. Special Abilities (revision 512855), for bc-calc

Last edited 22 October 2026, 01:47. Sections read in full: Strong Against, Resistant, Insanely Tough, Massive Damage, Insane Damage, Critical, Metal, Witch Killer, EVA Angel Killer.
- Strong Against: 1.5x damage dealt and 0.5x damage taken against the trait; fruit treasures 1.8x and 0.4x; affected by "Strong" Cat Combos.
- Resistant: 1/4 damage taken; fruit 1/5; affected by "Resistant" combos.
- Insanely Tough: 1/6 damage taken; fruit 1/7; "no Combos or Talent Orbs affect it".
- Massive Damage: 3x; fruit 4x; affected by "Massive Damage" combos.
- Insane Damage: 5x; fruit 6x; "no Combos or Talent Orbs affect it".
- Critical: "Critical Hits inflict 2x damage on all targets and ignore the "Metal" ability that reduces all damage taken to 1"; affected by "Critical Chance" combos.
- Metal: "take only 1 damage per hit. Toxic attacks, Critical Hits and The Cat God's Wrath of God miracle ignore this ability."
- Witch Killer (added in version 5.5, Madoka Magica collab units): "deals x5 damage to and takes 1/10 damage from Witches"; with the "My Very Best Friend" combo, x25 damage and 1/50 damage taken.
- EVA Angel Killer (added in version 6.10, Evangelion collab units): "deals x5 damage to and takes 1/5 damage from EVA Angels"; with the "You Will Find Happiness" combo, x25 and 1/25.

## 7. Not found

- https://battlecats.miraheze.org/wiki/Magnification does not exist (no page). No wiki statement on the rounding order of enemy stage magnification was found in these reads.
