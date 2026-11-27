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


def test_readme_quick_start_sets_up_the_environment_before_the_first_command():
    """Delta audit 3, d3-2: the quick start said `uv sync` and then `python -m bc_counters`,
    which a stranger's own Python cannot import ("No module named bc_counters") unless the
    environment is active, and it gave no clone command. The setup block now clones, syncs
    and activates (or names `uv run`) before the first command; and the install section says
    that a pip install has no site/data, so `--dataset` takes a release zip."""
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    quick = readme.split("## Use it in 30 seconds", 1)[1].split("\n## ", 1)[0]
    setup = ("git clone https://github.com/ASM-21/bc-counters\ncd bc-counters\nuv sync\n"
             "source .venv/bin/activate\n")
    first_command = quick.find("$ python -m bc_counters ")
    assert -1 < quick.find(setup) < first_command
    assert "`uv run` in front of each command" in quick[:first_command]
    install = readme.split("## Install and usage", 1)[1].split("\n## ", 1)[0]
    assert -1 < install.find("pass a bc-dataset release zip with `--dataset`") \
        < install.find("$ python -m bc_counters ")


def test_launch_checklist_matches_the_audit_state():
    """Delta audit 3, d3-3: the launch checklist still listed delta audit 2's E-1 and E-8 to
    E-12 as open after D-71 to D-75 changed them, and did not name the held-out set, the one
    benchmark item left before announcing."""
    text = (ROOT / "docs" / "LAUNCH_CHECKLIST.md").read_text(encoding="utf-8")
    assert "lists E-1 and E-8 to E-12 as open" not in text
    assert "Delta audit 3" in text and "benchmarks/held_out_stages.yml" in text
