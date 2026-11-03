# Glossary

Words used in this repo, in plain terms. For what they mean in the game, follow the links to The Battle Cats Wiki on Miraheze instead of relying on these short lines.

| Word | Meaning here | Read more |
|---|---|---|
| Stage | One battle, named by bc-dataset's stage ID such as RS-000-00 (family, map, stage). | [Wiki main page](https://battlecats.miraheze.org/) |
| Stage family | The group a stage file belongs to (RS, EX, L and so on); labeled with battlecatsinfo's names. | bc-dataset ID_SCHEME.md |
| Unit, form | A cat (unit_id, 0 is the Cat) and one of its forms (0 normal, 1 evolved, 2 true, 3 ultra). | bc-dataset ID_SCHEME.md |
| Lineup | The cats you take into battle: 10 slots in 2 rows of 5 (single-source). | |
| Trait | An enemy type such as red, floating or traitless; cats can deal more or take less damage against targeted traits. | [Special Abilities](https://battlecats.miraheze.org/w/index.php?title=Special_Abilities&oldid=512855) |
| Magnification | The percent a stage multiplies an enemy's hit points and attack by. | |
| Crown | A difficulty level of a map (bc-dataset calls it a star level). Stages with more than one are not ranked. | |
| Restriction | A stage's lineup rule: rarities, a cost range, a deploy limit, first row only, or a list of allowed or banned units. | |
| Summon-only unit | A unit another cat summons in battle; it is never put in a lineup. | docs/DECISIONS.md D-40 |
| Level tier | One of the levels profiles are computed at: 1, 10, 20, 30, 40, 50. | [Level-up](https://battlecats.miraheze.org/w/index.php?title=Level-up&oldid=437316) |
| Treasures | Bonuses from cleared chapters; assumed at maximum for attack and health. | [Treasure](https://battlecats.miraheze.org/w/index.php?title=Treasure&oldid=502488) |
| Threat share | How much of a stage's danger one enemy is, in this model: hit points times count. Not a game number. | docs/HOW_IT_WORKS.md |
| Not scored | A form bc-calc gives no number for, because it has an ability bc-calc does not model. | docs/LIMITATIONS.md |
| heuristic, modeled | A scoring rule chosen for this tool, not a fact from the game. | docs/ACCURACY.md |
| cross-checked\*, single-source | How many sources back a fact. | docs/ACCURACY.md |
