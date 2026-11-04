"""Load the model weights (config/weights.yml; schemas/weights.schema.json).

From a clone the file is read from config/; an installed package carries a copy
as bc_counters/weights.yml. --weights on the CLI reads another file.
"""

from __future__ import annotations

import hashlib
from importlib import resources
from pathlib import Path
from typing import Any

import yaml

from bc_counters.errors import InputError, explain

REPO_FILE = Path(__file__).resolve().parents[2] / "config" / "weights.yml"
REQUIRED = ("boss_weight", "close_call_pct", "coverage", "crowd_control", "economy",
            "max_same_role", "offense", "range", "role_threshold", "survivability",
            "unlimited_spawn_count", "weak_share_pct")


def default_text() -> str:
    if REPO_FILE.is_file():
        return REPO_FILE.read_text(encoding="utf-8")
    return resources.files("bc_counters").joinpath("weights.yml").read_text(encoding="utf-8")


def parse(text: str, origin: str = "weights.yml") -> tuple[dict[str, float], dict[str, Any]]:
    """(id -> value, the whole document). Checks ids, ranges and that every constant is set."""
    try:
        doc = yaml.safe_load(text)
        entries = {w["id"]: w for w in doc["weights"]}
    except (yaml.YAMLError, TypeError, KeyError) as exc:
        raise InputError(explain(f"{origin} is not a valid weights file ({exc})",
                                 "it must follow schemas/weights.schema.json",
                                 "start from config/weights.yml")) from None
    missing = [k for k in REQUIRED if k not in entries]
    unknown = [k for k in entries if k not in REQUIRED]
    bad = [k for k, w in entries.items() if not (w["min"] <= w["value"] <= w["max"])]
    if missing or unknown or bad:
        raise InputError(explain(
            f"{origin}: missing {missing}, unknown {unknown}, out of range {bad}",
            "every model constant must be set once, within its range",
            "start from config/weights.yml"))
    return {k: entries[k]["value"] for k in REQUIRED}, doc


def load(path: str | Path | None = None) -> tuple[dict[str, float], dict[str, Any], str]:
    """(values, document, sha256 of the text)."""
    try:
        text = Path(path).read_text(encoding="utf-8") if path else default_text()
    except (OSError, UnicodeDecodeError) as exc:
        raise InputError(explain(f"cannot read the weights file {path} ({exc.__class__.__name__})",
                                 "--weights must name a readable YAML file",
                                 "check the path, or leave out --weights to use "
                                 "config/weights.yml")) from None
    values, doc = parse(text, str(path or "config/weights.yml"))
    return values, doc, hashlib.sha256(text.encode("utf-8")).hexdigest()
