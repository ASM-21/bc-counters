"""The stage-table loader reads real data and fails closed on anything else (CLAUDE.md A7)."""

import json
import os
import shutil
import zipfile
from pathlib import Path

import pytest

from bc_counters.errors import DatasetError
from bc_counters.stage_data import StageData
from tests.synthetic import write_release

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "fixtures" / "bc-dataset-en-15.6.1-subset"


def small_release(folder: Path, **over) -> Path:
    args = dict(
        stages=[{"stage_id": "SYN-000-00"}],
        spawns=[{"stage_id": "SYN-000-00", "enemy_id": 0},
                {"stage_id": "SYN-000-00", "enemy_id": 1, "boss_code": 1}],
        enemies=[{"enemy_id": 0, "traits": ["red"]}, {"enemy_id": 1, "traits": ["black"]}],
    )
    args.update(over)
    return write_release(folder, **args)


def test_real_fixture_loads_as_partial():
    data = StageData.open(FIXTURE)
    assert data.partial
    assert (data.region, data.game_version) == ("en", "15.6.1")
    assert "RS-000-00" in data.stage_ids()
    assert data.stage_name("RS-000-00") == "Rich Cat (Easy)"
    assert data.stage_name("RC-004-00") is None  # no name in the en name file
    assert data.stage("RR-000-00").time_limit_min > 0
    assert data.unit_name(0, 0) == "Cat"
    block = data.inputs_block()
    assert block["partial"] is True
    # The fixture names the bc-dataset commit its inputs were copied from.
    inputs = json.loads((ROOT / "docs/inputs/bc-dataset/PROVENANCE.json").read_text("utf-8"))
    assert block["dataset_commit"] == inputs["source_commit"]


def test_every_spawned_enemy_is_known():
    data = StageData.open(FIXTURE)
    for stage_id in data.stage_ids():
        for line in data.spawns(stage_id):
            assert data.enemy(line.enemy_id).enemy_id == line.enemy_id


def test_synthetic_release_is_full_and_typed(tmp_path):
    data = StageData.open(small_release(tmp_path / "rel"))
    assert not data.partial
    assert data.game_version == "0.0.0"
    lines = data.spawns("SYN-000-00")
    assert [line.enemy_id for line in lines] == [0, 1]
    assert lines[1].boss_code == 1 and lines[0].first_spawn_after_trigger is False
    assert data.enemy(0).traits == ("red",)
    assert data.stage("SYN-000-00").enemy_base_enemy_id is None


def test_zip_input(tmp_path):
    folder = small_release(tmp_path / "rel")
    zpath = tmp_path / "bc-dataset-en-0.0.0.zip"
    with zipfile.ZipFile(zpath, "w") as zf:
        for p in sorted((folder / "csv").glob("*.csv")):
            zf.write(p, f"csv/{p.name}")
    assert StageData.open(zpath).stage_ids() == ["SYN-000-00"]


def test_edited_full_table_fails(tmp_path):
    folder = small_release(tmp_path / "rel")
    path = folder / "csv" / "stages.csv"
    path.write_bytes(path.read_bytes().replace(b"3000", b"3001"))
    with pytest.raises(DatasetError, match="does not match its hash"):
        StageData.open(folder)


def test_edited_subset_fails(tmp_path):
    copy = tmp_path / FIXTURE.name
    shutil.copytree(FIXTURE, copy)
    path = copy / "csv" / "stage_spawns.csv"
    path.write_bytes(path.read_bytes().replace(b",100,", b",101,", 1))
    with pytest.raises(DatasetError, match="no matching record"):
        StageData.open(copy)


def test_subset_without_provenance_fails(tmp_path):
    copy = tmp_path / FIXTURE.name
    shutil.copytree(FIXTURE, copy)
    (copy / "PROVENANCE.json").unlink()
    with pytest.raises(DatasetError, match="no matching record"):
        StageData.open(copy)


def test_more_rows_than_listed_fails(tmp_path):
    folder = small_release(tmp_path / "rel")
    path = folder / "csv" / "enemies.csv"
    lines = path.read_bytes().splitlines(keepends=True)
    path.write_bytes(b"".join(lines + [lines[-1]]))
    with pytest.raises(DatasetError, match="rows but _versions lists"):
        StageData.open(folder)


@pytest.mark.parametrize("table", ["stages", "stage_spawns", "enemies", "enemy_stats",
                                   "names", "_versions"])
def test_missing_table_fails(tmp_path, table):
    folder = small_release(tmp_path / "rel")
    (folder / "csv" / f"{table}.csv").unlink()
    with pytest.raises(DatasetError, match=f"table {table} is missing"):
        StageData.open(folder)


def test_missing_column_fails(tmp_path):
    folder = small_release(tmp_path / "rel")
    path = folder / "csv" / "stages.csv"
    text = path.read_text(encoding="utf-8").replace("time_limit_min", "time_limit_x")
    path.write_text(text, encoding="utf-8")
    with pytest.raises(DatasetError, match="lacks column"):
        StageData.open(folder)


def test_other_schema_major_fails(tmp_path):
    with pytest.raises(DatasetError, match="table schema_version '2.0.0'"):
        StageData.open(small_release(tmp_path / "rel", schema_version="2.0.0"))
    with pytest.raises(DatasetError, match="needs the stage restriction tables"):
        StageData.open(small_release(tmp_path / "rel2", schema_version="1.2.0"))


def test_unknown_enemy_on_spawn_line_fails(tmp_path):
    folder = small_release(tmp_path / "rel", spawns=[{"stage_id": "SYN-000-00",
                                                      "enemy_id": 7}])
    with pytest.raises(DatasetError, match="spawns enemy 7"):
        StageData.open(folder)


def test_spawn_line_for_unknown_stage_fails(tmp_path):
    folder = small_release(tmp_path / "rel", spawns=[{"stage_id": "SYN-000-09",
                                                      "enemy_id": 0}])
    with pytest.raises(DatasetError, match="SYN-000-09"):
        StageData.open(folder)


def test_mixed_region_row_fails(tmp_path):
    folder = small_release(tmp_path / "rel", extra_rows={"names": [
        {"region": "jp", "lang": "ja", "entity_type": "stage", "stage_id": "SYN-000-00",
         "name": "SYNTHETIC"}]})
    with pytest.raises(DatasetError, match="has a row for jp"):
        StageData.open(folder)


def test_repeated_key_fails(tmp_path):
    folder = small_release(tmp_path / "rel", stages=[{"stage_id": "SYN-000-00"},
                                                     {"stage_id": "SYN-000-00"}])
    with pytest.raises(DatasetError, match="appears twice"):
        StageData.open(folder)


def test_bad_cell_fails(tmp_path):
    folder = small_release(tmp_path / "rel", stages=[{"stage_id": "SYN-000-00",
                                                      "time_limit_min": "soon"}])
    with pytest.raises(DatasetError, match="not a valid int"):
        StageData.open(folder)


def test_unknown_stage_lookup_explains(tmp_path):
    data = StageData.open(FIXTURE)
    with pytest.raises(DatasetError, match="partial") as info:
        data.stage("RS-999-00")
    assert "What to do" in str(info.value)


def test_missing_path_explains(tmp_path):
    with pytest.raises(DatasetError, match="What to do"):
        StageData.open(tmp_path / "nothing")


ZIP = os.environ.get("BC_DATASET_RELEASE_ZIP")


@pytest.mark.dev_zip
@pytest.mark.skipif(not ZIP, reason="BC_DATASET_RELEASE_ZIP is not set (dev-only zip)")
def test_full_release_zip_and_fixture_cut():
    """With the dev-only en zip: the full tables load, and the fixture recuts identically."""
    from tools import cut_dataset_fixture

    data = StageData.open(ZIP)
    assert not data.partial
    # en 15.6.1 at bc-dataset f48d1eb (en 14.7.0 had 5025 and 49043, docs/RECON.md 1a)
    assert len(data.stage_ids()) == 5473 and data.spawn_line_count == 54013
    assert cut_dataset_fixture.main(["--zip", ZIP, "--check"]) == 0
