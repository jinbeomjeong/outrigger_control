"""v5 paper A-type IMU in the Chrono T4 / T5 replay (P-8, ``chrono_t45_replay``).

An A-type record (``_IMUA`` tag and ``imu_sensor`` block) is rebuilt with the A-type outputs, so
its settings equal those of the A-type controller; a full-IMU record is rebuilt as before;
broken A-type records, ``_IMUAR`` and the study tags are refused. The harness T4h replay
(``t4h_replay``) still refuses ``_IMUA`` (not part of P-8).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

from outrigger_sim.control.c2 import C2Config, C2Controller, C2Geometry
from outrigger_sim.params import load_params

COUPLED = Path(__file__).resolve().parents[2] / "04_scripts" / "04_hydraulic" / "coupled"
if str(COUPLED) not in sys.path:
    sys.path.insert(0, str(COUPLED))

import chrono_t45_replay as t45  # noqa: E402
import imu_a_harness as imu  # noqa: E402

V5_A = imu.ImuSetting("inclinometer", "v5_A")


@pytest.fixture(scope="module")
def geometry() -> C2Geometry:
    return C2Geometry.from_params(load_params())


def _chrono_result(tag: str, imu_sensor: dict | None) -> dict:
    """The parts of a Chrono ``result.json`` that ``run_config`` reads (LAS-b on)."""
    meta: dict = {"two_pressure": {"settings": {}},
                  "liftoff_approach_slow": {"settings": {"enable": True}}}
    if imu_sensor is not None:
        meta[imu.RECORD_KEY] = json.loads(json.dumps(imu_sensor))
    return {"controller_tag": tag, "controller_meta": meta}


def test_an_a_type_record_is_rebuilt_as_the_a_type_controller(geometry) -> None:
    from outrigger_sim.control.r5_fallback_replay import monitor_setting_differences

    config = t45.run_config(_chrono_result("final_C4G2_LAS_K1_IMUA", V5_A.to_meta()))
    assert config.imu_outputs == "attitude"
    plain = t45.run_config(_chrono_result("final_C4G2_LAS_K1", None))
    assert str(plain.imu_outputs) == "full"
    recorded_meta = C2Controller(geometry, V5_A.controller_config(plain)).meta()
    assert monitor_setting_differences(recorded_meta, config, geometry)[0] == []
    # the settings check is effective: the plain rebuild of an A-type record differs
    assert monitor_setting_differences(recorded_meta, plain, geometry)[0]


def test_a_full_imu_record_is_rebuilt_as_before() -> None:
    from outrigger_sim.chrono.fallback_ratio import with_engine_fallback_ratio

    result = _chrono_result("final_C4G2_P3_LAS_K1", None)
    assert t45.a_type_setting(result, "x") is None
    expected, _ = with_engine_fallback_ratio(
        C2Config().with_10hz_d1(liftoff_approach_slow=True, flat_soil_margin_order_gate=True),
        "L2b_NSC")
    assert t45.run_config(result) == expected


def test_the_expect_controller_tag_also_marks_an_a_type_record() -> None:
    result = _chrono_result("final_C4G2_LAS_K1", V5_A.to_meta())
    del result["controller_tag"]
    result["c2_setup"] = {"expect_controller": {"name": "final_C4G2_LAS_K1_IMUA"}}
    assert t45.a_type_setting(result, "x") == V5_A


@pytest.mark.parametrize(
    ("tag", "block"),
    [
        ("final_C4G2_LAS_K1_IMUA", None),  # tag without the block
        ("final_C4G2_LAS_K1", V5_A.to_meta()),  # block without the tag
        ("final_C4G2_LAS_K1_IMUA", {**V5_A.to_meta(), "attitude_ki": 0.005}),  # other gains
        ("final_C4G2_LAS_K1_IMUA", {**V5_A.to_meta(), "gains_preset": "x"}),
        ("final_C4G2_LAS_K1_IMUA", {**V5_A.to_meta(), "model": "full"}),
        ("final_C4G2_LAS_K1_IMUAR", V5_A.to_meta()),  # attitude + rate stays refused
        ("final_C4G2_LAS_K1_IMUATT-A", None),
        ("final_C4G2_LAS_K1_IDEAL-x", None),
    ],
)
def test_broken_a_type_and_study_records_are_refused(tag, block) -> None:
    with pytest.raises(t45.IdealRecordError):
        t45.run_config(_chrono_result(tag, block))


def test_the_harness_t4h_replay_still_refuses_imua() -> None:
    import t4h_replay

    with pytest.raises(t4h_replay.IdealRecordError):
        t4h_replay.reject_ideal_record({"controller_tag": "final_C4G2_P3_LAS_K1_IMUA"}, "x")
