"""B5 baseline comparison (paper v4 review B5, paper section 4.10): C2 vs. ablation vs. IND.

Runs the project C2 (R8 preset of the reduced S9 harness), an ablation of it and an
"industry-style" baseline on the reduced closed-loop harness (``s9_soil_closed_loop.run_case``,
no Chrono), with one set of truth metrics for every controller. Moved from the control-expert
prototype (scratchpad ``b5_run.py``, 2026-10-30); same CLI, same cases, same command hashes.

Controllers (``--controllers``):
  C2    project preset ``cl.preset_config(COMBINED, imu, reapproach)`` = ``with_10hz_d1`` minus
        CHECK / zero calibration / REANCHOR / target check (the harness preset of every S9
        study).
  ABL   C2 with the soil response (U-S9-C1, incl. the P-S8-28 LOC anchor) and P-S8-28..35 off:
        lift_stroke_guard, stroke-end re-ground entry, twist_completion_relax,
        pre_loc_lift_pause, slope_clearance_margin, liftoff_window_reapproach, loc_revoke,
        diff_sink back to their (off) defaults. Config switches only. The final-controller
        switches of spec 429.11 are set off explicitly (``lift_stroke_guard.soil_stop`` False =
        no P-S8-36 SGS, ``slope_clearance_margin.flat_soil_margin_m`` 0 = no R4), so ABL stays
        the soil-response-off baseline whatever the preset defaults are.
  ABL28 attribution run: ABL with the soil response back on (LOC anchor off); LAS-b as C2
        (``require_soil_response`` True).
  IND   industry-style baseline on ``control/c8.py`` (C8 skeleton, comparison doc 7.2 alt. 1):
        pressure-threshold touchdown (1.5 F_min), four legs extended together to the
        stroke-based crawler clearance 50 mm, highest-leg attitude trim (P on the height
        deficit), pressure-threshold re-ground (1.5 F_min). No load distribution, no probe,
        no combined judge, no soil response. Harness parity with C2: 10 Hz, output one period
        late (d = 1), increment limit 0.25 v_max per period (ramp 0.4 s), attitude low-pass
        0.8 s x 2 on the 10 ms IMU samples (:class:`IndustryC8`, :class:`HarnessIndustry`).
        SGS and R4 are C2 config switches; IND has neither (meta ``controller_settings``
        None).
  IND_LAS  IND + a head-force lift-off approach slowdown in the C8 LIFT phase (record-only
        attribution column of U-6, spec 436.9.4, :class:`IndustryC8Las`); not in the
        ``--controllers`` default.
The C2 / ABL / IND values of these switches go into every record and the result meta
(``controller_settings``).

Cases (``--cases``): ids of ``CASES`` below, ``all`` (= ``CASES``), ``wide`` (every slope-suite
id as ``S|<id>`` and every g6-suite key as ``G|<key>``, harness defaults) or ``oos`` (the 100
out-of-sample cases ``b5_oos_cases.OOS_CASES``: ``X|<soil>|<pad>|<level>|<roll>,<pitch>|Fs<f>``
on the slope harness, ``G|g6x|...`` on the g6 harness), comma separated. An ``X|`` id is built
as ``SlopeCase(group="X")`` with its settle-table row; a soil case without a row is rejected
unless ``--allow-no-settle-row`` (run uncorrected) or ``--skip-no-settle-row`` (left out).
Out-of-sample ids must not repeat a study-1 (177) or G6 (116) harness key (ValueError).
``--official`` adds the official judgement of the same run (``b5_official.py``): the R2DS path
(slope: judge_case + settle check v2; g6: r72 gates + the G6-7 demotion), the C2 event rows NA
for IND; fields ``official_verdict``, ``official_verdict_strict`` (NA = failed),
``official_failed_rows``, ``official_flags``, ``official_na_rows``.
Harness paths:
  slope  s9_soil_slope cases (settle table hook_harness attached), as the slope suite
  g6     r72 per-pad soil (one weak pad), as the g6 suite; the record keeps ``soil_model`` and
         ``r72_path``, and a weak-pad case built without the per-pad soil is an error
         (spec 429.11.1, as r79)
  Extra keys: ``fs_kN`` override, ``event`` = (leg, depth m, duration s, delay after READY s)
  floor drop injected through ``plant.goff`` (rigid floor of the slope harness only; a soil
  case with an event is rejected), ``hold_s`` READY hold.

Truth metrics (identical for every controller): READY, FAULT, end attitude, min true F_cyl
after the crawler lift-off and after READY with the time below F_min (10 Hz windows of the
1 ms minimum), crawler load at / after READY, false LOC (LOC period crawler >= 0.01 W),
all-node crawler floor clearance at READY, max head-equivalent pressure (oil-column force /
A_head, 1 ms, moving and locked), max motor stroke.

Usage (dynamics-dev, numba; PowerShell):
  conda run -n dynamics-dev python -I b5_baseline_compare.py run --cases A1-rigid \
      --controllers C2 --workers 1 --affinity 0x00000002 --out smoke.json
  python -I b5_baseline_compare.py run --cases oos --controllers C2,ABL,IND --official \
      --workers 4 --affinity 0x0F000000 --out 06_analysis/02_control/s9/rev84/b5_oos.json
  python -I b5_baseline_compare.py list
Paper v5 U-6 (``u3_u6_rerun_rules.md`` 1, 3): ``--v5-setting VB`` runs C2 / ABL / IND on the VB
plant (``04_hydraulic/coupled/v5_rerun.py``; the ③ bound on C2 only, tags since the LAS-b
switch ``final_C4G2_P3_LAS``, ``ABL_LAS`` (ABL + LAS-b without S1, end ``zone``, spec 436.9.4)
and ``IND`` (no LAS-b), ``u3_u6_rerun_rules_rev2.md`` 1), ``--ids-from <v4 json> [--pad B]``
keeps exactly the stored cases of ``--cases``; the default ``--out`` is then
``06_analysis/02_control/v5_rerun/las/u6_b5_<label>_VB.json`` (LAS-tag runs, rules rev2 1 #9).
``--controllers IND_LAS`` alone is the record-only column of rules rev2 3
(:class:`IndustryC8Las`, spec 436.9.4); it needs ``--v5-setting`` and its default ``--out`` is
``06_analysis/02_control/v5_rerun/las/u6_b5_<label>_VB_IND_LAS.json``. With ``--v5-setting`` an
existing output needs ``--overwrite``; a file directly in ``v5_rerun/`` (pre-switch) is never
written (``v5_rerun.check_out_path``).
``--out`` defaults to ``06_analysis/02_control/s9/rev84/b5_<main|wide|oos|cases>.json``. Table and
figure: ``b5_baseline_table.py`` and ``b5_baseline_figure.py``. Units SI unless the key says
otherwise (mm, kN, bar, deg, s).
"""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import math
import os
import sys
import time
import traceback
from dataclasses import asdict, dataclass, replace
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("MKL_THREADING_LAYER", "TBB")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
S9_DIR = ROOT / "04_scripts" / "03_control" / "s9"
S8_DIR = ROOT / "04_scripts" / "03_control" / "s8"
for _path in (ROOT / "03_src", S9_DIR, S8_DIR):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import b5_oos_cases as oos  # noqa: E402

from outrigger_sim.control import c8  # noqa: E402
from outrigger_sim.control.c2 import (  # noqa: E402
    LIFTOFF_SLOW_END_EVENT,
    LIFTOFF_SLOW_EVENT,
    LIFTOFF_SLOW_TIME_TOLERANCE_S,
    R8_LAS_LIGHT_LEG_FRACTION_OF_F_MIN,
    R8_LAS_MAX_S,
    R8_LAS_OFF_PERIODS,
    R8_LAS_RHO_ON,
    R8_LAS_SLOW_MEAN_FRACTION,
    R8_LAS_SUM_OFF_FRACTION_W,
    R8_LAS_SUM_ON_FRACTION_W,
    C2Phase,
    _SoilState,
    diagonal_deficit_ratio,
)
from outrigger_sim.control.two_pressure import BODY_MASS_WITHOUT_YAML_KG  # noqa: E402
from outrigger_sim.sensors.attitude import AttitudeEstimator, CascadedLowPass  # noqa: E402
from outrigger_sim.sensors.imu import STANDARD_GRAVITY_M_S2  # noqa: E402
from outrigger_sim.signals import Command  # noqa: E402

SETTLE_TABLE_PATH = ROOT / "06_analysis" / "00_dynamics" / "slope_crawler_settle.json"
DEFAULT_OUT_DIR = ROOT / "06_analysis" / "02_control" / "s9" / "rev84"
CONTROLLERS = ("C2", "ABL", "IND", "ABL28", "IND_LAS")
DEFAULT_CONTROLLERS = ("C2", "ABL", "IND", "ABL28")
"""``--controllers`` default (the set before IND_LAS; IND_LAS is asked for by name)."""
INDUSTRY_CONTROLLERS = ("IND", "IND_LAS")
"""C8-skeleton controllers (``b5_official`` ``is_industry``)."""
LEGS = ("FL", "FR", "RL", "RR")
RIGID_SOIL = "rigid"
LOC_EVENT = "crawler_liftoff_confirmed"
FALSE_LOC_WEIGHT_FRACTION = 0.01
RUT_MIN_MM = 25.0
ATT_TOL_DEG = 0.2
STROKE_GATE_MM = 684.8
PA_PER_BAR = 1e5
MOVING_SPEED_EPS = 1e-6
"""Command or valve magnitude above which a 1 ms chunk counts as moving (pressure split)."""
TIME_EPS_S = 1e-9

# IND harness parity with the C2 preset (module docstring)
IND_PERIOD_S = 0.1
IND_OUTPUT_RAMP_S = 0.4
"""0 -> v_max in 0.4 s at 10 Hz = increment limit 0.25 v_max per period."""
IND_ATTITUDE_TIME_CONSTANT_S = 0.8
IND_ATTITUDE_STAGES = 2
IMU_SAMPLE_PERIOD_S = 0.01

CASES: dict[str, dict] = {
    # A1 ground type (flat, top, pad B, F_s 4 kN)
    "A1-rigid": {"harness": "slope", "src": "H5|rigid|B|top|flat"},
    "A1-G1": {"harness": "slope", "src": "H1|G1|B|top|flat"},
    "A1-J1": {"harness": "slope", "src": "H1|J1|B|top|flat"},
    "A1-J2": {"harness": "slope", "src": "H1|J2|B|top|flat"},
    # A2 slope
    "A2-rigid-roll4.4": {"harness": "slope", "src": "H5|rigid|B|top|roll_pos"},
    "A2-J1B-roll0.75": {"harness": "slope", "src": "H3|J1|B|top|roll_pos@k0.75"},
    "A2-J1B-nd0.75": {"harness": "slope", "src": "H3|J1|B|top|nose_down@k0.75"},
    "A2-J1B-edge0.75": {"harness": "slope", "src": "H3|J1|B|top|edge_nd@k0.75"},
    # A3 one weak pad (G6)
    "A3-G1+J1@RR": {"harness": "g6", "src": "g6|G1+J1@RR|top|Fs4"},
    "A3-G1+J1@FL": {"harness": "g6", "src": "g6|G1+J1@FL|top|Fs4"},
    # A4 floor drop under RR after READY (G4-like: 11.5 mm in 2 s), rigid flat
    "A4-G4RR-Fs0": {"harness": "slope", "src": "H5|rigid|B|top|flat", "fs_kN": 0.0,
                    "event": ("RR", 0.0115, 2.0, 2.0), "hold_s": 30.0},
    "A4-G4RR-Fs8": {"harness": "slope", "src": "H5|rigid|B|top|flat", "fs_kN": 8.0,
                    "event": ("RR", 0.0115, 2.0, 2.0), "hold_s": 30.0},
    # B1 auger (pair with A1-J2)
    "B1-J2B-bottom": {"harness": "slope", "src": "H2|J2|B|bottom|flat"},
    # B2 seal friction (pair with A1-rigid F_s 4)
    "B2-rigid-Fs0": {"harness": "slope", "src": "H5|rigid|B|top|flat", "fs_kN": 0.0},
    "B2-rigid-Fs8": {"harness": "slope", "src": "H5|rigid|B|top|flat", "fs_kN": 8.0},
    # B3 pad (pair with A1-J1)
    "B3-J1A": {"harness": "slope", "src": "H1|J1|A|top|flat"},
}
CASE_DISPLAY_NAMES: dict[str, str] = {
    "A1-rigid": "강체 평지",
    "A1-G1": "G1 평지",
    "A1-J1": "J1 평지",
    "A1-J2": "J2 평지",
    "A2-rigid-roll4.4": "강체 좌우 4.4°",
    # floor angles of the src, k x direction limit of s9_soil_slope.SLOPES_DEG (k = 0.75)
    "A2-J1B-roll0.75": "J1 좌우 3.3°",
    "A2-J1B-nd0.75": "J1 앞내림 2.4°",
    "A2-J1B-edge0.75": "J1 모서리 1.65°·1.2°",
    "A3-G1+J1@RR": "G1+J1 연약부 RR",
    "A3-G1+J1@FL": "G1+J1 연약부 FL",
    "A4-G4RR-Fs0": "RR 침하 사건 F_s 0",
    "A4-G4RR-Fs8": "RR 침하 사건 F_s 8",
    "B1-J2B-bottom": "J2 오거 하단",
    "B2-rigid-Fs0": "강체 F_s 0",
    "B2-rigid-Fs8": "강체 F_s 8",
    "B3-J1A": "J1 패드 A",
}
"""Short display names of the table cases for the paper table and figure (user decision
2026-10-30). Slopes are floor angles (edge: roll·pitch); F_s is the seal friction in kN.
Plain text: :func:`case_display_name` writes F_s as math for LaTeX and matplotlib. The table
and the figure list the cases in ``CASES`` order."""
SEAL_FRICTION_TEXT = "F_s"
SEAL_FRICTION_MATH = "$F_s$"
WIDE_PREFIX = {"S|": "slope", "G|": "g6"}
"""Wide set (``--cases wide``): every slope-suite id as ``S|<id>`` (177) and every g6-suite key
as ``G|<key>`` (116), harness defaults (no override, no event)."""
WEAK_PAD_SOIL_SEPARATOR = "+"
"""g6 soil string ``<base>+<weak>@<leg>``: one weak pad."""
R72_PATH_ENV = "R72_PATH"
OOS_FIELDS_BEFORE_PITCH = 4
"""``|`` count of an ``X|`` id cut at the comma of its angles
(``X|<soil>|<pad>|<level>|<roll>``)."""

_RUN: dict = {}
"""Per-worker state of the running case (controller, hooks, logs); one job per process."""


# ------------------------------------------------------------------------------------- cases
def case_display_name(case_id: str, *, as_math: bool = False) -> str:
    """Display name of a table case, F_s as ``$F_s$`` when ``as_math`` (LaTeX, matplotlib).

    Raises:
        KeyError: ``case_id`` is not a table case.
    """
    name = CASE_DISPLAY_NAMES[case_id]
    if as_math:
        return name.replace(SEAL_FRICTION_TEXT, SEAL_FRICTION_MATH)
    return name


def case_group(case_id: str) -> str:
    """Independent-variable symbol of a table case (``"A2-J1B-nd0.75"`` -> ``"A2"``)."""
    return case_id.split("-")[0]


def check_event_allowed(case_id: str, spec: dict) -> None:
    """Reject a floor-drop event outside the rigid floor of the slope harness.

    The event moves ``plant.goff``, the offset of the rigid floor; a soil floor ignores it, so
    the run would silently have no event.

    Raises:
        ValueError: ``spec`` has an ``event`` and is not a rigid slope-harness case.
    """
    if "event" not in spec:
        return
    soil = spec["src"].split("|")[1] if spec["harness"] == "slope" else None
    if soil != RIGID_SOIL:
        raise ValueError(f"{case_id}: a floor-drop event needs the rigid floor of the slope "
                         f"harness, got harness {spec['harness']!r} src {spec['src']!r}")


def case_spec(case_id: str) -> dict:
    """Case spec of a table id, a wide-set id (``S|...`` / ``G|...``) or an out-of-sample
    slope id (``X|...``, src = the id itself, parsed).

    Raises:
        KeyError: Unknown case id.
        ValueError: The case has a floor-drop event on a soil floor, or a malformed ``X|`` id.
    """
    if case_id in CASES:
        spec = CASES[case_id]
    elif case_id.startswith(oos.OOS_SLOPE_PREFIX):
        oos.parse_slope_case(case_id)
        spec = {"harness": "slope", "src": case_id}
    else:
        spec = _wide_case_spec(case_id)
    check_event_allowed(case_id, spec)
    return spec


def settle_row_problems(case_ids: list[str], settle_rows: dict, *,
                        allow_no_settle_row: bool) -> dict[str, str]:
    """``{case id: reason}`` of the ``X|`` soil ids without a settle-table row."""
    problems = {}
    for case_id in case_ids:
        if not case_id.startswith(oos.OOS_SLOPE_PREFIX):
            continue
        try:
            oos.slope_case_payload(case_id, settle_rows, allow_no_settle_row=allow_no_settle_row)
        except oos.NoSettleRowError as exc:
            problems[case_id] = str(exc)
    return problems


def check_oos_overlap(case_ids: list[str]) -> None:
    """Out-of-sample ids against study 1 (177) and the G6 screen (116).

    Raises:
        ValueError: An out-of-sample id repeats an in-sample harness key or another id.
    """
    oos_ids = [case_id for case_id in case_ids if oos.is_oos_id(case_id)]
    if not oos_ids:
        return
    import s9_soil_slope as slope

    with _argv_as_root():
        import r72_g6_screen as g6
    g6_keys = g6.all_jobs("all") + g6.all_jobs("rigid_all")
    oos.check_no_overlap(oos_ids, oos.in_sample_keys(slope.build_cases(), g6_keys))


def load_settle_rows() -> dict:
    """``hook_harness`` rows of the dynamics settle table."""
    return json.loads(SETTLE_TABLE_PATH.read_text(encoding="utf-8"))["hook_harness"]


def _wide_case_spec(case_id: str) -> dict:
    for prefix, harness in WIDE_PREFIX.items():
        if case_id.startswith(prefix):
            return {"harness": harness, "src": case_id[len(prefix):]}
    raise KeyError(case_id)


def wide_ids() -> list[str]:
    """Every slope-suite id (``S|``) and every g6-suite key (``G|``)."""
    import s9_soil_slope as slope

    ids = [f"S|{case.to_dict()['id']}" for case in slope.build_cases()]
    with _argv_as_root():
        import r72_g6_screen as g6
    ids += [f"G|{key}" for key in g6.all_jobs("all") + g6.all_jobs("rigid_all")]
    return ids


@contextlib.contextmanager
def _argv_as_root():
    """``r72_g6_screen`` reads the project root from ``sys.argv[1]`` at import time."""
    saved = sys.argv
    sys.argv = [saved[0] if saved else "", str(ROOT)]
    try:
        yield
    finally:
        sys.argv = saved


# ------------------------------------------------------------------------------- controllers
def ablation_config(c2, config):
    """C2 config with the soil response and P-S8-28 .. P-S8-35 off (switches only).

    The final-controller switches (spec 429.11: SGS ``soil_stop``, R4 ``flat_soil_margin_m``)
    are set off by value, not left to the settings defaults: the R8 preset turns them on.
    LAS-b stays as the preset has it (user decision 2026-11-08: ABL runs with LAS-b too); it
    starts without the soil response (``require_soil_response`` False), else it would never
    start in ABL. The pre-switch preset (``pre_las_preset_runner.py``) gives the ABL before it.
    The K1 order gate flag also stays as the preset has it (``las_k1_rules_adopt.md`` 9.2: tag
    ``ABL_LAS_K1``); with R4 off it never decides anything, so the commands do not change.
    """
    liftoff_slow = config.liftoff_approach_slow
    if liftoff_slow.enable:
        liftoff_slow = replace(liftoff_slow, require_soil_response=False)
    slope_margin = c2.SlopeClearanceMarginSettings(
        flat_soil_margin_m=0.0,
        flat_soil_margin_order_gate=config.slope_clearance_margin.flat_soil_margin_order_gate,
    )
    return replace(
        config,
        soil=c2.SoilResponseSettings(),
        lift_stroke_guard=c2.LiftStrokeGuardSettings(soil_stop=False),
        fault_reground=replace(config.fault_reground, stroke_end_entry=False),
        twist_completion_relax=c2.TwistCompletionRelaxSettings(),
        pre_loc_lift_pause=c2.PreLocLiftPauseSettings(),
        slope_clearance_margin=slope_margin,
        liftoff_window_reapproach=c2.LiftoffWindowReapproachSettings(),
        loc_revoke=c2.LocRevokeSettings(),
        diff_sink=c2.DiffSinkSettings(),
        liftoff_approach_slow=liftoff_slow,
    )


@dataclass(frozen=True)
class PhaseEvent:
    """Controller event in the shape ``run_case`` reads from ``ctrl.events``."""

    t_s: float
    name: str


class IndustryC8(c8.C8Controller):
    """C8 skeleton with the C2 harness parity: 10 Hz, ramp 0.4 s, 100 Hz attitude filter on
    the 10 ms IMU samples and the command output one period late (d = 1)."""

    def __init__(self, geometry, settings: c8.C8Settings | None = None) -> None:
        settings = settings or c8.C8Settings(period_s=IND_PERIOD_S,
                                             output_ramp_time_s=IND_OUTPUT_RAMP_S)
        super().__init__(geometry, settings)
        self._attitude = AttitudeEstimator(CascadedLowPass(
            IND_ATTITUDE_TIME_CONSTANT_S, IND_ATTITUDE_STAGES, IMU_SAMPLE_PERIOD_S))
        self.reset()

    def reset(self) -> None:
        super().reset()
        self._delayed_speeds_m_s = np.zeros(4)

    def _update_filters(self, measurements) -> None:
        """Run the attitude filter on every IMU sample of the period (C2 parity); attitude
        samples of an attitude-only IMU (the v5 paper A-type, P-6) go into the same low-pass
        as angles, in place of the tilt from the specific force."""
        attitudes = measurements.imu_attitude_samples_rad
        if attitudes is not None:
            for roll_rad, pitch_rad in attitudes:
                estimate = self._attitude.update_angles(measurements.t_s, roll_rad, pitch_rad)
            self._set_attitude(estimate)
            return
        samples = measurements.imu_specific_force_samples_m_s2
        if samples is None:
            samples = [measurements.specific_force_m_s2]
        for sample in samples:
            estimate = self._attitude.update(measurements.t_s, sample)
        self._set_attitude(estimate)

    def _set_attitude(self, estimate) -> None:
        """The filtered attitude of the period and the C8 completion filter on it."""
        self._roll_rad, self._pitch_rad = estimate.roll_rad, estimate.pitch_rad
        slow = self._completion_filter.update([estimate.roll_rad, estimate.pitch_rad])
        self._slow_roll_rad, self._slow_pitch_rad = float(slow[0]), float(slow[1])

    def update(self, measurements) -> Command:
        """Return the C8 command of the previous period (output delay d = 1)."""
        command = super().update(measurements)
        delayed = self._delayed_speeds_m_s
        self._delayed_speeds_m_s = np.array(command.leg_speed_m_s, float)
        return Command(t_s=measurements.t_s, leg_speed_m_s=delayed)


def industry_reference_weight_N(geometry) -> float:
    """``W_ref`` as ``C2Controller._reference_weight_N``: YAML superstructure mass x g."""
    mass_kg = geometry.superstructure_mass_kg
    if mass_kg is None:
        mass_kg = BODY_MASS_WITHOUT_YAML_KG
    return mass_kg * STANDARD_GRAVITY_M_S2


@dataclass(frozen=True)
class IndustryLiftoffSlowSettings:
    """IND_LAS head-force lift-off approach slowdown (spec 436.9.4; the C2 b0 thresholds).

    A record-only attribution column of U-6 (user decision Q1 = I-2), not LAS-b itself: the
    gates read the C8 LIFT phase and the C8 load estimate (head pressure x head area, which
    reads high by the seal friction while extending; not validated on IND).
    """

    enable: bool = True
    sum_on_fraction_W: float = R8_LAS_SUM_ON_FRACTION_W
    light_leg_fraction_of_F_min: float = R8_LAS_LIGHT_LEG_FRACTION_OF_F_MIN
    slow_mean_fraction: float = R8_LAS_SLOW_MEAN_FRACTION
    sum_off_fraction_W: float = R8_LAS_SUM_OFF_FRACTION_W
    off_periods: int = R8_LAS_OFF_PERIODS
    max_s: float = R8_LAS_MAX_S
    rho_on: float = R8_LAS_RHO_ON


IND_LAS_END_PHASE = "phase"
IND_LAS_END_SUM = "sum"
IND_LAS_END_TIME = "time"


@dataclass
class _IndustryLiftoffSlowState:
    """One run of :class:`IndustryC8Las` (meta reads all of it)."""

    is_armed: bool = True
    is_active: bool = False
    has_left_lift: bool = False
    has_lift_started: bool = False
    previous_rho: float | None = None
    start_s: float | None = None
    start_leg: int | None = None
    start_rho: float | None = None
    start_rho_prev: float | None = None
    sum_periods: int = 0
    end_s: float | None = None
    end_reason: str | None = None
    active_periods: int = 0
    scaled_periods: int = 0


class IndustryC8Las(IndustryC8):
    """IND + the head-force lift-off approach slowdown (IND_LAS, spec 436.9.4 table).

    In a C8 ``LIFT`` period whose command came from ``_lift`` (not the period that moves on to
    ``REGROUND``), once per run: ``sum L >= alpha W_ref``, ``min L < beta F_min``, ``rho >=
    rho_on`` and ``rho > rho_{k-1}`` (``c2.diagonal_deficit_ratio``; ``rho_{k-1}`` of the last
    LIFT period, cleared in any other period) and a mean command above ``gamma v_max`` start
    it; the command is scaled to that mean until ``phase`` (a period that is not such a LIFT
    period), ``sum`` (``off_periods`` active periods in a row at ``sum L >= alpha_end W_ref``)
    or ``time`` (``max_s``). An ending period keeps its command. The scale acts before the
    stroke-end clip, the 0.4 s ramp and the output delay d = 1. With ``enable`` False, or when
    it never starts, the commands are those of :class:`IndustryC8`.
    """

    def __init__(self, geometry, settings: c8.C8Settings | None = None,
                 slow: IndustryLiftoffSlowSettings | None = None) -> None:
        self.slow_settings = slow if slow is not None else IndustryLiftoffSlowSettings()
        super().__init__(geometry, settings)

    def reset(self) -> None:
        super().reset()
        self._slow = _IndustryLiftoffSlowState()
        self._pending_events: list[tuple[float, str]] = []

    def drain_events(self) -> list[tuple[float, str]]:
        """The slowdown events of the last update (``HarnessIndustry`` adds them after the
        ``ind_phase:*`` event of the same period)."""
        events, self._pending_events = self._pending_events, []
        return events

    def _phase_command(self, t_s, force_N, rod_stroke_m):
        phase_before = self.phase
        speeds = super()._phase_command(t_s, force_N, rod_stroke_m)
        if not self.slow_settings.enable:
            return speeds
        is_lift_step = phase_before is c8.C8Phase.LIFT and self.phase is c8.C8Phase.LIFT
        slow = self._slow
        slow.has_lift_started = slow.has_lift_started or phase_before is c8.C8Phase.LIFT
        if slow.has_lift_started and self.phase is not c8.C8Phase.LIFT:
            slow.has_left_lift = True
        if not is_lift_step:
            return self._outside_lift(float(t_s), speeds)
        return self._lift_step(float(t_s), np.asarray(force_N, float), speeds)

    def _outside_lift(self, t_s: float, speeds):
        """S2 false: forget ``rho_{k-1}``; a running slowdown ends (``phase``, no action)."""
        self._slow.previous_rho = None
        if self._slow.is_active:
            self._end_slow(t_s, IND_LAS_END_PHASE)
        return speeds

    def _lift_step(self, t_s: float, loads_N, speeds):
        slow = self._slow
        rho, lightest_leg = diagonal_deficit_ratio(loads_N)
        should_start = slow.is_armed and not slow.has_left_lift and self._start_gates_hold(
            loads_N, rho, speeds)
        rho_before = slow.previous_rho
        slow.previous_rho = rho
        if should_start:
            slow.is_armed = False
            slow.is_active = True
            slow.start_s, slow.start_leg = t_s, lightest_leg
            slow.start_rho, slow.start_rho_prev = float(rho), rho_before
            self._pending_events.append((t_s, f"{LIFTOFF_SLOW_EVENT}:{LEGS[lightest_leg]}"))
        if not slow.is_active:
            return speeds
        reason = self._end_reason(t_s, loads_N)
        if reason is not None:
            self._end_slow(t_s, reason)
            return speeds
        slow.active_periods += 1
        return self._scaled_to_slow_mean(speeds)

    def _start_gates_hold(self, loads_N, rho: float, speeds) -> bool:
        settings = self.slow_settings
        previous_rho = self._slow.previous_rho
        is_twist_rising = (previous_rho is not None and rho >= settings.rho_on
                           and rho > previous_rho)
        weight_N = industry_reference_weight_N(self.geometry)
        is_sum_heavy = float(np.sum(loads_N)) >= settings.sum_on_fraction_W * weight_N
        is_leg_light = (float(np.min(loads_N))
                        < settings.light_leg_fraction_of_F_min * self.geometry.F_min_N)
        is_fast = (float(np.mean(speeds))
                   > settings.slow_mean_fraction * self.geometry.max_speed_m_s)
        return is_sum_heavy and is_leg_light and is_twist_rising and is_fast

    def _end_reason(self, t_s: float, loads_N) -> str | None:
        """``sum`` then ``time`` (``phase`` is :meth:`_outside_lift`); the ``sum`` count is
        updated here, active periods only."""
        settings, slow = self.slow_settings, self._slow
        weight_N = industry_reference_weight_N(self.geometry)
        if float(np.sum(loads_N)) >= settings.sum_off_fraction_W * weight_N:
            slow.sum_periods += 1
        else:
            slow.sum_periods = 0
        if slow.sum_periods >= settings.off_periods:
            return IND_LAS_END_SUM
        if t_s - slow.start_s >= settings.max_s - LIFTOFF_SLOW_TIME_TOLERANCE_S:
            return IND_LAS_END_TIME
        return None

    def _scaled_to_slow_mean(self, speeds):
        """``u min(1, gamma v_max / mean(u))``."""
        slow_mean_m_s = self.slow_settings.slow_mean_fraction * self.geometry.max_speed_m_s
        mean_m_s = float(np.mean(speeds))
        if mean_m_s <= slow_mean_m_s:
            return speeds
        self._slow.scaled_periods += 1
        return speeds * (slow_mean_m_s / mean_m_s)

    def _end_slow(self, t_s: float, reason: str) -> None:
        slow = self._slow
        slow.is_active = False
        slow.end_s, slow.end_reason = t_s, reason
        self._pending_events.append((t_s, f"{LIFTOFF_SLOW_END_EVENT}:{reason}"))

    def meta(self) -> dict:
        """C8 meta + ``liftoff_approach_slow`` (settings, load basis, start / end record)."""
        slow = self._slow
        return {**super().meta(), "liftoff_approach_slow": {
            "settings": asdict(self.slow_settings),
            "load_basis": str(self.settings.load_estimate),
            "start_s": slow.start_s,
            "start_leg": None if slow.start_leg is None else LEGS[slow.start_leg],
            "start_rho": slow.start_rho, "start_rho_prev": slow.start_rho_prev,
            "end_s": slow.end_s, "end_reason": slow.end_reason,
            "active_periods": slow.active_periods, "scaled_periods": slow.scaled_periods}}


IND_PHASE_AS_C2 = {
    "touch": C2Phase.TOUCH, "attitude": C2Phase.LEVEL, "lift": C2Phase.LEVEL,
    "reground": C2Phase.LEVEL, "trim": C2Phase.LEVEL, "done": C2Phase.DONE,
    "ready": C2Phase.READY,
}
"""C8 phase -> the C2 phase that ``run_case`` keys its READY / DONE bookkeeping on."""


@dataclass
class IndustryRunState:
    """The part of the C2 run state the slope judge log reads (IND never re-anchors)."""

    reanchor_anchor_pitch_rad: float | None = None


class HarnessIndustry:
    """IND in the C2 surface that ``run_case`` reads (``phase`` as ``C2Phase``, ``events``,
    ``probe_history``); every C8 phase change is an ``ind_phase:<phase>`` event.

    The official judges (``b5_official``) also read C2 internals; IND answers them neutrally:
    a default (empty) soil state, ``W_ref`` as C2 computes it, no clearance estimate (nan) and
    no REANCHOR anchor. The rows built on them are NA for IND."""

    def __init__(self, inner: IndustryC8, name: str = "IND") -> None:
        self.name = name
        self.inner = inner
        self.geometry = inner.geometry
        self.period_s = inner.period_s
        self.events: list[PhaseEvent] = []
        self.probe_history: list = []
        self._last_phase = str(inner.phase)
        self._state = IndustryRunState()
        self._neutral_soil_state = _SoilState()

    @property
    def phase(self) -> C2Phase:
        return IND_PHASE_AS_C2[str(self.inner.phase)]

    def _soil_state(self) -> _SoilState:
        return self._neutral_soil_state

    def _reference_weight_N(self) -> float:
        """``W_ref`` as ``C2Controller._reference_weight_N``: YAML superstructure mass x g."""
        return industry_reference_weight_N(self.geometry)

    def _clearance_estimate_m(self, rod_stroke_m) -> float:
        del rod_stroke_m  # IND keeps no crawler clearance estimate of its own
        return math.nan

    def reset(self) -> None:
        self.inner.reset()
        self.events.clear()
        self._last_phase = str(self.inner.phase)

    def update(self, measurements) -> Command:
        command = self.inner.update(measurements)
        phase = str(self.inner.phase)
        if phase != self._last_phase:
            self.events.append(PhaseEvent(float(measurements.t_s), f"ind_phase:{phase}"))
            self._last_phase = phase
        drain = getattr(self.inner, "drain_events", None)  # IND_LAS: after the phase event
        if drain is not None:
            self.events += [PhaseEvent(t_s, name) for t_s, name in drain()]
        return command


def _c2_config(cl, c2, name: str, variant: dict):
    config = cl.preset_config(c2.ContactJudge.COMBINED, with_imu_samples=True,
                              with_reapproach=True)
    if variant.get("reanchor"):
        config = replace(config, reanchor=replace(config.reanchor, enable=True))
    if name == "ABL":
        return ablation_config(c2, config)
    if name == "ABL28":  # soil response on, P-S8-28 .. 35 off, LAS-b as C2 (spec 436.9.4)
        soil = replace(config.soil, loc_anchor_enable=False)
        return replace(ablation_config(c2, config), soil=soil,
                       liftoff_approach_slow=config.liftoff_approach_slow)
    return config


def make_factory(name: str):
    """``make_controller(cl, c2, variant)`` replacement for the harness, controller ``name``."""

    def factory(cl, c2, variant):
        if name == "IND":
            ctrl = HarnessIndustry(_industry_class(IndustryC8).from_params(cl.PARAMS))
        elif name == "IND_LAS":  # record-only attribution column (spec 436.9.4)
            ctrl = HarnessIndustry(_industry_class(IndustryC8Las).from_params(cl.PARAMS),
                                   name="IND_LAS")
        else:
            ctrl = c2.C2Controller.from_params(cl.PARAMS, _c2_config(cl, c2, name, variant))
        ctrl.reset()
        _RUN["ctrl"] = ctrl
        if _RUN.get("v5_setting"):  # paper v5 U-6: has_rod_reading of every controller
            _v5_rerun().observe_rod_readings(ctrl)
        on_created = _RUN.get("on_controller_created")
        if on_created is not None:  # --official: the judge's capture of the settle state
            on_created(cl, ctrl)
        return ctrl

    return factory


def _industry_class(base):
    """``base``, or its A-type IMU subclass when the paper v5 rerun asks for the inclinometer
    (``v5_rerun.industry_class``, P-6: the C8 constants stay, the sensor changes)."""
    if not _RUN.get("v5_setting"):
        return base
    phase_values = {phase: c2_phase.value for phase, c2_phase in IND_PHASE_AS_C2.items()}
    return _v5_rerun().industry_class(base, IMU_SAMPLE_PERIOD_S, phase_values)


IND_CONTROLLER_SETTINGS = {"soil_stop": None, "soil_stop_scope": None,
                           "flat_soil_margin_m": None}
"""IND (C8 skeleton) has no SGS and no R4: the C2 switches do not exist there."""


def controller_settings(ctrl) -> dict:
    """Final-controller switches (spec 429.11) of a built controller, for the result meta.

    Returns:
        ``soil_stop`` (P-S8-36 SGS), ``soil_stop_scope`` and ``flat_soil_margin_m`` (R4, m);
        all None for IND.
    """
    if isinstance(ctrl, HarnessIndustry):
        return dict(IND_CONTROLLER_SETTINGS)
    guard = ctrl.config.lift_stroke_guard
    return {"soil_stop": bool(guard.soil_stop), "soil_stop_scope": guard.soil_stop_scope,
            "flat_soil_margin_m": float(ctrl.config.slope_clearance_margin.flat_soil_margin_m)}


def settings_meta(records: list[dict]) -> dict:
    """``{controller: settings}`` from the records; a controller whose records disagree gets
    the list of its distinct settings (a mixed batch shows up in the meta)."""
    distinct: dict[str, list[dict]] = {}
    for record in records:
        settings = record.get("controller_settings")
        if settings is None:
            continue
        seen = distinct.setdefault(record["controller"], [])
        if settings not in seen:
            seen.append(settings)
    return {name: values[0] if len(values) == 1 else values
            for name, values in distinct.items()}


# ------------------------------------------------------------------------------------- hooks
def _apply_floor_drop(plant) -> None:
    """Lower the rigid floor under the event leg linearly from READY + delay."""
    event = _RUN.get("event")
    if event is None or _RUN.get("t_ready_s") is None:
        return
    leg, depth_m, duration_s, delay_s = event
    t_start_s = _RUN["t_ready_s"] + delay_s
    if plant.t < t_start_s - 1e-12:
        return
    fraction = min(max((plant.t - t_start_s) / duration_s, 0.0), 1.0)
    plant.goff[LEGS.index(leg)] = depth_m * fraction
    _RUN.setdefault("t_event_s", t_start_s)


def _install_step_hook(cl) -> None:
    """Wrap ``cl._lagged_step`` once: per 1 ms chunk crawler force, max oil-column force per leg
    split moving / locked, and the optional floor-drop event (rigid floor ``plant.goff``)."""
    if getattr(cl._lagged_step, "is_b5_hook", False):
        return
    inner = cl._lagged_step

    def hooked(plant, command, valve, steps):
        _apply_floor_drop(plant)
        is_moving = ((np.abs(np.asarray(command, float)) > MOVING_SPEED_EPS)
                     | (np.abs(valve) > MOVING_SPEED_EPS))
        accumulated = inner(plant, command, valve, steps)
        _RUN["plant"] = plant  # paper v5 U-6 record (the plant of the v5 block)
        peak_N = np.asarray(accumulated[16:20], float).copy()
        _RUN["pmax_move_N"] = np.maximum(_RUN["pmax_move_N"],
                                         np.where(is_moving, peak_N, -np.inf))
        _RUN["pmax_lock_N"] = np.maximum(_RUN["pmax_lock_N"],
                                         np.where(is_moving, -np.inf, peak_N))
        _RUN["crawler"].append((float(plant.t), float(accumulated[15])))
        return accumulated

    # keep the marker attributes of the hooks already in the chain (late_loc_rule and others)
    markers = {key: value for key, value in getattr(inner, "__dict__", {}).items()
               if key.startswith("is_")}
    hooked.__dict__.update(markers)
    hooked.is_b5_hook = True
    cl._lagged_step = hooked


def _wrap_control_period(sl, base_period):
    """Record READY time, the all-node crawler clearance at READY and a per-period log row
    ``(t, phase, true minimum F_cyl per leg, crawler max)``."""

    def period(cl, Measurements, plant, cmd, valve, ha, period_s, rec, sens=None):
        measurements = base_period(cl, Measurements, plant, cmd, valve, ha, period_s, rec, sens)
        ctrl = _RUN.get("ctrl")
        phase = str(ctrl.phase) if ctrl is not None else "?"
        if phase == "ready" and _RUN.get("t_ready_s") is None:
            _RUN["t_ready_s"] = float(plant.t)
            _RUN["rut_all_ready_mm"] = float(np.min(sl.crawler_node_heights(cl, plant))) * 1e3
        _RUN["log"].append((float(plant.t), phase, np.asarray(rec["fmin"], float).copy(),
                            float(rec["crmax"])))
        return measurements

    return period


# ----------------------------------------------------------------------------------- one job
def _slope_case(src: str, *, allow_no_settle_row: bool = False) -> dict:
    """Slope case payload with its settle-table row: a study-1 id or an ``X|`` id."""
    import s9_soil_slope as slope

    table = load_settle_rows()
    if src.startswith(oos.OOS_SLOPE_PREFIX):
        return oos.slope_case_payload(src, table, allow_no_settle_row=allow_no_settle_row)
    for case in slope.attach_settle_table(slope.build_cases(), table):
        payload = case.to_dict()
        if payload["id"] == src:
            return payload
    raise KeyError(src)


def _prepare_slope_run(spec: dict, job: dict):
    """Install the slope-suite patches; return the patched harness module, its input and the
    case payload. ``--official`` logs through ``s9_soil_slope._control_period_logged`` and
    captures the settle state as ``_make_project_controller`` does."""
    import s9_soil_slope as slope

    sl = slope._install_patches()
    case = _slope_case(spec["src"], allow_no_settle_row=job.get("allow_no_settle_row", False))
    if "fs_kN" in spec:
        case["fs_kN"] = spec["fs_kN"]
    slope._CAP.clear()
    slope._CAP["crawler_series"] = []
    slope._CAP["settle"] = None
    row = case.get("settle_table")
    slope._CAP["settle_table"] = slope.SettleTableRow(**row) if row else None
    slope._CAP["case"] = case
    if job.get("official"):
        import b5_official

        # spec 427.9 SL-1 soil-guard stop reads the moving pressure record (as run_one)
        slope._CAP["moving_pressure"] = slope.soil_guard_stop_rule.MovingPressureRecord()
        base_period = slope._control_period_logged
        _RUN["on_controller_created"] = b5_official.capture_slope_start
    else:
        base_period = slope._ORIGINALS["control_period"]
    sl.control_period = _wrap_control_period(sl, base_period)
    run_input = slope.run_case_input(case)
    if "fs_kN" in spec:
        run_input["fs_kN"] = spec["fs_kN"]
    return sl, run_input, case


def _import_g6():
    with _argv_as_root():
        import r72_g6_screen as g6
    return g6


def _prepare_g6_run(sl, spec: dict) -> dict:
    """Install the g6-suite patches on ``sl``; return the run input."""
    g6 = _import_g6()
    g6._install()
    g6._CAP.clear()
    g6._CAP["crawler_series"] = []
    sl.control_period = _wrap_control_period(sl, g6._ORIG_CONTROL_PERIOD)
    _tag, soil, level, fs = spec["src"].split("|")
    return {"id": spec["src"], "soil": soil, "pad": "B", "level": level,
            "fs_kN": float(fs[2:]), "variant": {}}


def _run_g6_job_official(sl, controller: str, src: str) -> tuple[dict, dict]:
    """Run ``r72_g6_screen.job(src)`` with the b5 controller and hooks; return the r72 record
    and the ``run_case`` output.

    ``job`` re-installs its patches through the module names, so the b5 factory replaces
    ``make_controller_preset`` (filling the r72 capture) and the b5 period wrapper sits on
    ``control_period_logged`` (keeping the r72 F_cyl log)."""
    g6 = _import_g6()
    factory = make_factory(controller)

    def factory_with_r72_capture(cl, c2, variant):
        ctrl = factory(cl, c2, variant)
        g6._CAP["ctrl"] = ctrl
        if "plant" in g6._CAP:  # as make_controller_preset: right after the settle
            g6._CAP["node_d0"] = sl.crawler_node_heights(cl, g6._CAP["plant"])
        return ctrl

    original_logged = g6.control_period_logged
    original_run_case = sl.run_case

    def run_case_recorded(case: dict) -> dict:
        _RUN["out"] = original_run_case(case)
        return _RUN["out"]

    g6.make_controller_preset = factory_with_r72_capture
    g6.control_period_logged = _wrap_control_period(sl, original_logged)
    sl.run_case = run_case_recorded
    rec = g6.job(src)
    return rec, _RUN.get("out")


class WeakPatchMissingError(RuntimeError):
    """A one-weak-pad g6 run built without its per-pad soil (spec 429.11.1)."""


def soil_model_name(plant) -> str | None:
    """Class name of the plant's soil model (None without a plant or soil)."""
    soil = getattr(plant, "soil", None)
    return None if soil is None else type(soil).__name__


def is_weak_patch_missing(src: str, plant) -> bool:
    """A one-weak-pad g6 source (``<tag>|<base>+<weak>@<leg>|...``) whose plant has no per-pad
    soil (``SoilPadsPerLeg`` / ``MixedRigidPads`` carry ``n_arr``)."""
    soil = src.split("|")[1]
    if WEAK_PAD_SOIL_SEPARATOR not in soil:
        return False
    return not hasattr(getattr(plant, "soil", None), "n_arr")


def _run_g6(sl, spec: dict, run_input: dict, controller: str, is_official: bool,
            record: dict) -> tuple[dict, dict]:
    """Run a g6 job; return the ``run_case`` output and the official fields.

    Adds ``soil_model`` and ``r72_path`` to ``record`` right after the run, so they are kept
    when the soil check fails.

    Raises:
        WeakPatchMissingError: A one-weak-pad case ran on the uniform base soil (spec 429.11.1:
            such a run is never judged).
    """
    if is_official:
        rec, out = _run_g6_job_official(sl, controller, spec["src"])
    else:
        rec, out = None, sl.run_case(run_input)
    g6 = _import_g6()
    plant = g6._CAP.get("plant")
    record.update(soil_model=soil_model_name(plant), r72_path=g6.soil_path())
    if plant is not None and is_weak_patch_missing(spec["src"], plant):
        raise WeakPatchMissingError(
            f"weak soil patch missing (soil model {record['soil_model']}, "
            f"R72_PATH {os.environ.get(R72_PATH_ENV)!r})")
    official = _judge_g6_official(rec, controller) if is_official else {}
    return out, official


def _new_run_state(spec: dict, v5_setting: str | None = None) -> None:
    _RUN.clear()
    _RUN.update(pmax_move_N=np.full(4, -np.inf), pmax_lock_N=np.full(4, -np.inf),
                crawler=[], log=[], event=spec.get("event"), v5_setting=v5_setting)


V5_CONTROLLERS = ("C2", "ABL", "IND")
"""Controllers of the paper v5 U-6 rerun (rules 1: the VB plant for all, ③ on C2 only)."""
V5_RECORD_CONTROLLERS = ("IND_LAS",)
"""Record-only U-6 columns (rules rev2 3): run alone, written to their own file."""


def _v5_rerun():
    """``coupled/v5_rerun.py`` (paper v5 U-6); its folder joins ``sys.path`` at the end so that
    no module this script imported before resolves differently."""
    coupled = ROOT / "04_scripts" / "04_hydraulic" / "coupled"
    if str(coupled) not in sys.path:
        sys.path.append(str(coupled))
    import v5_rerun

    return v5_rerun


def run_job(job: dict) -> dict:
    """Run one (case, controller) job; errors go into the record (the batch keeps going)."""
    t0 = time.perf_counter()
    case_id, controller = job["case"], job["controller"]
    is_official = bool(job.get("official"))
    record = {"case": case_id, "src": None, "controller": controller}
    if oos.is_oos_id(case_id):
        record["oos_batch"] = oos.oos_batch(case_id)
    try:
        spec = case_spec(case_id)
        record["src"] = spec["src"]
        if job.get("v5_setting"):  # paper v5 U-6: one job per process (maxtasksperchild 1)
            _v5_rerun().install_in_worker(extend_start=controller == "C2")
        import late_loc_rule
        import s9_soil_closed_loop as sl

        _new_run_state(spec, job.get("v5_setting"))
        if spec["harness"] == "slope":
            sl, run_input, slope_case = _prepare_slope_run(spec, job)
        else:
            run_input = _prepare_g6_run(sl, spec)
        cl = sl._imports()[0]
        late_loc_rule.install_crawler_recorder(cl, lambda: None)  # keep the marker chain
        _install_step_hook(cl)
        sl.make_controller = make_factory(controller)
        if "hold_s" in spec:
            sl.HOLD_AFTER_READY_S = float(spec["hold_s"])
        official = {}
        if spec["harness"] == "g6":
            out, official = _run_g6(sl, spec, run_input, controller, is_official, record)
        elif is_official:
            out = sl.run_case(run_input)
            official = _judge_slope_official(slope_case, out, sl, cl, controller)
        else:
            out = sl.run_case(run_input)
        record.update(metrics(out, _RUN["ctrl"]))
        record.update(official)
        if job.get("v5_setting"):
            record["v5"] = _v5_rerun().run_record(
                _RUN.get("plant"), _RUN["ctrl"], controller_name=controller,
                harness_commands_sha256=record.get("commands_sha256"), record_key=case_id)
    except Exception as exc:  # noqa: BLE001  keep the batch going; the record carries it
        record.update(error=repr(exc), tb=traceback.format_exc()[-3000:])
    if _RUN.get("ctrl") is not None:
        record["controller_settings"] = controller_settings(_RUN["ctrl"])
    record["wall_s"] = round(time.perf_counter() - t0, 1)
    return record


def _judge_slope_official(case: dict, out: dict, sl, cl, controller: str) -> dict:
    import b5_official

    settle_table = json.loads(SETTLE_TABLE_PATH.read_text(encoding="utf-8"))
    return b5_official.judge_slope(case, out, sl, cl, settle_table,
                                   is_industry=controller in INDUSTRY_CONTROLLERS)


def _judge_g6_official(rec: dict, controller: str) -> dict:
    import b5_official

    return b5_official.judge_g6(rec, is_industry=controller in INDUSTRY_CONTROLLERS)


# ----------------------------------------------------------------------------------- metrics
def _time_below_fmin_s(rows, t_from_s, F_min_N: float, period_s: float) -> float | None:
    """Time after ``t_from_s`` with a period minimum F_cyl below F_min (s)."""
    if t_from_s is None:
        return None
    return round(sum(period_s for t, _, fmin, _ in rows
                     if t > t_from_s + TIME_EPS_S and float(np.min(fmin)) < F_min_N), 2)


def _false_locs(loc_times_s, crawler: np.ndarray, period_s: float, weight_N: float) -> list:
    """LOC events whose period still had a crawler force >= 0.01 W."""
    false_loc = []
    for t in loc_times_s:
        in_period = (crawler[:, 0] > t - period_s - TIME_EPS_S) & (crawler[:, 0] <= t + TIME_EPS_S)
        window = crawler[in_period, 1]
        peak_N = float(window.max()) if window.size else 0.0
        if peak_N >= FALSE_LOC_WEIGHT_FRACTION * weight_N:
            false_loc.append({"t_s": round(t, 2), "crawler_kN": round(peak_N / 1e3, 2)})
    return false_loc


def _min_force_after_event_kN(rows) -> float | None:
    t_event_s = _RUN.get("t_event_s")
    if t_event_s is None:
        return None
    values = [float(np.min(fmin)) for t, _, fmin, _ in rows if t > t_event_s + TIME_EPS_S]
    return round(min(values) / 1e3, 2) if values else None


def _lite_gates(out: dict, is_fault: bool, is_crawler_fail: bool, att_end, F_min_N) -> dict:
    """B5 lite gate: the same truth rows for every controller (no controller events)."""
    t_ready = out.get("t_ready_s")
    min_off = out.get("min_true_Fcyl_after_off_kN")
    rut_all = _RUN.get("rut_all_ready_mm")
    return {
        "ready_no_fault": bool(t_ready is not None and not is_fault),
        "crawler": bool(t_ready is not None and not is_crawler_fail
                        and (out.get("n_crawler_recontact") or 0) == 0),
        "Fmin": bool(min_off is not None and min_off >= F_min_N / 1e3),
        "att": bool(np.all(np.abs(att_end) <= ATT_TOL_DEG)),
        "rut": bool(rut_all is not None and rut_all >= RUT_MIN_MM),
        "stroke": bool(out.get("max_motor_stroke_mm", 1e9) <= STROKE_GATE_MM),
    }


def _pressure_fields(head_area_m2: np.ndarray) -> dict:
    p_move_bar = _RUN["pmax_move_N"] / head_area_m2 / PA_PER_BAR
    p_lock_bar = _RUN["pmax_lock_N"] / head_area_m2 / PA_PER_BAR
    has_move = np.isfinite(p_move_bar).any()
    return {
        "p_max_move_bar": round(float(np.max(p_move_bar)), 2) if has_move else None,
        "p_max_lock_bar": (round(float(np.max(p_lock_bar)), 2)
                           if np.isfinite(p_lock_bar).any() else None),
        "p_max_move_leg": LEGS[int(np.argmax(p_move_bar))] if has_move else None,
    }


def metrics(out: dict, ctrl) -> dict:
    """Truth metrics of one run from the ``run_case`` output and the hook logs."""
    geometry = ctrl.geometry
    F_min_N = float(geometry.F_min_N)
    period_s = float(ctrl.period_s)
    rows = _RUN["log"]
    # cylinder share of the weight: a conservative scale for the 0.01 W rule (rods left out)
    weight_N = out["W_cyl_N"]
    crawler = np.array(_RUN["crawler"], float) if _RUN["crawler"] else np.zeros((0, 2))
    t_ready = out.get("t_ready_s")
    events = [(float(e.t_s), e.name) for e in ctrl.events]
    loc_times = [t for t, name in events if name.startswith(LOC_EVENT)]
    cr_ready = out.get("crawler_N_at_ready")
    cr_after = out.get("crawler_N_max_after_ready")
    is_crawler_fail = bool(t_ready is not None
                           and ((cr_ready or 0.0) > 0.0 or (cr_after or 0.0) > 0.0))
    att_end = out.get("att_end_deg") or [math.nan, math.nan]
    is_fault = str(out.get("final_phase")) in ("fault", "fault_reground") or any(
        name.startswith("FAULT") for _, name in events)
    t_off = out.get("t_crawler_off_first_s")
    gates = _lite_gates(out, is_fault, is_crawler_fail, att_end, F_min_N)
    rut_all = _RUN.get("rut_all_ready_mm")
    return {
        "lite_pass": all(gates.values()), "lite_gates": gates,
        "t_ready_s": t_ready, "final_phase": out.get("final_phase"), "fault": is_fault,
        "att_end_deg": [round(float(a), 4) for a in att_end],
        "att_end_absmax_deg": round(float(np.max(np.abs(att_end))), 4),
        "att_ok": bool(np.all(np.abs(att_end) <= ATT_TOL_DEG)),
        "F_min_kN": round(F_min_N / 1e3, 3),
        "min_Fcyl_after_off_kN": out.get("min_true_Fcyl_after_off_kN"),
        "below_Fmin_after_off_s": _time_below_fmin_s(rows, t_off, F_min_N, period_s),
        "min_Fcyl_after_ready_kN": out.get("min_true_Fcyl_after_ready_kN"),
        "below_Fmin_after_ready_s": _time_below_fmin_s(rows, t_ready, F_min_N, period_s),
        "t_event_s": _RUN.get("t_event_s"),
        "min_Fcyl_after_event_kN": _min_force_after_event_kN(rows),
        "crawler_N_at_ready": cr_ready, "crawler_N_max_after_ready": cr_after,
        "n_crawler_recontact": out.get("n_crawler_recontact"),
        "crawler_liftoff_fail": is_crawler_fail,
        "n_loc": len(loc_times),
        "false_loc": _false_locs(loc_times, crawler, period_s, weight_N),
        "rut_all_ready_mm": None if rut_all is None else round(rut_all, 2),
        "rut_settle_ready_mm": out.get("clear_true_ready_mm"),
        "clear_est_ready_mm": out.get("clear_est_ready_mm"),
        **_pressure_fields(np.asarray(geometry.head_area_m2, float)),
        "max_motor_stroke_mm": round(out.get("max_motor_stroke_mm"), 2),
        "commands_sha256": out.get("commands_sha256"),
        "warnings": sorted({name.split(":")[0] for _, name in events
                            if name.startswith(("WARN", "FAULT"))}),
        # 436.8 rules rev3 R3-B5: the LAS-b events of the run (record only; IND_LAS gate)
        "liftoff_slow_events": [name for _, name in events
                                if name.startswith("INFO_LIFTOFF_SLOW")],
        "phase_path": out.get("phase_path", [])[:20],
        "sim_end_s": rows[-1][0] if rows else None,
    }


# -------------------------------------------------------------------------------------- main
def set_affinity(mask_text: str | None) -> dict:
    """Pin this process (and the pool workers it spawns) to the hex mask ``mask_text``.

    Raises:
        RuntimeError: Windows did not apply the mask.
    """
    if not mask_text:
        return {}
    import ctypes

    mask = int(mask_text, 16)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.GetCurrentProcess.restype = ctypes.c_void_p
    kernel32.SetProcessAffinityMask.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
    kernel32.GetProcessAffinityMask.argtypes = [
        ctypes.c_void_p, ctypes.POINTER(ctypes.c_size_t), ctypes.POINTER(ctypes.c_size_t)]
    handle = kernel32.GetCurrentProcess()
    is_set = bool(kernel32.SetProcessAffinityMask(handle, mask))
    process_mask, system_mask = ctypes.c_size_t(), ctypes.c_size_t()
    kernel32.GetProcessAffinityMask(handle, ctypes.byref(process_mask), ctypes.byref(system_mask))
    if not is_set or process_mask.value != mask:
        raise RuntimeError(f"affinity not applied: requested {hex(mask)}, "
                           f"got {hex(process_mask.value)}")
    return {"affinity": hex(process_mask.value)}


def resolve_case_ids(cases_arg: str) -> list[str]:
    """``all``, ``wide``, ``oos`` or a comma-separated id list."""
    if cases_arg == "all":
        return list(CASES)
    if cases_arg == "wide":
        return wide_ids()
    if cases_arg == "oos":
        return list(oos.OOS_CASES)
    return split_case_list(cases_arg)


def split_case_list(cases_arg: str) -> list[str]:
    """Comma-separated ids; the comma inside the ``<roll>,<pitch>`` field of an ``X|`` id
    stays in the id (``X|J1|B|top|0,2|Fs4,A1-rigid`` -> two ids)."""
    ids: list[str] = []
    for token in cases_arg.split(","):
        is_open_slope_id = (bool(ids) and ids[-1].startswith(oos.OOS_SLOPE_PREFIX)
                            and ids[-1].count("|") == OOS_FIELDS_BEFORE_PITCH)
        if is_open_slope_id:
            ids[-1] += f",{token}"
        else:
            ids.append(token)
    return ids


def default_out_path(cases_arg: str) -> Path:
    label = {"all": "main", "wide": "wide", "oos": "oos"}.get(cases_arg, "cases")
    return DEFAULT_OUT_DIR / f"b5_{label}.json"


def _invalid_arguments(case_ids: list[str], controllers: list[str]) -> list[str]:
    invalid = []
    for case_id in case_ids:
        try:
            case_spec(case_id)
        except KeyError:
            invalid.append(f"unknown case {case_id}")
        except ValueError as exc:
            invalid.append(str(exc))
    invalid += [f"unknown controller {name}" for name in controllers if name not in CONTROLLERS]
    return invalid


def _print_records(records: list[dict]) -> None:
    for record in records:
        if "error" in record:
            print(record["case"], record["controller"], "ERROR", record["error"])
            continue
        print(record["case"], record["controller"], {key: record.get(key) for key in (
            "t_ready_s", "final_phase", "att_end_absmax_deg", "min_Fcyl_after_off_kN",
            "below_Fmin_after_off_s", "crawler_liftoff_fail", "false_loc", "rut_all_ready_mm",
            "p_max_move_bar", "p_max_lock_bar", "official_verdict", "official_failed_rows",
            "wall_s") if key in record})


@dataclass(frozen=True)
class BatchOptions:
    """Per-job switches of a batch run."""

    is_official: bool = False
    allow_no_settle_row: bool = False
    rerun: object | None = None
    """``v5_rerun.RerunOptions`` of a paper v5 U-6 run (None: the batch as before)."""


def run_batch(case_ids: list[str], controllers: list[str], workers: int,
              affinity: str | None, out_path: Path,
              options: BatchOptions | None = None) -> list[dict]:
    """Run every (case, controller) job and write ``{"meta", "records"}`` to ``out_path``."""
    options = options or BatchOptions()
    placement = set_affinity(affinity)
    jobs = [{"case": case_id, "controller": name, "official": options.is_official,
             "allow_no_settle_row": options.allow_no_settle_row}
            for case_id in case_ids for name in controllers]
    rerun = options.rerun
    if rerun is not None and rerun.is_active:
        _v5_rerun().activate(rerun.setting)  # the pool workers inherit it
        jobs = [{**job, "v5_setting": rerun.setting} for job in jobs]
    t0 = time.perf_counter()
    # one process per job: the harness patches (make_plant, control_period, hold time) and the
    # numba state never leak from one case into the next
    with Pool(max(1, workers), maxtasksperchild=1) as pool:
        records = pool.map(run_job, jobs, chunksize=1)
    meta = {"script": str(Path(__file__)), "jobs": len(jobs), "workers": workers,
            "official": options.is_official,
            "allow_no_settle_row": options.allow_no_settle_row,
            "settle_table_sha256": hashlib.sha256(SETTLE_TABLE_PATH.read_bytes()).hexdigest(),
            "controller_settings": settings_meta(records),
            "r72_path_env": os.environ.get(R72_PATH_ENV),  # raw value; records hold the used one
            "wall_s": round(time.perf_counter() - t0, 1), **placement}
    if rerun is not None and (rerun.is_active or rerun.ids_from is not None):
        meta["v5"] = {**_v5_rerun().file_meta(rerun, case_ids, tuple(controllers)),
                      "ids_from": None if rerun.ids_from is None else str(rerun.ids_from),
                      "pad": rerun.pad}
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps({"meta": meta, "records": records}, indent=1, default=float),
                        encoding="utf-8")
    return records


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    run = sub.add_parser("run", help="run the cases and write the result JSON")
    run.add_argument("--cases", default="all", help="all, wide, oos or comma-separated ids")
    run.add_argument("--controllers", default=",".join(DEFAULT_CONTROLLERS),
                     help=f"comma list of {', '.join(CONTROLLERS)} (default without IND_LAS)")
    run.add_argument("--workers", type=int, default=1)
    run.add_argument("--affinity", default=None, help="hex mask, e.g. 0x00000002")
    run.add_argument("--out", type=Path, default=None,
                     help="result JSON (default rev84/b5_<main|wide|oos|cases>.json)")
    run.add_argument("--official", action="store_true",
                     help="add the official (R2DS) judgement of the same run")
    no_row = run.add_mutually_exclusive_group()
    no_row.add_argument("--allow-no-settle-row", action="store_true",
                        help="run X| soil cases without a settle-table row uncorrected")
    no_row.add_argument("--skip-no-settle-row", action="store_true",
                        help="leave out X| soil cases without a settle-table row")
    _v5_rerun().add_arguments(run)
    sub.add_parser("list", help="print the table cases and the out-of-sample cases")
    return parser.parse_args(argv)


def _rerun_case_ids(case_ids: list[str], controllers: list[str], rerun) -> list[str]:
    """Paper v5 U-6: with ``--ids-from`` exactly the stored cases (each once, stored order),
    which must be cases of ``--cases``; with ``--v5-setting`` only C2 / ABL / IND, or one
    record-only column (IND_LAS, rules rev2 3) alone, which needs ``--v5-setting``.

    Raises:
        SystemExit: Another controller with ``--v5-setting``, a record-only column with
            another controller or without ``--v5-setting`` (its default file would be the
            ``rev84/b5_<label>.json`` of the v4 baseline), or a stored case outside ``--cases``.
    """
    record_only_without_setting = [name for name in controllers
                                   if name in V5_RECORD_CONTROLLERS and not rerun.is_active]
    if record_only_without_setting:
        raise SystemExit(f"{record_only_without_setting} is a record-only column of the v5 U-6 "
                         "rerun (rules rev2 3); it needs --v5-setting VB")
    if rerun.is_active:
        record_only = [name for name in controllers if name in V5_RECORD_CONTROLLERS]
        if record_only and controllers != record_only[:1]:
            raise SystemExit(f"--v5-setting: {record_only} runs alone (own output file), got "
                             f"{controllers}")
        others = [name for name in controllers
                  if name not in V5_CONTROLLERS + V5_RECORD_CONTROLLERS]
        if others:
            raise SystemExit(f"--v5-setting runs {V5_CONTROLLERS} (or "
                             f"{V5_RECORD_CONTROLLERS} alone) only, got {others}")
    if rerun.ids_from is None:
        return case_ids
    v5 = _v5_rerun()
    return v5.select_known(v5.ids_from(rerun.ids_from, rerun.pad), case_ids)


def _out_path(args: argparse.Namespace, rerun) -> Path:
    if args.out is not None:
        return args.out
    if not rerun.is_active:
        return default_out_path(args.cases)
    label = {"all": "main", "wide": "wide", "oos": "oos"}.get(args.cases, "cases")
    v5 = _v5_rerun()
    if args.controllers in V5_RECORD_CONTROLLERS:  # rules rev2 3: its own file under las/
        return v5.LAS_OUT_DIR / f"u6_b5_{label}_{rerun.setting}_{args.controllers}.json"
    return v5.default_out_path(f"b5_{label}", rerun.setting, study="u6")  # las/ (rev2 1 #9)


def _without_unsettled_cases(case_ids: list[str], args: argparse.Namespace) -> list[str]:
    """Drop (``--skip-no-settle-row``) or reject the ``X|`` soil ids without a settle row.

    Raises:
        SystemExit: A soil id has no row and neither option was given.
    """
    problems = settle_row_problems(case_ids, load_settle_rows(),
                                   allow_no_settle_row=args.allow_no_settle_row)
    if not problems:
        return case_ids
    if not args.skip_no_settle_row:
        raise SystemExit("no settle-table row: " + "; ".join(problems.values()))
    print(f"skipped {len(problems)} case(s) without a settle-table row:", ", ".join(problems))
    return [case_id for case_id in case_ids if case_id not in problems]


def _print_case_list() -> None:
    for key, spec in CASES.items():
        print(key, spec)
    for batch, ids in oos.OOS_BATCH_IDS.items():
        for case_id in ids:
            print(batch, case_id)


def main(argv: list[str] | None = None) -> None:
    args = _parse_args(argv)
    if args.cmd == "list":
        _print_case_list()
        return
    rerun = _v5_rerun().options_from_args(args)
    controllers = args.controllers.split(",")
    case_ids = _rerun_case_ids(resolve_case_ids(args.cases), controllers, rerun)
    invalid = _invalid_arguments(case_ids, controllers)
    if invalid:
        raise SystemExit("invalid arguments: " + "; ".join(invalid))
    check_oos_overlap(case_ids)
    case_ids = _without_unsettled_cases(case_ids, args)
    out_path = _out_path(args, rerun)
    _v5_rerun().check_out_path(out_path, rerun)  # before the runs (rules rev2 1 #9 / #10)
    options = BatchOptions(is_official=args.official,
                           allow_no_settle_row=args.allow_no_settle_row, rerun=rerun)
    records = run_batch(case_ids, controllers, args.workers, args.affinity, out_path, options)
    _print_records(records)


if __name__ == "__main__":
    main()
