"""Copy the bc-dataset inputs in docs/inputs/bc-dataset/ from the releases a refresh used.

docs/inputs/bc-dataset/ records which bc-dataset releases site/data is built
from (PROVENANCE.json's tag, which tests/test_harness.py checks against
site/data/PROVENANCE.json) and, per region, the first 20 rows of every table
(samples/<region>/, CSV and JSON, exactly as the release has them). When the
weekly refresh builds site/data from newer releases, these inputs have to
move with it, or `make verify` fails (the same fault as bc-checklist's issue
#4, 2026-12-15).

update_inputs() rewrites, from the same release zips the builder read:
  - samples/<region>/<table>.csv and .json for every table in the zip;
  - DATA_DICTIONARY.md, from the zip;
  - PROVENANCE.json: tag, release_assets (new tags are added and earlier ones
    kept, since the test fixture names the release it was cut from), copied_utc,
    copied_by, notes and files_sha256 (every file except PROVENANCE.json).
LATEST.json, ID_SCHEME.md, RECON.md and columns.yml are copies of
bc-dataset's repository, not of a release, and are left as they are;
PROVENANCE.json's source_commit still names the commit they came from.

tools/refresh.py calls it only after every gate has passed.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import zipfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent

INPUTS_DIR = ROOT / "docs" / "inputs" / "bc-dataset"
SAMPLE_ROWS = 20
COPIED_BY = "weekly refresh (tools/refresh.py)"
NOTE = ("samples/, DATA_DICTIONARY.md, tag and release_assets were copied from the release "
        "zips by the weekly refresh; LATEST.json, ID_SCHEME.md, RECON.md and columns.yml are "
        "from bc-dataset's main at source_commit.")


def _head_csv(data: bytes, rows: int = SAMPLE_ROWS) -> bytes:
    """The header and the first `rows` records, byte for byte (quoted newlines kept)."""
    text = data.decode("utf-8")
    reader = csv.reader(io.StringIO(text, newline=""))
    lines = text.splitlines(keepends=True)
    end = 0
    for count, _ in enumerate(reader):
        end = reader.line_num
        if count == rows:  # header plus `rows` records
            break
    return "".join(lines[:end]).encode("utf-8")


def _head_json(data: bytes, rows: int = SAMPLE_ROWS) -> bytes:
    doc = json.loads(data.decode("utf-8"))
    if isinstance(doc, dict) and isinstance(doc.get("rows"), list):
        doc = {**doc, "rows": doc["rows"][:rows]}
    return (json.dumps(doc, indent=2, separators=(", ", ": "), ensure_ascii=False)
            + "\n").encode("utf-8")


def _zip_files(path: Path) -> dict[str, bytes]:
    if path.is_dir():
        return {p.relative_to(path).as_posix(): p.read_bytes()
                for p in sorted(path.rglob("*")) if p.is_file()}
    with zipfile.ZipFile(path) as archive:
        return {n: archive.read(n) for n in archive.namelist() if not n.endswith("/")}


def _write(path: Path, data: bytes) -> bool:
    if path.is_file() and path.read_bytes() == data:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return True


def update_inputs(sources: dict[str, Path], tags: dict[str, str], zip_sha256: dict[str, str],
                  copied_utc: str, inputs_dir: Path = INPUTS_DIR) -> bool:
    """sources and tags are keyed by region. Returns True if any file changed."""
    changed = False
    dictionary: bytes | None = None
    for region, source in sorted(sources.items()):
        files = _zip_files(source)
        for name, data in files.items():
            folder, _, base = name.partition("/")
            if folder == "csv" and base.endswith(".csv"):
                changed |= _write(inputs_dir / "samples" / region / base, _head_csv(data))
            elif folder == "json" and base.endswith(".json"):
                changed |= _write(inputs_dir / "samples" / region / base, _head_json(data))
        dictionary = dictionary or files.get("DATA_DICTIONARY.md")
    if dictionary is not None:
        changed |= _write(inputs_dir / "DATA_DICTIONARY.md", dictionary)

    prov_path = inputs_dir / "PROVENANCE.json"
    prov: dict[str, Any] = json.loads(prov_path.read_text(encoding="utf-8"))
    new_tags = {r: tags[r] for r in sorted(tags)}
    if prov.get("tag") != new_tags or changed:
        prov["tag"] = new_tags
        prov["published"] = True
        assets = dict(prov.get("release_assets") or {})
        assets.update({tags[r]: {"path": f"bc-dataset-{tags[r]}.zip", "sha256": zip_sha256[r]}
                       for r in sorted(tags)})
        prov["release_assets"] = dict(sorted(assets.items()))
        prov["copied_utc"] = copied_utc
        prov["copied_by"] = COPIED_BY
        notes = [n for n in prov.get("notes", []) if n != NOTE]
        prov["notes"] = notes + [NOTE]
    files = sorted(p.relative_to(inputs_dir).as_posix() for p in inputs_dir.rglob("*")
                   if p.is_file())
    prov["files_sha256"] = {
        name: hashlib.sha256((inputs_dir / name).read_bytes()).hexdigest()
        for name in files if name != "PROVENANCE.json"
    }
    text = (json.dumps(prov, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    changed |= _write(prov_path, text)
    return changed
