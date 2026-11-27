"""Public-readiness checks (delta audit 3, docs/AUDIT.md): what a stranger sees once the
repo is public."""

import json
import subprocess
from pathlib import Path, PurePosixPath, PureWindowsPath

import pytest

ROOT = Path(__file__).resolve().parent.parent

# Built from parts so that this file does not match itself.
SANDBOX_MARKERS = ("/home/" + "claude", "/tmp/" + "claude", "/root/" + ".",
                   "claude.ai/code/" + "session_")


def _tracked_text_files() -> list[tuple[str, str]]:
    try:
        out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True,
                             check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("not a git checkout")
    files = []
    for name in out.decode("utf-8").split("\0"):
        path = ROOT / name
        if not name or not path.is_file():
            continue
        try:
            files.append((name, path.read_text(encoding="utf-8")))
        except UnicodeDecodeError:
            continue  # binary (the social preview, the vendored wheel)
    return files


def test_no_tracked_file_names_a_path_or_session_of_the_build_machine():
    """Delta audit 3, d3-1: the inputs' PROVENANCE.json files, the vendored wheel's
    PROVENANCE.json, RECON, STAGE1_REPORT and earlier audit text named folders of the build
    machine. Session links belong in commit trailers only."""
    found = [f"{name}: {marker}" for name, text in _tracked_text_files()
             for marker in SANDBOX_MARKERS if marker in text]
    assert not found, found


def test_dev_only_zips_are_named_by_file_name_only():
    prov = json.loads((ROOT / "docs" / "inputs" / "bc-dataset" / "PROVENANCE.json")
                      .read_text(encoding="utf-8"))
    assets = {**prov.get("release_assets", {}), **prov.get("release_assets_dev_only", {})}
    assert assets
    for key, asset in assets.items():
        name = asset["path"]
        assert name.endswith(".zip"), key
        assert PurePosixPath(name).name == name and PureWindowsPath(name).name == name, key
