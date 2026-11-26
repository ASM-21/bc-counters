"""Fixed contract values: schema versions, labels, and the lineup size.

Every game fact here carries its source and verification status (CLAUDE.md A1
and A3). Tests compare the schema versions with the schemas' defaults.
"""

from __future__ import annotations

from dataclasses import dataclass

# Version of bc-counters' own schemas (tools/gen_schemas.py). 0.x while in beta.
SCHEMA_VERSION = "0.5.0"
# bc-checklist's owned.json: readers accept any 1.x.y (its DATA_MODEL.md).
OWNED_SUPPORTED_MAJOR = 1
# bc-dataset's table schema: this version reads 1.x.y.
DATASET_SUPPORTED_MAJOR = 1

DISCLAIMER = "Suggestions, not guarantees. This does not simulate the battle."
# The credit BCData's maintainer asked for, shown wherever the game data is shown or
# shipped (bc-dataset inputs, PROVENANCE.json notes; docs/DECISIONS.md D-67).
DATA_CREDIT = ("game data sourced from BCData (https://git.battlecatsmodding.org/fieryhenry/"
               "BCData) which is hosted by fieryhenry (https://codeberg.org/fieryhenry)")
RELEASE_LABEL = "beta"
RESULT_BASIS = "modeled"
RESULT_STATUS = "heuristic"

REGIONS = ("en", "jp", "kr", "tw")
# The fifteen enemy trait flags bc-dataset publishes (enemies.trait_*).
TRAITS = ("red", "floating", "black", "metal", "traitless", "angel", "alien", "zombie",
          "relic", "aku", "witch", "eva", "colossus", "behemoth", "sage")
# Traits whose counters (killers and slayers) bc-calc does not model
# (docs/DECISIONS.md I-7; docs/inputs/bc-calc/docs/LIMITATIONS.md).
UNMODELED_TRAITS = ("witch", "eva", "colossus", "behemoth", "sage")


@dataclass(frozen=True)
class SourcedFact:
    """A game fact with where it comes from and how well it is verified."""

    value: int
    status: str
    independence_unproven: bool
    basis: str
    sources: tuple[str, ...]
    note: str


LINEUP_ROWS = SourcedFact(
    value=2, status="cross-checked", independence_unproven=True, basis="source",
    sources=("Battle Cats Ultimate, BCU_java_util_common at 8920447e, battle/LineUp.java "
             "line 27: the lineup is declared as Form[2][5]",
             "Battle Cats Wiki, Underground_Labyrinth oldid 510178 (10 units equipped) and "
             "Cat_Combo oldid 516958 (the top row is the first 5 entries); golden cases "
             "G0006, G0007"),
    note="2 rows of 5 (docs/DECISIONS.md D-62). The wiki is not shown to be independent of "
         "BCU, so cross-checked*; 2 rows combines two wiki pages. The in-game lineup screen "
         "(docs/HUMAN_VERIFICATION.md step 1) stays the authority.",
)
LINEUP_SLOTS_PER_ROW = SourcedFact(
    value=5, status="cross-checked", independence_unproven=True, basis="source",
    sources=LINEUP_ROWS.sources, note=LINEUP_ROWS.note,
)


def lineup_slots() -> int:
    """Total lineup slots: rows times slots per row (derived from two cross-checked* facts)."""
    return LINEUP_ROWS.value * LINEUP_SLOTS_PER_ROW.value


def version_tuple(version: str) -> tuple[int, ...]:
    """Compare game versions as integer tuples (suite contract, CLAUDE.md section 8)."""
    return tuple(int(part) for part in version.split("."))


# Frames per second: bc-calc's frames.py (formula frame_rate, single-source).
FRAMES_PER_SECOND = 30

# A lineup holds at most one form of each unit: BCU removes another form of the same
# unit when it places one (battle/LineUp.java lines 165-175 at 8920447e). single-source.
ONE_FORM_PER_UNIT_SOURCE = ("Battle Cats Ultimate, battle/LineUp.java lines 165-175 at "
                            "8920447e: a same-unit form is removed when one is placed")

# Stage warnings: code -> message shown to people. A blocking code replaces the ranking
# with the warning (Andrew's decisions 4c of 2026-11-02 and of 2026-11-03).
WARNING_MESSAGES = {
    "alien_enemy": "An enemy is an alien. Its stats under magnification are not computed, "
                   "so this stage is not ranked.",
    "starred_enemy": "An enemy has a star treasure multiplier. This stage is not ranked.",
    "timed_stage": "This stage has a time limit; its triggers count damage, not percent. "
                   "It is not ranked.",
    "multi_crown": "This map has more than one crown level. Crowns are not modeled, so this "
                   "stage is not ranked.",
    "cost_restriction": "This stage limits deploy cost, and the cost a unit has in battle is "
                        "unknown. It is not ranked.",
    "restrictions_crowns_unchecked": "Restrictions and crowns not checked: this stage "
                                     "family is not linked to the game's map numbers.",
    "unmodeled_trait": "An enemy has a trait (witch, eva, colossus, behemoth or sage) whose "
                       "killer and slayer abilities are not modeled.",
    "unmodeled_trait_majority": "Half or more of this stage's threat is witch, eva, "
                                "colossus, behemoth or sage enemies, whose counters are not "
                                "scored, so this stage is not ranked.",
    "unnamed_enemy": "An enemy has no name in this region's name file.",
    "enemy_base_stand_in": "An enemy stands in for the enemy base.",
    "cat_deaths_trigger": "Some enemies appear only after a number of your cats are "
                          "defeated.",
    "summon_only_listed": "A form in your list is a unit another cat summons in battle; it is "
                          "not deployed from the lineup, so it is left out.",
    "level_above_cap": "A level in your list is above the unit's level cap; the highest "
                       "computed tier at or below it is used.",
    "no_named_unit_allowed": "This stage's rules allow only cats that have no name in this "
                             "region's data (they may not be in this version of the game), "
                             "so no cat the tool can show may be deployed. It is not ranked.",
}
BLOCKING_WARNINGS = frozenset({"alien_enemy", "starred_enemy", "timed_stage", "multi_crown",
                               "cost_restriction", "unmodeled_trait_majority",
                               "no_named_unit_allowed"})
# Andrew's decision of 2026-11-04 (audit finding A-5): no ranking when this percent or more
# of a stage's threat (threat shares, docs/HOW_IT_WORKS.md) is enemies with a trait in
# UNMODELED_TRAITS. A model rule, not a game fact (basis modeled).
UNMODELED_BLOCK_PCT = 50

# The "typical collection" (docs/DECISIONS.md D-63): an assumption standing for the
# players the wiki's strategy pages are written for. Every deployable, named form whose
# units.rarity_code is in this set: codes 0 to 3, Normal, Special, Rare and Super Rare,
# without Uber Rare (4) and Legend Rare (5). The names of all six codes: wiki unit page
# titles (one unit per code) and battlecatsinfo's code order agree; cross-checked*
# (D-64).
TYPICAL_RARITY_CODES = (0, 1, 2, 3)

# Which owned set a result assumed (delta audit 2, E-9; docs/DECISIONS.md D-73): the
# result's owned.mode, and the line the CLI and the site print for it. {forms} is the
# number of forms given.
OWNED_MODE_TEXTS = {
    "own_everything": "Cats: assumed you own every deployable form with a name in this "
                      "region ({forms} forms; an assumption, not your collection).",
    "typical_collection": "Cats: assumed a typical collection, every Normal, Special, Rare "
                          "and Super Rare form with a name in this region, no Uber or Legend "
                          "Rare ({forms} forms; an assumption, docs/DECISIONS.md D-63).",
    "owned_list": "Cats: the {forms} forms in your list.",
}

# Fill with the next best (delta audit 2, E-1; Andrew's decision of 2026-11-26;
# docs/DECISIONS.md D-71): once every cat left has a main role that already holds
# max_same_role slots, the remaining slots take the best cats left regardless of role, and
# each such slot says so. {max} is max_same_role.
OVER_ROLE_LIMIT_TEXT = ("Over the role limit: every cat left has a main role that already "
                        "holds {max} slots (max_same_role), so this is the best cat left, "
                        "picked regardless of role.")
