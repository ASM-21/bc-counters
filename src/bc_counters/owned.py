"""Read a bc-checklist owned.json: the unit forms one player owns.

The contract is bc-checklist's schema, vendored as schemas/owned.schema.json
(docs/inputs/bc-checklist/). This module checks the same rules by hand, so the
installed tool needs no schema library; tests/test_owned.py runs both checks on
the same files and requires them to agree. On top of the schema it checks the
rules bc-checklist's DATA_MODEL.md states: entries sorted by unit_id then form,
no repeated pair. Readers accept any schema 1.x.y.

The file stays on the player's machine. bc-counters never sends it anywhere
(CLAUDE.md section 3).
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from bc_counters.contract import REGIONS
from bc_counters.errors import InputError, explain

_SCHEMA_VERSION = re.compile(r"^1\.[0-9]+\.[0-9]+$")
_GAME_VERSION = re.compile(r"^[0-9]+(\.[0-9]+)*$")
_TOP = {"schema_version", "region", "game_version", "units"}
_ENTRY = {"unit_id", "form", "level", "plus_level"}


@dataclass(frozen=True)
class OwnedForm:
    unit_id: int
    form: int
    level: int | None
    plus_level: int | None


@dataclass(frozen=True)
class OwnedSet:
    schema_version: str
    region: str
    game_version: str
    forms: tuple[OwnedForm, ...]


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def problems(doc: Any) -> list[str]:
    """Every rule the document breaks, each with a JSON path; empty when valid."""
    found: list[str] = []
    if not isinstance(doc, dict):
        return ["$: must be a JSON object"]
    for key in sorted(_TOP - set(doc)):
        found.append(f"$: missing required field {key!r}")
    for key in sorted(set(doc) - _TOP):
        found.append(f"$.{key}: unknown field (made by a newer or different tool?)")
    sv = doc.get("schema_version")
    if "schema_version" in doc and not (isinstance(sv, str) and _SCHEMA_VERSION.match(sv)):
        found.append("$.schema_version: must be a version 1.x.y")
    if "region" in doc and doc["region"] not in REGIONS:
        found.append("$.region: must be one of " + ", ".join(REGIONS))
    gv = doc.get("game_version")
    if "game_version" in doc and not (isinstance(gv, str) and _GAME_VERSION.match(gv)):
        found.append("$.game_version: must look like 15.6.0")
    units = doc.get("units")
    if "units" in doc and not isinstance(units, list):
        found.append("$.units: must be a list")
        units = None
    previous: tuple[int, int] | None = None
    for i, entry in enumerate(units or []):
        where = f"$.units[{i}]"
        if not isinstance(entry, dict):
            found.append(f"{where}: must be an object")
            continue
        for key in sorted({"unit_id", "form"} - set(entry)):
            found.append(f"{where}: missing required field {key!r}")
        for key in sorted(set(entry) - _ENTRY):
            found.append(f"{where}.{key}: unknown field")
        for key, low in (("unit_id", 0), ("form", 0), ("level", 1), ("plus_level", 0)):
            if key in entry and not (_is_int(entry[key]) and entry[key] >= low):
                found.append(f"{where}.{key}: must be an integer of at least {low}")
        if _is_int(entry.get("unit_id")) and _is_int(entry.get("form")):
            pair = (entry["unit_id"], entry["form"])
            if previous is not None and pair <= previous:
                found.append(f"{where}: entries must be sorted by unit_id then form, with no "
                             "repeated pair")
            previous = pair
    return found


def parse(doc: Any, origin: str = "owned.json") -> OwnedSet:
    """Turn a checked document into an OwnedSet, or raise InputError listing every problem."""
    found = problems(doc)
    if found:
        shown = "; ".join(found[:10]) + (f"; and {len(found) - 10} more" if len(found) > 10
                                         else "")
        raise InputError(explain(
            f"{origin} is not a valid owned.json ({shown})",
            "bc-counters reads the owned.json that bc-checklist exports (schema 1.x)",
            "export owned.json again from bc-checklist, or fix the fields listed"))
    return OwnedSet(
        schema_version=doc["schema_version"], region=doc["region"],
        game_version=doc["game_version"],
        forms=tuple(OwnedForm(e["unit_id"], e["form"], e.get("level"), e.get("plus_level"))
                    for e in doc["units"]))


def load(path: str | Path) -> OwnedSet:
    path = Path(path)
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise InputError(explain(f"{path} does not exist", "the owned file was not found",
                                 "check the path")) from None
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise InputError(explain(f"{path} is not JSON ({exc})",
                                 "owned.json is a JSON file exported by bc-checklist",
                                 "export it again from bc-checklist")) from None
    except OSError as exc:
        raise InputError(explain(f"cannot read {path} ({exc.__class__.__name__})",
                                 "owned.json must be a readable file",
                                 "check the path; it should name the file bc-checklist "
                                 "exported")) from None
    return parse(doc, path.name)
