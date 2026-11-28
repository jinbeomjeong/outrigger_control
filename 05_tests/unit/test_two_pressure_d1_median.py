"""C-m of ``control/two_pressure`` (436.9 edition 9 design, ``06_analysis/02_control/j_p3_cause/
ed9_design/control_d1_rule/report.md`` 3.1 and 8): a D1'' head step is unexplained only when
``|r_j - r_{j-1}|`` and ``|r_j - med(r_{j-1}, r_{j-2}, r_{j-3})|`` both reach the threshold.

Synthetic cases (the report 8 list): the false FAULT of three samples (one outlier reference),
a persistent sensor jump and a one-sample spike faulted in their own period, the ``k+2`` form
that defeats the two-period rule C-d, the fallback with fewer than three references, the
reference residuals taken with this period's ``M_eff``, and the switch off bit for bit against
the run commit C8 module (``git show``).
"""

from __future__ import annotations

import copy
import importlib.util
import json
import pickle
import subprocess
import sys
from collections import deque
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from outrigger_sim.control.two_pressure import (
    D1_MEDIAN_REFERENCES,
    StepReason,
    TwoPressureMonitor,
    TwoPressureSettings,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_two_pressure_d1_imu as d1  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RUN_COMMIT_C8 = "56849248371b4916e2fe683265e7abffdd6fb8d7"
MODULE_PATH = "03_src/outrigger_sim/control/two_pressure.py"
BAR = d1.BAR
FL, FR, RL, RR = d1.FL, d1.FR, d1.RL, d1.RR
OUTLIER_N = -100e3
"""The lift-off instant sample: the four-leg sum 100 kN low for one 10 Hz reading (the 10 ms
IMU mean does not see it; ``aa_cause_analysis.md`` 2: -55 .. -84 kN)."""
MEDIAN_STEP = f"INFO_PRESSURE_STEP:FR:head:{StepReason.IMU_RESIDUAL_MEDIAN}"


def _monitor(*, check: bool, **changes) -> TwoPressureMonitor:
    return d1._monitor(imu_residual_median_check=check, **changes)


def _spread(sum_change_N: float) -> np.ndarray:
    """A sum change spread evenly over the four legs (every head change below 100 bar)."""
    return np.full(4, sum_change_N / 4.0)


def _bench(*, check: bool, load_N=d1.HEAVY_LOAD_N, references: int = 2) -> d1._Bench:
    """READY stay (``M_eff``), then ``references`` quiet lifted periods."""
    bench = d1._Bench(_monitor(check=check))
    bench.ready_stay(load_N=load_N)
    for _ in range(references):
        bench.read(*d1._pressures(load_N))
    return bench


def _false_fault_form(bench: d1._Bench, load_N=d1.HEAVY_LOAD_N) -> None:
    """Period j-1: the outlier reading; period j: back, with 146 kN moved FL -> FR (FR head
    +110 bar, plus the return from the outlier: a 129 bar candidate, FL -91 bar none)."""
    bench.read(*d1._pressures(load_N + _spread(OUTLIER_N)))
    moved_N = 110.0 * BAR * d1.HEAD_AREA[FR]
    bench.read(*d1._pressures(load_N + np.array([-moved_N, moved_N, 0.0, 0.0])))


# --- the false FAULT (report 2.2) ----------------------------------------------------------------


def test_false_fault_of_three_samples_is_explained_by_the_median() -> None:
    off = _bench(check=False)
    _false_fault_form(off)
    assert off.monitor.head_fault_legs == [FR]  # C0: |r_j - r_{j-1}| = 100 kN >= 85.5 kN
    on = _bench(check=True)
    _false_fault_form(on)
    assert on.monitor.head_fault_legs == []
    assert d1._steps(on.names) == [MEDIAN_STEP]
    assert "INFO_HEAD_PRESSURE_FAULT_REASON:FR:D1_step" not in on.names


def test_fewer_than_three_references_fall_back_to_the_last_period_rule() -> None:
    """One quiet lifted period plus the outlier = two references: C0, the FAULT stays (the
    READY stay itself is lifted, so a period on the ground starts the count)."""
    on = _bench(check=True, references=0)
    on.read(*d1._pressures(d1.HEAVY_LOAD_N), lifted=False)
    on.read(*d1._pressures(d1.HEAVY_LOAD_N))
    _false_fault_form(on)
    assert len(on.monitor._d1_reference_pairs) == D1_MEDIAN_REFERENCES  # j joined after
    assert on.monitor.head_fault_legs == [FR]


def test_a_period_on_the_ground_breaks_the_references() -> None:
    on = _bench(check=True)
    on.read(*d1._pressures(d1.HEAVY_LOAD_N), lifted=False)  # crawler down (or re-contact hold)
    assert len(on.monitor._d1_reference_pairs) == 0
    on.read(*d1._pressures(d1.HEAVY_LOAD_N))
    _false_fault_form(on)
    assert on.monitor.head_fault_legs == [FR]  # two references only: C0


# --- real sensor faults keep their period (report 3.2) --------------------------------------------


@pytest.mark.parametrize("jump_bar", [150.0, -150.0, 100.5, -100.5])
def test_persistent_jump_is_a_fault_in_its_own_period(jump_bar) -> None:
    on = _bench(check=True, references=3)
    head, rod = d1._pressures(d1.HEAVY_LOAD_N)
    head[RL] += jump_bar * BAR
    on.read(head, rod)
    assert on.monitor.head_fault_legs == [RL]
    assert "INFO_HEAD_PRESSURE_FAULT_REASON:RL:D1_step" in on.names


def test_one_sample_spike_is_a_fault_in_its_own_period() -> None:
    on = _bench(check=True, references=3)
    head, rod = d1._pressures(d1.HEAVY_LOAD_N)
    spiked = head.copy()
    spiked[FL] += 150.0 * BAR
    on.read(spiked, rod)
    assert on.monitor.head_fault_legs == [FL]
    on.read(head, rod)
    assert on.monitor.head_fault_legs == [FL]


def test_k_plus_2_form_that_defeats_c_d_is_still_a_fault() -> None:
    """r_{j-2} is the outlier; at j a real RL jump brings r back to it. The two-period rule
    C-d (``|r_j - r_{j-2}|``) would explain it; the median of (0, -100 kN, 0) does not."""
    on = _bench(check=True, references=2)
    on.read(*d1._pressures(d1.HEAVY_LOAD_N + _spread(OUTLIER_N)))  # j-2
    on.read(*d1._pressures(d1.HEAVY_LOAD_N))  # j-1
    head, rod = d1._pressures(d1.HEAVY_LOAD_N)
    jump_Pa = OUTLIER_N / d1.HEAD_AREA[RL]  # -105 bar: r_j = r_{j-2}
    head[RL] += jump_Pa
    pairs = on.monitor._d1_reference_pairs
    mass_kg = on.monitor.d1_imu_mass_kg()
    r_two_before = pairs[1][0] - mass_kg * pairs[1][1]
    on.read(head, rod)
    r_now = on.monitor._d1_reference_pairs[-1][0] - mass_kg * d1.GRAVITY_M_S2
    assert abs(r_now - r_two_before) < 1.0  # C-d would see no change
    assert on.monitor.head_fault_legs == [RL]


# --- the reference residuals use this period's M_eff ----------------------------------------------


def test_references_are_recomputed_with_this_periods_mass() -> None:
    monitor = _monitor(check=True)
    monitor._d1_reference_pairs = deque([(700e3, 9.7), (690e3, 9.9), (705e3, 9.8)],
                                        maxlen=D1_MEDIAN_REFERENCES)
    for mass_kg in (70e3, 72e3):
        references = [sum_N - mass_kg * f_z for sum_N, f_z in monitor._d1_reference_pairs]
        expected = abs(1e3 - float(np.median(references)))
        assert monitor._median_residual_change_N(1e3, mass_kg) == expected
    assert monitor._median_residual_change_N(1e3, 70e3) != monitor._median_residual_change_N(
        1e3, 72e3)


def test_median_is_none_when_off_or_short() -> None:
    off = _monitor(check=False)
    assert off._median_residual_change_N(0.0, 70e3) is None
    on = _monitor(check=True)
    assert on._median_residual_change_N(0.0, 70e3) is None  # no references yet


# --- settings, meta, reset and pickles -----------------------------------------------------


def test_class_default_is_off_and_the_meta_key_appears_only_when_on() -> None:
    assert TwoPressureSettings().imu_residual_median_check is False
    assert "imu_residual_median_check" not in TwoPressureSettings().to_meta()
    on = replace(TwoPressureSettings(), imu_residual_median_check=True)
    assert on.to_meta()["imu_residual_median_check"] is True
    json.dumps(on.to_meta())


def test_reset_empties_the_references() -> None:
    on = _bench(check=True, references=3)
    assert len(on.monitor._d1_reference_pairs) == D1_MEDIAN_REFERENCES
    on.monitor.reset()
    assert "_d1_reference_pairs" not in vars(on.monitor)
    assert on.monitor._d1_reference_pairs is None


def test_settings_pickled_before_c_m_read_off() -> None:
    state = dict(TwoPressureSettings().with_r8_period().__dict__)
    del state["imu_residual_median_check"]
    old = object.__new__(TwoPressureSettings)
    old.__dict__.update(state)
    restored = pickle.loads(pickle.dumps(old))
    assert restored.imu_residual_median_check is False
    assert "imu_residual_median_check" not in restored.to_meta()


def test_monitor_pickled_before_c_m_runs_and_keeps_references_with_new_settings() -> None:
    bench = _bench(check=False)
    old = copy.deepcopy(bench.monitor)
    assert "_d1_reference_pairs" not in vars(old)
    restored = pickle.loads(pickle.dumps(old))
    restored.refresh_settings(replace(restored.settings, imu_residual_median_check=True))
    later = d1._Bench(restored, t_s=bench.t_s)
    later.read(*d1._pressures(d1.HEAVY_LOAD_N))
    assert len(restored._d1_reference_pairs) == 1


def test_no_state_is_created_while_off() -> None:
    off = _bench(check=False, references=3)
    _false_fault_form(off)
    assert "_d1_reference_pairs" not in vars(off.monitor)


# --- switch off = the run commit C8 module, bit for bit ------------------------------------


def _c8_module():
    """``two_pressure.py`` of C8 as a module of its own (``git show``)."""
    text = subprocess.run(["git", "-C", str(ROOT), "show", f"{RUN_COMMIT_C8}:{MODULE_PATH}"],
                          capture_output=True, text=True, encoding="utf-8", check=True,
                          timeout=120).stdout
    spec = importlib.util.spec_from_loader("two_pressure_c8", loader=None)
    module = importlib.util.module_from_spec(spec)
    sys.modules["two_pressure_c8"] = module
    exec(compile(text, f"{RUN_COMMIT_C8}:{MODULE_PATH}", "exec"), module.__dict__)  # noqa: S102
    return module


def _script(monitor) -> tuple[list[str], list, dict]:
    """A scripted run with the false-FAULT form, a bounce, a regain and a sensor jump."""
    bench = d1._Bench(monitor)
    bench.ready_stay(load_N=d1.HEAVY_LOAD_N)
    for _ in range(3):
        bench.read(*d1._pressures(d1.HEAVY_LOAD_N))
    _false_fault_form(bench)
    rng = np.random.default_rng(11)
    forces = []
    for _ in range(20):
        load_N = d1.HEAVY_LOAD_N * (1.0 + rng.normal(0.0, 0.05))
        out = monitor.read(bench.t_s, *d1._pressures(load_N), d1.STILL, False, 2e3,
                           stroke_m=np.full(4, d1.STROKE_M),
                           imu_specific_force_z_m_s2=d1.GRAVITY_M_S2 * (1 + rng.normal(0, .02)),
                           is_crawler_lifted=True)
        bench.t_s += d1.PERIOD_S
        bench.names += [name for name, _ in monitor.pop_events()]
        forces.append([list(out.nominal), list(out.lower), list(out.upper)])
    head, rod = d1._pressures(d1.HEAVY_LOAD_N)
    head[RL] += 150.0 * BAR
    bench.read(head, rod)
    return bench.names, forces, monitor.meta()


def test_switch_off_is_the_c8_module_bit_for_bit() -> None:
    c8 = _c8_module()
    settings_c8 = c8.TwoPressureSettings().with_r8_period()
    old = c8.TwoPressureMonitor(d1.HEAD_AREA, d1.ANNULUS, d1.V_MAX, d1.F_MIN_N, d1.PERIOD_S,
                                settings=settings_c8, stroke_max_m=0.70)
    new = _monitor(check=False)
    old_names, old_forces, old_meta = _script(old)
    new_names, new_forces, new_meta = _script(new)
    assert "INFO_HEAD_PRESSURE_FAULT_REASON:FR:D1_step" in new_names  # the form did fault
    assert new_names == old_names
    assert new_forces == old_forces
    assert json.dumps(new_meta, sort_keys=True, default=str) == json.dumps(
        old_meta, sort_keys=True, default=str)


def test_switch_on_changes_only_a_run_with_a_d1_step_fault() -> None:
    """P9-D1-2 premise: a run without a D1'' ``D1_step`` FAULT is the same with C-m on (the
    median explains only what C0 left unexplained)."""
    def quiet_script(check: bool):
        bench = d1._Bench(_monitor(check=check))
        bench.ready_stay(load_N=d1.HEAVY_LOAD_N)
        d1._bounce(bench)
        for _ in range(5):
            bench.read(*d1._pressures(d1.HEAVY_LOAD_N))
        return bench.names, bench.monitor.head_fault_legs

    assert quiet_script(True) == quiet_script(False)
