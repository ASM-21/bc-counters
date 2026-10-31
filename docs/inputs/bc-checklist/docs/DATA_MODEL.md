# Data model

What bc-checklist reads and writes, and the rules each file follows. Every field, with its type, unit and an example, is listed in [DATA_DICTIONARY.md](DATA_DICTIONARY.md), which is generated from the JSON Schemas in `schemas/`.

## The files

| File | Schema | Written by | Read by |
|---|---|---|---|
| Profile backup (any name, `.json`) | `schemas/profile.schema.json` | the app's Export backup | the app's Import |
| `owned.json` | `schemas/owned.schema.json` | the app's Export for bc-counters | bc-counters and other tools |
| `site/data/units.json` | `schemas/units.schema.json` | the refresh script, from a bc-dataset release | the app |
| `site/data/PROVENANCE.json` | `schemas/provenance.schema.json` | the refresh script | maintainers, the refresh gate |
| `tests/golden/*.json` | `schemas/golden_case.schema.json` | people who check values in the game | `python -m src.refresh.golden` |

Field names shared across the suite follow CLAUDE.md section 8: `unit_id`, `form`, `region` (`en`, `jp`, `kr`, `tw`), `game_version`. Times are ISO 8601 in UTC with a `Z` suffix. bc-dataset owns unit IDs and form numbers; this tool copies them and never renumbers them.

## Versions and migrations

Every file carries `schema_version`. The current versions are: profile backup <!-- claim:profile-schema-version -->1.0.0<!-- /claim -->, owned.json <!-- claim:owned-schema-version -->1.0.0<!-- /claim -->, units.json <!-- claim:units-schema-version -->1.0.0<!-- /claim -->, golden case <!-- claim:golden-schema-version -->1.0.0<!-- /claim -->. Each schema stores its current version as the `default` of `schema_version`, and the app's constants in `site/app/contract.js` are tested against it.

When the app imports a backup (`site/app/migrate.js`):

1. A file that is not JSON, or whose `format` is not `bc-checklist-profiles`, is refused.
2. A file with a newer `schema_version` than the app knows is refused with a message to reload the page. The app never guesses what newer fields mean.
3. An older file is migrated one step at a time. Each step is a pure function that returns a new object, so the file being read is never changed. Schema 1.0.0 is the first version, so no migration exists yet.
4. The result is validated. Any problem refuses the whole import and lists each problem with its path, such as `$.profiles[0].units[2].level`. The data already saved in the browser is not touched.

5. Profiles from the file replace saved profiles with the same `profile_id` (the app names them and asks first); other saved profiles stay; new ones are added. Each imported profile is then checked against the current unit list, so units missing from it are archived.

Unknown fields are a problem, not something to drop quietly: a file with a field the app does not know was made by a newer or different tool, and silently losing that field would lose data.

## Profile backup

A backup holds every profile in the browser: one per account, for example one EN and one JP account. Each profile names its `region`, so it is checked against that region's unit list.

For each unit the player has touched there is one entry, sorted by `unit_id`. A unit with no entry is unowned, not wishlisted and has no note, which keeps backups small.

- `owned` is true or false. `forms` lists the form numbers the player ticked, sorted, without repeats. Ticking any form requires `owned` to be true.
- `level` and `plus_level` are optional (null when not entered). They are never clamped. If bc-dataset publishes level caps, a value above the cap shows a warning only, because the caps are not verified in game (docs/ACCURACY.md).
- `note` is plain text of up to <!-- claim:note-max-length -->1000<!-- /claim --> characters, counted as Unicode code points so an emoji counts once. A profile `name` is up to <!-- claim:profile-name-max-length -->60<!-- /claim --> characters.
- `archived` is true when the unit was missing from the last unit list loaded for the profile. Archived entries are kept, never deleted. `last_seen_name` keeps the unit's last known name so an archived unit still shows one.
- `completion_set` picks what the completion numbers count: `cat_guide` (the default: units bc-dataset marks as shown in the in-game Cat Guide) or `all` (every unit in the region's list).

Besides the schema, the app requires that profile IDs are unique, units are sorted by `unit_id` with no repeats, and forms are sorted. The export always writes files this way.

A minimal backup:

```json
{
  "exported_utc": "2026-10-22T12:00:00.000Z",
  "format": "bc-checklist-profiles",
  "profiles": [
    {
      "completion_set": "cat_guide",
      "created_utc": "2026-10-22T10:00:00.000Z",
      "data_game_version": null,
      "name": "My EN account",
      "profile_id": "p-min",
      "region": "en",
      "units": [],
      "updated_utc": "2026-10-22T11:00:00.000Z"
    }
  ],
  "schema_version": "1.0.0"
}
```

A backup never holds transfer codes, confirmation codes or any account data, and the app never asks for them.

## owned.json for bc-counters

`owned.json` lists what one profile owns, so bc-counters can suggest counters from the player's own units. bc-checklist defines this schema and bc-counters reads it (Andrew's decision of 2026-10-22).

- Top level: `schema_version`, `region`, `game_version` (the unit list's version the profile was checked against) and `units`.
- `units` has one entry per owned (`unit_id`, `form`) pair, sorted by `unit_id`, then `form`. Every pair exists in the unit list of `game_version`: a ticked form the current list does not have (for example after a dataset update) stays in the profile but is left out of `owned.json`, and the app says how many.
- `level` and `plus_level` are copied from the profile when entered, and left out when not.
- Readers should accept any `1.x.y`. Minor versions only add optional fields.

<!-- caveat:owned-without-form -->A unit marked owned with no form ticked is left out of `owned.json`, because which form the player has is not known. The app says how many units were left out this way when it exports.

```json
{
  "game_version": "15.6.0",
  "region": "en",
  "schema_version": "1.0.0",
  "units": [
    {"form": 0, "level": 30, "plus_level": 5, "unit_id": 0},
    {"form": 1, "level": 30, "plus_level": 5, "unit_id": 0}
  ]
}
```

## The unit list

`site/data/units.json` holds one list per region. Field names follow bc-dataset's tables: each unit has its `unit_id`, `rarity_code`, `max_level` and `max_plus_level` (from bc-dataset's `units` table), its forms with names (from `unit_forms` and `names`), and `in_cat_guide`. Each region's list also carries `rarity_labels` and `field_status`, the verification status (CLAUDE.md A3) of each field as bc-dataset's column registry gives it. The app shows those statuses next to the values and hides anything `unverified`.

Two fields have no source yet. bc-dataset publishes no Cat Guide flag, so `in_cat_guide` is null and completion counts every unit in the region's list. bc-dataset publishes no rarity names, so `rarity_labels` is empty and the app shows the rarity code. Both are open questions (docs/OPEN_QUESTIONS.md Q13, Q14).

The list is built only from a tagged bc-dataset release or a vendored bc-dataset snapshot, never from another source (Andrew's decision of 2026-10-22). `PROVENANCE.json` next to it records the bc-dataset repo, its tag (null for an unpublished snapshot) and commit, the download time, the SHA-256 of every input table as bc-dataset's `_versions` table lists it, and the SHA-256 of `units.json` itself.

<!-- caveat:unpublished-snapshot -->The committed unit list is an unpublished bc-dataset snapshot, not a tagged release: the data version is <!-- claim:units-data-version -->unpublished bc-dataset snapshot 17e5326<!-- /claim -->. It has <!-- claim:units-region-count -->4<!-- /claim --> regions and <!-- claim:units-unit-count -->3327<!-- /claim --> units in all, at game versions <!-- claim:units-region-versions -->en 14.7.0, jp 15.0.0, kr 14.7.0, tw 14.7.0<!-- /claim -->. Those are old versions (bc-dataset reads a frozen copy of the game data), so units added to the game since then are missing. Before launch the snapshot must be replaced with a tagged bc-dataset release (docs/LAUNCH_CHECKLIST.md).

Before any new list is published, a gate checks the schema, sort order and repeats, canonical JSON form, and the provenance hashes. It changes nothing:

```console example
$ python -m src.refresh.validate_units > /dev/null && echo "unit list ok"
unit list ok
```

## Golden cases

A golden case records one value a person saw in the game or on the Battle Cats Wiki: the Cat Guide count for a region, or a unit's name, rarity label, form count or level caps. `python -m src.refresh.golden` compares each case with the unit list when the region and game version match, and reports pass, fail or skipped. A field the unit list does not publish yet (status `unverified`, such as rarity names) is not compared, and a Cat Guide count is skipped while the list has no Cat Guide flag. `make test` fails if any case fails. There are <!-- claim:golden-case-count -->0<!-- /claim --> cases so far.

```console example
$ python -m src.refresh.golden
golden: 0 case(s): 0 pass, 0 fail, 0 skipped
```

## Test fixtures

<!-- caveat:synthetic-fixtures -->Everything in `fixtures/` is synthetic. File names start with `SYNTHETIC_`, and every name, note and label inside starts with "SYNTHETIC". The IDs, codes and counts are invented and are not game data. They test the schemas, the importer and the gates only.
