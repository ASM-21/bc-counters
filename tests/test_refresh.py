"""The refresh pipeline fails closed (CLAUDE.md A7), tested offline with SYNTHETIC releases."""

import hashlib
import json
import zipfile

from tests.synthetic import write_release
from tools import refresh

URL = "https://example.invalid/LATEST.json"
ZIP_URL = "https://example.invalid/SYNTHETIC-en.zip"


def synthetic_zip(tmp_path, stages=2):
    folder = write_release(
        tmp_path / "rel", stages=[{"stage_id": f"SYN-000-0{i}"} for i in range(stages)],
        spawns=[{"stage_id": f"SYN-000-0{i}", "enemy_id": 0} for i in range(stages)],
        enemies=[{"enemy_id": 0, "traits": ["red"]}], forms=[{"unit_id": 0, "form": 0}])
    path = tmp_path / f"SYNTHETIC-en-{stages}.zip"
    with zipfile.ZipFile(path, "w") as zf:
        for p in sorted((folder / "csv").glob("*.csv")):
            zf.write(p, f"csv/{p.name}")
    return path


def setup(tmp_path, monkeypatch, published=True, stages=2, sha=None):
    z = synthetic_zip(tmp_path, stages)
    latest = {"regions": {"en": {
        "published": published, "asset_url": ZIP_URL if published else None,
        "asset_name": "SYNTHETIC-en.zip", "tag": "en-0.0.0",
        "asset_sha256": sha or hashlib.sha256(z.read_bytes()).hexdigest()}}}
    lpath = tmp_path / "SYNTHETIC_LATEST.json"
    lpath.write_text(json.dumps(latest))
    fmap = tmp_path / "SYNTHETIC_map.json"
    fmap.write_text(json.dumps({URL: lpath.name, ZIP_URL: z.name}))
    monkeypatch.setenv("BC_OFFLINE", "1")
    monkeypatch.setenv("BC_HTTP_FIXTURES", str(fmap))
    out = tmp_path / "out"
    out.mkdir(exist_ok=True)
    return out, ["--latest-url", URL, "--out", str(out), "--key-file", str(tmp_path / "key"),
                 "--report", str(tmp_path / "report.md")]


def test_nothing_published_changes_nothing(tmp_path, monkeypatch):
    out, args = setup(tmp_path, monkeypatch, published=False)
    assert refresh.main(args) == 0
    assert list(out.iterdir()) == []


def test_good_release_is_written_and_valid(tmp_path, monkeypatch):
    out, args = setup(tmp_path, monkeypatch)
    assert refresh.main(args) == 0
    prov = json.loads((out / "PROVENANCE.json").read_text())
    assert prov["regions"]["en"]["bc_dataset"]["dataset_tag"] == "en-0.0.0"
    assert (out / "en" / "stages" / "SYN.json").is_file()
    assert refresh.main(args) == 0  # a second run changes nothing


def test_hash_mismatch_keeps_last_good(tmp_path, monkeypatch):
    out, args = setup(tmp_path, monkeypatch, sha="0" * 64)
    (out / "keep.json").write_text("{}")
    assert refresh.main(args) == 1
    assert (tmp_path / "key").read_text().strip() == "refresh:en-sha256"
    assert [p.name for p in out.iterdir()] == ["keep.json"]


def test_large_drop_is_refused(tmp_path, monkeypatch):
    out, args = setup(tmp_path, monkeypatch, stages=5)
    assert refresh.main(args) == 0
    small = tmp_path / "small"
    small.mkdir()
    out2, args2 = setup(small, monkeypatch, stages=2)
    args2[args2.index("--out") + 1] = str(out)
    before = (out / "en" / "stage_index.json").read_text()
    assert refresh.main(args2) == 1
    assert (small / "key").read_text().strip() == "refresh:en-stages-drop"
    assert (out / "en" / "stage_index.json").read_text() == before
