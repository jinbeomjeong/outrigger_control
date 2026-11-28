"""Expected ``imu_sensor`` blocks (``imua_expected_sensor``, rules draft revision 11 1.1) and the
2.2 record location helpers of ``imua_records``.

* the two harness cells are the setting's own blocks as JSON values; ``chrono_c2`` waits for
  C-1; a Chrono block is taken only when it differs in ``raw_imu`` alone and has no
  ``rate_noise_std``;
* whole-block comparison: key order free, any other key or value counts;
* the CLI end to end from another folder (an existing ``--out`` refused);
* ``locate_record`` / ``record_status``: own folder, a reused D-1 record through the H-1 result
  folder, and the three incomplete cases.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
COUPLED = ROOT / "04_scripts" / "04_hydraulic" / "coupled"
if str(COUPLED) not in sys.path:
    sys.path.insert(0, str(COUPLED))

import imu_a_harness as imu  # noqa: E402
import imua_expected_sensor as expected  # noqa: E402
import imua_records  # noqa: E402

V5_A = imu.ImuSetting("inclinometer", "v5_A")


def _chrono_result(tmp_path: Path, block: dict) -> Path:
    path = tmp_path / "case" / "result.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"controller_meta": {imu.RECORD_KEY: block}}), encoding="utf-8")
    return path


def test_harness_cells_are_the_setting_blocks() -> None:
    document = expected.expected_document(None)
    assert document["harness_c2"] == json.loads(json.dumps(V5_A.to_meta()))
    assert document["harness_ind"] == json.loads(json.dumps(V5_A.industry_meta()))
    assert document["chrono_c2"] is None and document["chrono_c2_status"] == expected.PENDING
    assert document["checkout"]["script_sha256_lf"]


def test_blocks_are_compared_whole() -> None:
    block = V5_A.to_meta()
    assert expected.blocks_equal(block, dict(reversed(list(block.items()))))
    assert not expected.blocks_equal(block, {**block, "attitude_ki": 0.005})
    assert not expected.blocks_equal(block, {k: v for k, v in block.items() if k != "sensor"})
    assert not expected.blocks_equal(block, {**block, "rate_noise_std": 0.0})


@pytest.mark.parametrize(("left", "right", "equal"), [
    (True, 1, False),  # [A-2]: true is not 1
    (False, 0, False),
    (1, 1.0, True),  # numbers by value
    (0.08, 0.08, True),
    (None, False, False),
    ("1", 1, False),
    ([1, 2], [1, 2.0], True),
    ([1, 2], [2, 1], False),  # arrays keep their order
    ({"a": 1, "b": [True]}, {"b": [True], "a": 1.0}, True),  # key order free
    ({"a": 1}, {"a": 1, "b": None}, False),
    ({"a": [True]}, {"a": [1]}, False),
])
def test_json_value_equality_of_definition_a2(left, right, equal) -> None:
    assert expected.json_values_equal(left, right) is equal
    assert expected.json_values_equal(right, left) is equal
    assert expected.blocks_equal({"x": left}, {"x": right}) is equal


def test_a_boolean_for_a_number_is_a_block_difference(tmp_path) -> None:
    """Negative case of Q-U18: a block with ``true`` where the expected has ``1`` differs, in
    the whole-block comparison and in the ``chrono_c2`` key check."""
    harness = expected.harness_blocks()["harness_c2"]
    flag = {**harness, "flag": 1}
    assert not expected.blocks_equal(flag, {**harness, "flag": True})
    assert expected.blocks_equal(flag, {**harness, "flag": 1.0})
    sensor = harness["sensor"]
    numeric_key = next(key for key, value in sensor.items()
                       if isinstance(value, (int, float)) and not isinstance(value, bool)
                       and value == 1)
    changed = {**harness, "sensor": {**sensor, numeric_key: True}}
    with pytest.raises(expected.BlockMismatch, match="sensor"):
        expected.chrono_block(_chrono_result(tmp_path, changed), harness)


def test_a_chrono_block_may_differ_in_raw_imu_only(tmp_path) -> None:
    harness = expected.harness_blocks()["harness_c2"]
    chrono = {**harness, "raw_imu": "Chrono truth, ideal grade"}
    document = expected.expected_document(_chrono_result(tmp_path, chrono))
    assert document["chrono_c2"] == chrono and document["chrono_c2_source"]["sha256"]
    with pytest.raises(expected.BlockMismatch, match="guard_kg"):
        expected.chrono_block(_chrono_result(tmp_path / "b", {**chrono, "guard_kg": 0.1}), harness)
    with pytest.raises(expected.BlockMismatch, match="rate_noise_std"):
        expected.chrono_block(_chrono_result(tmp_path / "c", {**chrono, "rate_noise_std": 0.0}),
                              harness)
    empty = tmp_path / "d" / "result.json"
    empty.parent.mkdir()
    empty.write_text("{}", encoding="utf-8")
    with pytest.raises(expected.InputError):
        expected.chrono_block(empty, harness)


def test_cli_end_to_end_from_another_folder(tmp_path) -> None:
    out = tmp_path / "out" / "imua_expected_imu_sensor.json"
    command = [sys.executable, "-I", "-B", str(COUPLED / "imua_expected_sensor.py"),
               "--out", str(out)]
    done = subprocess.run(command, cwd=tmp_path, capture_output=True, text=True,
                          encoding="utf-8", timeout=300)
    assert done.returncode == 0, done.stdout + done.stderr
    document = json.loads(out.read_text(encoding="utf-8"))
    assert document["harness_c2"]["gains_preset"] == "v5_A"
    assert "gains_preset" not in document["harness_ind"]
    assert subprocess.run(command, cwd=tmp_path, capture_output=True, timeout=300).returncode == 2
    bad = _chrono_result(tmp_path, {**document["harness_c2"], "model": "full"})
    mismatch = subprocess.run([*command[:-1], str(tmp_path / "x.json"), "--chrono-result",
                               str(bad)], cwd=tmp_path, capture_output=True, timeout=300)
    assert mismatch.returncode == 1 and not (tmp_path / "x.json").exists()


# --- 2.2 record location ------------------------------------------------------------------------
def _record(folder: Path, name: str, tag: str) -> None:
    imua_records.write_record(folder, name, {"t_s": np.zeros(1)}, {"controller_tag": tag})


def test_locate_and_check_records(tmp_path) -> None:
    result = tmp_path / "u3" / "u3_slope_V0.json"
    own = {"imua_record_file": "k_C2_0123456789ab.npz"}
    _record(imua_records.record_dir_of(result), own["imua_record_file"], "final_C4G2_LAS_K1_IMUA")
    path = imua_records.locate_record(result, own)
    assert path == tmp_path / "u3" / "u3_slope_V0_imua" / own["imua_record_file"]
    assert imua_records.record_status(path, "final_C4G2_LAS_K1_IMUA") == "complete"
    assert imua_records.record_status(path, "final_C4G2_LAS_K1") == "tag_mismatch"
    h1 = tmp_path / "run_abc1234" / "h1_d1.jsonl"
    reused = {"imua_record_file": "D1_x_V0_e0.0_aaaaaaaaaaaa.npz",
              imua_records.RECORD_SOURCE_KEY: "h1_d1_imua"}
    assert imua_records.locate_record(result, reused) is None  # no H-1 path to resolve
    located = imua_records.locate_record(result, reused, h1_result_path=h1)
    assert located == tmp_path / "run_abc1234" / "h1_d1_imua" / reused["imua_record_file"]
    assert imua_records.record_status(located, "x") == "missing"
    assert imua_records.record_status(imua_records.locate_record(result, {}), "x") == (
        "keys_absent")
