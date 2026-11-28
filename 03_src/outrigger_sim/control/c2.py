"""C2 levelling controller: kinematic decomposition + pressure twist loop + F_min guard.

Implementation of ``00_docs/04_control/c2_design.md`` section 14 (design by control-expert,
gains and details decided by the user on 2026-10-21, CLAUDE.md '제어 구조'). Engine
independent: the controller sees only :class:`~outrigger_sim.signals.Measurements` and follows
the :class:`~outrigger_sim.control.protocol.Controller` contract.

Leg speeds are composed from four decoupled channels (design section 1):

    u = A [z_dot, phi_dot, theta_dot]^T + n tau_dot

* attitude: PI on the 2nd-order filtered accelerometer tilt with conditional integration,
* heave: P on the low-passed crawler clearance estimated from the strokes (target 50 mm),
* twist: drive ``n^T P -> 0`` (decision D6) with a dead band, plus the F_min guard with
  priority (proposal N3): while the guard is active, the twist term that would unload the
  guarded leg is dropped.

Phases (design 14.2): TOUCH (extend until every pad bears load) -> LEVEL -> DONE ->
PROBE (combined contact judge only) -> READY (legs locked, monitoring). FAULT holds all legs.
The probe runs once after every completed levelling and again only after a re-level trigger
(decision D4); its seal-friction estimate may only widen the friction band ``F_band``
(decision D5, starts at 13 kN).

Revision R1 (design section 16, adopted by the user on 2026-10-21, decision G7):

* touch confirmation: a leg latches only after its load held for ``touch_hold_s``, and a leg
  that has seen the load approaches slowly (the rocking on the crawler used to latch legs at
  a peak and leave pads in the air at LEVEL entry),
* crawler-zone rule: a latch with hysteresis on a slow clearance estimate from ``stroke_m``
  and the low-passed cylinder force (the rod-stroke rule had become a 3 Hz relay),
* stroke ends: judged on ``stroke_m``, the coordinate the stroke limit acts on (L1 motor
  position, L2 / machine piston position), not on the rod position ``stroke_corrected_m``.

The rod position (``stroke_corrected_m``) still drives the ``lifted`` latch, the heave loop and
the probe.

Revision R2 (design section 17, final option set H4, adopted by the user on 2026-10-21, decision
G9): pad re-anchoring (REANCHOR) once per lifting cycle between the first DONE and PROBE / READY.
On a fore-aft slope (pitch on the crawler >= 2.5 deg) the light rear legs are unloaded one after
the other along the twist mode ``n`` until their pressure reading reaches a stop threshold, so
that each pad slips under mu N and re-anchors; this releases the internal pad tangential force
(rod lateral load) built up while lifting on the slope. The sequence is an open-loop command
(twist mode, no attitude change); the attitude, heave and twist loops are suspended and the
attitude monitor and load / stroke checks abort it. Afterwards LEVEL trims and completes again.

Revision R3 (roll / pitch target, ``00_docs/04_control/s6_control_spec.md`` section 2, user
decisions U1-U4 of 2026-10-21; acceptance rules in ``control/target.py``):

* T1-T4: the attitude error is ``phi_r - phi_f`` (``phi_r`` = ramped reference); completion,
  the READY re-level trigger and the REANCHOR attitude abort compare with the final target;
  completion only once the reference has reached it.
* C1-C3: a run starts in CHECK (``check_time_s`` with ``u = 0``, the mean filtered attitude of
  the last ``check_average_s`` is ``(phi_c, theta_c)``, the mean gyro rate of the whole CHECK
  is the gyro bias removed from the probe attitude cue, spec 10.3 P3; no bias removal with
  ``check_time_s = 0``), then A0-A4 accept the target -> TOUCH,
  or reject it -> IDLE (legs held, code kept, warning event; not a FAULT). A new request in
  IDLE restarts CHECK. A target change is accepted only in READY (A0-A5); in TOUCH ... PROBE it
  is ``REJ_BUSY``. ``theta_crawler`` (TOUCH end, REANCHOR) stays apart from ``(phi_c, theta_c)``.
* R1-R2: an accepted READY change ramps the reference (0.4 / 0.25 deg/s diamond); the first
  levelling has no ramp.
* H1-H3: REANCHOR applies when ``|theta_t - theta_anchor| >= 2.5 deg``, ``theta_anchor`` =
  ``theta_crawler`` or the target pitch of the last completed REANCHOR; once per lifting cycle,
  re-armed by an accepted target change (U3).
* Z1: ``clearance_target_m`` above 92.4 mm (spec P5 with the 65.3 end 0.6948 m, not rounded)
  is a configuration error (the stroke of the worst accepted target would leave less than
  10 mm).
* P1: the probe uses the combined verdict by default; it re-grounds the ungrounded leg with the
  smallest reading and reports ``probe_unresolved`` (READY, no re-grounding) when all four are
  judged ungrounded.

Revision R4 (``s6_control_spec.md`` 16-20, user decisions U16, U17, U21, U23 of 2026-10-21):

* P1: probe moves are trapezoids (plateau 0.56 s, ramps 0.36 s) that leave about 1/10 of the
  rocking of the rectangular move (``ProbeSettings.profile``),
* P2: the conditional integration uses the larger of the two axis errors for its upper bound
  (``C2Thresholds.integrator_band_mode``),
* P5: READY re-levels below ``F_min + 7 kN`` (checked: at least the guard margin + 2 kN),
* P6: a leg too close to its stroke end is probed retract first or skipped
  (``probe_skipped:stroke_margin``) and never re-grounded.

Revision R4.1 (``s6_control_spec.md`` 21.3 and 29):

* Q1: an attitude cue whose 0.3 s windows ripple (peak to peak after detrending > 0.15 of the
  expected response) or drift (> 0.25) abstains; the leg is then judged on band and stiffness,
* Q2: after a probe round the leg to re-ground is the lightest leg below ``F_min`` + guard
  margin, before any verdict (``ProbeSettings.reground_rule``, load first),
* K1: the stiffness cue is taken on the second half of the first move
  (``ProbeSettings.stiffness_window``),
* GE1: :class:`SupportGeometryShadow` records the pad heights against the stored floor normal
  (G1') and the four-pad non-planarity (G2) every period, with the U28 conditions as
  ``shadow_*`` events; meta ``support_geometry``. Shadow only: no command depends on it.

Revision R5 (``s6_control_spec.md`` revision 7 section 42.1 with 22.4, 32-39; user decisions
H5a, U30-a, U31-a, U33-a .. U37-a):

* H5a: after the first DONE the order is PROBE -> REANCHOR (when it applies) -> LEVEL trim ->
  READY (``ReanchorSettings.after_probe``); the first probe round sets ``F_band`` to its measured
  value (at least 1 kN, ``ProbeSettings.seal_band_rule``), so the REANCHOR stop floor
  ``F_min + F_band + 10 kN`` drops to F_min + 11 kN without seal friction. A completed REANCHOR goes
  to READY without a second probe; an aborted one or a re-level probes again first.
* B1': the CHECK gyro bias is the mean of the last ``T_b`` (grade dependent, 2 / 2.5 / 10 s)
  and is taken only when that window is quiet (noise-corrected RMS); CHECK waits up to
  ``check_max_s`` (10 s) for it, otherwise the bias is not removed (``WARN_GYRO_BIAS_SKIPPED``);
  an implausible estimate (> 60 deg/h) is dropped (``WARN_GYRO_BIAS_IMPLAUSIBLE``)
  (``control/standstill.py``).
* GE1': the shadow stores ``(n_0, h(t_ref), r(t_ref))`` and judges the changes ``d_i^Delta``
  (G1') and ``Delta r`` (G2, 1.4 mm), with ``r`` the RR residual of the four-pad plane (fixed
  sign). It evaluates only while the standstill gate ``is_geometry_valid`` is open; the
  reference is refreshed in DONE / READY only after a probe round with four grounded legs and
  no re-grounding target, and only with the gate open. Still shadow only (GE2 is R6, U33-a).
* The rod stroke derived when ``stroke_corrected_m`` is missing uses the oil column at the
  operating extension (L1 lumped split, dynamics-expert) unless
  ``C2Config.rod_stroke_fallback`` asks for ``k_oil(e)`` (L2 / L2b).

Revision R6 (``s6_control_spec.md`` 51.1, 53.3-53.4, 57, 61.3, 63-64; user decisions U43-U65):

* R6-P: the load reading is the net force ``p_h A_p - p_r A_ann`` when a rod-side pressure is
  measured (``control/two_pressure.py``: diagnosis D1-D6, per-leg fallback with a model upper
  bound, rod-side 350 / 300 bar and predicted lift-off watch, the ``Delta F1`` and retraction
  lift-off shadows); per-leg cylinder areas (P-15); the 350 bar check on the raw head pressure.
* R-H4' (U62, shape U66 / U67 of spec 65.1): just before READY all four legs extend together
  1.5 mm at 0.25 v_max and settle 0.2 s (``ready_heave``), so READY locks after an extension
  with no load or attitude change; skipped (``WARN_TAIL_SKIPPED:stroke_margin``) when a leg
  would pass the end-margin stroke (less ``end_overshoot_margin_m``, 0.5 mm in the R8 preset).
  Short locks (probe holds, REANCHOR, DONE) get no tail and
  the probe keeps +d -> E -> -d -> R. U63: the probe corrections use the C1 ``S_ii`` or the
  measured secant; U65: a fallback leg keeps a band >= 13 kN, its head-only probe estimates
  are not used and a rear fallback skips REANCHOR. U68 / U69: READY re-levels below F_min +
  7.5 kN, the REANCHOR floor margin is 11.5 kN. Spec 65.3: the stroke limits count from the
  measured soft end 0.6948 m (``STROKE_SOFT_MAX_M``) when the plant stroke is longer.
* R6-G (J-7, U61): GE2 acts in READY with the combined judge: G1-L (any time) and, after the
  first reference refresh of the READY stay, G1-S / G2 re-level and probe again (the probe
  verdict stays first); the same trigger key again within 30 s raises
  ``WARN_SUPPORT_CHANGE_REPEAT`` and is latched. :meth:`C2Config.with_r5_behaviour` turns R6
  off and reproduces the R5 commands, phases and events except ``shadow_*``.
* Revision 14 (spec 71-76, U70-U73): CHECK runs the airborne round-trip zero calibration of
  the force readings in parallel with B1' (``control/zero_calibration.py``; CHECK ends when
  both are done; ``check_time_s = 0`` means no CHECK and so no calibration). A leg whose
  calibration fails keeps ``c_i = 0`` and gets the lower-bound allowance (E-6) for the run.
  The locked-pressure warning is raised at 345 bar with a 300 bar pre-warning (E-4); the
  monitor watches the READY load-sum drift and the oil temperature since the calibration
  (E-5). :meth:`C2Config.with_r5_behaviour` turns all of it off.

R7 (``s6_control_spec.md`` revision 18 section 82.5 and revision 20 section 86, user decision C):
REANCHOR applies by default only on a relative nose-down slope ``theta_anchor - theta_t >= 2.5
deg`` (``ReanchorSettings.direction``; a nose-up slope is ``reanchor_skipped:nose_up``); the
meta records the direction as ``reanchor_direction``. ``TargetSettings``
``relative_pitch_span_nose_up_rad`` (default ``None``, symmetric) sets the nose-up half-span of
the D8 / relative diamonds; :meth:`C2Config.with_interim_b` is the provisional 3.1 deg operating
preset. :meth:`C2Config.with_r6_behaviour` (and so every older preset) restores both REANCHOR
directions and the symmetric diamonds.

R8-D1 (``s6_control_spec.md`` revision 26 101 (3)-(9), revision 30 136 / 139; user decisions
U-R8-6 = C2, U-R8-7, U-R8-8, U-R8-10 of 2026-10-24): :meth:`C2Config.with_10hz_d1` runs at
10 Hz with the output one period late (``R8Settings.output_delay_periods``, buffer inside the
controller), the attitude filter at 100 Hz on the IMU samples, the C2 gains, the twist loop on
a low-passed ``n^T P``, gains divided by the probe-measured stiffness (revision 31 149), the
increment limit (a FAULT stop skips it), R-1 / R-2, sample confirmation, R-3 and the stroke-end
slowdown. Revision 32 163.1 (U-R8-13, U-R8-14): the CHECK attitude is the mean raw 10 ms tilt
from ``check_quiet_after_motion_s`` after the last leg command (P-R8-9), R-5 is on with a
4-period horizon (P-R8-10), and in PROBE a low load on a leg not being probed stops the probe
and re-levels (P-R8-11, event ``probe_aborted_low_load:<leg>``). Revision 34 174.4 (U-R8-21,
replacing P-R8-12 of revision 33): a grounded leg that lifts again is re-approached with the
twist mode toward it (fastest leg 0.25 ``v_max``, one leg at a time) instead of the twist and
guard terms, until it reads ``F_min + 5 kN`` on three samples (P-R8-13, events
``leg_reapproach_start:<leg>``, ``leg_reapproach_contact:<leg>``,
``WARN_LEG_REAPPROACH_NO_CONTACT:<leg>``); P-R8-12 stays as
:meth:`LiftedReapproachSettings.leg_mode`. Revision 52 228.3 (P-S8-16, U-S8-49): a
re-approach within 2 s of the last one's end runs at 0.6 of the speed, and one on the other
diagonal within 0.8 s waits for two samples below 0 N (event
``leg_reapproach_deferred:<leg>``). :attr:`C2Controller.command_components_m_s` gives
the attitude / heave / twist / guard / re-approach parts of each LEVEL command (P-R8-14) and
the phase command of the other periods; :attr:`C2Controller.raw_output_m_s` and
:attr:`C2Controller.output_limit_flags` give the command before the limits and which limit
changed which leg (P-R8-15, revision 35 188.2). The probe stiffness warning range is
(0.8, 2.3) (P-R8-16).
Revision 57 285 (P-S9-1 .. P-S9-10, user decisions U-S9-C1 .. C6 of 2026-10-26): the soil
response :class:`SoilResponseSettings` (``C2Config.soil``, :meth:`C2Config.with_soil_response`)
confirms the crawler lift-off from a flat load sum while every leg extends (S-1), holds the
crawler zone and pushes every leg up until then (S-2, soil mode), corrects the corner clearance
by the pad sinkage seen at the lift-off (S-3), stops after 150 mm of unconfirmed push (S-4) and
records the weight estimate (S-5); ``LiftedReapproachSettings.max_duration_s`` ends a
re-approach that runs too long (P-S9-10). ``C2Config()`` keeps both off; since U-S9-C1 /
U-S9-C4 :meth:`C2Config.with_10hz_d1` turns both on (10 s limit); ``replace(config,
soil=SoilResponseSettings())`` turns the soil response off again (revision-56 commands unless a
re-approach lasts 10 s). :meth:`C2Controller.restore_liftoff_confirmation` sets an offline-judged
LOC in a run state unpickled from revision-56 code (merge rule of 2026-10-26, event
``INFO_SOIL_STATE_RESTORED``, meta ``soil.restored_from``).
Revision 64 322 / 323 (P-S8-23, P-S8-24; user decisions U-S8-68 .. U-S8-70 of 2026-10-27): with
the soil response on, D1'' applies once the lift-off is confirmed (LOC) and no crawler
re-contact is suspected (the monitor's 322.2 watch), with the YAML mass until a READY stay gives
one (``TwoPressureSettings.imu_mass_before_ready``); without it the phase rule stays. A
head-sensor fault while a leg is lifted goes to ``C2Phase.FAULT_REGROUND`` (re-ground the
lifted legs one at a time, then FAULT; ``control/fault_reground.py``) instead of FAULT at once.
:meth:`C2Config.with_10hz_d1` turns all three on; ``C2Config()`` keeps them off.
Revision 65 332 (P-S8-25) corrects FAULT_REGROUND: no raw-attitude abort, contact on all four
legs with a 1.0 s hold, faulty-leg cue (d), the scaled plane gap, and the D1 step rule
suspended after a head fault; the preset turns these on, the class defaults keep revision 64.
Revision 70 369 (P-S8-28, U-S8-78 / U-S8-79 of 2026-10-27), on a non-planar pad floor: the LOC
anchors a negative corner clearance (``SoilResponseSettings.loc_anchor_*``, event
``INFO_LOC_CLEARANCE_ANCHOR``), a LEVEL stroke-budget guard keeps a lifting leg below the end
margin (:class:`LiftStrokeGuardSettings`, ``WARN_LIFT_STROKE_LIMITED``,
``FAULT_LIFT_STROKE_LIMIT``), the stroke-end FAULT is named (``FAULT_STROKE_END``) and a
stroke-end FAULT re-grounds the lifted legs first (``FaultRegroundSettings.stroke_end_entry``).
:meth:`C2Config.with_10hz_d1` turns all of them on; ``C2Config()`` keeps them off.
P-S8-36 SGS (spec 427.9 / 427.12, adopted 2026-10-30): after a LOC (preset scope ``"any_loc"``,
user decision 2026-10-30; ``"soil_sign"`` arms only with a soil sign) the first guard period
stops the run (``LiftStrokeGuardSettings.soil_stop``, event
``FAULT_LIFT_STROKE_LIMIT:soil:<legs>``); off by default, on in the preset since the spec
429.11 switch (``C2Config().with_10hz_d1(soil_stop=False)`` turns it off).
P-S8-37 R4 (R4c30, spec 429.9, adopted 2026-10-30): a LOC after the soil mode on a level settle
(tilt at most 1 deg) where P-S8-31 did not raise the target raises the run's clearance target
by ``SlopeClearanceMarginSettings.flat_soil_margin_m`` (event ``INFO_LOC_FLAT_SOIL_MARGIN``);
off by default, 0.03 m in the preset since the spec 429.11 switch
(``C2Config().with_10hz_d1(flat_soil_margin_m=0.0)`` turns it off).
LAS-b K1 (``las_k1_rules.md``, adopted by ``las_k1_rules_adopt.md``): with
``SlopeClearanceMarginSettings.flat_soil_margin_order_gate`` R4 also needs the plateau start
to follow the soil-mode start in whole periods (event
``INFO_LOC_FLAT_SOIL_MARGIN_SKIPPED:order`` when it does not); off by default, on in the
preset since the K1 switch (``C2Config().with_10hz_d1(flat_soil_margin_order_gate=False)``
turns it off), the decisions are recorded either way (meta
``slope_clearance_margin.order_gate``).
User decision 2026-11-04: the command :meth:`C2Controller.update` returns is clipped to
``+-v_max`` (``C2Config.clip_returned_command``), the internal states keep the unclipped value;
off by default, on in the preset (``C2Config().with_10hz_d1(clip_returned_command=False)``
turns it off, as the v4 results ran).
C4G2 (TOUCH phase study 2026-11-04, adopted by the user decision of 2026-11-05, spec 433): at
TOUCH -> LEVEL the twist of the motor strokes is held at ``-D_hat / k_nom`` for 1.5 s or until a
re-approach starts, and a twisting increment of the LEVEL start ramp keeps the direction of the
command (:class:`TouchTwistHoldSettings`, event ``INFO_TOUCH_TWIST_HOLD``); off by default, on in
the preset (``C2Config().with_10hz_d1(touch_twist_hold=False)`` turns it off).
K1 (same study, rejected by the user decision of 2026-11-05): a re-trigger start waits for a
second low sample (``LiftedReapproachSettings.retrigger_samples``); off by default and in the
preset (``C2Config().with_10hz_d1(reapproach_retrigger_two_samples=True)`` turns it on).
LAS-b (variant b0, adopted 2026-11-08 after the targeted runs of ``las_targeted_rules.md``):
once per run, before the LOC and the soil mode, a crawler-zone LEVEL period with a heavy load
sum, a light leg and a rising diagonal deficit scales the command to a mean of 0.16 ``v_max``
for up to 1.5 s (:class:`LiftoffApproachSlowSettings`, events ``INFO_LIFTOFF_SLOW`` /
``INFO_LIFTOFF_SLOW_END``); off by default, on in the preset
(``C2Config().with_10hz_d1(liftoff_approach_slow=False)`` turns it off). Its end ramp
(``end_ramp_periods``, ``las_revA_targeted_rules.md`` 1.3, event
``INFO_LIFTOFF_SLOW_RAMP_END``) is 0 = off in the class and the preset alike.
K-2 (TOUCH phase measure, control-expert design 2026-11-10, not adopted): a ``touch_seen`` leg
does not stop on its first touchdown sample; it creeps on at ``creep_frac`` ``v_max`` and latches
on a window of touchdown loads (mean and minimum) or after ``cap_m`` of motor stroke (event
``INFO_TOUCH_CREEP_CAP``), instead of the 0.5 s hold and the P-S8-27 dip allowance
(:class:`TouchCreepLatchSettings`); off by default and in the preset.
P-S8-29 (user decision 2026-10-28, variant V2b): on a creeping pad DONE may accept a twist load
up to 15 kN that has stopped rising once attitude and clearance have held for 10 s
(:class:`TwistCompletionRelaxSettings`, event ``INFO_TWIST_UNSETTLED``); preset on, default off.
Only the start-IMU form exists
(the late IMU read C1 is not implemented). ``C2Config()`` keeps every R8 setting off, so the
R7 commands stay bit for bit.

With a level target, ``check_time_s = 0``, the rectangular probe without stroke guard, the
per-axis band, the 3 kN re-level margin (``allow_legacy_relevel_margin``) and the R4 probe
judge (verdict re-ground rule, no attitude quality gate, full stiffness window) the run is the
revision R2 run bit for bit (the reduced-model traces have no CHECK); with CHECK the same run
starts ``check_time_s`` later. The R4 and R4.1 defaults have their own regression traces
(``04_scripts/03_control/export_c2_r4_traces.py``); :meth:`C2Config.with_r41_behaviour` turns
the R5 changes off and reproduces the R4.1 commands and phases bit for bit. The GE1 shadow adds
``shadow_*`` and ``INFO_FLOOR_NONPLANAR`` events only (:func:`is_shadow_event`).

Combined contact judge (``control/ground_contact.py``): the probe of PROBE is a
:class:`~outrigger_sim.control.ground_contact.ProbeRound`; besides the decided stiffness verdict
it records the attitude response against the kinematic ``J`` and keeps each probe within the
attitude limit of decision D4. READY also reports a locked pressure above 350 bar
(``actuator.locked_pressure_limit_Pa``, CLAUDE.md '압력 센서') as a warning event, once per leg.

The per-period order of operations reproduces the discrete control law of the reduced
model (``04_scripts/03_control/run_c2_revision.py`` class ``C2R``, gain set ``R:BS_hold``, on
top of ``run_c2_timedomain.py`` ``C2D`` and ``04_scripts/01_dynamics/run_control_comparison.py``),
which the design verified; ``05_tests/unit/test_c2.py`` replays recorded traces of that model.

Units SI (m, rad, N, s). Per-leg arrays follow ``LEG_ORDER`` (FL, FR, RL, RR).
"""

from __future__ import annotations

import logging
import math
from collections import deque
from collections.abc import Sequence
from dataclasses import asdict, dataclass, field, replace
from enum import Enum, StrEnum
from typing import Any, Literal

import numpy as np
from numpy.typing import ArrayLike, NDArray

from outrigger_sim.control import fault_reground
from outrigger_sim.control.extend_start_bound import (
    LineFillGateParams,
    retract_need_upper_bound,
)
from outrigger_sim.control.fault_reground import (
    ContactRule,
    FaultRegroundRun,
    FaultRegroundSettings,
    RegroundCue,
    RegroundEnd,
    RegroundSample,
    RegroundTarget,
    RegroundTrigger,
    TargetOutcome,
)
from outrigger_sim.control.ground_contact import (
    LoadBand,
    ProbeD6Settings,
    ProbeReading,
    ProbeResult,
    ProbeRound,
    ProbeSensitivity,
    ProbeSequence,
    ProbeSettings,
    RegroundRule,
    SealBandRule,
    attitude_sensitivity_rad_m,
    classify_load,
)
from outrigger_sim.control.lock_start_b import (
    B3End,
    BEnd,
    CompletionFlags,
    CylinderGeometry,
    FloorInputs,
    LevelDonePath,
    LockStartB,
    LockStartBSettings,
    LsbComponent,
)
from outrigger_sim.control.standstill import (
    GyroBiasEstimate,
    GyroBiasOutcome,
    StandstillGate,
    StandstillGateSettings,
    StandstillGateState,
    deg_per_hour,
    gyro_bias_motion_limit_rad_s,
    gyro_bias_window_s,
    window_statistics,
)
from outrigger_sim.control.target import (
    INTERIM_B_NOSE_UP_PITCH_SPAN_RAD,
    AttitudeTarget,
    CrawlerSettleMap,
    SlopeLimitMode,
    TargetAcceptance,
    TargetCheck,
    TargetCode,
    TargetLimits,
    check_target,
    floor_usage,
    ramp_reference,
)
from outrigger_sim.control.two_pressure import (
    BODY_MASS_WITHOUT_YAML_KG,
    NOMINAL_DEAD_LENGTH_M,
    D6Witness,
    ExtendStartRule,
    FallbackRatioChoice,
    FallbackRatioSource,
    FallbackSlopeInputs,
    ImuMassSource,
    LoadEstimate,
    PressureForces,
    TwoPressureMonitor,
    TwoPressureSettings,
)
from outrigger_sim.control.zero_calibration import (
    LegCalibration,
    SkipReason,
    ZeroCalibration,
    ZeroCalibrationMode,
    ZeroCalibrationSettings,
)
from outrigger_sim.params import LEG_ORDER, Params, ParamsError
from outrigger_sim.sensors.attitude import (
    ATTITUDE_FILTER_STAGE_COUNT,
    ATTITUDE_FILTER_TIME_CONSTANT_S,
    AttitudeEstimate,
    AttitudeEstimator,
    CascadedLowPass,
)
from outrigger_sim.sensors.hydraulic import (
    leg_annulus_areas_from_params,
    leg_head_areas_from_params,
)
from outrigger_sim.sensors.imu import IMU_MOUNT_C1_BODY_M, STANDARD_GRAVITY_M_S2
from outrigger_sim.signals import DEFAULT_CONTROL_PERIOD_S, LEG_COUNT, Command, Measurements

logger = logging.getLogger(__name__)

C2_CONTROLLER_NAME = "C2"
C2_REVISION = "R7"
R8_REVISION = "R8-D1 (C2)"
"""Meta revision of a config with R8 settings (:meth:`C2Config.with_10hz_d1`)."""
DESIGN_SOURCE = (
    "00_docs/04_control/c2_design.md section 14, revision R1 section 16, revision R2 section 17; "
    "revision R3 00_docs/04_control/s6_control_spec.md section 2 (user decisions 2026-10-21); "
    "revision R5 s6_control_spec.md revision 7 section 42.1 (user decisions 2026-10-22); "
    "revision R6 s6_control_spec.md 51.1, 53.3-53.4, 57, 59.1 J-7, 61.3, 63-64 (U43-U65); "
    "revision R7 s6_control_spec.md 82.5, 86.1-86.3 (user decisions C and provisional B); "
    "R8-D1 preset s6_control_spec.md rev. 26 101, rev. 30 136 / 139 (C2, 2026-10-24)"
)

# Crawler footprint box in body xy (m): parts_classified.csv row 'COMPOUND' bbox, CAD (X, Z)
# -> body (y, x). Not in the YAML; same value as 04_scripts/01_dynamics/dyn_model.py
# geometry_from_params (used by the reduced model the design was verified on).
CRAWLER_XY_BOX_M = ((-1.840, 1.844), (-1.366, 1.366))
CRAWLER_CORNER_NAMES = ("RR", "RL", "FR", "FL")
"""Corners of ``C2Geometry.crawler_corners_xy_m`` in its order (x_min / x_max = rear / front,
y_min / y_max = right / left)."""

# Float sample times (k * T) may miss the touch hold time by rounding; this slack keeps the
# latch on the intended period (same value as the reduced model, design 14.4).
TOUCH_HOLD_SLACK_S = 1e-9

# REANCHOR comparison slacks, the values of the reduced model the design verified (design 17.7
# Q5): float sample times may miss a hold time by rounding, the slope threshold is compared in
# radians converted from degrees, and the return ends once the commanded travel is this small.
REANCHOR_HOLD_SLACK_S = 1e-9
REANCHOR_THETA_SLACK_RAD = 1e-12
REANCHOR_RETURN_DONE_M = 1e-10

OIL_BULK_MODULUS_KEY = "actuator.oil_bulk_modulus_eff_Pa"
OIL_DEAD_LENGTH_KEY = "actuator.oil_dead_length_m"
LOCKED_PRESSURE_LIMIT_KEY = "actuator.locked_pressure_limit_Pa"
RETRACT_LOCK_ROD_PRESSURE_KEY = "actuator.rod_side.p_r0_after_retract_Pa"
CB_LAG_TAU_KEY = "actuator.rod_side.release_tau_s"

# Spec 2.3 A5: stroke window of a READY target change, 10 mm stroke margin + 3 mm for the
# predictor error (-2.39 ... +2.35 mm against the envelope map).
TARGET_STROKE_MARGIN_M = 0.013

# Spec 2.6 Z1: worst stroke of an accepted target at the 50 mm clearance target and its slope
# with the clearance target (s6_control_spec.json envelope_rule_A.worst_accepted,
# heave_target_rule); the stroke must stay 10 mm inside s_max (c* <= 92 mm, spec 65.3).
WORST_ACCEPTED_STROKE_M = 0.6422
WORST_STROKE_PER_CLEARANCE = 1.005
REFERENCE_CLEARANCE_M = 0.05
CLEARANCE_RULE_STROKE_MARGIN_M = 0.010
ENVELOPE_STROKE_MAX_M = 0.6948
"""Stroke end the envelope behind rule A was computed for (spec 65.3: the measured soft end;
642.2 mm worst static stroke, so ``c* <= 92 mm``)."""
STROKE_SOFT_MAX_M = 0.6948
"""Spec 65.3 (user decision): software stroke end = the stroke sensor's measured range; the
FAULT threshold (1 mm before), the A5 window (13 mm) and the 10 mm end margins count from
``min(s_max, STROKE_SOFT_MAX_M)``, so a plant with the 0.68 m YAML stroke keeps its limits."""
STROKE_END_MARGIN_M = 0.010
"""Spec 65.1 / 65.3: end margin of the READY heave tail guard (0.6848 m for a 0.70 m plant)."""

# Spec 20.2 P5: the READY re-level threshold must lie this far above the LEVEL guard threshold.
RELEVEL_ABOVE_GUARD_N = 2500.0
"""Spec 65.2 (U68): READY re-level threshold >= guard margin + 2.5 kN (was 2 kN)."""

# CHECK end and comparisons of float sample times (same convention as the touch hold).
CHECK_TIME_SLACK_S = 1e-9


# --- configuration -------------------------------------------------------------------------


class C2Phase(StrEnum):
    """Controller phase (design 14.2)."""

    CHECK = "check"
    """Standstill on the crawler, measures ``(phi_c, theta_c)``, then A0-A4 (spec C1)."""
    IDLE = "idle"
    """Target rejected at CHECK: legs held, code kept, warning event; not a fault (C2)."""
    TOUCH = "touch"
    LEVEL = "level"
    DONE = "done"
    REANCHOR = "reanchor"
    """Pad re-anchoring after the first DONE (revision R2, design 17)."""
    PROBE = "probe"
    READY = "ready"
    FAULT = "fault"
    FAULT_REGROUND = "fault_reground"
    """P-S8-24 (spec rev. 64 323): after a head-sensor fault, the lifted legs are re-grounded
    one at a time, then FAULT."""


FAULT_REGROUND_ENTRY_PHASES = frozenset(
    {C2Phase.LEVEL, C2Phase.DONE, C2Phase.REANCHOR, C2Phase.PROBE, C2Phase.READY}
)
"""Spec 323.2: phases from which a head-sensor fault goes to FAULT_REGROUND (the machine is on
its legs); a fault in CHECK / TOUCH stops at once."""
GEOMETRY_GATE_PHASES = frozenset({C2Phase.DONE, C2Phase.PROBE, C2Phase.READY})
"""GE1'-c (spec 32.1): phases in which the standstill gate may open (the probe moves are kept
out by the command-free time)."""
CRAWLER_LIFTED_PHASES = frozenset(
    {
        C2Phase.LEVEL,
        C2Phase.DONE,
        C2Phase.REANCHOR,
        C2Phase.PROBE,
        C2Phase.READY,
        C2Phase.FAULT_REGROUND,
    }
)
"""D1'' (spec rev. 48 218.4, P-S8-14): phases after the crawler left the ground, in which a
head step is judged by the IMU residual (the crawler load of CHECK / TOUCH is not in the leg
sum). FAULT keeps the D1' sum rule. FAULT_REGROUND is entered from lifted phases only (spec
rev. 65 332.4). With the soil response on, the LOC replaces this phase rule (P-S8-23 ②, spec
rev. 64 322.1: LEVEL and the soil mode carry crawler load)."""
REFERENCE_UPDATE_PHASES = frozenset({C2Phase.DONE, C2Phase.READY})
"""GE1'-b: phases whose entry arms a refresh of the shadow reference."""
REAPPROACH_PHASES = frozenset({C2Phase.LEVEL, C2Phase.DONE, C2Phase.PROBE, C2Phase.READY})
"""P-R8-12 / P-R8-13: phases in which a lifted leg is watched and re-approaches (spec 172.1;
DONE is the one-period hand-over to PROBE / READY)."""
NO_REAPPROACH_STRONG_COUNTS = (0,) * LEG_COUNT
"""P-S8-16 RT 1: the other-diagonal confirmation counts of a run with nothing counted yet."""
REAPPROACH_DEFERRED_EVENT = "leg_reapproach_deferred"
"""P-S8-16 RT 1: event prefix of a deferred other-diagonal start (``:<leg>``, not a warning)."""
REAPPROACH_DEFERRED_RETRIGGER_REASON = "retrigger"
"""K1: ``leg_reapproach_deferred:<leg>:retrigger``, a re-trigger waiting for its second sample."""
R8_RETRIGGER_CONFIRM_SAMPLES = 2
"""K1 (TOUCH phase study, user decision 2026-11-04): consecutive low samples of a re-trigger."""
COMMAND_COMPONENT_NAMES = (
    "attitude",
    "heave",
    "twist",
    "guard",
    "reapproach",
    "touch_twist",
    "phase_path",
)
"""P-R8-14 (spec rev. 34 179.1) / P-R8-15 (rev. 35 188.2): keys of
:attr:`C2Controller.command_components_m_s`, read by the runner's ``r8_series.cmp_<name>_u``
columns. ``phase_path`` is the command of a period that ran no LEVEL step."""


class OutputLimit(StrEnum):
    """P-R8-15 (spec rev. 35 188.2): the stages between the raw command and the computed
    output, keys of :attr:`C2Controller.output_limit_flags`."""

    SPEED_SCALE = "speed_scale"
    """LEVEL: the whole vector scaled to ``v_max`` (design 6.1)."""
    CRAWLER_RULE = "crawler_rule"
    """LEVEL: the crawler-zone heave so that no leg retracts (R1)."""
    STROKE_END = "stroke_end"
    """Stroke-end clipping (LEVEL, REANCHOR), the stroke-end FAULT stop and the spec 99.3 end
    slowdown."""
    INCREMENT = "increment"
    """The R8 increment limit, or the R7 output ramp."""
    LIFTOFF_SLOW = "liftoff_slow"
    """LEVEL: the LAS-b lift-off approach slowdown scaled the command to its mean
    (:class:`LiftoffApproachSlowSettings`)."""


class ContactJudge(StrEnum):
    """How leg loads are judged (design 14.1 ``contact``)."""

    PRESSURE = "pressure"
    """Raw pressure reading only."""
    COMBINED = "combined"
    """Lower bound ``P - F_band``, free-air offset at touchdown, probe after levelling."""


@dataclass(frozen=True)
class C2Gains:
    """Loop gains (design section 9, user decision 2026-10-21)."""

    attitude_kp_1_s: float = 0.4
    """Roll / pitch proportional gain (rad/s per rad)."""
    attitude_ki_1_s2: float = 0.02
    """Roll / pitch integral gain (rad/s per rad s)."""
    heave_kz_1_s: float = 0.5
    """Heave gain on the clearance error (m/s per m)."""
    twist_ktw_1_s: float = 1.0
    """Twist loop gain on ``n^T P / k_nom`` (proposal N2: 0.5 -> 1.0)."""
    guard_kg_1_s: float = 1.0
    """F_min guard gain on the load deficit / ``k_nom`` (proposal N3: 0.5 -> 1.0)."""


@dataclass(frozen=True)
class C2Filters:
    """Signal filters; every stage is the forward-Euler stage of ``sensors.attitude``."""

    attitude_time_constant_s: float = ATTITUDE_FILTER_TIME_CONSTANT_S
    """Per-stage tau of the attitude low-pass (user decision 2026-10-20)."""
    attitude_stage_count: int = ATTITUDE_FILTER_STAGE_COUNT
    completion_time_constant_s: float = 1.0
    """Extra stage on the filtered attitude for completion and re-level checks (design 14.2)."""
    clearance_time_constant_s: float = 0.2
    """Low-pass on the stroke-based crawler clearance for the heave loop (proposal N1)."""
    crawler_rule_pressure_time_constant_s: float = 0.2
    """Low-pass on the cylinder force for the crawler-zone clearance estimate (R1, 16.2)."""
    twist_load_time_constant_s: float | None = None
    """R8 C2 (spec 136, 139 P-4): one stage on ``n^T P`` of the twist loop only; the F_min
    guard keeps the raw per-leg reading. ``None`` = no filter (R7)."""


class IntegratorBandMode(StrEnum):
    """Upper bound of the conditional integration (spec 16.2 P2)."""

    AXIS = "axis"
    """Each axis integrates while its own error is inside the band (R2 / R3)."""
    JOINT = "joint"
    """Both axes integrate only while ``max(|e_phi|, |e_theta|)`` is below the upper bound;
    the 0.01 deg lower bound stays per axis (R4 default)."""


@dataclass(frozen=True)
class C2Thresholds:
    """Phase, guard and completion thresholds (design 14.4-14.6, reduced model values)."""

    touch_load_factor: float = 1.5
    """Touchdown when the leg load reaches this multiple of F_min (pad preload)."""
    touch_hold_s: float = 0.5
    """R1 (16.3): the touchdown load must hold without a break this long before a leg latches
    (2/3 of the 0.75 s period of the rocking on the crawler)."""
    touch_approach_speed_fraction: float = 0.25
    """R1 (16.3): extension speed / ``v_max`` of a leg that has seen the touchdown load once."""
    free_air_window_s: float = 5.0
    """Combined judge: free-air reading = median of the readings of the first 5 s."""
    rod_weight_N: float = 1047.2
    """Rod + pad weight seen by the free-air reading (reduced model ``rod_weight_N``)."""
    clearance_target_m: float = 0.05
    """Crawler clearance after levelling (YAML ``simulation.crawler_clearance_m``)."""
    lifted_clearance_m: float = 0.01
    """``lifted`` latches once the clearance estimate exceeds this."""
    crawler_zone_release_m: float = 0.02
    """R1 (16.2): the crawler zone (add pure heave instead of retracting) ends once the slow
    clearance estimate reaches this."""
    crawler_zone_rearm_m: float = 0.01
    """R1 (16.2): the crawler zone starts again only below this; the 10 mm hysteresis keeps the
    3 Hz rocking from toggling the rule."""
    integrator_band_rad: tuple[float, float] = (math.radians(0.01), math.radians(0.2))
    """Conditional integration: integrate only while ``low < |error| < high``."""
    integrator_band_mode: IntegratorBandMode = IntegratorBandMode.JOINT
    """Spec 16.2 P2 (U17): ``joint`` (default) applies the upper bound to the larger of the two
    axis errors, so a moving axis does not charge the other axis's integrator; ``axis`` is the
    per-axis band of R2 / R3 (their regression traces)."""
    integrator_limit_rad_s: float = 0.02
    twist_deadband_N: float = 2000.0
    guard_margin_N: float = 5000.0
    """The guard acts below ``F_min + guard_margin_N``."""
    done_attitude_rad: float = math.radians(0.03)
    done_clearance_tolerance_m: float = 2e-3
    done_twist_N: float = 3000.0
    done_hold_s: float = 1.0
    relevel_attitude_rad: float = math.radians(0.07)
    relevel_load_margin_N: float = 7500.0
    """READY re-levels when the lowest load estimate drops below ``F_min + margin``. U68 (spec
    65.2): guard 5 + overshoot 1.2 + 3 sigma 1.24 kN -> 7.5 kN (ASSUMPTION, L1-R; R4-R5: 7 kN,
    R2 / R3: 3 kN, which left READY idle 2 kN below the guard threshold)."""
    stroke_end_fault_margin_m: float = 1e-3
    stroke_end_fault_speed_m_s: float = 1e-5
    """A leg counts as 'still asked to extend' above this command."""
    stroke_end_fault_time_s: float = 2.0
    stroke_end_clip_margin_m: float = 1e-4
    locked_pressure_warning_margin_Pa: float = 5e5
    """E-4 (U72): READY warns above the locked limit minus this (345 bar for 350 bar); the
    sensor error near 350 bar is about 3 bar after the calibration. R5: 0."""
    locked_pressure_prewarning_Pa: float | None = 300e5
    """E-4: head-side pre-warning (``locked_pressure_prewarning:<leg>``); ``None`` = off."""
    allow_legacy_relevel_margin: bool = False
    """Skip the P5 check ``relevel_load_margin_N >= guard_margin_N + 2 kN``; only for replaying
    the R2 / R3 regression traces (3 kN)."""

    def __post_init__(self) -> None:
        object.__setattr__(
            self, "integrator_band_mode", IntegratorBandMode(self.integrator_band_mode)
        )
        required_N = self.guard_margin_N + RELEVEL_ABOVE_GUARD_N
        if not self.allow_legacy_relevel_margin and self.relevel_load_margin_N < required_N:
            raise ValueError(
                f"relevel_load_margin_N {self.relevel_load_margin_N:.0f} N < guard_margin_N + "
                f"{RELEVEL_ABOVE_GUARD_N:.0f} N = {required_N:.0f} N (spec 20.2 P5): READY "
                "would wait below the LEVEL guard threshold"
            )


class ReanchorDirection(StrEnum):
    """Pitch directions in which REANCHOR applies (spec 82.5, R7 candidate)."""

    BOTH = "both"
    """``|theta_t - theta_anchor| >= theta_min`` (H2, R2-R6)."""
    NOSE_DOWN_ONLY = "nose_down_only"
    """Option C: only ``theta_anchor - theta_t >= theta_min`` (relative nose-down, theta > 0 =
    nose down); a relative nose-up slope is skipped as ``reanchor_skipped:nose_up``."""
    OFF = "off"
    """Never (``reanchor_skipped:direction_off``)."""


class StopPredictor(StrEnum):
    """How the REANCHOR MOVE judges the stop reading (R8 R-1, spec 99.3, 139 P-6)."""

    OFF = "off"
    """The reading itself (R2-R7)."""
    READING_RATE = "reading_rate"
    """``P_hat = P - r_hat (1 + d)`` with ``r_hat`` the mean unloading per period over the
    last ``stop_predictor_intervals`` periods of the step and ``d`` the output delay: the
    reading is one period old and the stop acts ``d`` periods late."""


@dataclass(frozen=True)
class ReanchorSettings:
    """Pad re-anchoring after the first levelling (design 17, revision R2, option set H4).

    The fields are the settings of design 17.7 Q2 without their ``reanchor_`` prefix.
    """

    enable: bool = True
    direction: ReanchorDirection = ReanchorDirection.NOSE_DOWN_ONLY
    """Spec 82.5: user decision C (no H4 on a nose-up slope) first. Whether the nose-down side
    also goes ``off`` is still open; that decision changes only this default.
    :meth:`C2Config.with_r6_behaviour` restores ``both``."""
    theta_min_rad: float = math.radians(2.5)
    """Applied only when the filtered pitch on the crawler (at TOUCH -> LEVEL) is at least
    this large; the tangential force grows with the slope squared (design 17.2.2)."""
    wait_s: float = 2.0
    """Standstill between the first DONE and the first move."""
    speed_fraction: float = 0.1
    """Speed of the fastest leg / ``v_max`` (0.25 broke the F_min + 5 kN criterion)."""
    stair_N: tuple[float, ...] = (45e3, 30e3, 20e3, 20e3)
    """Stop reading of the target leg per step, before the floor; one step per entry."""
    floor_abs_N: float = 20e3
    floor_margin_N: float = 11.5e3
    """Stop floor ``F_min + F_band + margin``: 5 kN criterion + hold-phase drop + pressure noise
    (design 17.3); U69 (spec 65.2): 5 + 5.2 + 1.24 kN -> 11.5 kN (R2-R5: 10 kN)."""
    targets: tuple[str, ...] = ("RR", "RL")
    """Target legs, cycled over the steps: the lighter axle (case C mass: the rear)."""
    hold_s: float = 1.0
    """Standstill after the stop, before the commanded travel is returned."""
    hold2_s: float = 1.0
    """Standstill after the return, before the next step."""
    other_margin_N: float = 5e3
    """MOVE aborts when a non-target load estimate drops below ``F_min + margin``."""
    hold_guard_margin_N: float = 0.0
    """HOLD aborts when any load estimate drops below ``F_min + margin``."""
    max_step_stroke_m: float = 8e-3
    """MOVE aborts at this commanded travel (about 3 x the expected 1.2-2.9 mm)."""
    attitude_abort_rad: float = math.radians(0.07)
    """Aborts when the completion-filtered roll or pitch exceeds this (re-level trigger)."""
    stroke_end_margin_m: float = 0.01
    """Applied only when every motor stroke is this far from both stroke ends."""
    after_probe: bool = True
    """H5a (spec 22.4, ``reanchor_after_probe``): with the combined judge the first DONE probes
    first and REANCHOR follows the probe, so its stop floor uses the measured ``F_band``;
    ``False`` = R2-R4.1 order (REANCHOR at the first DONE, probe after the trim)."""
    stop_predictor: StopPredictor = StopPredictor.OFF
    """R8 R-1: stop on the predicted reading (``reading_rate``) instead of the reading."""
    stop_predictor_intervals: int = 3
    """R-1: ``r_hat`` from up to this many period-to-period changes (4 readings)."""

    def __post_init__(self) -> None:
        if not 0.0 < self.speed_fraction <= 1.0:
            raise ValueError(f"speed_fraction must be in (0, 1], got {self.speed_fraction!r}")
        if self.stop_predictor_intervals < 1:
            raise ValueError("stop_predictor_intervals must be >= 1")
        object.__setattr__(self, "stop_predictor", StopPredictor(self.stop_predictor))
        if not self.stair_N:
            raise ValueError("stair_N needs at least one step")
        unknown = [leg for leg in self.targets if leg not in LEG_ORDER]
        if not self.targets or unknown:
            raise ValueError(f"targets must be leg names of {LEG_ORDER}, got {self.targets!r}")
        object.__setattr__(self, "direction", ReanchorDirection(self.direction))
        object.__setattr__(self, "stair_N", tuple(self.stair_N))
        object.__setattr__(self, "targets", tuple(self.targets))


@dataclass(frozen=True)
class TargetSettings:
    """Roll / pitch target, its acceptance and ramp (revision R3, spec 2.2-2.4)."""

    target: AttitudeTarget = field(default_factory=AttitudeTarget)
    """Target requested at the start of a run (judged at the end of CHECK; default level)."""
    slope_limit_mode: SlopeLimitMode = SlopeLimitMode.OPERATING
    """``verification`` (5.5 / 3.5 deg D8 / relative diamond) for the simulation checks only."""
    acceptance: TargetAcceptance = TargetAcceptance.REJECT
    """U1: reject; ``project`` is an option, ``off`` only for trace replays beyond the limits."""
    check_time_s: float = 2.0
    """C1 standstill (ASSUMPTION); 0 skips it (TOUCH runs in the first period, as in R2)."""
    check_average_s: float = 1.0
    """C1: ``(phi_c, theta_c)`` = mean filtered attitude over this window (ASSUMPTION); with
    ``r8.check_attitude_from_raw_tilt`` the mean raw IMU-rate tilt."""
    check_quiet_after_motion_s: float = 0.5
    """P-R8-9 ``T_q`` (ASSUMPTION, spec 158.1: valve lag tail and the first half period of the
    rocking): the raw-tilt CHECK window starts this long after the last nonzero leg command
    (the zero-calibration round trip included). Unused on the filtered-attitude path."""
    roll_ramp_rate_rad_s: float = math.radians(0.4)
    """R1 (U4): reference ramp of a READY change (ASSUMPTION)."""
    pitch_ramp_rate_rad_s: float = math.radians(0.25)
    crawler_settle_map: CrawlerSettleMap | None = None
    """X5: floor estimate of A1 / A4 in the verification mode
    (:meth:`CrawlerSettleMap.for_level`); ``None`` = identity. Operating mode: identity only."""
    check_max_s: float = 10.0
    """B1' (U31-a): CHECK is extended up to this long while the bias window is not quiet or
    shorter than ``T_b``; ``check_max_s = check_time_s`` never extends (R4.1)."""
    gyro_noise_std_rad_s: float = 0.0
    """B1' / GE1' gate: per-sample gyro white noise ``sigma_g`` of the grade (from the IMU
    setting, ``ImuErrorConfig.gyro_noise_std_rad_s``; ASSUMPTION in simulation)."""
    gyro_bias_target_std_rad_s: float = deg_per_hour(4.0)
    """B1' (spec 39): ``T_b = clamp(T (sigma_g / target)^2, check_time_s, check_max_s)``
    (ASSUMPTION 4 deg/h: ideal 2 s, good 2.5 s, normal 10 s)."""
    gyro_bias_max_rate_rms_rad_s: float | None = math.radians(0.01)
    """B1' (spec 32.2, 39, 44.2): noise-corrected RMS about the window mean, per axis, above
    which a ``gyro_bias_max_rate_rms_window_s`` window is moving (ASSUMPTION); the limit of a
    ``T_b`` window is :meth:`gyro_bias_motion_limit_rad_s`. ``None`` = no motion condition
    (R4.1)."""
    gyro_bias_max_rate_rms_window_s: float = 2.0
    """R5-B (U41-a): window length the base limit belongs to."""
    gyro_bias_max_rate_rms_cap_rad_s: float = math.radians(0.02)
    """R5-B (U41-a): the scaled limit never exceeds this (reached at a 10 s window)."""
    gyro_bias_plausible_rad_s: float | None = deg_per_hour(60.0)
    """B1' (spec 32.2): an estimate above 3 x the normal grade bias is discarded; ``None`` =
    no check (R4.1)."""
    relative_pitch_span_nose_up_rad: float | None = None
    """R7 (spec 86.3): nose-up half-span of the D8 / relative diamonds on top of the mode's
    limits (:attr:`TargetLimits.relative_pitch_span_nose_up_rad`); ``None`` = symmetric. The
    provisional B operating value is :meth:`C2Config.with_interim_b`. Operating mode only: the
    verification mode keeps its symmetric 5.5 / 3.5 deg check range (spec revision 22 90.2)."""

    def __post_init__(self) -> None:
        if self.check_time_s < 0.0 or self.check_average_s <= 0.0:
            raise ValueError("check_time_s must be >= 0 and check_average_s > 0")
        if self.check_quiet_after_motion_s < 0.0:
            raise ValueError("check_quiet_after_motion_s must be >= 0")
        if self.check_max_s < self.check_time_s:
            raise ValueError("check_max_s must be >= check_time_s")
        if self.gyro_noise_std_rad_s < 0.0 or not self.gyro_bias_target_std_rad_s > 0.0:
            raise ValueError("gyro_noise_std_rad_s must be >= 0, the target std > 0")
        if not (self.roll_ramp_rate_rad_s > 0.0 and self.pitch_ramp_rate_rad_s > 0.0):
            raise ValueError("ramp rates must be > 0")
        object.__setattr__(self, "slope_limit_mode", SlopeLimitMode(self.slope_limit_mode))
        object.__setattr__(self, "acceptance", TargetAcceptance(self.acceptance))
        is_operating = self.slope_limit_mode is SlopeLimitMode.OPERATING
        if is_operating and not self.settle_map.is_identity:
            raise ValueError(
                "crawler_settle_map: the operating mode judges the measured attitude (user "
                "decision U12); a settle map is for the verification mode only"
            )
        if not is_operating and self.relative_pitch_span_nose_up_rad is not None:
            raise ValueError(
                "relative_pitch_span_nose_up_rad: the provisional B nose-up limit "
                "(C2Config.with_interim_b) is an operating limit; the verification mode keeps "
                "its symmetric check range (spec revision 22 90.2)"
            )

    @property
    def limits(self) -> TargetLimits:
        limits = TargetLimits.for_mode(self.slope_limit_mode)
        if self.relative_pitch_span_nose_up_rad is None:
            return limits
        return replace(limits, relative_pitch_span_nose_up_rad=self.relative_pitch_span_nose_up_rad)

    @property
    def settle_map(self) -> CrawlerSettleMap:
        return self.crawler_settle_map or CrawlerSettleMap.identity()

    def gyro_bias_window_s(self, period_s: float) -> float:
        """B1' averaging length ``T_b`` for gyro samples of ``period_s`` (spec 39)."""
        return gyro_bias_window_s(
            self.gyro_noise_std_rad_s,
            self.gyro_bias_target_std_rad_s,
            period_s,
            self.check_time_s,
            self.check_max_s,
        )

    def gyro_bias_motion_limit_rad_s(self, window_s: float) -> float | None:
        """B1' motion limit ``omega_th(T_b) = min(base sqrt(T_b / 2 s), cap)`` (spec 44.2)."""
        if self.gyro_bias_max_rate_rms_rad_s is None:
            return None
        return gyro_bias_motion_limit_rad_s(
            window_s,
            self.gyro_bias_max_rate_rms_rad_s,
            self.gyro_bias_max_rate_rms_window_s,
            self.gyro_bias_max_rate_rms_cap_rad_s,
        )


class RodStrokeFallback(StrEnum):
    """Rod stroke derived when a reading has no ``stroke_corrected_m``."""

    OPERATING_OIL_COLUMN = "operating_oil_column"
    """``s - F / k_oil(e_op)`` with the oil column at the operating extension: the L1 lumped
    split ``1 / k_oil + 1 / k_s = 1 / k_n`` (dynamics-expert, R5 default)."""
    STROKE_OIL_COLUMN = "stroke_oil_column"
    """``s - F / k_oil(s)`` with the extension-dependent column (R4.1; L2 / L2b plants)."""
    REQUIRED = "required"
    """No fallback: a reading without ``stroke_corrected_m`` is an error."""


class GeometryJudge(StrEnum):
    """R6-G (J-7): whether the GE2 geometry cues act (spec 57, U59, U61)."""

    SHADOW = "shadow"
    """Recorded only (R5)."""
    ACTIVE = "active"
    """READY re-level + probe on G1-L / G1-S / G2 (combined judge only; the pressure judge is
    always shadow, U59)."""


@dataclass(frozen=True)
class GeometryJudgeSettings:
    """R6-G settings (spec 37.3, 49.4, 57; ASSUMPTION values)."""

    mode: GeometryJudge = GeometryJudge.ACTIVE
    repeat_window_s: float = 30.0
    """37.3: the same trigger key again within this time -> ``WARN_SUPPORT_CHANGE_REPEAT``."""
    mismatch_load_change_N: float = 3000.0
    """K-6 / D7: a G1-S leg whose net force changed less than this since the reference ->
    ``WARN_GEOMETRY_PRESSURE_MISMATCH``."""

    def __post_init__(self) -> None:
        object.__setattr__(self, "mode", GeometryJudge(self.mode))


class RetractTailMode(StrEnum):
    """Shape of the R-H4' extension tail (spec 65.1, U66 / U67)."""

    READY_HEAVE = "ready_heave"
    """Just before READY: all four legs extend ``tail_m`` together (pure heave: no load or
    attitude change), settle, lock. Once per READY entry after a retraction."""
    PER_TRANSITION = "per_transition"
    """Spec rev. 11 (legacy option): each grounded leg whose last move was a retraction, at
    DONE / READY entry and the REANCHOR stop."""


@dataclass(frozen=True)
class LockTailSettings:
    """U62 / U66 / U67 (R-H4', spec 63.3, 65.1): extension tail before READY locks."""

    enable: bool = True
    mode: RetractTailMode = RetractTailMode.READY_HEAVE
    tail_m: float = 1.5e-3
    """``retract_tail_m`` (U66: 1.5 mm; 2.0 mm covers the adverse case, ASSUMPTION)."""
    speed_fraction: float = 0.25
    """``retract_tail_speed_fraction`` of ``v_max``."""
    settle_s: float = 0.2
    """``tail_settle_s``: standstill after the tail before READY acts."""
    end_overshoot_margin_m: float = 0.0
    """Extra stroke kept clear of the stroke-end guard when deciding whether the READY tail
    fits (``WARN_TAIL_SKIPPED:stroke_margin``); covers the overshoot after the tail. 0 keeps
    the pre-2026-10-27 rule; the R8 preset uses 0.5 mm."""

    def __post_init__(self) -> None:
        object.__setattr__(self, "mode", RetractTailMode(self.mode))
        if self.tail_m < 0.0 or not 0.0 < self.speed_fraction <= 1.0:
            raise ValueError("tail_m must be >= 0 and speed_fraction in (0, 1]")
        if self.end_overshoot_margin_m < 0.0:
            raise ValueError("end_overshoot_margin_m must be >= 0")


class TwistGainReference(StrEnum):
    """Stiffness the twist and guard gains are divided by (R8, spec 135, 139 P-5, U-R8-8)."""

    NOMINAL = "k_nom"
    """``k_nom`` (R7)."""
    MEASURED_SII = "measured_Sii"
    """``k_nom`` times the median ratio of the probe-measured ``S_ii`` to the head-only nominal
    ``S_ii`` (``C2Geometry.load_sensitivity_diag_N_m``) over the legs of the last probe round
    the stiffness cue calls grounded (spec 144); ``pre_probe_stiffness_scale`` before a probe."""


@dataclass(frozen=True)
class IncrementLimit:
    """Output change per leg and period, replacing the soft ramp at 10 Hz (spec 99.3, 99.4).

    Symmetric 0.25 is fixed by Chrono bundle C (U-R8-27, 2026-10-24); a fraction of 0.1 or
    less is not allowed.
    """

    fraction_per_period: float = 0.25
    """``|u_k - u_(k-1)| <= fraction v_max`` per leg (R8 C2 default 0.25, spec 134)."""
    guard_fraction_per_period: float = 0.25
    """Limit of a leg whose change has the sign of the F_min guard term this period."""

    def __post_init__(self) -> None:
        for name in ("fraction_per_period", "guard_fraction_per_period"):
            if not 0.0 < getattr(self, name) <= 2.0:
                raise ValueError(f"{name} must be in (0, 2], got {getattr(self, name)!r}")


@dataclass(frozen=True)
class SampleConfirmation:
    """Consecutive samples a load verdict needs at 10 Hz (spec 99.3 '표본 확인 규칙')."""

    above_samples: int = 1
    """(a) friction band ABOVE (grounded); a single sample after a fast lift-off can read
    +23 kN on a leg in the air (hydraulics 18)."""
    below_samples: int = 1
    """(b) friction band BELOW (lifted)."""
    relevel_samples: int = 1
    """(c) READY P5 low-load re-level (and the PROBE abort of P-R8-11). The guard and the
    REANCHOR holds stay at 1 (d)."""

    def __post_init__(self) -> None:
        if min(self.above_samples, self.below_samples, self.relevel_samples) < 1:
            raise ValueError("sample counts must be >= 1")

    @property
    def is_active(self) -> bool:
        return max(self.above_samples, self.below_samples) > 1


class FallbackSlope(StrEnum):
    """Fall of a rod-side fallback leg in R-5 (P-S8-22, spec rev. 61 302.4)."""

    LEVEL = "level"
    """The change of the lower load estimate itself (the rule before P-S8-22)."""
    NOMINAL_GAP = "nominal_gap"
    """Spec 302.2: in a column-bound lock stretch the fall is
    ``D = max{G(R_rate) Dh, G(R_hi) Dh - (n / h) C}`` (nominal slope plus the gap term)."""


@dataclass(frozen=True)
class FastRelevelSettings:
    """R-5 (spec 134, 139 P-9; on in the R8-D1 preset, U-R8-13): P5 on the predicted reading.

    In READY (spec 147 / P-R8-8: the P5 re-level runs in READY, not DONE) and, with
    ``R8Settings.probe_abort_on_low_load``, in PROBE on the legs not being probed (P-R8-11), a
    leg whose lower load estimate falls faster than ``rate_threshold_N_s`` (mean over the last
    ``rate_intervals`` periods, the latest period falling as well) and whose predicted estimate
    ``L - r_hat h T`` is below the P5 threshold re-levels on that one sample. Only the falling
    direction counts, so a single upward 102 Hz sample does not.

    P-S8-22 (spec rev. 61 302 / 304, U-S8-60 .. 62): with ``fallback_slope = "nominal_gap"``
    a rod-side fallback leg inside one column-bound lock stretch falls by ``D`` of
    :class:`~outrigger_sim.control.two_pressure.FallbackSlopeInputs` instead of the change
    of its (column-bound) lower estimate; the rate test uses ``D / (n T)`` as well. The level
    ``L`` and every level consumer stay. The class defaults keep the rule before P-S8-22 (and
    a settings object pickled before it reads them).
    """

    rate_threshold_N_s: float = 20e3
    """ASSUMPTION (spec 139 P-9)."""
    rate_intervals: int = 3
    horizon_periods: int | None = None
    """Prediction horizon ``h`` in periods (P-R8-10, spec 157.2); ``None`` = ``1 + d`` (the
    revision-31 behaviour)."""
    fallback_slope: FallbackSlope = FallbackSlope.LEVEL
    fallback_ratio_source: FallbackRatioSource = FallbackRatioSource.COLUMN_NOMINAL
    """``nominal_gap`` only (spec 302.4, U-S8-61): ``column_nominal`` for the machine and L2b,
    ``plant_meta`` for L1 runs, ``online`` as an option."""
    fallback_nominal_head_dead_m: float = NOMINAL_DEAD_LENGTH_M
    fallback_nominal_rod_dead_m: float = NOMINAL_DEAD_LENGTH_M
    """``L_0h`` / ``L_0r`` of ``R_nom(s)`` (ASSUMPTION, hydraulics nominal, spec 305 (1))."""
    fallback_plant_ratio: tuple[float, ...] | None = None
    """``plant_meta``: fixed L1-R ratio per leg from the plant meta; ``None`` = the two-pressure
    ``fallback_locked_ratio`` (1.296 / 1.232, spec 302.4: +0.2 / +0.3 % on the plant)."""

    def __post_init__(self) -> None:
        if not self.rate_threshold_N_s > 0.0 or self.rate_intervals < 1:
            raise ValueError("rate_threshold_N_s must be > 0 and rate_intervals >= 1")
        horizon = self.horizon_periods
        if horizon is not None and (isinstance(horizon, bool) or not isinstance(horizon, int)
                                    or horizon < 1):
            raise ValueError(f"horizon_periods must be an int >= 1 or None, got {horizon!r}")
        object.__setattr__(self, "fallback_slope", FallbackSlope(self.fallback_slope))
        object.__setattr__(
            self, "fallback_ratio_source", FallbackRatioSource(self.fallback_ratio_source)
        )
        for name in ("fallback_nominal_head_dead_m", "fallback_nominal_rod_dead_m"):
            length_m = getattr(self, name)
            if not (math.isfinite(length_m) and length_m > 0.0):
                raise ValueError(f"{name} must be a finite length > 0, got {length_m!r}")
        if self.fallback_plant_ratio is not None:
            ratios = tuple(float(value) for value in self.fallback_plant_ratio)
            if len(ratios) != LEG_COUNT or not all(
                math.isfinite(value) and value > 0.0 for value in ratios
            ):
                raise ValueError(
                    f"fallback_plant_ratio: expected {LEG_COUNT} finite ratios > 0, "
                    f"got {self.fallback_plant_ratio!r}"
                )
            object.__setattr__(self, "fallback_plant_ratio", ratios)

    @property
    def uses_fallback_slope(self) -> bool:
        return self.fallback_slope is FallbackSlope.NOMINAL_GAP

    def fallback_ratio_choice(self) -> FallbackRatioChoice | None:
        """The monitor's ratio choice for ``nominal_gap``; ``None`` for ``level``."""
        if not self.uses_fallback_slope:
            return None
        return FallbackRatioChoice(
            source=self.fallback_ratio_source,
            rate_intervals=self.rate_intervals,
            nominal_head_dead_m=self.fallback_nominal_head_dead_m,
            nominal_rod_dead_m=self.fallback_nominal_rod_dead_m,
            plant_ratio=self.fallback_plant_ratio,
        )

    def to_meta(self) -> dict[str, Any]:
        meta = asdict(self)
        meta["fallback_slope"] = str(self.fallback_slope)
        meta["fallback_ratio_source"] = str(self.fallback_ratio_source)
        return meta


FALLBACK_SLOPE_EVENT = "INFO_R5_FALLBACK_SLOPE"


@dataclass(frozen=True)
class FallbackSlopeReport:
    """One leg whose R-5 fallback fall passed the rate threshold (spec 304 ⑤).

    Attributes:
        leg: Leg index (LEG_ORDER).
        horizon_drop_N: ``(h / n) D``: the fall subtracted from ``L`` for the prediction.
        horizon_gap_N: ``(h / n) gap``: how far the covering term lies above the nominal one.
    """

    leg: int
    horizon_drop_N: float
    horizon_gap_N: float

    @property
    def event_name(self) -> str:
        """``INFO_R5_FALLBACK_SLOPE:<leg>:<D_kN>:<gap_kN>`` (kN, two decimals, over ``h``)."""
        values_kN = f"{self.horizon_drop_N / 1e3:.2f}:{self.horizon_gap_N / 1e3:.2f}"
        return f"{FALLBACK_SLOPE_EVENT}:{LEG_ORDER[self.leg]}:{values_kN}"


def fallback_slope_drops(
    drop_per_period: NDArray[np.float64],
    inputs_by_leg: Sequence[FallbackSlopeInputs | None],
    settings: FastRelevelSettings,
    horizon_periods: int,
    period_s: float,
    excluded_leg: int | None,
) -> tuple[NDArray[np.float64], list[FallbackSlopeReport]]:
    """P-S8-22 (spec 302.2): the R-5 per-period fall with ``D / n`` on every leg that has
    fallback inputs (302.2 conditions 1-3 met); the other legs keep their value bit for bit.

    Shared by :class:`C2Controller` and the offline replay
    (:mod:`outrigger_sim.control.contact_replay`).

    Args:
        drop_per_period: ``(L_(k-n) - L_k) / n`` per leg (4,); returned unchanged (the same
            array) when no leg has inputs.
        inputs_by_leg: :class:`FallbackSlopeInputs` per leg, ``None`` = the level rule.
        settings: R-5 settings (``n``, rate threshold).
        horizon_periods: ``h``.
        period_s: ``T``.
        excluded_leg: The probed leg (not watched: neither replaced nor reported).

    Returns:
        (per-period fall, reports): a report for every replaced leg whose ``D / (n T)``
        passes the rate threshold, whether or not it triggers (304 ⑤).
    """
    rate_intervals = settings.rate_intervals
    horizon_scale = horizon_periods / rate_intervals
    drops = drop_per_period
    reports = []
    for leg, inputs in enumerate(inputs_by_leg):
        if inputs is None or leg == excluded_leg:
            continue
        drop_N, gap_N = inputs.drop_N(rate_intervals, horizon_periods)
        if drops is drop_per_period:
            drops = drop_per_period.copy()
        drops[leg] = drop_N / rate_intervals
        if drops[leg] / period_s > settings.rate_threshold_N_s:
            reports.append(
                FallbackSlopeReport(leg, horizon_scale * drop_N, horizon_scale * gap_N)
            )
    return drops, reports


class ReapproachMode(StrEnum):
    """How a lifted leg is driven back to the floor (:class:`LiftedReapproachSettings`)."""

    LEG = "leg"
    """P-R8-12 (spec rev. 33 172.1): the lifted leg alone at ``speed_fraction v_max``, the
    twist and guard terms held at zero."""
    TWIST = "twist"
    """P-R8-13 (spec rev. 34 174.4): the twist and guard terms replaced by the twist mode toward
    the lifted leg, the fastest leg at ``twist_speed_fraction v_max``."""


def _is_positive_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 1


def _is_non_negative_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _normalized_free_air_cap(
    excess_N: Sequence[float] | None,
) -> tuple[float, float, float, float] | None:
    """``touch_free_air_cap_excess_N`` as four finite positive floats (``None`` kept)."""
    if excess_N is None:
        return None
    values = tuple(float(value) for value in excess_N)
    if len(values) != LEG_COUNT or not all(math.isfinite(v) and v > 0.0 for v in values):
        raise ValueError(
            "touch_free_air_cap_excess_N must be four finite values > 0 (FL, FR, RL, RR) "
            f"or None, got {excess_N!r}"
        )
    return (values[0], values[1], values[2], values[3])


REAPPROACH_WINDOW_TOLERANCE_S = 1e-9
"""Sample times are sums of 0.1 s steps; a start exactly one window after the end is outside
(the rule RT harness ``r51_reapp_closed_loop.py`` compares the same way)."""


def _is_inside_reapproach_window(
    t_s: float, last_end_s: float | None, window_s: float | None
) -> bool:
    if window_s is None or last_end_s is None:
        return False
    return t_s - last_end_s < window_s - REAPPROACH_WINDOW_TOLERANCE_S


@dataclass(frozen=True)
class LiftedReapproachSettings:
    """Re-approach of a low-load or lifted leg (P-R8-13, spec rev. 34 174.4 / 179.1, U-R8-21;
    start level P-S8-5, spec rev. 42 212.10, U-S8-9).

    Once the machine is lifted, a touched leg that is low-load (lower load estimate below
    ``load_fraction_of_F_min F_min``, 1.4 ``F_min`` in the R8 preset) or lifted for
    ``samples`` periods in a row (LEVEL, DONE, PROBE or
    READY; never the leg being probed or re-grounded) starts a re-approach (event
    ``leg_reapproach_start:<leg>``). READY, DONE and PROBE go back to LEVEL as the P5 re-level
    does, and no DONE is declared while it is active. ``single_leg``: while one leg
    re-approaches, no other leg starts (the diagonal leg lifting by the rocking would).

    * ``mode`` ``twist`` (P-R8-13, the default): the twist and guard terms are replaced by
      ``tau_dot = sign(n_j) twist_speed_fraction v_max / max|n|`` (``j`` = the lifted leg), so
      the fastest leg moves at ``twist_speed_fraction v_max`` and the lifted corner closes about
      3.8 times faster than by its own leg (spec 173.2); the attitude and heave terms stay. A
      period in which a grounded leg this twist retracts (FR, RL for RR) reads below ``F_min +
      protect_margin_N`` (lower estimate) has ``tau_dot = 0``.
    * ``mode`` ``leg`` (P-R8-12, :meth:`leg_mode`): the lifted leg alone at
      ``speed_fraction v_max`` with the twist and guard terms held at zero.

    It ends after ``exit_samples`` samples in a row at or above ``F_min + exit_margin_N``
    (``leg_reapproach_contact:<leg>``), or after ``max_travel_m`` of motor stroke or (P-S9-10,
    spec rev. 57 285, U-S9-C4) ``max_duration_s`` of time
    (``WARN_LEG_REAPPROACH_NO_CONTACT:<leg>``; the leg then stays on the guard path until it
    reads ``F_min`` again).

    Re-trigger rule RT (P-S8-16, spec rev. 52 228.3, U-S8-49), measured from the end of the
    previous re-approach (any outcome) and its leg's twist sign:

    * ``opposite_window_s``: a start on the other diagonal (twist sign differs) inside this
      window also needs the lower load estimate below ``opposite_strong_level_N`` on
      ``opposite_strong_samples`` samples in a row; otherwise it is deferred (event
      ``leg_reapproach_deferred:<leg>`` once per deferred stretch) and the guard path acts.
    * ``retrigger_window_s``: a re-approach started inside this window is a re-trigger and
      runs at ``retrigger_speed_factor`` times the speed (twist and leg mode).
    * ``retrigger_samples`` (K1): a re-trigger also needs this many low samples in a row; a
      first start keeps ``samples``. Until then it is deferred (event
      ``leg_reapproach_deferred:<leg>:retrigger``).

    The class defaults turn both off (the P-R8-13 behaviour, bit-identical); every new key has
    a class-level default so controllers unpickled from older code read "off".
    """

    enable: bool = False
    mode: ReapproachMode = ReapproachMode.TWIST
    load_fraction_of_F_min: float = 0.5
    """Start level as a fraction of ``F_min``, in (0, 2]. Default ASSUMPTION (spec 172.5):
    4.7 kN, below the 10.75 kN G4 minimum. The R8 preset uses 1.4 (13.2 kN, U-S8-9, spec
    rev. 43 213.3.2): with seal friction the low-load leg must start moving before its lower
    bound falls under ``F_min / 2``, or the G4 minimum drops below ``F_min``."""
    samples: int | None = 1
    """Consecutive low samples to start (spec 174.4: 1); ``None`` =
    ``SampleConfirmation.relevel_samples`` (P-R8-12: 2)."""
    single_leg: bool = True
    exit_margin_N: float = 5000.0
    """ASSUMPTION (spec 179.4): the exit level is ``F_min`` plus this (the guard margin)."""
    exit_samples: int = 3
    """ASSUMPTION (spec 179.4): consecutive samples at the exit level, so a contact in one
    rocking half-period does not end it (P-R8-12 chattered on 1 sample, spec 173.1)."""
    twist_speed_fraction: float = 0.25
    """ASSUMPTION (spec 179.4): fastest leg of the twist re-approach; 0.3 leaves RL 15.5 kN,
    0.35 lifts RL (spec 174.2)."""
    protect_margin_N: float = 5000.0
    """ASSUMPTION (spec 179.4): twist mode holds ``tau_dot`` at zero while a grounded leg it
    retracts reads below ``F_min`` plus this. The protected legs are only those the twist
    retracts, ``sign(n_i) != sign(n_j)`` (FR and RL when RR lifted; spec rev. 35 183 #1,
    U-R8-25, the revised 174.4 wording): the diagonal leg is extended and gains load."""
    speed_fraction: float = 0.25
    """Leg mode: ASSUMPTION (spec 172.5), the R1 re-approach speed of TOUCH (5.23 mm/s)."""
    max_travel_m: float = 0.04
    """ASSUMPTION (spec 172.5): the R-2 touch window."""
    retrigger_window_s: float | None = None
    """RT 2: a start within this time after the previous end is a re-trigger; ``None`` = off."""
    retrigger_speed_factor: float = 1.0
    """RT 2: speed factor of a re-trigger, in (0, 1]."""
    retrigger_samples: int = 1
    """K1: consecutive low samples of a start inside ``retrigger_window_s``; 1 = off. The other
    legs' re-approach resets the count, as it does for ``samples``."""
    opposite_window_s: float | None = None
    """RT 1: window of the other-diagonal confirmation; ``None`` = off."""
    opposite_strong_level_N: float = 0.0
    """RT 1: the lower load estimate must be below this (0 N: lifted beyond the seal band)."""
    opposite_strong_samples: int = 2
    """RT 1: consecutive samples below ``opposite_strong_level_N``."""
    max_duration_s: float | None = None
    """P-S9-10 (spec rev. 57 283.3 / 285, U-S9-C4): a re-approach still active this long after
    its start ends as ``no_contact`` (the twist protection can hold ``tau_dot`` at zero for good
    when two legs lift together, so ``max_travel_m`` is never reached); ``None`` = off."""
    short_run_s: float | None = None
    """Edition 8 H3' (``jp3_remedy_spec_v8_rules.md`` 3.7): a run that is not a re-trigger and
    would end on contact within this time of its start needs ``short_run_exit_samples``
    samples in a row instead of ``exit_samples`` (ASSUMPTION ``T_r`` 0.5 s: the rocking load
    window 0.18..0.45 s). ``None`` = off."""
    short_run_exit_samples: int = 4
    """Edition 8 H3' ``N_s`` (ASSUMPTION 4: 0.3 s of samples, wider than the load window)."""

    def __post_init__(self) -> None:
        object.__setattr__(self, "mode", ReapproachMode(self.mode))
        if self.short_run_s is not None:
            if not self.short_run_s > 0.0:
                raise ValueError(f"short_run_s must be > 0 or None, got {self.short_run_s!r}")
            short_samples = self.short_run_exit_samples
            if not _is_positive_int(short_samples) or short_samples < self.exit_samples:
                raise ValueError("short_run_exit_samples must be an int >= exit_samples, got "
                                 f"{short_samples!r}")
        if not 0.0 < self.load_fraction_of_F_min <= 2.0:
            raise ValueError("load_fraction_of_F_min must be in (0, 2]")
        if self.samples is not None and not _is_positive_int(self.samples):
            raise ValueError(f"samples must be an int >= 1 or None, got {self.samples!r}")
        if not _is_positive_int(self.exit_samples):
            raise ValueError(f"exit_samples must be an int >= 1, got {self.exit_samples!r}")
        if not _is_positive_int(self.retrigger_samples):
            raise ValueError(
                f"retrigger_samples must be an int >= 1, got {self.retrigger_samples!r}"
            )
        if not self.exit_margin_N >= 0.0 or not self.protect_margin_N >= 0.0:
            raise ValueError("exit_margin_N and protect_margin_N must be >= 0")
        if not 0.0 < self.speed_fraction <= 1.0:
            raise ValueError("speed_fraction must be in (0, 1]")
        if not 0.0 < self.twist_speed_fraction <= 1.0:
            raise ValueError("twist_speed_fraction must be in (0, 1]")
        if not self.max_travel_m > 0.0:
            raise ValueError("max_travel_m must be > 0")
        for name in ("retrigger_window_s", "opposite_window_s", "max_duration_s"):
            window_s = getattr(self, name)
            if window_s is not None and not window_s > 0.0:
                raise ValueError(f"{name} must be > 0 or None, got {window_s!r}")
        if not 0.0 < self.retrigger_speed_factor <= 1.0:
            raise ValueError("retrigger_speed_factor must be in (0, 1]")
        if not _is_positive_int(self.opposite_strong_samples):
            raise ValueError(
                "opposite_strong_samples must be an int >= 1, "
                f"got {self.opposite_strong_samples!r}"
            )

    def has_run_too_long(self, t_s: float, start_s: float) -> bool:
        """P-S9-10: a run started at ``start_s`` has reached ``max_duration_s`` at ``t_s``."""
        if self.max_duration_s is None:
            return False
        return t_s - start_s >= self.max_duration_s - REAPPROACH_WINDOW_TOLERANCE_S

    def is_retrigger(self, t_s: float, last_end_s: float | None) -> bool:
        """RT 2: a start at ``t_s`` falls inside the re-trigger window of the last end."""
        return _is_inside_reapproach_window(t_s, last_end_s, self.retrigger_window_s)

    def exit_samples_of(self, t_s: float, start_s: float, is_retrigger: bool) -> int:
        """Edition 8 H3': the exit samples a run started at ``start_s`` needs at ``t_s``
        (``short_run_exit_samples`` for a first run within ``short_run_s`` of its start, the
        boundary included; ``exit_samples`` otherwise and with H3' off)."""
        if self.short_run_s is None or is_retrigger:
            return self.exit_samples
        if t_s - start_s <= self.short_run_s + REAPPROACH_WINDOW_TOLERANCE_S:
            return self.short_run_exit_samples
        return self.exit_samples

    def needs_strong_confirmation(
        self, t_s: float, last_end_s: float | None, last_sign: float, leg_sign: float
    ) -> bool:
        """RT 1: a start at ``t_s`` on a leg of twist sign ``leg_sign`` is on the other
        diagonal of the last re-approach (``last_sign``) inside the opposite window."""
        is_inside = _is_inside_reapproach_window(t_s, last_end_s, self.opposite_window_s)
        return is_inside and leg_sign != last_sign

    @classmethod
    def leg_mode(cls) -> LiftedReapproachSettings:
        """P-R8-12 as revision 33 ran it (on): the lifted leg alone at 0.25 ``v_max``, start on
        the P5 sample count, end on one sample at ``F_min``, several legs at once."""
        return cls(
            enable=True,
            mode=ReapproachMode.LEG,
            samples=None,
            single_leg=False,
            exit_margin_N=0.0,
            exit_samples=1,
        )


@dataclass(frozen=True)
class R8Settings:
    """10 Hz / output delay changes of spec rev. 26 101 (3)-(9) and rev. 30 139 (C2 R8-D1).

    Every default is the R7 behaviour, so ``R8Settings()`` changes nothing;
    :meth:`C2Config.with_10hz_d1` sets the decided values. Only the start-IMU form (C2,
    U-R8-6) exists: the attitude loop reads the IMU filter at ``t_k`` like everything else.
    """

    output_delay_periods: int = 0
    """``d``: the command computed from the samples of ``t_k`` is output at ``t_(k+d)``
    (output buffer of ``d``; U-R8-2 = 1). Run the runner with ``command_delay_periods = 0``
    then, or the delay counts twice."""
    imu_sample_period_s: float | None = None
    """The attitude low-pass runs on ``Measurements.imu_specific_force_samples_m_s2`` at this
    period (P-3: 0.01 s); ``None`` = once per control period on the period mean (R7)."""
    increment_limit: IncrementLimit | None = None
    """Replaces ``output_ramp_time_s`` (which must then be ``None``)."""
    touch_window_m: float | None = None
    """R-2: before a leg has seen its touch load, it extends at ``touch_window_speed_fraction``
    once its motor stroke is within this distance of the level-floor touch extension."""
    touch_window_speed_fraction: float = 0.5
    touch_free_air_min_travel_m: float | None = None
    """P-S8-6 (spec rev. 43 213.3.1 / 213.8, U-S8-11), combined judge only: the free-air
    reference of a leg takes only the TOUCH samples whose motor stroke has advanced at least
    this far since TOUCH entry (seal friction reversed to the extending side), for
    ``thresholds.free_air_window_s`` from its first such sample, and the leg rod weight is
    ``C2Geometry.rod_weight_N``. ``None`` = the R7 rule (every sample from TOUCH entry, the
    scalar ``thresholds.rod_weight_N``)."""
    touch_free_air_min_samples: int = 1
    """P-S8-6: a leg is judged for touchdown only once its free-air reference holds this many
    samples (before that its touchdown load is ``-inf``)."""
    touch_free_air_cap_excess_N: tuple[float, float, float, float] | None = None
    """P-S8-26 (spec rev. 67 344.3, U-S8-73), with ``touch_free_air_min_travel_m`` only: per
    leg (FL, FR, RL, RR) the largest excess over ``m_rod g`` a moving airborne leg can read
    (the seal friction ``F_s,cap``). A free-air median above ``m_rod g + F_s,cap`` holds
    ground load (a leg grounded before TOUCH, PS-7), so the reference is cut to that value
    and ``INFO_TOUCH_FREE_AIR_CAPPED:<leg>`` is recorded once. ``None`` = no cap (P-S8-6)."""
    touch_seen_samples: int = 1
    """P-S8-6, combined judge only: ``touch_seen`` (the slow approach) latches after this many
    touchdown-load samples in a row; 1 = the R7 latch on one sample."""
    touch_hold_dip_samples: int = 0
    """P-S8-27 (spec rev. 68 356.3, U-S8-76 (a)): a ``touch_seen`` leg that is a TOUCH latch
    candidate keeps its candidate and waits (speed 0) over up to this many samples below the
    touchdown level in a row; one more drops it as before. The hold time runs on through the
    dips, the latch is judged on samples at the level only. 0 = no dip held (P-S8-26)."""
    confirmation: SampleConfirmation = field(default_factory=SampleConfirmation)
    end_slowdown_window_m: float | None = None
    """Spec 99.3: within this distance below ``soft end - 10 mm`` the leg speeds are scaled so
    that no extending leg there exceeds ``end_slowdown_speed_fraction`` of ``v_max``."""
    end_slowdown_speed_fraction: float = 0.25
    twist_gain_reference: TwistGainReference = TwistGainReference.NOMINAL
    pre_probe_stiffness_scale: float = 1.0
    """Stiffness scale before the first probe (the R8-D1 preset: 1.2, spec 143 / 149 P-R8-1:
    a locked leg is about 20 % stiffer than ``k_nom`` through its rod-side chamber)."""
    measured_stiffness_scale_min: float | None = 1.0
    """Lower bound of the measured scale (ASSUMPTION, spec 144.3): the gains never rise above
    the ``k_nom`` design, the only stiffness the linear checks covered from below.
    ``None`` = no bound."""
    measured_stiffness_scale_max: float | None = 1.5
    """Upper bound of the measured scale (ASSUMPTION, spec 144.3, U-R8-11): above 1.5 the
    attitude channel limits the margin anyway and lower gains only slow the READY recovery.
    ``None`` = no bound."""
    stiffness_warning_range: tuple[float, float] = (0.8, 2.3)
    """A raw median ratio outside this range gives ``WARN_PROBE_STIFFNESS_OUT_OF_RANGE``
    (spec 144.3: stiffness outside the verified range). Upper 2.3: ASSUMPTION (spec rev. 35
    188.2 P-R8-16), beta 1.6 GPa with L1-R reads 2.17; 1.5 before. Independent of the scale
    bound ``measured_stiffness_scale_max`` (still 1.5)."""
    fast_relevel: FastRelevelSettings | None = None
    is_instant_sampling: bool = False
    """Pressures are 10 Hz instantaneous samples: the meta marks the 345 bar warning as a
    quasi-static watch (spec 99.3, 101 (9))."""
    check_attitude_from_raw_tilt: bool = False
    """P-R8-9 (spec 158.1): ``(phi_c, theta_c)`` = mean of the IMU-rate raw tilt over the last
    ``target.check_average_s``, starting no earlier than ``target.check_quiet_after_motion_s``
    after the last nonzero leg command; CHECK is extended until that window is full
    (``target.check_max_s`` at most). ``False`` = mean of the filtered attitude (R7, rev. 31).
    Acts only with ``imu_sample_period_s`` (no IMU-rate samples = the R7 path, spec 158.1)."""
    probe_abort_on_low_load: bool = False
    """P-R8-11 (spec 159.2, U-R8-14): in PROBE the READY P5 rule (and R-5 when on) watches the
    legs not being probed; a hit stops the probe and re-levels (``probe_aborted_low_load``)."""
    lifted_reapproach: LiftedReapproachSettings = field(
        default_factory=LiftedReapproachSettings
    )
    """P-R8-13 (spec rev. 34 174.4, U-R8-21; P-R8-12 = :meth:`LiftedReapproachSettings.
    leg_mode`); off by default."""

    def __post_init__(self) -> None:
        delay = self.output_delay_periods
        if isinstance(delay, bool) or not isinstance(delay, int) or delay < 0:
            raise ValueError(f"output_delay_periods must be an int >= 0, got {delay!r}")
        if self.imu_sample_period_s is not None and not self.imu_sample_period_s > 0.0:
            raise ValueError("imu_sample_period_s must be > 0 or None")
        if not 0.0 < self.touch_window_speed_fraction <= 1.0:
            raise ValueError("touch_window_speed_fraction must be in (0, 1]")
        min_travel = self.touch_free_air_min_travel_m
        if min_travel is not None and not min_travel > 0.0:
            raise ValueError("touch_free_air_min_travel_m must be > 0 or None")
        object.__setattr__(
            self,
            "touch_free_air_cap_excess_N",
            _normalized_free_air_cap(self.touch_free_air_cap_excess_N),
        )
        for name in ("touch_free_air_min_samples", "touch_seen_samples"):
            value = getattr(self, name)
            if not _is_positive_int(value):
                raise ValueError(f"{name} must be an int >= 1, got {value!r}")
        dip_samples = self.touch_hold_dip_samples
        if isinstance(dip_samples, bool) or not isinstance(dip_samples, int) or dip_samples < 0:
            raise ValueError(f"touch_hold_dip_samples must be an int >= 0, got {dip_samples!r}")
        if not 0.0 < self.end_slowdown_speed_fraction <= 1.0:
            raise ValueError("end_slowdown_speed_fraction must be in (0, 1]")
        if not self.pre_probe_stiffness_scale > 0.0:
            raise ValueError("pre_probe_stiffness_scale must be > 0")
        scale_min = self.measured_stiffness_scale_min
        if scale_min is not None and not scale_min > 0.0:
            raise ValueError("measured_stiffness_scale_min must be > 0 or None")
        scale_max = self.measured_stiffness_scale_max
        if scale_max is not None:
            if not scale_max > 0.0:
                raise ValueError("measured_stiffness_scale_max must be > 0 or None")
            if scale_min is not None and scale_max < scale_min:
                raise ValueError("measured_stiffness_scale_max must be >= the minimum")
        warning_low, warning_high = self.stiffness_warning_range
        if not 0.0 < warning_low <= warning_high:
            raise ValueError("stiffness_warning_range must be (low, high) with 0 < low <= high")
        object.__setattr__(
            self, "twist_gain_reference", TwistGainReference(self.twist_gain_reference)
        )

    @property
    def is_active(self) -> bool:
        """Anything differs from R7."""
        return self != R8Settings()

    @property
    def uses_raw_check_attitude(self) -> bool:
        """P-R8-9 is in force: switched on and IMU-rate samples to average."""
        return self.check_attitude_from_raw_tilt and self.imu_sample_period_s is not None

    def to_meta(self) -> dict[str, Any]:
        meta = asdict(self)
        meta["twist_gain_reference"] = str(self.twist_gain_reference)
        if self.fast_relevel is not None:
            meta["fast_relevel"] = self.fast_relevel.to_meta()
        return meta


R8_PERIOD_S = 0.1
"""Pressure, stroke and valve output period (user decision 2026-10-22, U-R8-10)."""
R8_IMU_SAMPLE_PERIOD_S = 0.01
"""IMU 100 Hz, its own path (Q-R4)."""
R8_D1_C2_GAINS = {
    "attitude_kp_1_s": 0.2,
    "attitude_ki_1_s2": 0.01,
    "twist_ktw_1_s": 0.5,
    "guard_kg_1_s": 0.15,
}
"""Spec 136 C2 column (U-R8-7: guard 0.15)."""
R8_D1_ATTITUDE_TIME_CONSTANT_S = 0.8
R8_D1_TWIST_LOAD_TIME_CONSTANT_S = 0.2
R8_ZERO_HOLD_S = 1.0
"""R-3: 10 samples at 10 Hz."""
R8_ZERO_HOLD_STD_N = (730.0, 730.0, 530.0, 530.0)
"""R-3: ``1.76 sigma_0`` front / rear (spec 99.3)."""
R8_ZERO_RETURN_TIMEOUT_TOLERANCE_M = 0.5e-3
"""Spec 416.3 (variant D, user decision 2026-10-29): about 3.5 sigma of the start-to-sample
stroke difference (sqrt(2) x 0.1 mm), 1/6 of the 3 mm move."""
R8_D1_PRE_PROBE_STIFFNESS_SCALE = 1.2
"""Spec 143 / 149 P-R8-1: the twist and guard gains before the first probe are 1 / 1.2."""
R8_D1_MEASURED_STIFFNESS_SCALE_MAX = 1.5
"""Spec 144.3 / 149 P-R8-3 (ASSUMPTION, U-R8-11 accepted 2026-10-24)."""
R8_D1_STIFFNESS_WARNING_RANGE = (0.8, 2.3)
"""Spec rev. 35 188.2 P-R8-16 (ASSUMPTION): raw probe ratio range without a warning; the
upper end holds beta 1.6 GPa (raw 2.17) plus a margin. Was (0.8, 1.5)."""
MIN_STIFFNESS_SCALE_LEGS = 3
"""Spec 144.3: a probe round updates the measured scale only with at least this many legs the
stiffness cue calls grounded (3 legs of the 4-point support are representative)."""
STIFFNESS_SCALE_DENOMINATOR = "load_sensitivity_diag_N_m (head-only k_nom)"
"""Meta: the nominal ``S_ii`` the probe-measured ``S_ii`` is divided by (spec 144.2)."""
R8_D1_FAST_RELEVEL_HORIZON_PERIODS = 4
"""P-R8-10 (ASSUMPTION, spec 157.2 / 163.4): ``1 + d + ceil(tau_v / T)`` plus one period of
sample phase; to be confirmed by the harness (3 against 4) and the Chrono re-run."""
R8_D1_TOUCH_FREE_AIR_MIN_TRAVEL_M = 0.5e-3
"""P-S8-6 (ASSUMPTION, spec rev. 43 213.9): travel that reverses the seal friction, stick band
/ oil stiffness ~ 16 kN / 3e7 N/m."""
R8_D1_TOUCH_FREE_AIR_MIN_SAMPLES = 3
"""P-S8-6 (ASSUMPTION, spec 213.9): a stable median."""
R8_D1_TOUCH_SEEN_SAMPLES = 2
"""P-S8-6 (ASSUMPTION, spec 213.9): the R8 sample-confirmation rule."""
R8_D1_TOUCH_FREE_AIR_CAP_EXCESS_N = (8000.0, 8000.0, 6666.4, 6666.4)
"""P-S8-26 (ASSUMPTION, spec rev. 67 344.3 / 347.3, U-S8-73 (a)): ``F_s,cap`` per leg = the
seal-friction sensitivity upper value 8 kN, rear 0.833 x."""
R8_D1_TOUCH_HOLD_DIP_SAMPLES = 2
"""P-S8-27 (spec rev. 68 356.1 / 356.2, U-S8-76 (a), candidate c1b): two dips in a row held,
the third drops the candidate; latched within 2.5 s on the C-S8-73 records at +-4 kN offset."""
R8_D1_REAPPROACH_LOAD_FRACTION_OF_F_MIN = 1.4
"""P-S8-5 (U-S8-9, spec rev. 42 212.4 / rev. 43 213.3.2): re-approach start level."""
R8_D1_REAPPROACH_RETRIGGER_WINDOW_S = 2.0
"""P-S8-16 rule RT (spec rev. 52 228.3, U-S8-45 / U-S8-49, ASSUMPTION): covers the same-diagonal
closing runs after an event (0.4..1.6 s); 1.5..3.0 s gave the same reduced result."""
R8_D1_REAPPROACH_RETRIGGER_SPEED_FACTOR = 0.6
"""P-S8-16 (spec rev. 52 228.3, ASSUMPTION): between 0.5 (pair time up) and 0.7 (adjacent
gap up) on the reduced closed loop."""
R8_D1_REAPPROACH_OPPOSITE_WINDOW_S = 0.8
"""P-S8-16 (spec rev. 52 228.3, U-S8-45 candidate T_3, ASSUMPTION): 0.5..1.2 s gave the same
reduced result."""
R8_D1_REAPPROACH_OPPOSITE_STRONG_LEVEL_N = 0.0
"""P-S8-16 (spec rev. 52 228.3, U-S8-45): lower bound below zero = surely lifted."""
R8_D1_REAPPROACH_OPPOSITE_STRONG_SAMPLES = 2
"""P-S8-16 (spec rev. 52 228.3): 2 and 3 gave the same result, 1 failed 3 of 28."""
R8_D1_REAPPROACH_MAX_DURATION_S = 10.0
"""P-S9-10 (spec rev. 57 283.3 / 285, U-S9-C4 2026-10-26): the longest re-approach of the S8
records (1,068 runs of ``07_results/S8``, c37 bundle E and ML 768 included) lasted 1.8 s."""
# P-S8-28 (spec rev. 70 369, adopted candidate AG2c5; values ASSUMPTION of 370)
R8_LOC_ANCHOR_DEADZONE_M = 0.020
R8_LOC_ANCHOR_OFFSET_M = 0.005
R8_LIFT_GUARD_EXTRA_MARGIN_M = 0.002
R8_LIFT_GUARD_LOOKAHEAD_PERIODS = 2
R8_LIFT_GUARD_HOLD_LIMIT_S = 3.0
R8_LIFT_GUARD_SHIFT_CLEARANCE_MARGIN_M = 0.005
R8_STROKE_END_REGROUND_TRAVEL_M = 0.030
R8_TAIL_END_OVERSHOOT_MARGIN_M = 0.0005
"""READY tail skip margin (user decision 2026-10-27): the harness rerun showed the run
maximum after a tail at the end value + 0.50 mm (lock settle-back after the tail rise)."""
# P-S8-29 relaxed twist completion (user decision 2026-10-28: variant V2b of the r73 screen)
R8_TWIST_RELAX_SETTLE_S = 10.0
R8_TWIST_RELAX_WINDOW_S = 5.0
R8_TWIST_RELAX_DROP_N = 0.0
R8_TWIST_RELAX_RISE_TOL_N = 600.0
"""User decision U-S8-80 (b), 2026-10-28: the G6 Chrono J1 SCM residual oscillation rose by up
to 0.59 kN inside the 5 s window (spec rev. 75 392); the class default stays 300 N."""
R8_TWIST_RELAX_MAX_TWIST_N = 15000.0
# P-S8-30 pre-LOC lift slowdown (user decision 2026-10-28: variant P30fz of the r74 screen)
R8_PRE_LOC_PAUSE_ON_FRACTION_OF_F_MIN = 3.0
R8_PRE_LOC_PAUSE_OFF_FRACTION_OF_F_MIN = 3.5
R8_PRE_LOC_PAUSE_FALLING_N = 2000.0
R8_PRE_LOC_PAUSE_MAX_PAUSE_S = 3.0
R8_PRE_LOC_PAUSE_SLOW_LIFT_MEAN_FRACTION = 0.16
"""The LOC plateau mean-speed floor 0.15 ``v_max`` plus 1/15 for the output ramp, so the
plateau window keeps filling during the slowdown."""
R8_PRE_LOC_PAUSE_REAPPROACH_SPEED_FACTOR = 4.0
# P-S8-31 slope clearance margin (user decision 2026-10-29, decision 11: variant E3c10)
SLOPE_MARGIN_TILT_MIN_RAD = math.radians(1.0)
SLOPE_MARGIN_M = 0.030
R8_SLOPE_MARGIN_MIN_CLEARANCE_AT_P_M = 0.010
"""Soil sign c_min(t_P) of E3c10: above the rigid / G1 study-1 maximum 6.5 mm and the 7.5 mm a
rigid slope reads with sensor noise (r79 L2 ref), spec 417.3."""
R8_FLAT_SOIL_MARGIN_M = 0.03
"""P-S8-37 R4c30 flat-soil clearance margin of the R8 preset (spec 429.9 / 429.11)."""
# LAS-b lift-off approach slowdown (variant b0 of ``las_targeted_rules.md`` 1.2 / 1.3 and rev1 2,
# adopted 2026-11-08 after the targeted runs T-1 / T-2)
R8_LAS_SUM_ON_FRACTION_W = 0.6
R8_LAS_LIGHT_LEG_FRACTION_OF_F_MIN = 3.5
R8_LAS_SLOW_MEAN_FRACTION = 0.16
R8_LAS_SUM_OFF_FRACTION_W = 0.85
R8_LAS_OFF_PERIODS = 5
R8_LAS_MAX_S = 1.5
R8_LAS_RHO_ON = 0.18
"""ASSUMPTION of rev1 1 #2: the diagonal deficit ratio that starts the slowdown."""
R8_D1_SETTINGS = R8Settings(
    output_delay_periods=1,
    imu_sample_period_s=R8_IMU_SAMPLE_PERIOD_S,
    increment_limit=IncrementLimit(),
    touch_window_m=0.04,
    touch_window_speed_fraction=0.5,
    touch_free_air_min_travel_m=R8_D1_TOUCH_FREE_AIR_MIN_TRAVEL_M,
    touch_free_air_min_samples=R8_D1_TOUCH_FREE_AIR_MIN_SAMPLES,
    touch_free_air_cap_excess_N=R8_D1_TOUCH_FREE_AIR_CAP_EXCESS_N,
    touch_seen_samples=R8_D1_TOUCH_SEEN_SAMPLES,
    touch_hold_dip_samples=R8_D1_TOUCH_HOLD_DIP_SAMPLES,
    confirmation=SampleConfirmation(above_samples=3, below_samples=2, relevel_samples=2),
    end_slowdown_window_m=0.015,
    end_slowdown_speed_fraction=0.25,
    twist_gain_reference=TwistGainReference.MEASURED_SII,
    pre_probe_stiffness_scale=R8_D1_PRE_PROBE_STIFFNESS_SCALE,
    measured_stiffness_scale_min=1.0,
    measured_stiffness_scale_max=R8_D1_MEASURED_STIFFNESS_SCALE_MAX,
    stiffness_warning_range=R8_D1_STIFFNESS_WARNING_RANGE,
    fast_relevel=FastRelevelSettings(
        horizon_periods=R8_D1_FAST_RELEVEL_HORIZON_PERIODS,
        fallback_slope=FallbackSlope.NOMINAL_GAP,
        fallback_ratio_source=FallbackRatioSource.COLUMN_NOMINAL,
    ),
    is_instant_sampling=True,
    check_attitude_from_raw_tilt=True,
    probe_abort_on_low_load=True,
    lifted_reapproach=LiftedReapproachSettings(
        enable=True,
        load_fraction_of_F_min=R8_D1_REAPPROACH_LOAD_FRACTION_OF_F_MIN,
        retrigger_window_s=R8_D1_REAPPROACH_RETRIGGER_WINDOW_S,
        retrigger_speed_factor=R8_D1_REAPPROACH_RETRIGGER_SPEED_FACTOR,
        opposite_window_s=R8_D1_REAPPROACH_OPPOSITE_WINDOW_S,
        opposite_strong_level_N=R8_D1_REAPPROACH_OPPOSITE_STRONG_LEVEL_N,
        opposite_strong_samples=R8_D1_REAPPROACH_OPPOSITE_STRONG_SAMPLES,
        max_duration_s=R8_D1_REAPPROACH_MAX_DURATION_S,
    ),
)
"""The R8 part of :meth:`C2Config.with_10hz_d1` (spec 99.3, 136, 139, rev. 31 149, rev. 32
163.1: P-R8-9 raw-tilt CHECK attitude, P-R8-10 R-5 on with horizon 4, P-R8-11 PROBE abort;
rev. 34 174.4: P-R8-13 lifted-leg re-approach in the twist mode, replacing P-R8-12; rev. 43
213.8: P-S8-5 re-approach start at 1.4 ``F_min``, P-S8-6 TOUCH free air from moving samples;
rev. 52 228.3: P-S8-16 re-trigger rule RT; rev. 57 285: P-S9-10 re-approach time limit 10 s;
rev. 61 304: P-S8-22 R-5 fallback slope ``nominal_gap`` with ``column_nominal``, the
operating default of U-S8-61 (L1 runs switch to ``plant_meta`` with
:meth:`C2Config.with_fallback_ratio_source`))."""
# Edition 8 controller changes (``jp3_remedy_spec_v8_rules.md`` 3.3 .. 3.8, user decisions
# 2026-11-26); on through :meth:`C2Config.with_ed8` only (the v5 option ``ed8_settings``).
ED8_PSW_MIN_TRAVEL_M = 0.05e-3
"""PSW ``delta`` (spec v8 3.3, harness value; on a machine ``max(0.05, 3 sqrt(2) sigma_x)`` mm)."""
ED8_STIFFNESS_WARNING_RANGE = (0.8, 3.6)
"""Spec v8 3.4: the rigid three-leg upper bound 3.53 of a stuck-neighbour probe, PM 66.6 deg at
3.6 (``control_k1_window/report.md`` 5)."""
ED8_SHORT_RUN_S = 0.5
"""H3' ``T_r`` (spec v8 3.7, ASSUMPTION)."""
ED8_SHORT_RUN_EXIT_SAMPLES = 4
"""H3' ``N_s`` (spec v8 3.7, ASSUMPTION)."""
ED8_REAPPROACH_KEYS = ("short_run_s", "short_run_exit_samples")
ED8_RELAX_KEYS = ("locked_drift_waiver", "waiver_max_rise_N", "waiver_margin_N")
ED8_SETTING_KEYS = ("psw_min_travel_m", "stiffness_warning_range", *ED8_REAPPROACH_KEYS,
                    *ED8_RELAX_KEYS)
"""Keys of :meth:`C2Config.with_ed8` (the v5 option ``ed8_settings``)."""
ED8_CONTROLLER_SETTINGS: dict[str, Any] = {
    "psw_min_travel_m": ED8_PSW_MIN_TRAVEL_M,
    "stiffness_warning_range": ED8_STIFFNESS_WARNING_RANGE,
    "short_run_s": ED8_SHORT_RUN_S,
    "short_run_exit_samples": ED8_SHORT_RUN_EXIT_SAMPLES,
    "locked_drift_waiver": True,
}
"""The edition 8 judged controller changes (PSW, warning range, H3', L-2; the waiver limits at
their class defaults 2.5 kN / 0.5 kN)."""
QUASI_STATIC_PRESSURE_NOTE = (
    "10 Hz instantaneous samples: the 345 bar warning sees about 43 % of a heave transient "
    "and hardly any 102 Hz ringing; it is a quasi-static watch, not an overpressure "
    "protection (spec 99.3, U-R8-4)"
)


R5_RELEVEL_LOAD_MARGIN_N = 7000.0
R5_REANCHOR_FLOOR_MARGIN_N = 10e3
PROBE_CORRECTION_SENSITIVITY_N_M = (5.83e6, 5.83e6, 6.98e6, 6.98e6)
"""U63 (spec 63.2): C1 ``S_ii`` (other legs locked after an extension), REXOME35 stiffness."""
SUPPORT_PAD_STIFFNESS_R6_N_M = (2.166e8, 2.166e8, 2.051e8, 2.051e8)
"""Spec 64.2: GE1' series stiffness ``k_s`` per leg (dynamics 5.11)."""


def _r6_probe_settings() -> ProbeSettings:
    """R6 probe: the original +d -> E -> -d -> R order (spec 65.1) with the U63 corrections."""
    return ProbeSettings(
        sequence=ProbeSequence.EXTEND_RETRACT,
        sensitivity=ProbeSensitivity.MEASURED_IF_GROUNDED,
    )


SOIL_PLATEAU_WINDOW_MAX_SAMPLES = 200
"""Memory bound of the S-1 window (as the reference rules ``04_scripts/03_control/s9/
s9_soil_rules.py``). Every window sample has a mean leg speed of at least 0.15 ``v_max``, so
200 samples span >= 63 mm of mean stroke and the 10 mm tail never reaches the bound."""
SOIL_EVENT_MODE_START = "soil_mode_start"
SOIL_EVENT_LIFTOFF_CONFIRMED = "crawler_liftoff_confirmed"
SOIL_EVENT_CLEARANCE_BIAS = "INFO_CLEARANCE_BIAS"
SOIL_EVENT_LIFTOFF_UNCONFIRMED = "WARN_CRAWLER_LIFTOFF_UNCONFIRMED"
SOIL_EVENT_WEIGHT_MISMATCH = "WARN_WEIGHT_MISMATCH"
SOIL_EVENT_STATE_RESTORED = "INFO_SOIL_STATE_RESTORED"
""":meth:`C2Controller.restore_liftoff_confirmation` (merge compatibility rule, 2026-10-26)."""
SOIL_EVENT_LOC_ANCHOR = "INFO_LOC_CLEARANCE_ANCHOR"
"""``INFO_LOC_CLEARANCE_ANCHOR:<b_FL>,<b_FR>,<b_RL>,<b_RR>`` (applied bias, mm; spec rev. 70
369.1)."""
SOIL_EVENT_MODE_DEFER = "INFO_SOIL_MODE_DEFER"
"""S2D (``s2_soil_defer_rules.md`` 1.2): a latch release before the LOC deferred the soil mode."""
SOIL_EVENT_MODE_DEFER_END = "INFO_SOIL_MODE_DEFER_END"
"""``INFO_SOIL_MODE_DEFER_END:<loc|periods|stroke|rise|window>``: the S2D deferral ended."""
SOIL_MODE_SOURCE_RELEASE = "release"
"""Start-history ``source`` (S2D rev2 RS2-1): the soil mode started at the latch release."""
SOIL_MODE_SOURCE_EXPIRY = "expiry"
"""Start-history ``source``: the soil mode started when an S2D deferral expired."""
SOIL_DEFER_PREVIOUS_PERIOD_FACTOR = 1.5
"""The window values of the previous S-1 update count as "the previous period" only when that
update was at most this many control periods ago (a LOC revocation or a phase change in
between leaves no previous rise)."""


class SoilDeferEnd(StrEnum):
    """Why an S2D deferral ended (``s2_soil_defer_rules.md`` 1.2)."""

    LOC = "loc"
    """The LOC came first: no soil mode."""
    PERIODS = "periods"
    """``mode_defer_periods`` deferral periods were used: soil mode starts."""
    STROKE = "stroke"
    """The mean motor stroke advanced ``mode_defer_stroke_m``: soil mode starts."""
    RISE = "rise"
    """The window rise grew above ``k_d R_0`` or stopped falling: soil mode starts."""
    WINDOW = "window"
    """The window had no 10 mm tail this period (cleared or too short): soil mode starts."""
LIFT_GUARD_WARNING_EVENT = "WARN_LIFT_STROKE_LIMITED"
"""``WARN_LIFT_STROKE_LIMITED:<legs>``: first guard period of a LEVEL entry (369.2)."""
LIFT_GUARD_FAULT_EVENT = "FAULT_LIFT_STROKE_LIMIT"
"""``FAULT_LIFT_STROKE_LIMIT:<legs>``: the guard held every leg for ``hold_limit_s`` (369.2)."""
STROKE_END_FAULT_EVENT = "FAULT_STROKE_END"
"""``FAULT_STROKE_END:<legs>``: the legs pushing at the stroke end (369.3)."""
LIFT_GUARD_SOIL_STOP_EVENT = f"{LIFT_GUARD_FAULT_EVENT}:soil"
"""``FAULT_LIFT_STROKE_LIMIT:soil:<legs>``: P-S8-36 SGS stopped the run in the first guard
period after a LOC with the soil sign (spec 427.9)."""
SOIL_SIGN_SOIL_MODE = "soil_mode"
"""Soil sign of a LOC: the soil mode (S-2) ran in the lifting cycle."""
SOIL_SIGN_CLEARANCE_TILT = "clearance_tilt"
"""Soil sign of a LOC: ``c_min(t_P)`` and the settle tilt above the P-S8-33 gate values."""
SOIL_STOP_SCOPE_SOIL_SIGN = "soil_sign"
"""P-S8-36 arms only after a LOC with a soil sign (adopted form, spec 427.12)."""
SOIL_STOP_SCOPE_ANY_LOC = "any_loc"
"""P-S8-36 arms after every confirmed LOC of a soil-response run (spec 427.12.5, P36sa)."""
SOIL_STOP_SCOPES = (SOIL_STOP_SCOPE_SOIL_SIGN, SOIL_STOP_SCOPE_ANY_LOC)
SOIL_SIGN_HISTORY_META_LIMIT = 10
"""Entries of the soil-sign history the meta keeps (the first ones of the run)."""


@dataclass(frozen=True)
class SoilResponseSettings:
    """C2 soil response S-1 .. S-5 (spec rev. 57 282.4 / 285 P-S9-1, U-S9-C1 / C2 / C6).

    On soft soil the pads sink while the crawler still carries weight, so the stroke-based
    crawler clearance (rigid floor) overstates the real one: the crawler-zone latch would
    release and the attitude loop could retract legs with the crawler still loaded.

    * S-1 lift-off confirmation (LOC): in LEVEL before the LOC, a window of consecutive
      periods whose previous applied output retracted no leg and averaged at least
      ``plateau_mean_speed_fraction v_max``; once its mean motor stroke has advanced
      ``plateau_window_m``, the load sum ``sum F_i`` regressed on the mean stroke over the
      shortest such tail rises by at most ``plateau_rise_max_N`` per ``plateau_window_m`` and
      averages at least ``plausibility_fraction W_ref`` -> ``crawler_liftoff_confirmed``.
    * S-2 soil mode: a crawler-zone release without the LOC keeps the zone latched instead
      (``soil_mode_start``); every leg then extends at least ``push_speed_fraction v_max``
      (pure heave added, rescaled to ``v_max``) and DONE waits for the LOC.
    * S-3 corner bias: at the LOC ``b_k = c_k(t_P) - (rho_k - min rho)``, ``rho_k = y_k d_phi
      - x_k d_theta`` (raw-tilt attitude change since the crawler settle), clipped at zero and
      dropped while the smallest unbiased corner clearance ``c_min(t_P)`` is within
      ``corner_bias_deadzone_m`` (user decision 2026-10-26: no IMU); every control use of the
      crawler-corner clearance reads ``c_k - b_k`` afterwards.
    * S-4 limit: ``max_push_m`` of mean motor stroke in soil mode without the LOC ->
      ``WARN_CRAWLER_LIFTOFF_UNCONFIRMED`` and FAULT.
    * S-5 record: ``W_hat / W_ref`` outside ``weight_record_range`` -> ``WARN_WEIGHT_MISMATCH``
      (no command effect).
    * S-3 LOC anchor (spec rev. 70 369.1, P-S8-28 (a)): with ``loc_anchor_enable`` and
      ``c_min(t_P) < -loc_anchor_deadzone_m`` every corner takes ``b_k = b_k^raw +
      loc_anchor_offset_m`` with its sign. On a pad floor that is not planar the stroke-plane
      fit reads too little clearance; ``c_k(t) - b_k`` then follows the stroke change since
      ``t_P`` and the last corner to rise reads ``-loc_anchor_offset_m`` at ``t_P``.
    * S2D soil-mode deferral (``s2_soil_defer_rules.md`` 1.2, appendix A.1): at a latch
      release before the LOC, while the S-1 window tail of this period rises by at most
      ``mode_defer_rise_factor plateau_rise_max_N``, less than in the previous period, with a
      mean load sum of at least ``plausibility_fraction W_ref``, the latch is held without the
      soil mode for up to ``mode_defer_periods`` periods. The LOC ends the deferral without a
      soil mode; ``periods``, ``mode_defer_stroke_m`` of mean motor stroke, a growing rise or
      no window tail start the soil mode, with the S-4 push measured from the deferral start.
      ``mode_defer_periods`` 0 (default) is the rule without the deferral, bit for bit.
      ``mode_defer_shadow`` evaluates the configured deferral and records it in the meta
      without acting on it (commands and events stay those of the rule without it). The meta
      ``soil`` keeps the run's history (``s2_soil_defer_rules_rev2.md`` RS2-1, record only):
      ``mode_starts`` (``t_s``, ``push_base_stroke_m``, ``source`` ``release`` / ``expiry``)
      and ``deferrals`` (every acting deferral); a LOC revocation or a new lifting cycle does
      not clear them, and a release after a revocation evaluates the deferral again.

    Every key has a class-level default (``enable`` False), so configs unpickled from older
    code read "off" and run revision 56 bit for bit.
    """

    enable: bool = False
    plateau_window_m: float = 0.010
    """S-1 mean motor-stroke progress of the plateau window."""
    plateau_mean_speed_fraction: float = 0.15
    """S-1 minimum mean leg speed of a window period, fraction of ``v_max``."""
    plateau_rise_max_N: float = 2000.0
    """S-1 largest load-sum rise over ``plateau_window_m`` on the plateau (U-S9-C2)."""
    plausibility_fraction: float = 0.85
    """S-1 window-mean load sum at least this fraction of ``W_ref``."""
    push_speed_fraction: float = 0.25
    """S-2 smallest leg speed in soil mode, fraction of ``v_max``."""
    corner_bias_deadzone_m: float = 0.020
    """S-3 no bias while the smallest unbiased corner clearance at ``t_P`` is at most this."""
    max_push_m: float = 0.15
    """S-4 mean motor-stroke increase in soil mode without the LOC (nominal study 1 up to
    149.2 mm (H2 S1 B bottom rpB), x1.2 J1 flat reaches 150 (spec 426.9.B1))."""
    weight_record_range: tuple[float, float] = (0.9, 1.15)
    """S-5 ``W_hat / W_ref`` range without a warning (ASSUMPTION, U-S9-C6: record only)."""
    settle_tilt_samples: int = 10
    """S-3 without CHECK: periods of raw tilt at the TOUCH start that give the settle attitude."""
    loc_anchor_enable: bool = False
    """S-3 LOC anchor (spec rev. 70 369.1): apply the signed raw bias below the dead zone."""
    loc_anchor_deadzone_m: float = 0.020
    """The anchor applies while ``c_min(t_P) < -loc_anchor_deadzone_m`` (the
    ``corner_bias_deadzone_m`` reason mirrored: IMU filter lag 0.4 deg x 2.7 m = 19 mm)."""
    loc_anchor_offset_m: float = 0.005
    """``-c_hat_0``: the last corner to rise reads this much below zero at ``t_P`` (the crawler
    contact indentation the harness saw, -6 .. -7 mm; ASSUMPTION of spec rev. 70 370)."""
    mode_defer_periods: int = 0
    """S2D ``N_d``: most periods (the start period included) a latch release before the LOC
    may defer the soil mode; 0 = no deferral (``s2_soil_defer_rules.md`` 1.2)."""
    mode_defer_stroke_m: float = 0.0
    """S2D ``Delta s_d``: mean motor-stroke progress since the deferral start that ends it."""
    mode_defer_rise_factor: float = 4.0
    """S2D ``k_d``: the window rise may be at most ``k_d plateau_rise_max_N`` to defer."""
    mode_defer_shadow: bool = False
    """Record only: evaluate the configured deferral in the meta, never act on it."""

    def __post_init__(self) -> None:
        if not _is_non_negative_int(self.mode_defer_periods):
            raise ValueError(
                f"mode_defer_periods must be an int >= 0, got {self.mode_defer_periods!r}"
            )
        if not self.mode_defer_stroke_m >= 0.0:
            raise ValueError(f"mode_defer_stroke_m must be >= 0, got {self.mode_defer_stroke_m!r}")
        if not self.mode_defer_rise_factor > 0.0:
            raise ValueError(
                f"mode_defer_rise_factor must be > 0, got {self.mode_defer_rise_factor!r}"
            )
        if not isinstance(self.mode_defer_shadow, bool):
            raise ValueError(f"mode_defer_shadow must be a bool, got {self.mode_defer_shadow!r}")
        for name in ("plateau_window_m", "max_push_m"):
            if not getattr(self, name) > 0.0:
                raise ValueError(f"{name} must be > 0, got {getattr(self, name)!r}")
        for name in ("loc_anchor_deadzone_m", "loc_anchor_offset_m"):
            if not getattr(self, name) >= 0.0:
                raise ValueError(f"{name} must be >= 0, got {getattr(self, name)!r}")
        for name in ("plateau_mean_speed_fraction", "push_speed_fraction"):
            if not 0.0 < getattr(self, name) <= 1.0:
                raise ValueError(f"{name} must be in (0, 1], got {getattr(self, name)!r}")
        if not self.plateau_rise_max_N >= 0.0 or not self.corner_bias_deadzone_m >= 0.0:
            raise ValueError("plateau_rise_max_N and corner_bias_deadzone_m must be >= 0")
        if not self.plausibility_fraction > 0.0:
            raise ValueError("plausibility_fraction must be > 0")
        low, high = self.weight_record_range
        if not 0.0 < low <= high:
            raise ValueError("weight_record_range must be (low, high) with 0 < low <= high")
        object.__setattr__(self, "weight_record_range", (float(low), float(high)))
        if not _is_positive_int(self.settle_tilt_samples):
            raise ValueError(
                f"settle_tilt_samples must be an int >= 1, got {self.settle_tilt_samples!r}"
            )

    def to_meta(self) -> dict[str, Any]:
        meta = asdict(self)
        meta["weight_record_range"] = list(self.weight_record_range)
        return meta


class LiftGuardMode(StrEnum):
    """What the stroke-budget guard did in one LEVEL period (spec rev. 70 369.2)."""

    SHIFT_DOWN = "shift_down"
    """(i) every leg lowered by the fastest guarded leg's speed (attitude and twist kept)."""
    HOLD_ALL = "hold_all"
    """(ii) every leg at zero and the attitude integrators not updated."""


@dataclass(frozen=True)
class LiftStrokeGuardSettings:
    """Stroke-budget guard of LEVEL after the LOC (spec rev. 70 369.2, P-S8-28 (b)).

    On a pad floor that is not planar the lift can ask a leg for more stroke than is left. A
    leg extending at ``u_i`` with ``s_i + u_i lookahead_periods T_s >= s_g``, ``s_g = s_soft -
    STROKE_END_MARGIN_M - extra_margin_m``, is guarded: outside the crawler zone and with the
    clearance estimate above ``lifted_clearance_m + shift_clearance_margin_m`` every leg is
    lowered by ``max u_g`` (:attr:`LiftGuardMode.SHIFT_DOWN`); otherwise every leg stops and
    the attitude integrators hold (:attr:`LiftGuardMode.HOLD_ALL`; a single stopped leg let the
    attitude loop wind up to 9.8 deg in the rev. 70 screen). Once guarded, DONE needs only the
    clearance at ``lifted_clearance_m``; a hold of ``hold_limit_s`` without DONE is a FAULT.

    ``enable`` and ``name_stroke_end_fault`` default to off; plain class-level defaults, so
    configs unpickled from older code read "off".
    """

    enable: bool = False
    extra_margin_m: float = 0.002
    """Below the 684.8 mm end margin: the output increment limit and the valve lag overshot
    it by 0.07 .. 0.37 mm in the rev. 70 G2R screen."""
    lookahead_periods: int = 2
    """``1 + d`` periods (d = 1)."""
    hold_limit_s: float = 3.0
    shift_clearance_margin_m: float = 0.005
    name_stroke_end_fault: bool = False
    """Spec 369.3: the stroke-end FAULT raises ``FAULT_STROKE_END:<legs>`` (no command
    effect)."""
    soil_stop: bool = False
    """P-S8-36 SGS (spec 427.9 / 427.12.3): once armed after a LOC, the first guard period in
    LEVEL (either mode) blocks DONE and ends in FAULT through the guard FAULT handling
    (``FAULT_LIFT_STROKE_LIMIT:soil:<legs>``) instead of a stroke-limited completion."""
    soil_stop_scope: Literal["soil_sign", "any_loc"] = SOIL_STOP_SCOPE_SOIL_SIGN
    """``"soil_sign"``: armed only after a LOC with the soil sign (the P-S8-33 L1gs gate);
    ``"any_loc"``: armed after every confirmed LOC of the run (spec 427.12.5, P36sa)."""

    def __post_init__(self) -> None:
        if self.soil_stop_scope not in SOIL_STOP_SCOPES:
            raise ValueError(
                f"soil_stop_scope must be one of {SOIL_STOP_SCOPES}, "
                f"got {self.soil_stop_scope!r}"
            )
        for name in ("extra_margin_m", "shift_clearance_margin_m"):
            if not getattr(self, name) >= 0.0:
                raise ValueError(f"{name} must be >= 0, got {getattr(self, name)!r}")
        if not self.hold_limit_s > 0.0:
            raise ValueError(f"hold_limit_s must be > 0, got {self.hold_limit_s!r}")
        if not _is_positive_int(self.lookahead_periods):
            raise ValueError(
                f"lookahead_periods must be an int >= 1, got {self.lookahead_periods!r}"
            )


TWIST_RELAX_DONE_EVENT = "INFO_TWIST_UNSETTLED"
"""``INFO_TWIST_UNSETTLED:<D kN, one decimal>``: DONE through the relaxed twist condition
(P-S8-29); the S9 recorder counts it by this name."""
TWIST_RELAX_TIME_TOLERANCE_S = 1e-9
"""Sample times are sums of 0.1 s steps; equal times must compare as equal."""


@dataclass(frozen=True)
class TwistCompletionRelaxSettings:
    """Relaxed twist condition of the completion on a creeping pad (P-S8-29, variant V2b).

    On a soft pad the twist load ``|D|`` (``D = n . F``) falls slowly and DONE waits long for
    ``done_twist_N``. In LEVEL after the LOC the twist condition also counts as met when the
    attitude condition (reference on target, completion deviation below ``done_attitude_rad``)
    and the clearance condition have held without a break for ``settle_s``, ``|D|`` has not
    risen over the last ``window_s`` (now <= window start - ``drop_N``, window maximum <=
    window start + ``rise_tol_N``), ``|D| <= max_twist_N`` and (``require_loads_ge_F_min``)
    every leg's lower load estimate is at least ``F_min``. Such a DONE raises
    :data:`TWIST_RELAX_DONE_EVENT`.

    Off by default; plain class-level defaults, so configs unpickled from older code read
    "off".
    """

    enable: bool = False
    settle_s: float = 10.0
    window_s: float = 5.0
    drop_N: float = 0.0
    """V2b: 0 accepts a standing ``|D|`` (V2 asked for a 500 N fall)."""
    rise_tol_N: float = 300.0
    max_twist_N: float = 15000.0
    require_loads_ge_F_min: bool = True
    locked_drift_waiver: bool = False
    """Edition 8 L-2 (``jp3_remedy_spec_v8_rules.md`` 3.8): when ``|D|`` has risen, the "not
    rising" condition is waived while some leg has been still under a same-sign sub-hold
    command (A(i)-b conditions 1 and 2) for the whole window, the window rise is at most
    ``waiver_max_rise_N`` and ``|D| + waiver_margin_N <= max_twist_N``. Off by default."""
    waiver_max_rise_N: float = 2500.0
    """ASSUMPTION (spec v8 3.8): 0.5 kN/s over the 5 s window (observed drift 0.19..0.32 kN/s)."""
    waiver_margin_N: float = 500.0
    """ASSUMPTION (spec v8 3.8): the drift bound times ``done_hold_s``."""

    def __post_init__(self) -> None:
        for name in ("settle_s", "window_s"):
            if not getattr(self, name) > 0.0:
                raise ValueError(f"{name} must be > 0, got {getattr(self, name)!r}")
        for name in ("drop_N", "rise_tol_N", "max_twist_N", "waiver_max_rise_N",
                     "waiver_margin_N"):
            if not getattr(self, name) >= 0.0:
                raise ValueError(f"{name} must be >= 0, got {getattr(self, name)!r}")
        if not isinstance(self.locked_drift_waiver, bool):
            raise ValueError("locked_drift_waiver must be a bool")


LIFT_PAUSED_EVENT = "INFO_LIFT_PAUSED"
"""``INFO_LIFT_PAUSED:<leg>``: a pre-LOC lift slowdown started on that leg (P-S8-30)."""
PRE_LOC_PAUSE_TIME_TOLERANCE_S = 1e-9
"""Sample times are sums of 0.1 s steps; the time limit must not miss its period."""


@dataclass(frozen=True)
class PreLocLiftPauseSettings:
    """Slow lift and fast re-approach before the lift-off confirmation (P-S8-30, P30fz).

    On a weak pad a diagonal leg can lose its load while the lift goes on before the LOC.
    Inside the window (soil response on, LEVEL, no LOC yet) a slowdown starts when a leg whose
    lower load estimate fell by at least ``falling_N`` since the last window period reads below
    ``on_fraction_of_F_min F_min`` (the lowest such leg is watched; with
    ``only_before_soil_mode`` not after the soil mode has started). While it runs, a leg
    command with a mean above ``slow_lift_mean_fraction v_max`` loses its common positive heave
    (``u - max(0, min u)``) and is raised back to that mean, so the LOC plateau window keeps
    filling. It ends when the watched leg reads ``off_fraction_of_F_min F_min`` or after
    ``max_pause_s``. Inside the window every re-approach also runs ``reapproach_speed_factor``
    times faster. Each start raises :data:`LIFT_PAUSED_EVENT`.

    Off by default; plain class-level defaults, so configs unpickled from older code read
    "off".
    """

    enable: bool = False
    on_fraction_of_F_min: float = R8_PRE_LOC_PAUSE_ON_FRACTION_OF_F_MIN
    off_fraction_of_F_min: float = R8_PRE_LOC_PAUSE_OFF_FRACTION_OF_F_MIN
    falling_N: float = R8_PRE_LOC_PAUSE_FALLING_N
    max_pause_s: float = R8_PRE_LOC_PAUSE_MAX_PAUSE_S
    slow_lift_mean_fraction: float = R8_PRE_LOC_PAUSE_SLOW_LIFT_MEAN_FRACTION
    reapproach_speed_factor: float = R8_PRE_LOC_PAUSE_REAPPROACH_SPEED_FACTOR
    only_before_soil_mode: bool = True
    """No new slowdown once the soil mode has started (the crawler is about to leave)."""

    def __post_init__(self) -> None:
        if not self.on_fraction_of_F_min > 0.0:
            raise ValueError(f"on_fraction_of_F_min must be > 0, got {self.on_fraction_of_F_min!r}")
        if not self.off_fraction_of_F_min >= self.on_fraction_of_F_min:
            raise ValueError(
                f"off_fraction_of_F_min must be >= on_fraction_of_F_min "
                f"({self.on_fraction_of_F_min!r}), got {self.off_fraction_of_F_min!r}"
            )
        if not self.falling_N >= 0.0:
            raise ValueError(f"falling_N must be >= 0, got {self.falling_N!r}")
        if not self.max_pause_s > 0.0:
            raise ValueError(f"max_pause_s must be > 0, got {self.max_pause_s!r}")
        if not 0.0 < self.slow_lift_mean_fraction <= 1.0:
            raise ValueError(
                f"slow_lift_mean_fraction must be in (0, 1], got {self.slow_lift_mean_fraction!r}"
            )
        if not self.reapproach_speed_factor >= 1.0:
            raise ValueError(
                f"reapproach_speed_factor must be >= 1, got {self.reapproach_speed_factor!r}"
            )


LIFTOFF_SLOW_EVENT = "INFO_LIFTOFF_SLOW"
"""``INFO_LIFTOFF_SLOW:<leg>``: the LAS-b slowdown started; the leg is the lightest one."""
LIFTOFF_SLOW_END_EVENT = "INFO_LIFTOFF_SLOW_END"
"""``INFO_LIFTOFF_SLOW_END:<reason>``: the LAS-b slowdown ended (:class:`LiftoffSlowEnd`)."""
LIFTOFF_SLOW_TIME_TOLERANCE_S = 1e-9
"""Sample times are sums of 0.1 s steps; the time limit must not miss its period."""
DIAGONAL_PARTNER_LEG = (3, 2, 1, 0)
"""Diagonal partner per leg (LEG_ORDER FL, FR, RL, RR): FL-RR and FR-RL."""


class LiftoffSlowEnd(StrEnum):
    """Why a LAS-b slowdown ended, in the order the end conditions are tested."""

    LOC = "loc"
    """A lift-off confirmation was seen in this run."""
    PHASE = "phase"
    """The period is not a LEVEL period (also a period without a LEVEL step)."""
    SOIL = "soil"
    """The soil mode has started."""
    REAPPROACH = "reapproach"
    """A leg is being re-approached."""
    ZONE = "zone"
    """The crawler zone was left (S5 false). Only with ``require_soil_response=False`` (U-6
    ABL, spec 436.9.4), where there is no LOC or soil mode to end the slowdown."""
    SUM = "sum"
    """The load sum stayed at or above ``sum_off_fraction_W W_ref`` for ``off_periods``."""
    TIME = "time"
    """``max_s`` since the start."""


LIFTOFF_SLOW_RAMP_END_EVENT = "INFO_LIFTOFF_SLOW_RAMP_END"
"""``INFO_LIFTOFF_SLOW_RAMP_END:<reason>``: the LAS-b end ramp ended (:class:`LiftoffRampEnd`);
only in a run whose ramp started (``end_ramp_periods`` >= 1)."""


class LiftoffRampEnd(StrEnum):
    """Why the LAS-b end ramp ended (las_revA_targeted_rules.md 1.3), cancels in their order."""

    DONE = "done"
    """All ``N_r`` ramp periods were applied."""
    LOC = "loc"
    PHASE = "phase"
    """Not a LEVEL period (also a period without a LEVEL step)."""
    SOIL = "soil"
    REAPPROACH = "reapproach"
    ZONE = "zone"
    """The crawler zone was left with ``require_soil_response=False``."""


def liftoff_ramp_factor(start_factor: float, step: int, ramp_periods: int) -> float:
    """``lambda_m = lambda_0 + (1 - lambda_0) m / (N_r + 1)`` (las_revA_targeted_rules.md 1.3)."""
    return start_factor + (1.0 - start_factor) * step / (ramp_periods + 1)


@dataclass(frozen=True)
class LiftoffApproachSlowSettings:
    """LAS-b lift-off approach slowdown (variant b0, ``las_targeted_rules.md`` 1.2 and rev1 2).

    On a weak pad the attitude loop can lift the crawler at the saturated speed while the
    lightest leg's diagonal is already unloading (the P-S8-30 slowdown does not act there: the
    crawler-zone rule has raised the smallest leg command to zero). Once per run, in a LEVEL
    period before any LOC and before the soil mode, inside the crawler zone, without a
    re-approach, with the load sum at least ``sum_on_fraction_W W_ref``, the lightest leg below
    ``light_leg_fraction_of_F_min F_min``, the diagonal deficit ratio ``rho`` at least ``rho_on``
    and rising since the last LEVEL period, and a mean command above ``slow_mean_fraction
    v_max``, the command is scaled to that mean until an end reason (:class:`LiftoffSlowEnd`).
    ``rho = (sum L - 2 (L_i* + L_p(i*))) / sum L`` with ``i*`` the lightest leg (the smaller
    index on a tie) and ``p`` its diagonal partner. Events :data:`LIFTOFF_SLOW_EVENT` and
    :data:`LIFTOFF_SLOW_END_EVENT`.

    Off by default, on in :meth:`C2Config.with_10hz_d1`; plain class-level defaults, so
    configs unpickled from older code read "off".
    """

    enable: bool = False
    sum_on_fraction_W: float = R8_LAS_SUM_ON_FRACTION_W
    """``alpha``: start needs ``sum L >= alpha W_ref``."""
    light_leg_fraction_of_F_min: float = R8_LAS_LIGHT_LEG_FRACTION_OF_F_MIN
    """``beta``: start needs ``min L < beta F_min``."""
    slow_mean_fraction: float = R8_LAS_SLOW_MEAN_FRACTION
    """``gamma``: start needs a mean above ``gamma v_max``; the slowdown scales to that mean."""
    sum_off_fraction_W: float = R8_LAS_SUM_OFF_FRACTION_W
    """``alpha_end``: end ``sum`` counts periods with ``sum L >= alpha_end W_ref``."""
    off_periods: int = R8_LAS_OFF_PERIODS
    """``n_end``: periods in a row of the ``sum`` end."""
    max_s: float = R8_LAS_MAX_S
    """``T_max``: longest slowdown."""
    rho_on: float = R8_LAS_RHO_ON
    """S7' of rev1 2: start needs ``rho >= rho_on`` and ``rho`` above the last LEVEL period's."""
    require_soil_response: bool = True
    """S1: start only with ``soil.enable``. ``False`` drops S1 for a baseline without the soil
    response (U-6 ABL, user decision 2026-11-08); without the soil response there is no LOC and
    no soil mode, so S3 / S4 always hold and the ``loc`` / ``soil`` ends never come. ``False``
    also adds the end ``zone`` (the crawler zone left, spec 436.9.4) in their place."""
    min_active_periods: int = 0
    """``n_min`` (``las_rev_targeted_rules.md`` 1.4, candidate ③): the ``sum`` end needs at least
    this many acted periods since the start. Only ``sum`` waits; the ``loc`` / ``phase`` /
    ``soil`` / ``reapproach`` / ``zone`` and ``time`` ends do not. 0 (and anything up to 4 with
    ``off_periods`` 5) changes nothing, so the b0 commands stay bit for bit; configs unpickled
    from older code read 0."""
    end_ramp_periods: int = 0
    """``N_r`` (las_revA_targeted_rules.md 1.3): after a ``sum`` / ``time`` end, scale the
    command by lambda_m = lambda_0 + (1 - lambda_0) m / (N_r + 1), m = 1..N_r (m = 1 at the
    end period), floored at the slow mean; 0 keeps the b0 / P5 commands bit for bit;
    configs unpickled from older code read 0."""

    def __post_init__(self) -> None:
        if self.min_active_periods < 0:
            raise ValueError(
                f"min_active_periods must be >= 0, got {self.min_active_periods!r}"
            )
        is_count = isinstance(self.end_ramp_periods, int) and not isinstance(
            self.end_ramp_periods, bool
        )
        if not is_count or self.end_ramp_periods < 0:
            raise ValueError(
                f"end_ramp_periods must be an int >= 0, got {self.end_ramp_periods!r}"
            )
        for name in ("sum_on_fraction_W", "light_leg_fraction_of_F_min", "max_s"):
            if not getattr(self, name) > 0.0:
                raise ValueError(f"{name} must be > 0, got {getattr(self, name)!r}")
        if not 0.0 < self.slow_mean_fraction <= 1.0:
            raise ValueError(
                f"slow_mean_fraction must be in (0, 1], got {self.slow_mean_fraction!r}"
            )
        if not self.sum_off_fraction_W >= self.sum_on_fraction_W:
            raise ValueError(
                f"sum_off_fraction_W must be >= sum_on_fraction_W "
                f"({self.sum_on_fraction_W!r}), got {self.sum_off_fraction_W!r}"
            )
        if self.off_periods < 1:
            raise ValueError(f"off_periods must be >= 1, got {self.off_periods!r}")


SLOPE_MARGIN_EVENT = "INFO_LOC_CLEARANCE_MARGIN"
"""``INFO_LOC_CLEARANCE_MARGIN:<effective target mm, integer>``: P-S8-31 raised the clearance
target at the LOC."""
FLAT_SOIL_MARGIN_EVENT = "INFO_LOC_FLAT_SOIL_MARGIN"
"""``INFO_LOC_FLAT_SOIL_MARGIN:<effective target mm, integer>``: P-S8-37 R4 raised the
clearance target at a LOC on a level settle after the soil mode (spec 429.9)."""
FLAT_SOIL_MARGIN_ORDER_SKIP_EVENT = "INFO_LOC_FLAT_SOIL_MARGIN_SKIPPED:order"
"""LAS-b K1 (``las_k1_rules.md`` 1.2): the order gate kept R4 off at a LOC whose plateau start
does not follow the soil-mode start (INFO, only with ``flat_soil_margin_order_gate``)."""


@dataclass(frozen=True)
class SlopeClearanceMarginSettings:
    """P-S8-31 (E3c10, spec 414 / 417): raise the clearance target at the LOC on a tilted
    crawler settle when the plateau-start crawler clearance estimate shows a soil sign.

    Right after the LOC (same period, once per run) the run's clearance target becomes
    ``thresholds.clearance_target_m + margin_m`` when the settle attitude is known,
    ``max(|roll|, |pitch|) > tilt_min_rad``, (with ``require_soil_use``) the soil mode ran or the
    S-3 corner bias applies, and (with ``min_clearance_at_P_m``) ``c_min(t_P) >`` that value.
    The config is not changed; :meth:`C2Controller.reset` restores the configured target.

    Off by default; plain class-level defaults, so configs unpickled from older code read
    "off".
    """

    enable: bool = False
    tilt_min_rad: float = SLOPE_MARGIN_TILT_MIN_RAD
    """Strict: fires when ``max(|roll|, |pitch|) > tilt_min_rad`` (gravity-referenced settle)."""
    margin_m: float = SLOPE_MARGIN_M
    """Added to ``thresholds.clearance_target_m`` for the rest of the run."""
    require_soil_use: bool = False
    """True = the original E3 (soil mode or a corner bias needed)."""
    min_clearance_at_P_m: float | None = None
    """``None`` = no soil-sign condition; strict: needs ``c_min(t_P) >`` this value."""
    flat_soil_margin_m: float = 0.0
    """P-S8-37 R4 (R4c30, spec 429.9): at a LOC where this margin did not fire, with the soil
    mode used in the lifting cycle, a known settle with ``max(|roll|, |pitch|) <=
    tilt_min_rad`` and no raised run target yet, the run's clearance target becomes
    ``thresholds.clearance_target_m + flat_soil_margin_m`` (event
    ``INFO_LOC_FLAT_SOIL_MARGIN``). ``0`` = off (class default; the R8 preset uses 0.03 m); a
    positive value acts whether or not ``enable`` is set."""
    flat_soil_margin_order_gate: bool = False
    """LAS-b K1 (``las_k1_rules.md`` 1.1): R4 also needs the plateau start ``t_P`` of the LOC
    to come after the latest soil-mode start ``t_S`` in whole control periods,
    ``round(t_P / T_s) > round(t_S / T_s)``; otherwise R4 stays off (event
    ``INFO_LOC_FLAT_SOIL_MARGIN_SKIPPED:order``). Off by default (class level, the behaviour
    before K1); on in the R8 preset since its adoption (``las_k1_rules_adopt.md`` 9.1). The
    decision record (meta ``order_gate``) is kept either way."""

    def __post_init__(self) -> None:
        for name in ("tilt_min_rad", "margin_m", "flat_soil_margin_m"):
            if not getattr(self, name) >= 0.0:
                raise ValueError(f"{name} must be >= 0, got {getattr(self, name)!r}")


LOC_WINDOW_RESTART_EVENT = "INFO_LOC_WINDOW_RESTART"
"""``INFO_LOC_WINDOW_RESTART:<legs>``: P-S8-32 cleared a non-empty S-1 window because of the
re-approaching legs (leg names in LEG_ORDER, comma separated)."""


class LiftoffWindowReapproach(StrEnum):
    """S-1 plateau window against a lifted re-approach (P-S8-32, spec 419)."""

    OFF = "off"
    """The window as P-S9-2 (class default)."""
    RESTART = "restart"
    """LWa (user decision 2026-10-29): while any re-approach is active the window takes no
    sample and is cleared; a new window starts the period after the last one ended. The LWb
    alternative ("exclude") was not adopted and is not implemented."""


@dataclass(frozen=True)
class LiftoffWindowReapproachSettings:
    """P-S8-32 (spec 419.2 / 420.1 (3)). Off by default; a plain class-level default, so
    configs unpickled from older code read "off"."""

    mode: LiftoffWindowReapproach = LiftoffWindowReapproach.OFF

    def __post_init__(self) -> None:
        object.__setattr__(self, "mode", LiftoffWindowReapproach(self.mode))


LOC_REVOKE_EVENT = "INFO_LOC_REVOKED"
"""``INFO_LOC_REVOKED:<rise kN, one decimal>``: P-S8-33 revoked the LOC; the value is the 1 s
mean load sum above ``W_hat`` that revoked it."""
LOC_REVOKE_SKIPPED_EVENT = "INFO_LOC_REVOKE_SKIPPED"
"""``INFO_LOC_REVOKE_SKIPPED:stroke``: the P-S8-33 stroke guard withheld a revocation (record
only; the LOC stays and its watch ends)."""
LOC_REVOKE_TIME_MATCH_S = 1e-6
"""Time tolerance of the P-S8-33 load-sum averaging window."""


@dataclass(frozen=True)
class LocRevokeSettings:
    """P-S8-33 (L1, spec 424.10): revoke a LOC that the load sum contradicts afterwards.

    After a LOC and until the mean motor stroke is ``watch_m`` past the LOC stroke, the phase
    leaves LEVEL (first DONE) or the LOC is gone, the ``mean_s`` mean of the load sum is
    compared with ``W_hat + max(rise_N, rise_fraction_W * W_ref)``; above it on
    ``confirm_periods`` periods in a row revokes the LOC (at most ``max_revokes`` per run).

    Spec 424.10.2 (L1gs): with ``soil_gate`` the watch starts only at a LOC with a soil sign
    (the soil mode started, or ``c_min(t_P) > gate_min_clearance_at_P_m`` on a settle tilt
    ``max(|roll|, |pitch|) > gate_tilt_min_rad``); with ``stroke_guard`` a due revocation is
    withheld when the largest motor stroke is at or above the lift guard stroke minus
    ``stroke_margin_m``; with ``keep_slope_margin_on_revoke`` a revocation keeps the P-S8-31
    margin (no second application). Off by default; plain class-level defaults, so configs
    unpickled from older code read "off".
    """

    enable: bool = False
    watch_m: float = 0.020
    """Mean motor stroke past the LOC stroke that ends the watch."""
    rise_N: float = 2000.0
    rise_fraction_W: float = 0.005
    """Rise limit ``max(rise_N, rise_fraction_W * W_ref)`` above ``W_hat``."""
    mean_s: float = 1.0
    """Length of the load-sum moving mean."""
    confirm_periods: int = 2
    max_revokes: int = 2
    soil_gate: bool = False
    gate_min_clearance_at_P_m: float = 0.010
    """Strict: the clearance part of the soil sign needs ``c_min(t_P) >`` this value."""
    gate_tilt_min_rad: float = math.radians(1.0)
    """Strict: and a settle tilt ``max(|roll|, |pitch|) >`` this value."""
    stroke_guard: bool = False
    stroke_margin_m: float = 0.040
    """Below the lift guard stroke (682.8 - 40 = 642.8 mm): from there no revocation."""
    keep_slope_margin_on_revoke: bool = False

    def __post_init__(self) -> None:
        for name in ("watch_m", "rise_N", "rise_fraction_W", "mean_s", "stroke_margin_m"):
            if not getattr(self, name) > 0.0:
                raise ValueError(f"{name} must be > 0, got {getattr(self, name)!r}")
        if not self.gate_min_clearance_at_P_m > 0.0:
            raise ValueError(
                f"gate_min_clearance_at_P_m must be > 0, got {self.gate_min_clearance_at_P_m!r}"
            )
        if self.confirm_periods < 1 or self.max_revokes < 0:
            raise ValueError("confirm_periods must be >= 1 and max_revokes >= 0")


DIFF_SINK_HOLD_EVENT = "INFO_DIFF_SINK_HOLD"
"""``INFO_DIFF_SINK_HOLD:<FL,RL|FR,RR>:<|r_a| mm/s>``: P-S8-35 started adding speed to the
sinking side."""
DIFF_SINK_RELEASE_EVENT = "INFO_DIFF_SINK_RELEASE"
"""``INFO_DIFF_SINK_RELEASE:<settled|time|stroke|reversed|done>``: P-S8-35 hold ended."""
DIFF_SINK_SIGNAL_WINDOW_S = 1.0
"""Moving window of the stroke slope and of the gyro roll-rate mean."""
DIFF_SINK_SIGNAL_PERIODS = 10
"""Control periods (10 Hz) of ``DIFF_SINK_SIGNAL_WINDOW_S``."""
DIFF_SINK_AXIS_LEGS = ((0, 1), (2, 3))
"""(left, right) leg index of the front and the rear axis (LEG_ORDER FL, FR, RL, RR)."""
DIFF_SINK_LEFT_LEGS = (0, 2)
DIFF_SINK_RIGHT_LEGS = (1, 3)


@dataclass(frozen=True)
class DiffSinkSettings:
    """P-S8-35 (DSb75, spec 424.11 / 424.11.1 / 424.11.2): differential pad sinking after the LOC.

    From the first LOC of the run (a gate decided once there: the P-S8-33 soil sign and a settle
    tilt ``max(|roll|, |pitch|) <= gate_max_settle_tilt_rad``) to the first DONE, LOC
    revocations included, each axis's rate ``r_a = (s'_L - s'_R) - w_a phi'`` is watched:
    ``s'`` = 1 s least-squares slope of the motor strokes, ``phi'`` = 1 s mean gyro roll rate.
    ``max |r_a| > threshold_m_s`` for ``confirm_s`` starts a hold on the axis of the largest
    rate (side = its sign, ``r > 0``: the left side sinks). While held, every axis sinking the
    same way adds ``min(gain |r_a|, add_cap_fraction v_max)`` to its sinking leg (before the
    P-S8-28 guard; the other legs and the attitude loop stay) and DONE waits. The hold ends
    when the holding axis reverses beyond ``release_m_s`` (first), both axes stay below
    ``release_m_s`` for ``release_s``, after ``max_s``, at the stroke limit (lift guard stroke
    minus ``stroke_margin_m``) or when the phase leaves LEVEL.

    Off by default; a plain class-level default, so configs unpickled from older code read "off".
    """

    enable: bool = False
    threshold_m_s: float = 0.003
    confirm_s: float = 1.0
    release_m_s: float = 0.001
    release_s: float = 0.5
    max_s: float = 10.0
    gain: float = 1.5
    """Added speed per differential sinking rate [(m/s) / (m/s)]."""
    add_cap_fraction: float = 0.75
    """Cap of the added speed as a fraction of ``v_max``."""
    track_w_m: tuple[float, float] = (2.648, 2.411)
    """Pad track width front / rear [m] (roll lever of each axis)."""
    gate_max_settle_tilt_rad: float | None = math.radians(1.0)
    """``None``: no settle tilt condition; an unknown settle attitude closes the gate."""
    stroke_margin_m: float = 0.040
    """Below the lift guard stroke (682.8 - 40 = 642.8 mm): no hold from there."""

    def __post_init__(self) -> None:
        if not 0.0 < self.release_m_s < self.threshold_m_s:
            raise ValueError("diff sink needs 0 < release_m_s < threshold_m_s")
        for name in ("confirm_s", "release_s", "max_s", "gain", "add_cap_fraction",
                     "stroke_margin_m"):
            if not getattr(self, name) > 0.0:
                raise ValueError(f"{name} must be > 0, got {getattr(self, name)!r}")


TOUCH_TWIST_HOLD_EVENT = "INFO_TOUCH_TWIST_HOLD"
"""``INFO_TOUCH_TWIST_HOLD:<target mm, 3 decimals>``: C4 started at the TOUCH -> LEVEL period."""
VECTOR_RAMP_CUT_TOLERANCE_M_S = 1e-12
"""G1: a leg counts as cut by the increment limit above this difference (rounding of the clip)."""


class TouchTwistHoldEnd(StrEnum):
    """Why a C4 hold ended (meta ``touch_twist_hold.end_reason``)."""

    TIME = "time"
    PHASE = "phase"
    REAPPROACH = "reapproach"


@dataclass(frozen=True)
class TouchTwistHoldSettings:
    """C4G2: twist at the LEVEL entry (TOUCH phase study, user decisions 2026-11-04).

    C4 (``enable``): at TOUCH -> LEVEL, ``D_hat`` = mean ``n^T F`` of the last
    ``estimate_samples`` TOUCH samples and the target ``tau* = clip(-D_hat / k_nom, +-cap_m)``.
    For ``hold_s`` the LEVEL command becomes ``max(u + gain_1_s (tau* - n^T (s - s_te)) n, 0)``,
    rescaled to ``v_max``; ``s_te`` = motor strokes at TOUCH -> LEVEL. Nothing starts when
    ``|D_hat| < deadband_N``. A re-approach ends the hold for good.

    G2 (``vector_ramp``): in LEVEL until the first period with a command the increment limit does
    not cut, a cut set with ``|n^T (l - rho r)| >= ramp_twist_tol_m_s`` takes the common-ratio
    increment ``rho r`` on all four legs, so the command keeps its direction during the start
    ramp (``l`` per-leg limited increment, ``r`` requested increment, ``rho`` smallest ratio of the
    cut legs). Below the tolerance the per-leg limit stays, so a symmetric start keeps its bits;
    ``ramp_twist_tol_m_s = 0`` is G1. Needs the R8 increment limit. A set the per-leg limit
    already cuts by one ratio stays as it is.

    Off by default, on in :meth:`C2Config.with_10hz_d1`; a plain class-level default, so configs
    unpickled from older code read "off".
    """

    enable: bool = False
    vector_ramp: bool = False
    ramp_twist_tol_m_s: float = 0.2e-3
    """ASSUMPTION: 0.02 mm of twist a period, about 0.5 kN of ``D``."""
    gain_1_s: float = 2.5
    """ASSUMPTION: delay ``d + T/2 + tau_v`` = 0.25 s gives about 54 deg of phase margin."""
    hold_s: float = 1.5
    """ASSUMPTION: covers the LEVEL start ramp (about 0.8 s) and the lift-off on screened rows."""
    cap_m: float = 3.0e-3
    """ASSUMPTION: largest ``|tau*|``, about 68 kN of ``D`` at ``k_nom``."""
    deadband_N: float = 1.0e3
    estimate_samples: int = 3
    """TOUCH samples (0.3 s at 10 Hz) of ``D_hat``; every leg has been at rest for 0.2 s by then, so
    ``D_hat`` holds the seal friction the stopped legs keep (``n^T F_s = 0`` needs all four legs
    extending)."""

    def __post_init__(self) -> None:
        for name in ("gain_1_s", "hold_s", "cap_m", "estimate_samples"):
            if not getattr(self, name) > 0:
                raise ValueError(f"{name} must be > 0, got {getattr(self, name)!r}")
        for name in ("deadband_N", "ramp_twist_tol_m_s"):
            if getattr(self, name) < 0.0:
                raise ValueError(f"{name} must be >= 0, got {getattr(self, name)!r}")


TOUCH_CREEP_LATCH_EVENT = "INFO_TOUCH_CREEP_LATCH"
"""``INFO_TOUCH_CREEP_LATCH:<leg>``: K-2 latched a leg (load window or stroke cap, K2-7)."""
TOUCH_CREEP_CAP_EVENT = "INFO_TOUCH_CREEP_CAP"
"""``INFO_TOUCH_CREEP_CAP:<leg>``: K-2 latched a leg on the stroke cap, not on its loads; comes
after its ``INFO_TOUCH_CREEP_LATCH``."""
TOUCH_CREEP_CAP_SLACK_M = 1e-12
"""Rounding allowance of the K-2 stroke cap comparison."""


class TouchCreepLatchReason(StrEnum):
    """Why K-2 latched a leg (meta ``touch_creep_latch.latches[].reason``)."""

    LOAD_WINDOW = "load_window"
    STROKE_CAP = "stroke_cap"


@dataclass(frozen=True)
class TouchCreepLatchSettings:
    """K-2: touchdown latch on a load window with a slow creep (control-expert, 2026-11-10).

    With ``enable`` a TOUCH leg whose ``touch_seen`` is set extends at ``creep_frac`` ``v_max``
    instead of stopping on its first touchdown sample. It latches (stops, touched) once the last
    ``latch_window`` touchdown loads of the TOUCH judge have a mean of at least
    ``latch_mean_factor`` ``F_min`` and a minimum of at least ``latch_min_factor`` ``F_min``, so a
    dip below the touchdown level inside the window does not restart it. A leg whose motor stroke
    has grown ``cap_m`` since its ``touch_seen`` sample latches anyway (event
    ``INFO_TOUCH_CREEP_CAP``). The ``touch_hold_s`` hold and the P-S8-27 dip allowance
    (``R8Settings.touch_hold_dip_samples``) are not used on this path; a leg before
    ``touch_seen`` approaches as before (free speed or the R-2 window) and does not stop.

    Off by default and in :meth:`C2Config.with_10hz_d1` (adoption after verification is the
    user's decision); a plain class-level default, so configs unpickled from older code read
    "off".
    """

    enable: bool = False
    creep_frac: float = 0.05
    """Creep speed as a fraction of ``v_max`` (1.05 mm/s at 20.924 mm/s)."""
    latch_window: int = 5
    """Touchdown-load samples of the latch window (0.5 s at 10 Hz)."""
    latch_mean_factor: float = 1.5
    """Window mean needed, in ``F_min``."""
    latch_min_factor: float = 1.0
    """Window minimum needed, in ``F_min``."""
    cap_m: float = 0.015
    """Motor stroke after the ``touch_seen`` sample at which the leg latches regardless."""

    def __post_init__(self) -> None:
        if not 0.0 < self.creep_frac <= 1.0:
            raise ValueError(f"creep_frac must be in (0, 1], got {self.creep_frac!r}")
        if isinstance(self.latch_window, bool) or not isinstance(self.latch_window, int):
            raise ValueError(f"latch_window must be an int >= 1, got {self.latch_window!r}")
        if self.latch_window < 1:
            raise ValueError(f"latch_window must be an int >= 1, got {self.latch_window!r}")
        for name in ("latch_mean_factor", "latch_min_factor"):
            if getattr(self, name) < 0.0:
                raise ValueError(f"{name} must be >= 0, got {getattr(self, name)!r}")
        if not self.cap_m > 0.0:
            raise ValueError(f"cap_m must be > 0, got {self.cap_m!r}")


@dataclass(frozen=True)
class RestoredLiftoff:
    """S-1 lift-off confirmation handed to :meth:`C2Controller.restore_liftoff_confirmation`.

    The values a soil-on run would have stored at its LOC, judged offline on the record of a
    run made without the soil response (times on the run's clock).
    """

    plateau_start_s: float
    """``t_P``: first sample of the confirming window."""
    liftoff_s: float
    """``t_L``: LOC time."""
    weight_estimate_N: float
    """``W_hat``: window-mean load sum at the LOC."""
    clearance_at_plateau_start_m: float
    """Smallest unbiased corner clearance at ``t_P`` (must be inside the S-3 dead zone)."""
    clearance_at_liftoff_m: float
    """Smallest unbiased corner clearance at ``t_L``."""
    source: str
    """Where the values come from; kept in the event and in meta ``soil.restored_from``."""


@dataclass(frozen=True)
class C2Config:
    """Complete C2 setting; the defaults are the decided design values."""

    gains: C2Gains = field(default_factory=C2Gains)
    filters: C2Filters = field(default_factory=C2Filters)
    thresholds: C2Thresholds = field(default_factory=C2Thresholds)
    probe: ProbeSettings = field(default_factory=_r6_probe_settings)
    """Probe of the combined judge (``control/ground_contact.py``); R6: the U63 corrections."""
    reanchor: ReanchorSettings = field(default_factory=ReanchorSettings)
    target: TargetSettings = field(default_factory=TargetSettings)
    contact: ContactJudge = ContactJudge.COMBINED
    """Combined by default: the probe after levelling is part of the base procedure (D4)."""
    initial_seal_band_N: float = 13e3
    """``F_band`` at the start of a run (decision D5: design limit 12 kN + 3 sigma)."""
    output_ramp_time_s: float | None = 0.1
    """Output ramp ``|du| <= v_max T / ramp`` (design 14.7); ``None`` turns it off (L2 valve).

    :meth:`C2Controller.from_params` without a config takes YAML ``actuator.command_ramp_s``
    instead, so the controller ramp matches the actuator command limit."""
    period_s: float = DEFAULT_CONTROL_PERIOD_S
    standstill_gate: StandstillGateSettings = field(default_factory=StandstillGateSettings)
    """GE1' standstill gate (spec 38, U35-a); its ``sigma_g`` is ``target.gyro_noise_std_rad_s``."""
    rod_stroke_fallback: RodStrokeFallback = RodStrokeFallback.OPERATING_OIL_COLUMN
    """Rod stroke when ``stroke_corrected_m`` is missing (R5: L1 operating oil column)."""
    load_estimate: LoadEstimate = LoadEstimate.NET
    """R6-P (P-2, U43): ``net`` uses the rod-side pressure when measured; ``head_only`` = R5."""
    two_pressure: TwoPressureSettings = field(default_factory=TwoPressureSettings)
    """R6-P diagnosis, fallback and rod-side watch thresholds (spec 64.2)."""
    geometry_judge: GeometryJudgeSettings = field(default_factory=GeometryJudgeSettings)
    lock_tail: LockTailSettings = field(default_factory=LockTailSettings)
    probe_correction_sensitivity_N_m: tuple[float, ...] | None = PROBE_CORRECTION_SENSITIVITY_N_M
    """U63: ``S_ii`` of the probe corrections; ``None`` = the nominal load sensitivity."""
    support_pad_stiffness_N_m: tuple[float, ...] = SUPPORT_PAD_STIFFNESS_R6_N_M
    """GE1' deflection term ``F / k_s`` per leg (R5: 2.17e8 N/m on every leg)."""
    zero_calibration: ZeroCalibrationSettings = field(default_factory=ZeroCalibrationSettings)
    """E-3 (U71): CHECK airborne round-trip zero calibration (default on; R5 presets off)."""
    pressure_offset_allowance_N: tuple[float, ...] = (0.0,) * LEG_COUNT
    """E-6: lower-bound deduction per leg (guard, P5, Q2, REANCHOR stop, ABOVE); default 0.
    A leg whose calibration fails takes the larger of this and the failure allowance."""
    r8: R8Settings = field(default_factory=R8Settings)
    """10 Hz / output-delay behaviour (default R7; :meth:`with_10hz_d1`)."""
    soil: SoilResponseSettings = SoilResponseSettings()
    """Soil response S-1 .. S-5 (spec rev. 57 285); off by default. A plain class-level default,
    so configs unpickled from older code read "off"."""
    fault_reground: FaultRegroundSettings = FaultRegroundSettings()
    """FAULT_REGROUND after a head-sensor fault (P-S8-24, spec rev. 64 323); off by default, a
    plain class-level default as ``soil``."""
    lift_stroke_guard: LiftStrokeGuardSettings = LiftStrokeGuardSettings()
    """Stroke-budget guard of LEVEL (P-S8-28, spec rev. 70 369.2); off by default, a plain
    class-level default as ``soil``."""
    twist_completion_relax: TwistCompletionRelaxSettings = TwistCompletionRelaxSettings()
    """Relaxed twist condition of DONE on a creeping pad (P-S8-29); off by default, a plain
    class-level default as ``soil``."""
    pre_loc_lift_pause: PreLocLiftPauseSettings = PreLocLiftPauseSettings()
    """Pre-LOC lift slowdown and fast re-approach (P-S8-30); off by default, a plain
    class-level default as ``soil``."""
    liftoff_approach_slow: LiftoffApproachSlowSettings = LiftoffApproachSlowSettings()
    """LAS-b lift-off approach slowdown (variant b0); off by default, a plain class-level
    default as ``soil``."""
    slope_clearance_margin: SlopeClearanceMarginSettings = SlopeClearanceMarginSettings()
    """Clearance target margin at the LOC on a tilted settle (P-S8-31); off by default, a plain
    class-level default as ``soil``."""
    liftoff_window_reapproach: LiftoffWindowReapproachSettings = LiftoffWindowReapproachSettings()
    """S-1 window against a lifted re-approach (P-S8-32, LWa); off by default, a plain
    class-level default as ``soil``."""
    diff_sink: DiffSinkSettings = DiffSinkSettings()
    """Differential pad sinking after the LOC (P-S8-35, DSb75); off by default, a plain
    class-level default as ``soil``."""
    loc_revoke: LocRevokeSettings = LocRevokeSettings()
    """LOC revocation after the LOC (P-S8-33, L1gs); off by default, a plain class-level default
    as ``soil``."""
    clip_returned_command: bool = False
    """Clip only the command :meth:`C2Controller.update` returns to ``+-v_max`` (user decision
    2026-11-04, the DSb75 addition comes after the vector scale, up to 1.75 ``v_max``). Every
    internal state keeps the unclipped value. Off by default, a plain class-level default as
    ``soil``."""
    touch_twist_hold: TouchTwistHoldSettings = TouchTwistHoldSettings()
    """C4G1 at the LEVEL entry; off by default, a plain class-level default as ``soil``."""
    touch_creep_latch: TouchCreepLatchSettings = TouchCreepLatchSettings()
    """K-2 TOUCH latch with a slow creep; off by default and in the preset, a plain class-level
    default as ``soil``."""
    lock_start_b: LockStartBSettings = LockStartBSettings()
    """Edition 6 A(i) / A(ii) / B (``lock_start_b.py``); off by default and in
    :meth:`with_10hz_d1`, on through :meth:`with_lock_start_b`. A plain class-level default as
    ``soil``."""
    probe_d6: ProbeD6Settings = ProbeD6Settings()
    """Edition 7 D6 opening witness and probe retract position target
    (``jp3_remedy_spec_v7.md`` 3.2); off by default and in :meth:`with_10hz_d1`, on through
    :meth:`with_probe_d6`. A plain class-level default as ``soil``."""

    def __post_init__(self) -> None:
        if not self.period_s > 0.0:
            raise ValueError(f"period_s must be > 0, got {self.period_s!r}")
        if self.output_ramp_time_s is not None and not self.output_ramp_time_s > 0.0:
            raise ValueError(
                f"output_ramp_time_s must be > 0 or None, got {self.output_ramp_time_s!r}"
            )
        if self.r8.increment_limit is not None and self.output_ramp_time_s is not None:
            raise ValueError(
                "r8.increment_limit replaces the soft ramp: set output_ramp_time_s to None"
            )
        object.__setattr__(self, "contact", ContactJudge(self.contact))
        object.__setattr__(self, "rod_stroke_fallback", RodStrokeFallback(self.rod_stroke_fallback))
        object.__setattr__(self, "load_estimate", LoadEstimate(self.load_estimate))
        allowance = tuple(float(value) for value in self.pressure_offset_allowance_N)
        if len(allowance) != LEG_COUNT or min(allowance) < 0.0:
            raise ValueError(
                f"pressure_offset_allowance_N: expected {LEG_COUNT} values >= 0, "
                f"got {self.pressure_offset_allowance_N!r}"
            )
        object.__setattr__(self, "pressure_offset_allowance_N", allowance)

    def with_r6_behaviour(self) -> C2Config:
        """Copy with every R7 change turned off (R6 replays).

        REANCHOR applies on both pitch directions again (``ReanchorDirection.BOTH``, spec 82.5)
        and the D8 / relative diamonds are symmetric (``relative_pitch_span_nose_up_rad``
        ``None``, spec 86.3). Only those two fields are touched.
        """
        reanchor = replace(self.reanchor, direction=ReanchorDirection.BOTH)
        target = replace(self.target, relative_pitch_span_nose_up_rad=None)
        return replace(self, reanchor=reanchor, target=target)

    def with_r8_diagnostics(self) -> C2Config:
        """Copy with the 10 Hz (R8) pressure-diagnosis constants (spec rev. 29 126 #3).

        Only ``two_pressure`` is touched (:meth:`TwoPressureSettings.with_r8_period`: load
        baseline settle 0.5 s / mean 1.5 s, D4 2 samples = 0.2 s, D5 hold 0.5 s, E-5 hold
        30 s). The whole R8-D1 setting (period, gains, filters, limits) is
        :meth:`with_10hz_d1`, which includes this.
        """
        return replace(self, two_pressure=self.two_pressure.with_r8_period())

    def with_lock_valve(self, lock_valve: str, counterbalance: Any | None = None) -> C2Config:
        """Copy whose R6-P diagnosis knows the lock valve of the run (P-S8-11, U-S8-23).

        Only ``two_pressure`` is touched (:meth:`TwoPressureSettings.with_lock_valve`): with
        ``counterbalance`` the D2 extend upper bound and the fallback estimate ``p_r_hat``
        follow the CB rod-side law (spec rev. 46 216.10); ``pilot_check`` is the default.

        Args:
            lock_valve: YAML ``actuator.lock_valve``.
            counterbalance: YAML ``actuator.counterbalance`` (``params.l2b.counterbalance`` of
                the plant parameters), needed for ``counterbalance``.
        """
        two_pressure = self.two_pressure.with_lock_valve(lock_valve, counterbalance)
        return replace(self, two_pressure=two_pressure)

    def with_lock_closure(self, overlap_speed_m_s: float, closing_delay_s: float,
                          valve_tau_s: float) -> C2Config:
        """Copy whose R6-P lock window follows the plant lock closure (v5 spec 2.6, LC).

        Only ``two_pressure`` is touched (:meth:`TwoPressureSettings.with_lock_closure`). Scalars
        on purpose: the controller does not import the plant hydraulics; the v5 runners build them
        from one ``LockClosureSetting`` (``hydraulics.v5_options.apply_lock_window``).
        """
        two_pressure = self.two_pressure.with_lock_closure(overlap_speed_m_s, closing_delay_s,
                                                           valve_tau_s)
        return replace(self, two_pressure=two_pressure)

    def with_lock_start_b(
        self, components: Sequence[str], parameters: dict[str, Any] | None = None
    ) -> C2Config:
        """Copy with the edition 6 components on (``jp3_remedy_spec_v6.md`` 3).

        Args:
            components: Names of :class:`LsbComponent` (``A_i``, ``A_ii``, ``B``).
            parameters: Other :class:`LockStartBSettings` fields (the placeholders of spec 3);
                None = the defaults.

        Raises:
            ValueError: No component, an unknown name, or a value the settings refuse.
        """
        if not components:
            raise ValueError("with_lock_start_b needs at least one component")
        settings = LockStartBSettings(components=tuple(components), **(parameters or {}))
        return replace(self, lock_start_b=settings)

    def with_probe_d6(self, values: dict[str, Any]) -> C2Config:
        """Copy with the edition 7 D6 witness / probe retract target (``ProbeD6Settings``).

        Raises:
            ValueError: Values that switch nothing on, or a value the settings refuse.
        """
        settings = ProbeD6Settings(**values)
        if not settings.is_enabled:
            raise ValueError("with_probe_d6 needs the witness or the retract position target")
        return replace(self, probe_d6=settings)

    def with_ed8(self, values: dict[str, Any]) -> C2Config:
        """Copy with the edition 8 controller changes of ``values`` (keys of
        :data:`ED8_SETTING_KEYS`; ``jp3_remedy_spec_v8_rules.md`` 3.3, 3.4, 3.7, 3.8).

        ``psw_min_travel_m`` -> ``probe.scale_mid_min_piston_travel_m`` (PSW),
        ``stiffness_warning_range`` -> ``r8.stiffness_warning_range``, ``short_run_s`` /
        ``short_run_exit_samples`` -> ``r8.lifted_reapproach`` (H3'), ``locked_drift_waiver`` /
        ``waiver_max_rise_N`` / ``waiver_margin_N`` -> ``twist_completion_relax`` (L-2). A key
        not given keeps the value of this config.

        Raises:
            ValueError: An unknown key, no key, or a value the settings refuse.
        """
        unknown = sorted(set(values) - set(ED8_SETTING_KEYS))
        if unknown or not values:
            raise ValueError(f"with_ed8: unknown keys {unknown} (known {ED8_SETTING_KEYS})")
        probe, r8, relax = self.probe, self.r8, self.twist_completion_relax
        if "psw_min_travel_m" in values:
            probe = replace(probe, scale_mid_min_piston_travel_m=values["psw_min_travel_m"])
        if "stiffness_warning_range" in values:
            low, high = values["stiffness_warning_range"]
            r8 = replace(r8, stiffness_warning_range=(float(low), float(high)))
        reapproach_changes = {key: values[key] for key in ED8_REAPPROACH_KEYS if key in values}
        if reapproach_changes:
            r8 = replace(r8, lifted_reapproach=replace(r8.lifted_reapproach,
                                                       **reapproach_changes))
        relax_changes = {key: values[key] for key in ED8_RELAX_KEYS if key in values}
        if relax_changes:
            relax = replace(relax, **relax_changes)
        return replace(self, probe=probe, r8=r8, twist_completion_relax=relax)

    @property
    def has_ed8_changes(self) -> bool:
        """An edition 8 controller change is on (PSW, a warning range other than the R8 one,
        H3', L-2 or the R2 witness record): the ``_ED8`` tag and the edition 8 records."""
        return (self.probe.scale_mid_min_piston_travel_m is not None
                or self.r8.stiffness_warning_range != R8_D1_STIFFNESS_WARNING_RANGE
                or self.r8.lifted_reapproach.short_run_s is not None
                or self.twist_completion_relax.locked_drift_waiver
                or self.probe_d6.is_witness_record_only)

    def with_fallback_ratio_source(
        self, source: str, plant_ratio: tuple[float, ...] | None = None
    ) -> C2Config:
        """Copy whose R-5 fallback slope takes its ratios from ``source`` (P-S8-22, U-S8-61).

        Simulation runs choose per engine (spec 304 ①): L1 ``plant_meta`` (with the L1-R
        plant meta ratio when the runner has it), L2b ``column_nominal`` (the preset value).
        Only ``r8.fast_relevel`` is touched.

        Args:
            source: ``plant_meta``, ``column_nominal`` or ``online``.
            plant_ratio: Fixed L1-R ratio per leg for ``plant_meta``; ``None`` = the
                two-pressure ``fallback_locked_ratio``.

        Raises:
            ValueError: R-5 is off, or an unknown source.
        """
        fast_relevel = self.r8.fast_relevel
        if fast_relevel is None:
            raise ValueError("with_fallback_ratio_source needs R-5 (r8.fast_relevel) on")
        fast_relevel = replace(
            fast_relevel, fallback_ratio_source=source, fallback_plant_ratio=plant_ratio
        )
        return replace(self, r8=replace(self.r8, fast_relevel=fast_relevel))

    def with_10hz_d1(
        self,
        *,
        soil_stop: bool = True,
        flat_soil_margin_m: float = R8_FLAT_SOIL_MARGIN_M,
        clip_returned_command: bool = True,
        touch_twist_hold: bool = True,
        reapproach_retrigger_two_samples: bool = False,
        extend_start_tracked: bool = False,
        liftoff_approach_slow: bool = True,
        flat_soil_margin_order_gate: bool = True,
        touch_creep_latch: bool = False,
        lock_start_b_components: Sequence[str] = (),
        imu_residual_median_check: bool = False,
    ) -> C2Config:
        """Copy with the R8-D1 design C2 (spec rev. 30 136 / 139, user decisions 2026-10-24).

        10 Hz pressures, strokes and valve output, output one period late (``d = 1``), the IMU
        filter at 100 Hz on the IMU samples, A8 attitude gains (Kp 0.2, Ki 0.01, two stages of
        0.8 s), twist gain 0.5 on ``n^T P`` low-passed 0.2 s (the guard keeps the raw reading),
        guard gain 0.15, both divided by the probe-measured stiffness (1.2 ``k_nom`` before
        the first probe, then the median measured / head-only nominal ``S_ii`` bounded to
        [1.0, 1.5], rev. 31 149), and spec 101 (3)-(9):
        increment limit 0.25 ``v_max`` per period instead of the soft ramp (a FAULT stop
        skips it, rev. 31 P-R8-5), R-1 predicted
        REANCHOR stop (horizon ``1 + d``), R-2 touch window 40 mm at 0.5 ``v_max``, sample
        confirmation (ABOVE 3, BELOW 2, P5 2), R-3 zero-calibration hold 1.0 s with the
        chi-square scatter limits, the stroke-end slowdown and the quasi-static 345 bar note;
        the 10 Hz diagnosis constants of :meth:`with_r8_diagnostics`. Spec rev. 32 163.1:
        the CHECK attitude is the mean raw 10 ms tilt after the quiet time (P-R8-9), R-5 is on
        with a 4-period horizon (P-R8-10, U-R8-13) and a low load on a leg not being probed
        stops the probe (P-R8-11, U-R8-14). Spec rev. 34 174.4 (U-R8-21, replacing P-R8-12 of
        rev. 33): a leg that lifts again is re-approached in the twist mode, fastest leg 0.25
        ``v_max``, one leg at a time, started on one low sample and ended on three samples at
        ``F_min + 5 kN`` (P-R8-13, :class:`LiftedReapproachSettings`). Spec rev. 43 213.8:
        the re-approach starts below 1.4 ``F_min`` (P-S8-5, U-S8-9), and the TOUCH free-air
        reference takes only samples after 0.5 mm of travel, judges with 3 of them and
        latches the slow approach on 2 samples in a row (P-S8-6, U-S8-11). Spec rev. 57 285
        (U-S9-C1 / U-S9-C4, 2026-10-26, after the P-S9-9 regression): the soil response
        S-1 .. S-5 is on (:class:`SoilResponseSettings`, the other soil keys of this config
        stay) and a re-approach ends after 10 s (P-S9-10). Spec rev. 64 (U-S8-68 .. U-S8-70,
        2026-10-27): D1'' takes the YAML mass before the first READY mass and watches for a
        crawler re-contact (P-S8-23), and a head-sensor fault re-grounds the lifted legs
        before FAULT (P-S8-24) with the spec rev. 65 332.5 corrections (P-S8-25): no
        raw-attitude abort, contact on all four legs with a 1.0 s hold, cue (d), the scaled
        plane gap and the D1 step rule suspended after a head fault. Spec rev. 67 344.3
        (U-S8-73 (a), 2026-10-27): the TOUCH free-air reference is capped at
        ``m_rod g + F_s,cap`` (P-S8-26, a leg grounded before TOUCH). Spec rev. 68 356.3
        (U-S8-76 (a), 2026-10-27): a ``touch_seen`` latch candidate waits over up to two
        samples below the touchdown level (P-S8-27). Spec rev. 70 369 (P-S8-28, U-S8-78 /
        U-S8-79, 2026-10-27): the LOC anchor (20 mm dead zone, 5 mm offset), the stroke-budget
        guard (2 mm, 2 periods, 3 s hold, 5 mm) with the named stroke-end FAULT, and the
        stroke-end FAULT re-ground (30 mm travel). User decision 2026-10-27: the READY tail
        is skipped when it would leave less than 0.5 mm below the end-margin stroke
        (``LockTailSettings.end_overshoot_margin_m``). User decision 2026-10-28 (P-S8-29,
        variant V2b): after 10 s of attitude and clearance on target and a twist load that has
        not risen over 5 s, DONE accepts ``|D|`` up to 15 kN
        (:class:`TwistCompletionRelaxSettings`). User decision 2026-10-28 (P-S8-30, variant
        P30fz): before the LOC a falling leg below 3.0 ``F_min`` slows the lift to a mean of
        0.16 ``v_max`` until it reads 3.5 ``F_min`` or for 3 s at most (not started after the
        soil-mode start), and re-approaches run 4 times faster
        (:class:`PreLocLiftPauseSettings`). User decision 2026-10-29 (spec 416.3, variant D):
        at the CHECK retract time-out a leg within 0.5 mm of its start stroke counts as
        returned. User decision 2026-10-29 (P-S8-31, decision 11 E3c10, spec 414.3): after the
        LOC on a settle tilted more than 1 deg with ``c_min(t_P)`` above 10 mm the clearance
        target of the run is 30 mm higher (:class:`SlopeClearanceMarginSettings`). User
        decision 2026-10-29 (P-S8-32, LWa, spec 419): the S-1 window is cleared while a
        re-approach is active (:class:`LiftoffWindowReapproachSettings`). User decision
        2026-10-29 (P-S8-33 L1gs, spec 424.10.2): LOC revocation gated by a soil sign and the
        stroke budget (:class:`LocRevokeSettings`); P-S8-34 removed. User decision 2026-10-30
        (P-S8-35 DSb75, spec 424.11 / 424.11.2): after the LOC on a level settle with a soil
        sign, a differential pad sinking adds speed to the sinking side
        (:class:`DiffSinkSettings`). The start-IMU form only:
        the late IMU read (C1) is not implemented (U-R8-6 = C2).

        Args:
            soil_stop: P-S8-36 SGS (spec 427.12 / 427.12.5): after a LOC the first
                stroke-budget guard period stops the run (scope ``"any_loc"``, user decision
                2026-10-30). On by default since the spec 429.11 switch; ``False`` gives the
                preset before it. The preset scope is ``"any_loc"`` either way.
            flat_soil_margin_m: P-S8-37 R4 (R4c30, spec 429.9): clearance margin of a LOC on a
                level settle after the soil mode
                (``SlopeClearanceMarginSettings.flat_soil_margin_m``). 0.03 m by default since
                the spec 429.11 switch; ``0`` turns it off.
            clip_returned_command: The returned command is clipped to ``+-v_max``
                (:attr:`clip_returned_command`). On by default since the user decision of
                2026-11-04; ``False`` gives the preset of the v4 results.
            touch_twist_hold: C4G2 (:class:`TouchTwistHoldSettings`, ``enable`` and
                ``vector_ramp``). On by default since the user decision of 2026-11-05 (spec 433);
                ``False`` gives the preset before that switch
                (``05_tests/unit/pre_c4g2_preset_runner.py`` runs a script that way).
            reapproach_retrigger_two_samples: K1, a re-trigger start needs two low samples in a
                row (``LiftedReapproachSettings.retrigger_samples``). Off: rejected by the user
                decision of 2026-11-05 (the code stays for the stored K1 runs).
            extend_start_tracked: ③ start bound after an extension
                (``TwoPressureSettings.extend_start_rule = "tracked_bound"``,
                ``p3_extend_start_spec.md`` 4). Off: the design is not adopted (diagnosis
                option); off keeps the preset bit for bit.
            liftoff_approach_slow: LAS-b, variant b0 (:class:`LiftoffApproachSlowSettings`,
                ``las_targeted_rules.md`` 1.2 and rev1 2). On by default since its adoption of
                2026-11-08; ``False`` gives the preset before that switch
                (``05_tests/unit/pre_las_preset_runner.py`` runs a script that way).
            flat_soil_margin_order_gate: LAS-b K1, the R4c30 order gate
                (``SlopeClearanceMarginSettings.flat_soil_margin_order_gate``,
                ``las_k1_rules_adopt.md`` 9.1). On by default since its adoption (K1 re-measure
                judgement ``las_k1_rem_judgement.md``); ``False`` gives the preset before that
                switch (``05_tests/unit/pre_k1_preset_runner.py`` runs a script that way). Not
                the touch-phase K1 of ``reapproach_retrigger_two_samples``.
            touch_creep_latch: K-2 TOUCH creep latch (:class:`TouchCreepLatchSettings`,
                ``k2_touch_creep_rules.md`` K2-8). Off by default (not adopted); ``True`` gives
                the K-2 arm of its verification.
            lock_start_b_components: Edition 6 components (``jp3_remedy_spec_v6.md`` 3,
                :meth:`with_lock_start_b` with the default thresholds). Empty by default (not
                sealed); empty keeps the preset bit for bit. The v5 harness turns them on
                through ``HydraulicOptions.lsb_components`` instead.
            imu_residual_median_check: D1'' median check C-m
                (``TwoPressureSettings.imu_residual_median_check``, 436.9 edition 9 design
                ``ed9_design/control_cm_switch/report.md`` 1.3). Off by default (not adopted);
                the v5 harness turns it on for the edition 9 batches only
                (``run_v5.D1_MEDIAN_BATCHES``). Set here once, every later stage ``replace``s.
        """
        retrigger_samples = R8_RETRIGGER_CONFIRM_SAMPLES if reapproach_retrigger_two_samples else 1
        config = self.with_r8_diagnostics()
        two_pressure = replace(
            config.two_pressure,
            imu_mass_before_ready=str(ImuMassSource.YAML),
            crawler_recontact_watch=True,
            suspend_steps_after_head_fault=True,
            imu_residual_median_check=bool(imu_residual_median_check),
        )
        if extend_start_tracked:
            two_pressure = replace(two_pressure,
                                   extend_start_rule=ExtendStartRule.TRACKED_BOUND)
        reground_settings = replace(
            config.fault_reground,
            enable=True,
            attitude_abort=False,
            contact_rule=ContactRule.ALL_LEGS_HOLD,
            hold_confirm_samples=fault_reground.HOLD_CONFIRM_SAMPLES,
            own_pre_fault_cue=True,
            plane_gap_scaled=True,
            stroke_end_entry=True,
            stroke_end_travel_m=R8_STROKE_END_REGROUND_TRAVEL_M,
        )
        soil = replace(
            config.soil,
            enable=True,
            loc_anchor_enable=True,
            loc_anchor_deadzone_m=R8_LOC_ANCHOR_DEADZONE_M,
            loc_anchor_offset_m=R8_LOC_ANCHOR_OFFSET_M,
        )
        lift_stroke_guard = replace(
            config.lift_stroke_guard,
            enable=True,
            extra_margin_m=R8_LIFT_GUARD_EXTRA_MARGIN_M,
            lookahead_periods=R8_LIFT_GUARD_LOOKAHEAD_PERIODS,
            hold_limit_s=R8_LIFT_GUARD_HOLD_LIMIT_S,
            shift_clearance_margin_m=R8_LIFT_GUARD_SHIFT_CLEARANCE_MARGIN_M,
            name_stroke_end_fault=True,
            soil_stop=soil_stop,
            soil_stop_scope=SOIL_STOP_SCOPE_ANY_LOC,  # user decision 2026-10-30, 427.12.5
        )
        lock_tail = replace(
            config.lock_tail, end_overshoot_margin_m=R8_TAIL_END_OVERSHOOT_MARGIN_M
        )
        twist_completion_relax = replace(
            config.twist_completion_relax,
            enable=True,
            settle_s=R8_TWIST_RELAX_SETTLE_S,
            window_s=R8_TWIST_RELAX_WINDOW_S,
            drop_N=R8_TWIST_RELAX_DROP_N,
            rise_tol_N=R8_TWIST_RELAX_RISE_TOL_N,
            max_twist_N=R8_TWIST_RELAX_MAX_TWIST_N,
            require_loads_ge_F_min=True,
        )
        pre_loc_lift_pause = replace(
            config.pre_loc_lift_pause,
            enable=True,
            on_fraction_of_F_min=R8_PRE_LOC_PAUSE_ON_FRACTION_OF_F_MIN,
            off_fraction_of_F_min=R8_PRE_LOC_PAUSE_OFF_FRACTION_OF_F_MIN,
            falling_N=R8_PRE_LOC_PAUSE_FALLING_N,
            max_pause_s=R8_PRE_LOC_PAUSE_MAX_PAUSE_S,
            slow_lift_mean_fraction=R8_PRE_LOC_PAUSE_SLOW_LIFT_MEAN_FRACTION,
            reapproach_speed_factor=R8_PRE_LOC_PAUSE_REAPPROACH_SPEED_FACTOR,
            only_before_soil_mode=True,
        )
        slope_clearance_margin = replace(
            config.slope_clearance_margin,
            enable=True,
            min_clearance_at_P_m=R8_SLOPE_MARGIN_MIN_CLEARANCE_AT_P_M,
            flat_soil_margin_m=flat_soil_margin_m,
            flat_soil_margin_order_gate=flat_soil_margin_order_gate,
        )
        preset = replace(
            config,
            clip_returned_command=clip_returned_command,
            touch_twist_hold=replace(
                config.touch_twist_hold, enable=touch_twist_hold, vector_ramp=touch_twist_hold
            ),
            touch_creep_latch=replace(config.touch_creep_latch, enable=touch_creep_latch),
            slope_clearance_margin=slope_clearance_margin,
            liftoff_window_reapproach=LiftoffWindowReapproachSettings(
                mode=LiftoffWindowReapproach.RESTART
            ),
            loc_revoke=replace(
                config.loc_revoke,
                enable=True,
                soil_gate=True,
                stroke_guard=True,
                keep_slope_margin_on_revoke=True,
            ),
            diff_sink=replace(config.diff_sink, enable=True),
            two_pressure=two_pressure,
            fault_reground=reground_settings,
            soil=soil,
            lift_stroke_guard=lift_stroke_guard,
            lock_tail=lock_tail,
            twist_completion_relax=twist_completion_relax,
            pre_loc_lift_pause=pre_loc_lift_pause,
            liftoff_approach_slow=replace(
                config.liftoff_approach_slow, enable=liftoff_approach_slow
            ),
            period_s=R8_PERIOD_S,
            output_ramp_time_s=None,
            gains=replace(config.gains, **R8_D1_C2_GAINS),
            filters=replace(
                config.filters,
                attitude_time_constant_s=R8_D1_ATTITUDE_TIME_CONSTANT_S,
                twist_load_time_constant_s=R8_D1_TWIST_LOAD_TIME_CONSTANT_S,
            ),
            reanchor=replace(config.reanchor, stop_predictor=StopPredictor.READING_RATE),
            zero_calibration=replace(
                config.zero_calibration,
                hold_s=R8_ZERO_HOLD_S,
                max_hold_std_per_leg_N=R8_ZERO_HOLD_STD_N,
                hold_std_ddof=1,
                return_timeout_tolerance_m=R8_ZERO_RETURN_TIMEOUT_TOLERANCE_M,
            ),
            r8=replace(
                R8_D1_SETTINGS,
                lifted_reapproach=replace(
                    R8_D1_SETTINGS.lifted_reapproach, retrigger_samples=retrigger_samples
                ),
            ),
        )
        if not lock_start_b_components:
            return preset
        return preset.with_lock_start_b(lock_start_b_components)

    def with_soil_response(self) -> C2Config:
        """Copy of :meth:`with_10hz_d1` with the soil response S-1 .. S-5 on (P-S9-8, spec
        rev. 57 285); the other :class:`SoilResponseSettings` keys of this config stay. Since
        U-S9-C1 the R8 preset has it on as well, so this is :meth:`with_10hz_d1`; it stays as
        the explicit S9 name."""
        return replace(self.with_10hz_d1(), soil=replace(self.soil, enable=True))

    def with_interim_b(self) -> C2Config:
        """Copy with the provisional nose-up limit B: 3.1 deg on the relative nose-up side.

        Provisional B (user decision 2026-10-22, "C first, provisional B"; spec 86.3): the
        relative nose-up half-span of the D8 start check (A1) and the relative diamond (A4) is
        3.1 deg, the nose-down side and the absolute diamond keep 3.2 deg. The return to
        3.2 deg follows ``dynamics_model.md`` 5.13.5 supplements 4 and 5. While B holds, the
        operating mode uses this preset, not the default (``None`` = 3.2 deg). Only
        ``target.relative_pitch_span_nose_up_rad`` is touched; in the verification mode it
        raises ``ValueError`` (spec 90.2).
        """
        target = replace(
            self.target, relative_pitch_span_nose_up_rad=INTERIM_B_NOSE_UP_PITCH_SPAN_RAD
        )
        return replace(self, target=target)

    def with_r5_behaviour(self) -> C2Config:
        """Copy with every R6 change turned off (R5 legacy replays).

        Head-only load reading (the rod-side pressure is ignored, so no diagnosis, fallback or
        rod-side watch), GE2 shadow, no lock tails, the R5 probe sequence and corrections, the
        R5 GE1' stiffness and the R5 margins (re-level 7 kN, REANCHOR floor 10 kN), no zero
        calibration and the 350 bar warning without pre-warning, on top of
        :meth:`with_r6_behaviour`. Only R6 / R7 fields are touched.
        The spec 65.3 stroke constants act through ``min(s_max, 0.6948 m)`` and leave a
        0.68 m plant unchanged.
        """
        r6 = self.with_r6_behaviour()
        thresholds = r6.thresholds
        if thresholds.relevel_load_margin_N == C2Thresholds.relevel_load_margin_N:
            # only the R6 default goes back; an explicit (e.g. R2 / R3 replay) value stays
            thresholds = replace(
                thresholds,
                relevel_load_margin_N=R5_RELEVEL_LOAD_MARGIN_N,
                allow_legacy_relevel_margin=True,
            )
        thresholds = replace(
            thresholds, locked_pressure_warning_margin_Pa=0.0, locked_pressure_prewarning_Pa=None
        )
        reanchor = r6.reanchor
        if reanchor.floor_margin_N == ReanchorSettings.floor_margin_N:
            reanchor = replace(reanchor, floor_margin_N=R5_REANCHOR_FLOOR_MARGIN_N)
        return replace(
            r6,
            thresholds=thresholds,
            reanchor=reanchor,
            probe=replace(
                self.probe,
                sequence=ProbeSequence.EXTEND_RETRACT,
                sensitivity=ProbeSensitivity.NOMINAL,
            ),
            load_estimate=LoadEstimate.HEAD_ONLY,
            two_pressure=replace(self.two_pressure, diagnostics=False),
            geometry_judge=replace(self.geometry_judge, mode=GeometryJudge.SHADOW),
            lock_tail=replace(self.lock_tail, enable=False),
            probe_correction_sensitivity_N_m=None,
            support_pad_stiffness_N_m=(SHADOW_PAD_STIFFNESS_N_M,) * LEG_COUNT,
            zero_calibration=replace(self.zero_calibration, mode=ZeroCalibrationMode.OFF),
        )

    def with_r41_behaviour(self) -> C2Config:
        """Copy with every R5 change of the commands and phases turned off (legacy replays).

        H5a order and band rule, the B1' CHECK extension and checks, and the R4.1 rod-stroke
        fallback, on top of :meth:`with_r5_behaviour`. The GE1' shadow (events only) stays R5.
        Only R5 / R6 fields are touched, so the other settings of this config are kept.
        """
        legacy = self.with_r5_behaviour()
        target = replace(
            legacy.target,
            check_max_s=self.target.check_time_s,  # T_b = check_time_s, no extension
            gyro_bias_max_rate_rms_rad_s=None,
            gyro_bias_plausible_rad_s=None,
        )
        return replace(
            legacy,
            reanchor=replace(legacy.reanchor, after_probe=False),
            probe=replace(legacy.probe, seal_band_rule=SealBandRule.WIDEN_ONLY),
            target=target,
            rod_stroke_fallback=RodStrokeFallback.STROKE_OIL_COLUMN,
        )


# --- geometry ------------------------------------------------------------------------------


STROKE_MEASURABLE_MAX_KEY = "sensors.stroke.measurable_max_m"
LEG_LOCKED_FORCE_LIMIT_KEY = "legs.{leg}.cylinder.locked_force_limit_N"


def _bounded(value: float, lower: float | None, upper: float | None) -> float:
    """``value`` clipped to the bounds that are given (``None`` = no bound on that side)."""
    if lower is not None:
        value = max(value, lower)
    if upper is not None:
        value = min(value, upper)
    return value


def _is_stiffness_scale_leg(result: ProbeResult) -> bool:
    """P-R8-3: a probe leg whose ratio enters the measured stiffness scale (grounded by its
    stiffness cue, probed, finite K1)."""
    return (bool(result.is_grounded_by_stiffness) and not result.is_skipped
            and math.isfinite(result.incremental_stiffness_N_m))


def _finite_or_none(value: float) -> float | None:
    return float(value) if math.isfinite(value) else None


def _optional_float(params: Params, key: str, default: float) -> float:
    try:
        return float(params.get(key))
    except ParamsError:
        return default


def _optional_float_or_none(params: Params, key: str) -> float | None:
    try:
        return float(params.get(key))
    except ParamsError:
        return None


def _optional_per_leg(params: Params, key: str) -> NDArray[np.float64] | None:
    """A YAML mapping ``{FL: .., FR: .., RL: .., RR: ..}`` in LEG_ORDER, ``None`` if absent."""
    try:
        by_leg = params.get(key)
    except ParamsError:
        return None
    return np.array([float(by_leg[leg]) for leg in LEG_ORDER])


def _leg_locked_force_limits_N(params: Params, head_area_m2: NDArray[np.float64]) -> NDArray:
    """350 bar head force per leg: ``legs.<leg>.cylinder.locked_force_limit_N`` when the YAML
    has it, else ``actuator.locked_pressure_limit_Pa`` x head area (P-15)."""
    limit_Pa = float(params.get(LOCKED_PRESSURE_LIMIT_KEY))
    limits = []
    for leg, area in zip(LEG_ORDER, head_area_m2, strict=True):
        key = LEG_LOCKED_FORCE_LIMIT_KEY.format(leg=leg)
        limits.append(_optional_float(params, key, limit_Pa * float(area)))
    return np.array(limits)


def _support_matrix(pad_xy_m: NDArray[np.float64]) -> NDArray[np.float64]:
    """``A`` (4x3): pad vertical displacement = A [z, phi, theta] (design section 1)."""
    return np.column_stack([np.ones(len(pad_xy_m)), pad_xy_m[:, 1], -pad_xy_m[:, 0]])


def _twist_vector(support_matrix: NDArray[np.float64]) -> NDArray[np.float64]:
    """Unit ``n`` with ``A^T n = 0``, sign chosen so that ``n[FL] > 0``."""
    _, _, right_singular = np.linalg.svd(support_matrix.T)
    twist = right_singular[-1]
    return twist / np.linalg.norm(twist) * np.sign(twist[0])


def _load_sensitivity(
    pad_stiffness_N_m: NDArray[np.float64], support_matrix: NDArray[np.float64]
) -> NDArray[np.float64]:
    """dF / d(extension) (4x4) with every leg in contact: ``K - K A (A^T K A)^-1 A^T K``."""
    stiffness = np.diag(pad_stiffness_N_m)
    weighted = support_matrix.T @ stiffness
    return stiffness - weighted.T @ np.linalg.solve(weighted @ support_matrix, weighted)


@dataclass(frozen=True, eq=False)
class C2Geometry:
    """Machine quantities the controller needs, derived from the parameters.

    Attributes:
        pad_xy_m: Pad bottom centres in body xy (4, 2).
        pad_bottom_z_retracted_m: Pad bottom heights, legs retracted (4,).
        support_matrix: ``A`` (4, 3), columns heave, roll, pitch.
        twist_vector: ``n`` (4,), unit, ``A^T n = 0``.
        nominal_pad_stiffness_N_m: ``k_nom``, mean L1 pad stiffness (beta 1.0 GPa).
        load_sensitivity_diag_N_m: ``S_ii`` of the load sensitivity with ``k_nom`` (4,).
        F_min_N: Minimum cylinder force (YAML ``control.F_min_cylinder_N``).
        max_speed_m_s: ``v_max``.
        stroke_max_m: ``s_max``.
        crawler_corners_xy_m: Crawler box corners in body xy (4, 2).
        crawler_bottom_z_m: Crawler bottom height in the CAD pose.
        head_area_m2: Cylinder head area per leg (4,) (pressure -> force; one value is
            broadcast to the four legs, P-15).
        oil_bulk_modulus_Pa: Effective bulk modulus for ``k_oil(e)``.
        oil_dead_length_m: Dead oil column length for ``k_oil(e)``.
        locked_force_limit_N: Head-only force at the locked pressure limit per leg (350 bar x
            head area); READY reports raw head readings above it (P-3).
        annulus_area_m2: Rod-side area per leg (4,) for the net force (0 = no rod side known).
        attitude_sensitivity_rad_m: ``J`` (4, 2), body (roll, pitch) per metre of a single
            leg's extension with ``k_nom`` on every pad (derived).
    """

    pad_xy_m: NDArray[np.float64]
    pad_bottom_z_retracted_m: NDArray[np.float64]
    support_matrix: NDArray[np.float64]
    twist_vector: NDArray[np.float64]
    nominal_pad_stiffness_N_m: float
    load_sensitivity_diag_N_m: NDArray[np.float64]
    F_min_N: float
    max_speed_m_s: float
    stroke_max_m: float
    crawler_corners_xy_m: NDArray[np.float64]
    crawler_bottom_z_m: float
    head_area_m2: NDArray[np.float64]
    oil_bulk_modulus_Pa: float
    oil_dead_length_m: float
    locked_force_limit_N: NDArray[np.float64] = math.inf  # type: ignore[assignment]
    annulus_area_m2: NDArray[np.float64] = 0.0  # type: ignore[assignment]
    stroke_measurable_max_m: float = STROKE_SOFT_MAX_M
    """Stroke sensor end (YAML ``sensors.stroke.measurable_max_m``, spec 65.3)."""
    rod_weight_N: NDArray[np.float64] | None = None
    """``m_rod g`` per leg from YAML ``legs.<leg>.moving_part.mass_kg`` (spec 76.4 (2)):
    zero calibration and the two-pressure monitor; ``None`` = their constants (tests)."""
    rod_lock_pressure_after_retract_Pa: NDArray[np.float64] | None = None
    """YAML ``actuator.rod_side.p_r0_after_retract_Pa`` per leg: the lower end of the fallback
    start after a retraction (P-S8-13); ``None`` = the monitor's constants (tests, old
    pickles)."""
    counterbalance_lag_tau_s: float | None = None
    """YAML ``actuator.rod_side.release_tau_s``: the CB rod-side lag bound of the fallback
    estimate (P-S8-15); ``None`` = the monitor's constant."""
    superstructure_mass_kg: float | None = None
    """YAML superstructure mass of the run's auger level: the D1'' ``nominal`` ``M_eff``
    option (dynamics rev. 41 R41-1); ``None`` = the monitor's constant."""
    imu_lever_arm_m: NDArray[np.float64] | None = None
    """IMU mount C1 minus the superstructure centre of mass of the auger level (body axes):
    the D1'' lever term (P-S8-14 ⑤); ``None`` = the monitor's constant (top level)."""
    attitude_sensitivity_rad_m: NDArray[np.float64] = field(init=False, repr=False)
    _plane_fit: NDArray[np.float64] = field(init=False, repr=False)
    """Pseudo-inverse of ``[1, x, y]`` at the pads (least-squares pad plane)."""
    _support_pinv: NDArray[np.float64] = field(init=False, repr=False)

    @classmethod
    def from_params(cls, params: Params) -> C2Geometry:
        """Derive the controller geometry from the loaded YAML parameters."""
        pad_centres = np.array([leg.pad_bottom_center_retracted_m for leg in params.legs])
        pad_xy = pad_centres[:, :2]
        support_matrix = _support_matrix(pad_xy)
        k_nom = float(np.mean(params.contact.rigid_floor.L1.kn_per_pad_N_m))
        sensitivity = _load_sensitivity(np.full(LEG_COUNT, k_nom), support_matrix)
        (x_min, x_max), (y_min, y_max) = CRAWLER_XY_BOX_M
        corners = np.array([[x_min, y_min], [x_min, y_max], [x_max, y_min], [x_max, y_max]])
        head_area = leg_head_areas_from_params(params)
        return cls(
            pad_xy_m=pad_xy,
            pad_bottom_z_retracted_m=pad_centres[:, 2],
            support_matrix=support_matrix,
            twist_vector=_twist_vector(support_matrix),
            nominal_pad_stiffness_N_m=k_nom,
            load_sensitivity_diag_N_m=np.diag(sensitivity).copy(),
            F_min_N=params.control.F_min_cylinder_N,
            max_speed_m_s=params.actuator.max_speed_m_s,
            stroke_max_m=params.actuator.stroke_m,
            crawler_corners_xy_m=corners,
            crawler_bottom_z_m=params.ground.crawler_bottom_z_m,
            head_area_m2=head_area,
            oil_bulk_modulus_Pa=float(params.get(OIL_BULK_MODULUS_KEY)),
            oil_dead_length_m=float(params.get(OIL_DEAD_LENGTH_KEY)),
            locked_force_limit_N=_leg_locked_force_limits_N(params, head_area),
            annulus_area_m2=leg_annulus_areas_from_params(params),
            stroke_measurable_max_m=_optional_float(
                params, STROKE_MEASURABLE_MAX_KEY, STROKE_SOFT_MAX_M
            ),
            rod_weight_N=np.array(
                [leg.moving_part.mass_kg * params.meta.gravity_m_s2 for leg in params.legs]
            ),
            rod_lock_pressure_after_retract_Pa=_optional_per_leg(
                params, RETRACT_LOCK_ROD_PRESSURE_KEY
            ),
            counterbalance_lag_tau_s=_optional_float_or_none(params, CB_LAG_TAU_KEY),
            superstructure_mass_kg=params.superstructure.mass_properties.mass_kg,
            imu_lever_arm_m=(np.array(IMU_MOUNT_C1_BODY_M)
                             - np.array(params.superstructure.mass_properties.com_m)),
        )

    def __post_init__(self) -> None:
        for name in ("head_area_m2", "locked_force_limit_N", "annulus_area_m2"):
            per_leg = np.broadcast_to(np.asarray(getattr(self, name), dtype=float), LEG_COUNT)
            object.__setattr__(self, name, per_leg.copy())
        nominal_stiffness = np.full(LEG_COUNT, self.nominal_pad_stiffness_N_m)
        sensitivity = attitude_sensitivity_rad_m(self.support_matrix, nominal_stiffness)
        object.__setattr__(self, "attitude_sensitivity_rad_m", sensitivity)
        plane_basis = np.column_stack([np.ones(LEG_COUNT), self.pad_xy_m])
        object.__setattr__(self, "_plane_fit", np.linalg.pinv(plane_basis))
        object.__setattr__(self, "_support_pinv", np.linalg.pinv(self.support_matrix))

    @property
    def stroke_soft_max_m(self) -> float:
        """Software stroke end ``min(s_max, measurable end)`` (spec 65.3, 0.6948 m)."""
        return min(self.stroke_max_m, self.stroke_measurable_max_m)

    def clearance_estimate_m(self, rod_stroke_m: ArrayLike) -> float:
        """Smallest crawler-corner clearance of the pad plane fitted to the strokes.

        Least-squares plane ``z = c0 + c1 x + c2 y`` through the pad bottoms ``z_retracted - x``
        (rigid body, floor at the crawler bottom), evaluated at the four crawler corners.
        """
        return float(np.min(self.clearance_corners_m(rod_stroke_m)))

    def clearance_corners_m(self, rod_stroke_m: ArrayLike) -> NDArray[np.float64]:
        """Clearance ``c_k`` of each crawler box corner (4,) from the fitted pad plane."""
        pad_z = self.pad_bottom_z_retracted_m - np.asarray(rod_stroke_m, dtype=float)
        plane = self._plane_fit @ pad_z
        corner_z = plane[0] + self.crawler_corners_xy_m @ plane[1:]
        return self.crawler_bottom_z_m - corner_z

    def predicted_strokes_m(
        self,
        motor_stroke_m: ArrayLike,
        rod_stroke_m: ArrayLike,
        attitude_change_rad: tuple[float, float],
        clearance_target_m: float,
        corner_bias_m: ArrayLike | None = None,
    ) -> NDArray[np.float64]:
        """Strokes after tilting by ``(d_phi, d_theta)`` at the clearance target (spec 2.3 A5).

        ``dz = c* - min_k(c_k + y_k d_phi - x_k d_theta)``, ``s_i + dz + y_i d_phi - x_i d_theta``
        (rigid body, small angles, linear in the extensions). ``corner_bias_m``: the S-3
        soil bias ``b_k`` subtracted from ``c_k`` (spec rev. 57 282.4); ``None`` = none.
        """
        roll_change, pitch_change = attitude_change_rad
        corners_xy = self.crawler_corners_xy_m
        corner_rise = corners_xy[:, 1] * roll_change - corners_xy[:, 0] * pitch_change
        corner_clearance = self.clearance_corners_m(rod_stroke_m)
        if corner_bias_m is not None:
            corner_clearance = corner_clearance - np.asarray(corner_bias_m, dtype=float)
        heave = clearance_target_m - float(np.min(corner_clearance + corner_rise))
        pad_rise = self.pad_xy_m[:, 1] * roll_change - self.pad_xy_m[:, 0] * pitch_change
        return np.asarray(motor_stroke_m, dtype=float) + heave + pad_rise

    def oil_stiffness_N_m(self, stroke_m: ArrayLike) -> NDArray[np.float64]:
        """Locked oil column stiffness ``k_oil(e) = beta A / (dead + e)`` per leg."""
        extension = np.asarray(stroke_m, dtype=float)
        return self.oil_bulk_modulus_Pa * self.head_area_m2 / (self.oil_dead_length_m + extension)

    def operating_extension_m(self, clearance_m: float) -> NDArray[np.float64]:
        """``e_op``: extensions with every pad on a level floor and the crawler ``clearance_m``
        above it (the extension the L1 lumped pad stiffness was split at)."""
        return self.pad_bottom_z_retracted_m - self.crawler_bottom_z_m + clearance_m

    def leg_speeds(
        self, heave_m_s: float, roll_rad_s: float, pitch_rad_s: float, twist_m_s: float
    ) -> NDArray[np.float64]:
        """Compose leg speeds ``u = A [z, phi, theta] + n tau`` (design section 1)."""
        rates = np.array([heave_m_s, roll_rad_s, pitch_rad_s])
        return self.support_matrix @ rates + self.twist_vector * twist_m_s

    def decompose(self, leg_speeds_m_s: ArrayLike) -> NDArray[np.float64]:
        """Inverse of :meth:`leg_speeds`: ``[A^+ u, n^T u]`` = (heave, roll, pitch, twist)."""
        speeds = np.asarray(leg_speeds_m_s, dtype=float)
        attitude_part = self._support_pinv @ speeds
        return np.append(attitude_part, self.twist_vector @ speeds)


# --- shadow floor estimate (spec 14.6 X9) --------------------------------------------------


def _level_from_body(roll_rad: float, pitch_rad: float) -> NDArray[np.float64]:
    """Rotation level frame <- body, ``R_y(theta) R_x(phi)`` (yaw left out)."""
    cos_roll, sin_roll = math.cos(roll_rad), math.sin(roll_rad)
    cos_pitch, sin_pitch = math.cos(pitch_rad), math.sin(pitch_rad)
    about_x = np.array([[1.0, 0.0, 0.0], [0.0, cos_roll, -sin_roll], [0.0, sin_roll, cos_roll]])
    about_y = np.array([[cos_pitch, 0.0, sin_pitch], [0.0, 1.0, 0.0], [-sin_pitch, 0.0, cos_pitch]])
    return about_y @ about_x


@dataclass(frozen=True)
class FloorPlaneEstimate:
    """Floor attitude from the pad bottoms at their touch latches (method (B), shadow only).

    Attributes:
        floor_rad: ``(phi_g, theta_g)`` of the least-squares plane through the four pads.
        residual_m: Largest pad distance from that plane (non-planarity of the four points).
        floor_usage: A1 usage of ``floor_rad`` with the run's limits.
        latch_times_s: Latch time of each leg.
    """

    floor_rad: tuple[float, float]
    residual_m: float
    floor_usage: float
    latch_times_s: tuple[float, ...]

    def to_meta(self) -> dict[str, Any]:
        return {
            "floor_rad": list(self.floor_rad),
            "residual_m": self.residual_m,
            "floor_usage": self.floor_usage,
            "latch_times_s": list(self.latch_times_s),
        }


class FloorPlaneEstimator:
    """Shadow floor estimate (B) of ``s6_control_spec.md`` 14 and dynamics 3.13.6 (X9).

    Best variant of dynamics 3.13.6: each leg's pad bottom is taken at its own touch latch from
    the piston stroke ``stroke_corrected_m`` and rotated into the level frame with the filtered
    attitude of that moment (the body turns by up to 0.1 deg while the crawler hands over load
    between latches). Body translation between latches is not seen (ASSUMPTION, part of the
    0.004 deg 90th percentile of dynamics 3.13.6). The estimate is recorded only; it decides
    nothing and changes no command.

    Args:
        geometry: Pad positions and retracted pad bottom heights.
    """

    def __init__(self, geometry: C2Geometry) -> None:
        self._geometry = geometry
        self.reset()

    def reset(self) -> None:
        self._points_m: list[NDArray[np.float64] | None] = [None] * LEG_COUNT
        self._latch_times_s: list[float | None] = [None] * LEG_COUNT

    def record_latch(
        self, leg: int, t_s: float, rod_stroke_m: float, attitude_rad: tuple[float, float]
    ) -> None:
        """Pad bottom of ``leg`` (level frame, about the body origin) at its touch latch."""
        geometry = self._geometry
        pad_x, pad_y = geometry.pad_xy_m[leg]
        pad_body = np.array([pad_x, pad_y, geometry.pad_bottom_z_retracted_m[leg] - rod_stroke_m])
        self._points_m[leg] = _level_from_body(*attitude_rad) @ pad_body
        self._latch_times_s[leg] = float(t_s)

    def estimate(self, limits: TargetLimits) -> FloorPlaneEstimate | None:
        """Plane through the four latched pads; ``None`` until every leg has latched."""
        if any(point is None for point in self._points_m):
            return None
        points = np.array(self._points_m)
        basis = np.column_stack([np.ones(LEG_COUNT), points[:, 0], points[:, 1]])
        coefficients, *_ = np.linalg.lstsq(basis, points[:, 2], rcond=None)
        residual_m = float(np.max(np.abs(points[:, 2] - basis @ coefficients)))
        _, slope_x, slope_y = coefficients
        normal = np.array([-slope_x, -slope_y, 1.0])
        normal /= np.linalg.norm(normal)
        floor_rad = (float(math.asin(-normal[1])), float(math.atan2(normal[0], normal[2])))
        latch_times = tuple(float(time_s) for time_s in self._latch_times_s)  # type: ignore[arg-type]
        return FloorPlaneEstimate(
            floor_rad, residual_m, floor_usage(floor_rad, limits), latch_times
        )


# --- support geometry shadow (spec 26, 29 GE1; R5 GE1' spec 37.3, 38) ----------------------

SHADOW_PAD_STIFFNESS_N_M = 2.17e8
"""Series stiffness below the piston (rod, pad, frame, concrete) for the deflection term
``+F / k_s`` of GE1 (spec 26.1, sign 32.5; ASSUMPTION)."""
SHADOW_LIFT_THRESHOLD_M = 5e-3
"""U28 G1-L: a pad risen more than this against the other three (ASSUMPTION)."""
SHADOW_SINK_THRESHOLD_M = -5e-3
"""U28 G1-S: a pad sunk more than this against the other three (ASSUMPTION)."""
SHADOW_NONPLANARITY_THRESHOLD_M = 1.4e-3
"""U28 G2 on ``|Delta r|`` (spec 32.4: 0.273 x 5 mm, rounded; was 1.5 mm in R4.1); also the
``INFO_FLOOR_NONPLANAR`` level of the absolute ``|r|`` (spec 37.3)."""
SHADOW_HOLD_S = 0.5
"""U28: a condition is flagged once it has held this long without a break, with the standstill
gate open all the time (ASSUMPTION)."""
SHADOW_HOLD_SLACK_S = 1e-9
RESIDUAL_SIGN_LEG = LEG_ORDER.index("RR")
"""``r = [(I - P) h]_RR``: the RR component fixes the sign of the four-pad residual (37.3)."""

SHADOW_EVENT_PREFIX = "shadow_"
FLOOR_NONPLANAR_CONDITION = "FLOOR_NONPLANAR"
FLOOR_NONPLANAR_EVENT = "INFO_FLOOR_NONPLANAR"
"""Absolute non-planarity of the floor (information, not a support change; spec 37.3)."""


def is_shadow_event(name: str) -> bool:
    """Whether an event comes from the GE1 shadow (no command depends on it)."""
    return name.startswith(SHADOW_EVENT_PREFIX) or name == FLOOR_NONPLANAR_EVENT


def _shadow_event_name(condition: str) -> str:
    if condition == FLOOR_NONPLANAR_CONDITION:
        return FLOOR_NONPLANAR_EVENT
    return f"{SHADOW_EVENT_PREFIX}{condition}"


def floor_normal(floor_rad: tuple[float, float]) -> NDArray[np.float64]:
    """Unit floor normal (level frame) of the X9 angles ``(phi_g, theta_g)``.

    Inverse of :meth:`FloorPlaneEstimator.estimate`: ``(cos phi sin theta, -sin phi,
    cos phi cos theta)``.
    """
    roll, pitch = floor_rad
    return np.array(
        [math.cos(roll) * math.sin(pitch), -math.sin(roll), math.cos(roll) * math.cos(pitch)]
    )


def _heights_above_others(heights_m: NDArray[np.float64]) -> NDArray[np.float64]:
    """Each value minus the median of the other three (G1', spec 26.1)."""
    return np.array(
        [heights_m[leg] - np.median(np.delete(heights_m, leg)) for leg in range(LEG_COUNT)]
    )


@dataclass(frozen=True)
class SupportGeometry:
    """One GE1' sample (every period once a reference is stored; cad records it with asdict).

    Attributes:
        t_s: Sample time.
        heights_delta_above_others_m: ``d_i^Delta = Delta h_i - median_{j != i} Delta h_j``
            (G1', + = risen against the other three since the reference), per leg.
        nonplanarity_delta_m: ``Delta r = r - r(t_ref)`` (G2).
        nonplanarity_m: ``r = [(I - P) h]_RR``, the absolute four-pad plane residual with the
            RR sign (floor non-planarity, information).
        heights_above_others_m: Absolute ``h_i - median_{j != i} h_j`` (the R4.1 G1' value;
            information only, it keeps the floor non-planarity).
        reference_t_s: When the reference was stored.
        is_geometry_valid: Standstill gate open: only then are the flags evaluated.
    """

    t_s: float
    heights_delta_above_others_m: tuple[float, ...]
    nonplanarity_delta_m: float
    nonplanarity_m: float
    heights_above_others_m: tuple[float, ...]
    reference_t_s: float
    is_geometry_valid: bool


@dataclass(frozen=True)
class SupportReference:
    """Stored GE1' reference ``(n_0, h(t_ref), r(t_ref))`` (spec 37.3)."""

    normal: NDArray[np.float64]
    heights_m: NDArray[np.float64]
    nonplanarity_m: float
    t_s: float
    source: str
    max_abs_height_change_m: float | None
    """``max_i |Delta h_i|`` against the previous reference when this one replaced it (soft
    ground: a refresh may hide accumulated sinking, spec 26.4 (3)); ``None`` for the first."""

    def to_meta(self) -> dict[str, Any]:
        return {
            "normal": self.normal.tolist(),
            "heights_m": self.heights_m.tolist(),
            "nonplanarity_m": self.nonplanarity_m,
            "t_s": self.t_s,
            "source": self.source,
            "max_abs_height_change_m": self.max_abs_height_change_m,
        }


class SupportGeometryShadow:
    """GE1' shadow of spec 37.3 (R5): stroke-geometry cues G1' and G2, recorded only.

    Every period the pad bottoms ``[x_i, y_i, z_i - e_i + F_i / k_s]`` (body axes; ``e`` = rod
    stroke with the oil compression removed, ``+F / k_s`` the deflection below the piston, so a
    loaded pad bottom sits that much higher than the stroke alone says) are turned into the
    level frame with the filtered attitude and projected on the stored normal: ``h_i``. The
    reference keeps ``n_0``, ``h(t_ref)`` and ``r(t_ref)``; the cues are the changes against
    it, so a non-planar floor accepted as the reference reads zero (spec 37.2). The U28
    conditions (``d^Delta`` > +5 mm, < -5 mm, ``|Delta r|`` > 1.4 mm) and the absolute
    ``|r|`` > 1.4 mm are evaluated only on samples with the standstill gate open and flagged
    once per reference after 0.5 s without a break; nothing acts on them.

    Args:
        geometry: Pad positions and retracted pad bottom heights.
    """

    def __init__(
        self, geometry: C2Geometry, pad_stiffness_N_m: ArrayLike = SHADOW_PAD_STIFFNESS_N_M
    ) -> None:
        self._geometry = geometry
        self.pad_stiffness_N_m = np.broadcast_to(
            np.asarray(pad_stiffness_N_m, dtype=float), LEG_COUNT
        ).copy()
        plane_basis = np.column_stack([np.ones(LEG_COUNT), geometry.pad_xy_m])
        plane_projection = plane_basis @ np.linalg.pinv(plane_basis)
        self._residual_row = (np.eye(LEG_COUNT) - plane_projection)[RESIDUAL_SIGN_LEG]
        self.reset()

    def reset(self) -> None:
        self.reference: SupportReference | None = None
        self.reference_history: list[SupportReference] = []
        self.latest: SupportGeometry | None = None
        self.max_abs_heights_delta_m = np.zeros(LEG_COUNT)
        """Largest ``|d^Delta|`` per leg over the gate-open samples."""
        self.max_abs_nonplanarity_delta_m = 0.0
        self.max_abs_nonplanarity_m = 0.0
        self.flags_t_s: dict[str, float] = {}
        """Condition -> time it was first held 0.5 s, since the last stored reference."""
        self._condition_since_s: dict[str, float] = {}

    def pad_bottoms_body_m(
        self, rod_stroke_m: NDArray[np.float64], cylinder_force_N: NDArray[np.float64]
    ) -> NDArray[np.float64]:
        """Pad bottom centres (4, 3) in body axes with the deflection added back."""
        geometry = self._geometry
        deflection_m = cylinder_force_N / self.pad_stiffness_N_m
        heights_m = geometry.pad_bottom_z_retracted_m - rod_stroke_m + deflection_m
        return np.column_stack([geometry.pad_xy_m, heights_m])

    def heights_m(
        self,
        normal: NDArray[np.float64],
        attitude_rad: tuple[float, float],
        rod_stroke_m: NDArray[np.float64],
        cylinder_force_N: NDArray[np.float64],
    ) -> NDArray[np.float64]:
        """``h_i = n . p_i``: pad bottoms in the level frame along ``normal``."""
        body_points = self.pad_bottoms_body_m(rod_stroke_m, cylinder_force_N)
        return body_points @ _level_from_body(*attitude_rad).T @ normal

    def nonplanarity_m(self, heights_m: NDArray[np.float64]) -> float:
        """``r = [(I - P) h]_RR`` (linear in ``h``, sign fixed by the RR row)."""
        return float(self._residual_row @ heights_m)

    def leg_residual_changes_m(self) -> NDArray[np.float64] | None:
        """Plane residual change of every pad in the latest sample (``+`` = above the plane of
        the four pads, against the reference); ``None`` before a sample.

        Four points against a three-parameter plane leave a rank-one ``I - P = v v^T / |v|^2``,
        so pad ``i`` carries ``Delta r v_i / v_RR`` with ``Delta r`` the RR value (P-S8-24
        cue (c); a pad and its diagonal partner read the same sign).
        """
        latest = self.latest
        if latest is None:
            return None
        row = self._residual_row
        return latest.nonplanarity_delta_m * row / row[RESIDUAL_SIGN_LEG]

    def leg_gap_estimates_m(self) -> NDArray[np.float64] | None:
        """Gap of every pad if it alone were off the plane: ``g_i = Delta r_i / (I - P)_ii``
        (spec rev. 65 332.3, P-S8-25 ③); ``None`` before a sample.

        One pad lifted by ``g`` changes its own residual by only ``(I - P)_ii g`` (0.227 front,
        0.273 rear for the YAML pads), so :meth:`leg_residual_changes_m` reads the gap 3.7 to
        4.4 times too small. A pad and its diagonal partner still read the same sign.
        """
        residual_changes_m = self.leg_residual_changes_m()
        if residual_changes_m is None:
            return None
        return residual_changes_m / self.residual_diagonal()

    def residual_diagonal(self) -> NDArray[np.float64]:
        """``diag(I - P)`` of the four-pad plane fit (computed from the geometry, so shadows
        unpickled from older code need no stored value)."""
        plane_basis = np.column_stack([np.ones(LEG_COUNT), self._geometry.pad_xy_m])
        plane_projection = plane_basis @ np.linalg.pinv(plane_basis)
        return np.diag(np.eye(LEG_COUNT) - plane_projection).copy()

    def pad_plane_normal(
        self,
        attitude_rad: tuple[float, float],
        rod_stroke_m: NDArray[np.float64],
        cylinder_force_N: NDArray[np.float64],
    ) -> NDArray[np.float64]:
        """Unit normal (level frame) of the least-squares plane through the current pads."""
        body_points = self.pad_bottoms_body_m(rod_stroke_m, cylinder_force_N)
        level_points = body_points @ _level_from_body(*attitude_rad).T
        basis = np.column_stack([np.ones(LEG_COUNT), level_points[:, :2]])
        coefficients, *_ = np.linalg.lstsq(basis, level_points[:, 2], rcond=None)
        _, slope_x, slope_y = coefficients
        normal = np.array([-slope_x, -slope_y, 1.0])
        return normal / np.linalg.norm(normal)

    def store_reference(
        self,
        t_s: float,
        attitude_rad: tuple[float, float],
        rod_stroke_m: NDArray[np.float64],
        cylinder_force_N: NDArray[np.float64],
        source: str,
        normal: NDArray[np.float64] | None = None,
    ) -> SupportReference:
        """Accept the current support geometry as normal; starts a new flag episode.

        Args:
            t_s: Reference time.
            attitude_rad: Filtered (roll, pitch).
            rod_stroke_m: Rod strokes.
            cylinder_force_N: Pressure readings as cylinder forces.
            source: ``touch``, ``done`` or ``ready`` (meta).
            normal: Floor normal to keep (TOUCH end: the X9 estimate); ``None`` = the plane of
                the current pads.
        """
        if normal is None:
            normal = self.pad_plane_normal(attitude_rad, rod_stroke_m, cylinder_force_N)
        unit_normal = normal / np.linalg.norm(normal)
        previous = self.reference
        max_change_m = None
        if previous is not None:
            heights_on_previous = self.heights_m(
                previous.normal, attitude_rad, rod_stroke_m, cylinder_force_N
            )
            max_change_m = float(np.max(np.abs(heights_on_previous - previous.heights_m)))
        heights = self.heights_m(unit_normal, attitude_rad, rod_stroke_m, cylinder_force_N)
        self.reference = SupportReference(
            unit_normal, heights, self.nonplanarity_m(heights), float(t_s), source, max_change_m
        )
        self.reference_history.append(self.reference)
        self.flags_t_s = {}
        self._condition_since_s = {}
        return self.reference

    def update(
        self,
        t_s: float,
        attitude_rad: tuple[float, float],
        rod_stroke_m: NDArray[np.float64],
        cylinder_force_N: NDArray[np.float64],
        is_geometry_valid: bool = True,
    ) -> list[str]:
        """One period; returns the conditions that have just held for 0.5 s (gate open)."""
        reference = self.reference
        if reference is None:
            return []
        heights = self.heights_m(reference.normal, attitude_rad, rod_stroke_m, cylinder_force_N)
        height_changes = _heights_above_others(heights - reference.heights_m)
        nonplanarity = self.nonplanarity_m(heights)
        nonplanarity_change = nonplanarity - reference.nonplanarity_m
        self.latest = SupportGeometry(
            t_s=float(t_s),
            heights_delta_above_others_m=tuple(map(float, height_changes)),
            nonplanarity_delta_m=nonplanarity_change,
            nonplanarity_m=nonplanarity,
            heights_above_others_m=tuple(map(float, _heights_above_others(heights))),
            reference_t_s=reference.t_s,
            is_geometry_valid=bool(is_geometry_valid),
        )
        if not is_geometry_valid:
            self._condition_since_s = {}  # the 0.5 s must run with the gate open
            return []
        self.max_abs_heights_delta_m = np.maximum(
            self.max_abs_heights_delta_m, np.abs(height_changes)
        )
        self.max_abs_nonplanarity_delta_m = max(
            self.max_abs_nonplanarity_delta_m, abs(nonplanarity_change)
        )
        self.max_abs_nonplanarity_m = max(self.max_abs_nonplanarity_m, abs(nonplanarity))
        conditions = self._conditions(height_changes, nonplanarity_change, nonplanarity)
        return self._update_holds(t_s, conditions)

    def _conditions(
        self,
        height_changes_m: NDArray[np.float64],
        nonplanarity_delta_m: float,
        nonplanarity_m: float,
    ) -> dict[str, bool]:
        conditions = {}
        for leg, name in enumerate(LEG_ORDER):
            conditions[f"G1L:{name}"] = bool(height_changes_m[leg] > SHADOW_LIFT_THRESHOLD_M)
            conditions[f"G1S:{name}"] = bool(height_changes_m[leg] < SHADOW_SINK_THRESHOLD_M)
        threshold_m = SHADOW_NONPLANARITY_THRESHOLD_M
        conditions["G2"] = abs(nonplanarity_delta_m) > threshold_m
        conditions[FLOOR_NONPLANAR_CONDITION] = abs(nonplanarity_m) > threshold_m
        return conditions

    def _update_holds(self, t_s: float, conditions: dict[str, bool]) -> list[str]:
        newly_held = []
        for name, is_met in conditions.items():
            if not is_met:
                self._condition_since_s.pop(name, None)
                continue
            since_s = self._condition_since_s.setdefault(name, t_s)
            has_held = t_s - since_s >= SHADOW_HOLD_S - SHADOW_HOLD_SLACK_S
            if has_held and name not in self.flags_t_s:
                self.flags_t_s[name] = float(t_s)
                newly_held.append(name)
        return newly_held

    def to_meta(self) -> dict[str, Any]:
        latest = self.latest
        reference = self.reference
        return {
            "reference": None if reference is None else reference.to_meta(),
            "reference_updates": [entry.to_meta() for entry in self.reference_history],
            "last": None if latest is None else asdict(latest),
            "max_abs_heights_delta_above_others_m": self.max_abs_heights_delta_m.tolist(),
            "max_abs_nonplanarity_delta_m": self.max_abs_nonplanarity_delta_m,
            "max_abs_nonplanarity_m": self.max_abs_nonplanarity_m,
            "flags_t_s": dict(self.flags_t_s),
            "settings": {
                "pad_stiffness_N_m": self.pad_stiffness_N_m.tolist(),
                "lift_threshold_m": SHADOW_LIFT_THRESHOLD_M,
                "sink_threshold_m": SHADOW_SINK_THRESHOLD_M,
                "nonplanarity_threshold_m": SHADOW_NONPLANARITY_THRESHOLD_M,
                "hold_s": SHADOW_HOLD_S,
                "residual_sign_leg": LEG_ORDER[RESIDUAL_SIGN_LEG],
            },
        }


# --- control law pieces --------------------------------------------------------------------


def scale_to_speed_limit(leg_speeds_m_s: ArrayLike, max_speed_m_s: float) -> NDArray[np.float64]:
    """Scale the whole vector so that no leg exceeds ``max_speed_m_s`` (direction kept).

    Clipping legs one by one would change the decomposition (design 6.1).
    """
    speeds = np.asarray(leg_speeds_m_s, dtype=float)
    largest = np.max(np.abs(speeds))
    if largest > max_speed_m_s:
        return speeds * (max_speed_m_s / largest)
    return speeds.copy()


@dataclass(frozen=True)
class TwistRates:
    """Twist channel of one LEVEL period (design 14.5 steps 4-5).

    Attributes:
        twist_m_s: Twist-loop term after the guard priority (the opposing part dropped).
        guard_m_s: F_min guard term (0 when the guard does not act).
        is_guard_active: The lowest load estimate is below ``F_min + margin``.
    """

    twist_m_s: float
    guard_m_s: float
    is_guard_active: bool

    @property
    def total_m_s(self) -> float:
        """``tau_dot`` = twist + guard (the twist term alone when the guard is idle)."""
        if not self.is_guard_active:
            return self.twist_m_s
        return self.twist_m_s + self.guard_m_s


def twist_rates(
    twist_load_N: float,
    load_estimate_N: ArrayLike,
    geometry: C2Geometry,
    gains: C2Gains,
    thresholds: C2Thresholds,
    stiffness_N_m: float | None = None,
) -> TwistRates:
    """Twist loop and F_min guard terms of ``tau_dot`` (m/s), see :func:`twist_rate_command`.

    Args:
        twist_load_N: ``n^T P`` the twist loop acts on (raw or low-passed, R8 C2).
        load_estimate_N: Lower load estimate per leg (the guard always uses this raw value).
        geometry: Twist vector, ``k_nom``, F_min.
        gains: ``K_tw``, ``K_g``.
        thresholds: Dead band and guard margin.
        stiffness_N_m: Stiffness the gains are divided by; ``None`` = ``k_nom`` (R8 P-5).
    """
    twist = geometry.twist_vector
    stiffness = geometry.nominal_pad_stiffness_N_m if stiffness_N_m is None else stiffness_N_m
    deadband = thresholds.twist_deadband_N
    if abs(twist_load_N) < deadband:
        twist_error = 0.0
    else:
        twist_error = twist_load_N - math.copysign(deadband, twist_load_N)
    rate = -gains.twist_ktw_1_s * twist_error / stiffness

    loads = np.asarray(load_estimate_N, dtype=float)
    guard_level = geometry.F_min_N + thresholds.guard_margin_N
    lowest_leg = int(np.argmin(loads))
    if loads[lowest_leg] >= guard_level:
        return TwistRates(rate, 0.0, False)
    direction = math.copysign(1.0, twist[lowest_leg])
    if rate * direction < 0:
        rate = 0.0
    guard = direction * gains.guard_kg_1_s * (guard_level - loads[lowest_leg]) / stiffness
    return TwistRates(rate, guard, True)


def twist_rate_command(
    cylinder_force_N: ArrayLike,
    load_estimate_N: ArrayLike,
    geometry: C2Geometry,
    gains: C2Gains,
    thresholds: C2Thresholds,
) -> tuple[float, bool]:
    """Twist channel speed ``tau_dot`` (m/s) and whether the F_min guard acted (design 14.5 4-5).

    Twist loop: ``tau_dot = -K_tw db(n^T P) / k_nom`` (decision D6). Guard: if the lowest load
    estimate ``L_i`` is below ``F_min + margin``, a twist term that would unload leg ``i`` is
    dropped (priority, N3) and ``sgn(n_i) K_g (F_min + margin - L_i) / k_nom`` is added.
    """
    twist_load = float(geometry.twist_vector @ np.asarray(cylinder_force_N, dtype=float))
    rates = twist_rates(twist_load, load_estimate_N, geometry, gains, thresholds)
    return rates.total_m_s, rates.is_guard_active


# --- run state -----------------------------------------------------------------------------


def _no_output_limits() -> dict[str, NDArray[np.bool_]]:
    return {limit.value: np.zeros(LEG_COUNT, dtype=bool) for limit in OutputLimit}


def diagonal_deficit_ratio(loads_N: ArrayLike) -> tuple[float, int]:
    """``(rho, i*)`` of LAS-b S7' (``las_targeted_rules_rev1.md`` 2).

    ``i*`` is the lightest leg (the smaller index on a tie) and ``rho`` how much less its
    diagonal carries than the other one, over the load sum; ``rho`` is NaN when the sum is not
    positive (the start gate is then false).
    """
    loads = np.asarray(loads_N, dtype=float)
    lightest_leg = int(np.argmin(loads))
    total_N = float(np.sum(loads))
    if not total_N > 0.0:
        return float("nan"), lightest_leg
    diagonal_N = float(loads[lightest_leg] + loads[DIAGONAL_PARTNER_LEG[lightest_leg]])
    return (total_N - 2.0 * diagonal_N) / total_N, lightest_leg


def _leg_names(legs: Sequence[int]) -> str:
    """``FL,RR``-style event text of leg indices, in the given order."""
    return ",".join(LEG_ORDER[leg] for leg in legs)


def _corner_values_in_leg_order_mm(values_m: NDArray[np.float64]) -> list[float]:
    """Per-crawler-corner values (order ``CRAWLER_CORNER_NAMES``) in mm, FL, FR, RL, RR."""
    by_name = dict(zip(CRAWLER_CORNER_NAMES, values_m, strict=True))
    return [float(by_name[name]) * 1e3 for name in LEG_ORDER]


def _corner_values_mm(values_m: NDArray[np.float64]) -> str:
    """``FL=..,FR=..,RL=..,RR=..`` in mm of a per-crawler-corner array (event text)."""
    by_name = dict(zip(CRAWLER_CORNER_NAMES, values_m, strict=True))
    return ",".join(f"{name}={by_name[name] * 1e3:.1f}" for name in LEG_ORDER)


def _last_imu_specific_force_z_m_s2(measurements: Measurements) -> float | None:
    """Body-z specific force of the last IMU sample of the period (the 10 ms partial mean
    ending at ``t_s``, D1'' 218.4); ``None`` when only the period mean is delivered (the
    monitor then keeps the D1' sum rule)."""
    samples = measurements.imu_specific_force_samples_m_s2
    if samples is None:
        return None
    return float(samples[-1][2])



@dataclass(frozen=True)
class _Reground:
    leg: int
    target_stroke_m: float


@dataclass(frozen=True)
class _RawTilt:
    """Unfiltered accelerometer tilt of one IMU-rate sample (P-R8-9)."""

    t_s: float
    roll_rad: float
    pitch_rad: float


@dataclass(frozen=True)
class C2Event:
    """Something the run should report (revision R2 re-anchoring events).

    Attributes:
        t_s: Measurement time of the period that raised it (s).
        name: ``reanchor_started``, ``reanchor_skipped:<reason>``, ``reanchor_aborted:<reason>``,
            ``reanchor_completed`` or ``reanchor_band_exceeded``; target events: a rejection
            code of :class:`~outrigger_sim.control.target.TargetCode` (``REJ_*``),
            ``WARN_TARGET_PROJECTED``, ``target_changed``; ``locked_pressure_over_limit:<leg>``;
            B1' ``WARN_GYRO_BIAS_SKIPPED``, ``WARN_GYRO_BIAS_IMPLAUSIBLE``; GE1' shadow flags
            ``shadow_G1L:<leg>``, ``shadow_G1S:<leg>``, ``shadow_G2`` and
            ``INFO_FLOOR_NONPLANAR`` (:func:`is_shadow_event`); R-5 ``relevel_predicted:<leg>``
            and (P-S8-22) ``INFO_R5_FALLBACK_SLOPE:<leg>:<D_kN>:<gap_kN>``; P-R8-11
            ``probe_aborted_low_load:<leg>``; P-R8-12 / P-R8-13
            ``leg_reapproach_start:<leg>``,
            ``leg_reapproach_contact:<leg>`` and ``WARN_LEG_REAPPROACH_NO_CONTACT:<leg>``;
            soil response (spec rev. 57 285 P-S9-7) ``soil_mode_start``,
            ``crawler_liftoff_confirmed``, ``INFO_CLEARANCE_BIAS:FL=..,FR=..,RL=..,RR=..``
            (crawler-corner bias in mm), ``WARN_CRAWLER_LIFTOFF_UNCONFIRMED`` and
            ``WARN_WEIGHT_MISMATCH:<W_hat / W_ref>``.
    """

    t_s: float
    name: str


class _ReanchorStage(Enum):
    """Sub-state of REANCHOR (design 17.2.3)."""

    WAIT = "wait"
    MOVE = "move"
    HOLD = "hold"
    RETURN = "return"
    HOLD2 = "hold2"
    ABORT_RETURN = "abort_return"


@dataclass
class _ReanchorRun:
    stop_force_N: tuple[float, ...]
    """``P_stop,k`` per step, fixed at the start with the ``F_band`` of that moment."""
    seal_band_used_N: float
    stage_start_s: float
    stage: _ReanchorStage = _ReanchorStage.WAIT
    step: int = 0
    commanded_m: NDArray[np.float64] = field(default_factory=lambda: np.zeros(LEG_COUNT))
    """``c_k``: commanded displacement of the current step, returned to zero afterwards."""
    abort_outcome: str | None = None
    stop_readings_N: list[tuple[str, float]] = field(default_factory=list)
    """(target leg, its reading) at every MOVE -> HOLD."""
    stop_predicted_readings_N: list[tuple[str, float]] = field(default_factory=list)
    """R-1: (target leg, the predicted reading the stop was judged on) at every MOVE -> HOLD."""
    stop_history_N: list[float] = field(default_factory=list)
    """R-1: target readings of the current MOVE step, oldest first."""
    is_band_exceeded: bool = False


@dataclass
class _Reapproach:
    """P-R8-12 / P-R8-13: one re-approach of a lifted leg (meta interval)."""

    leg: int
    start_s: float
    start_motor_stroke_m: float
    mode: ReapproachMode
    end_s: float | None = None
    travel_m: float = 0.0
    outcome: str | None = None
    """``contact``, ``no_contact`` or ``phase:<phase>`` (left the watched phases)."""
    exit_samples_seen: int = 0
    """Consecutive samples at the exit level (at the end: the count it ended with)."""
    protected_periods: int = 0
    """Twist mode: periods with ``tau_dot`` held at zero to protect another grounded leg."""
    is_retrigger: bool = False
    """P-S8-16 RT 2: started inside the re-trigger window (runs at the reduced speed)."""
    # Edition 8 Y8-8 record (written with H3' on only; class defaults for old pickles)
    exit_required_samples: int | None = None
    """The exit samples the run needed at its last exit test."""
    short_run_extended: bool = False
    """H3' kept the run going: it held ``exit_samples`` samples but fewer than required."""
    ordinary_end_s: float | None = None
    """The first sample at which the ``exit_samples`` rule alone would have ended it."""
    handover_diagonal_load_N: float | None = None
    """Lower load estimate of the diagonal leg at the contact end sample (the handover)."""

    def to_meta(self) -> dict[str, Any]:
        meta = {
            "leg": LEG_ORDER[self.leg],
            "mode": str(self.mode),
            "start_s": self.start_s,
            "end_s": self.end_s,
            "travel_m": self.travel_m,
            "outcome": self.outcome,
            "exit_samples_seen": self.exit_samples_seen,
            "protected_periods": self.protected_periods,
            "is_retrigger": self.is_retrigger,
        }
        if self.exit_required_samples is not None:  # edition 8 record (H3' on)
            meta.update(exit_required_samples=self.exit_required_samples,
                        short_run_extended=self.short_run_extended,
                        ordinary_end_s=self.ordinary_end_s,
                        handover_diagonal_load_N=self.handover_diagonal_load_N)
        return meta


@dataclass(frozen=True)
class _PlateauSample:
    """One period of the S-1 lift-off window (spec rev. 57 285 P-S9-2)."""

    t_s: float
    mean_motor_stroke_m: float
    load_sum_N: float
    corner_clearance_m: NDArray[np.float64]
    """Stroke-based crawler-corner clearance ``c_k`` (rigid floor, no bias)."""
    raw_attitude_rad: tuple[float, float]
    """Mean raw tilt (roll, pitch) of the period (without IMU-rate samples: the raw tilt of the
    period-mean specific force)."""


@dataclass(frozen=True)
class _FlatSoilOrderDecision:
    """LAS-b K1 record of one LOC at which R4 was evaluated (``las_k1_rules.md`` 1.2).

    Times are compared as whole control periods ``round(t / T_s)``, never as floats.
    """

    t_loc_s: float
    t_P_s: float | None
    t_S_s: float | None
    n_P: int | None
    n_S: int | None
    is_r4_due_without_gate: bool
    would_block: bool
    is_applied: bool

    @property
    def period_difference(self) -> int | None:
        """``dP = n_P - n_S`` (``None`` without both)."""
        if self.n_P is None or self.n_S is None:
            return None
        return self.n_P - self.n_S

    def to_meta(self) -> dict[str, Any]:
        return {
            "t_loc_s": self.t_loc_s,
            "t_P_s": self.t_P_s,
            "t_S_s": self.t_S_s,
            "n_P": self.n_P,
            "n_S": self.n_S,
            "dP": self.period_difference,
            "r4_due_without_gate": self.is_r4_due_without_gate,
            "would_block": self.would_block,
            "applied": self.is_applied,
        }


@dataclass
class _LocRevokeWatch:
    """P-S8-33 watch of one LOC."""

    stroke_loc_m: float
    """Mean motor stroke at the LOC."""
    weight_estimate_N: float
    """``W_hat`` of the watched LOC."""
    loads: list[tuple[float, float]] = field(default_factory=list)
    """(t s, load sum N) of every watched period."""
    periods_above: int = 0
    """Consecutive periods with the mean load sum above the limit."""


@dataclass
class _DiffSinkHold:
    """P-S8-35: the running hold."""

    t_start_s: float
    axis: int
    """0 = front (FL - FR), 1 = rear (RL - RR)."""
    sign: float
    """Sign of the holding axis's rate at the start (+1: the left side sinks)."""
    legs: tuple[int, int]
    """Sinking side (FL, RL) or (FR, RR)."""
    periods: int = 0


@dataclass
class _DiffSinkState:
    """P-S8-35 watch of one run: not touched by a LOC revocation, ended by the first DONE."""

    strokes: deque[tuple[float, NDArray[np.float64]]] = field(
        default_factory=lambda: deque(maxlen=DIFF_SINK_SIGNAL_PERIODS)
    )
    """(t s, motor strokes m) of the last 1 s of LEVEL periods."""
    gyro_roll: deque[float] | None = None
    """Gyro roll rate [rad/s] of the last 1 s (length fixed by the first period's samples)."""
    first_loc_s: float | None = None
    is_gate_open: bool = False
    is_watch_over: bool = False
    above_periods: int = 0
    below_periods: int = 0
    hold: _DiffSinkHold | None = None
    hold_periods: int = 0
    """Periods with a hold at the end of ``update`` (meta ``active_s``)."""
    events: list[dict[str, Any]] = field(default_factory=list)


@dataclass
class _LiftoffSlowState:
    """LAS-b of one run (:class:`LiftoffApproachSlowSettings`)."""

    is_armed: bool = True
    """No start yet (one start per run)."""
    is_active: bool = False
    has_loc_been_seen: bool = False
    """A LEVEL step saw a confirmed LOC in this run (a revocation does not clear it)."""
    has_level_step_run: bool = False
    """This period's command came from a LEVEL step."""
    previous_rho: float | None = None
    """``rho`` of the last period's LEVEL step; ``None`` after a period without one."""
    start_s: float | None = None
    start_leg: int | None = None
    start_rho: float | None = None
    """``rho_k`` of the start period (meta only)."""
    start_rho_prev: float | None = None
    """``rho_{k-1}`` the start compared against (meta only)."""
    sum_periods: int = 0
    """Active periods in a row with ``sum L >= sum_off_fraction_W W_ref``."""
    end_s: float | None = None
    end_reason: LiftoffSlowEnd | None = None
    active_periods: int = 0
    scaled_periods: int = 0
    last_scale_factor: float = 1.0
    """Scale of the last acted period (1.0 when it was not scaled): ``lambda_0`` of the ramp."""
    ramp_step: int = 0
    """``m`` of the next ramp period; 0 = no ramp (las_revA_targeted_rules.md 1.3)."""
    ramp_start_factor: float | None = None
    ramp_periods_applied: int = 0
    ramp_scaled_periods: int = 0
    ramp_end_s: float | None = None
    ramp_end_reason: LiftoffRampEnd | None = None

    @property
    def is_ramp_running(self) -> bool:
        return self.ramp_step >= 1 and self.ramp_end_reason is None


@dataclass
class _TouchTwistState:
    """C4 of one run: the TOUCH samples of ``D_hat``, then the hold (meta reads all of it)."""

    twist_loads_N: deque[float]
    """``n^T F`` of the last TOUCH samples."""
    twist_load_estimate_N: float | None = None
    """``D_hat``; ``None`` before TOUCH -> LEVEL."""
    target_m: float | None = None
    """``tau*``; ``None`` when no hold started (``|D_hat|`` inside the dead band)."""
    start_strokes_m: NDArray[np.float64] | None = None
    start_t_s: float | None = None
    is_holding: bool = False
    end_reason: TouchTwistHoldEnd | None = None
    end_t_s: float | None = None
    end_error_m: float | None = None
    """``tau* - n^T (s - s_te)`` at the end of the hold."""


@dataclass(frozen=True)
class _TouchCreepLatch:
    """K-2 latch of one leg (meta ``touch_creep_latch.latches``)."""

    leg: int
    t_s: float
    reason: TouchCreepLatchReason
    window_mean_N: float
    """Mean of the touchdown-load window at the latch (``-inf`` while not full)."""
    window_min_N: float
    creep_travel_m: float
    """Motor stroke gained since the leg's ``touch_seen`` sample."""

    def to_meta(self) -> dict[str, Any]:
        return {
            "leg": LEG_ORDER[self.leg],
            "t_s": self.t_s,
            "reason": str(self.reason),
            "window_mean_N": _finite_or_none(self.window_mean_N),
            "window_min_N": _finite_or_none(self.window_min_N),
            "creep_travel_m": self.creep_travel_m,
        }


def _finite_or_none(value: float) -> float | None:
    return value if math.isfinite(value) else None


@dataclass
class _SoilModeDefer:
    """One S2D deferral (acting) or its shadow record (``mode_defer_shadow``)."""

    start_s: float
    start_stroke_m: float
    """Mean motor stroke of the start period: the S-4 push base if the soil mode follows."""
    periods: int = 1
    """Deferral periods so far, the start period included."""
    end_s: float | None = None
    end_reason: SoilDeferEnd | None = None
    rise_delta_N: float | None = None
    """``R_k - R_{k-1}`` of the entry period (rev1 RS1-3, record only)."""

    @property
    def is_active(self) -> bool:
        return self.end_reason is None

    def to_meta(self) -> dict[str, Any]:
        return {
            "start_s": self.start_s,
            "start_stroke_m": self.start_stroke_m,
            "periods": self.periods,
            "end_s": self.end_s,
            "end_reason": None if self.end_reason is None else str(self.end_reason),
            "rise_delta_N": self.rise_delta_N,
        }


@dataclass
class _SoilState:
    """Soil response S-1 .. S-5 of one lifting cycle (cleared at TOUCH entry, P-S9-6).

    The S2D fields below have plain class-level defaults, so soil states pickled before them
    read "no window values, no deferral".
    """

    is_liftoff_confirmed: bool = False
    is_soil_mode: bool = False
    window: deque[_PlateauSample] = field(
        default_factory=lambda: deque(maxlen=SOIL_PLATEAU_WINDOW_MAX_SAMPLES)
    )
    settle_tilts: list[tuple[float, float]] = field(default_factory=list)
    """Raw tilts of the first TOUCH periods (settle attitude without CHECK)."""
    settle_attitude_rad: tuple[float, float] | None = None
    """Crawler settle attitude the S-3 corner rise is measured from."""
    corner_bias_m: NDArray[np.float64] = field(default_factory=lambda: np.zeros(LEG_COUNT))
    """S-3 bias ``b_k`` per crawler corner (order of ``C2Geometry.crawler_corners_xy_m``)."""
    corner_bias_raw_m: NDArray[np.float64] | None = None
    """``b_k`` before the clip at zero and the dead zone."""
    plateau_start_s: float | None = None
    """``t_P``: first sample of the confirming window (lift-off estimate)."""
    liftoff_s: float | None = None
    """``t_L``: LOC time."""
    weight_estimate_N: float | None = None
    """``W_hat``: window-mean load sum at the LOC."""
    weight_ratio: float | None = None
    clearance_at_plateau_start_m: float | None = None
    clearance_at_liftoff_m: float | None = None
    """Smallest unbiased corner clearance at ``t_P`` / ``t_L`` (rigid-floor check, spec 285:
    the LOC must come before the 20 mm crawler-zone release)."""
    soil_mode_start_s: float | None = None
    soil_mode_start_stroke_m: float | None = None
    push_m: float | None = None
    """Mean motor-stroke increase since the soil-mode start, updated every soil-mode period
    (so it ends at the LOC or the S-4 FAULT)."""
    restored_from: str | None = None
    """Source of a LOC set by :meth:`C2Controller.restore_liftoff_confirmation`; ``None`` when
    the controller confirmed the lift-off itself (or not yet)."""
    is_loc_anchor_applied: bool = False
    """The LOC took the signed raw bias plus the anchor offset (spec rev. 70 369.1); a
    class-level default for soil states pickled before it."""
    window_t_s: float | None = None
    """Time of the last S-1 window update (S2D reads the values below only for that period)."""
    last_tail_ok: bool = False
    """The window had a ``plateau_window_m`` tail in the last update (``R_k`` exists)."""
    last_rise_N: float | None = None
    """``R_k``: the tail rise of the last update (``_plateau_rise_N``, not recomputed)."""
    prev_rise_N: float | None = None
    """``R_{k-1}``: the tail rise of the update one period before; None without a tail."""
    last_tail_mean_load_N: float | None = None
    """``L_bar_k``: mean load sum of the last update's tail."""
    defer: _SoilModeDefer | None = None
    """The acting S2D deferral of this lifting cycle (the latest one)."""
    shadow_defer: _SoilModeDefer | None = None
    """The deferral ``mode_defer_shadow`` recorded without acting."""
    defer_checks: tuple[dict[str, Any], ...] = ()
    """S2D entry evaluations at latch releases before the LOC (record only)."""

    @property
    def has_corner_bias(self) -> bool:
        return bool(np.any(self.corner_bias_m != 0.0))


@dataclass
class _RunState:
    seal_band_N: float
    phase: C2Phase = C2Phase.TOUCH
    sample_count: int = 0
    touched: NDArray[np.bool_] = field(default_factory=lambda: np.zeros(LEG_COUNT, dtype=bool))
    touch_candidate_since_s: list[float | None] = field(default_factory=lambda: [None] * LEG_COUNT)
    """Start of the unbroken run of touchdown-load samples per leg (R1)."""
    touch_seen: NDArray[np.bool_] = field(default_factory=lambda: np.zeros(LEG_COUNT, dtype=bool))
    """The leg has reached the touchdown load at least once (approach speed, R1)."""
    in_crawler_zone: bool = True
    """Crawler-zone latch (R1); on at LEVEL entry and kept through re-levelling."""
    free_air_readings: list[NDArray[np.float64]] = field(default_factory=list)
    free_air_force_N: NDArray[np.float64] | None = None
    touch_load_counts: NDArray[np.int_] = field(
        default_factory=lambda: np.zeros(LEG_COUNT, dtype=int)
    )
    """Consecutive TOUCH samples at the touchdown load per leg (P-S8-6 ``touch_seen``)."""
    touch_entry_motor_stroke_m: NDArray[np.float64] | None = None
    """Motor strokes of the first TOUCH sample (P-S8-6 travel reference)."""
    free_air_first_moving_sample: list[int | None] = field(
        default_factory=lambda: [None] * LEG_COUNT
    )
    """P-S8-6: TOUCH sample index of each leg's first moving sample (its window start)."""
    free_air_moving_readings_N: list[list[float]] = field(
        default_factory=lambda: [[] for _ in range(LEG_COUNT)]
    )
    """P-S8-6: per-leg readings of the moving samples inside the free-air window."""
    roll_rad: float = 0.0
    pitch_rad: float = 0.0
    rate_attitude_rad: tuple[float, float] = (0.0, 0.0)
    """Gyro roll / pitch rate integrated since the run start (rad); only its changes are
    used (probe attitude cue)."""
    rate_attitude_recent: deque[tuple[float, float]] = field(default_factory=deque)
    """``rate_attitude_rad`` of the previous samples (probe attitude baseline); the controller
    sets the length."""
    completion_roll_rad: float = 0.0
    completion_pitch_rad: float = 0.0
    roll_integral: float = 0.0
    pitch_integral: float = 0.0
    is_lifted: bool = False
    complete_since_s: float | None = None
    stroke_end_steps: int = 0
    probe_round: ProbeRound | None = None
    reground: _Reground | None = None
    probe_round_count: int = 0
    probe_history: list[tuple[ProbeResult, ...]] = field(default_factory=list)
    previous_output_m_s: NDArray[np.float64] = field(default_factory=lambda: np.zeros(LEG_COUNT))
    theta_crawler_rad: float | None = None
    """Filtered pitch at TOUCH -> LEVEL, the floor slope seen on the crawler (R2)."""
    reanchor: _ReanchorRun | None = None
    reanchor_outcome: str | None = None
    """``completed``, ``aborted:<reason>`` or ``skipped:<reason>``; latched once per run."""
    events: list[C2Event] = field(default_factory=list)
    check_start_s: float | None = None
    check_attitudes: deque[tuple[float, float]] = field(default_factory=deque)
    """Filtered (roll, pitch) of the last CHECK samples; the controller sets the length."""
    period_raw_tilts: list[_RawTilt] = field(default_factory=list)
    """IMU-rate raw tilts of the current period (P-R8-9; empty on the R7 path)."""
    period_mean_raw_tilt_rad: tuple[float, float] = (0.0, 0.0)
    """R7 path (no IMU-rate samples): raw (roll, pitch) of the period-mean specific force,
    the S-3 raw tilt there (user decision 2026-10-26 (n-2))."""
    check_raw_tilts: list[_RawTilt] = field(default_factory=list)
    """Raw tilts of every CHECK period (P-R8-9 window)."""
    check_window: dict[str, Any] | None = None
    """P-R8-9 meta: the raw-tilt window ``(phi_c, theta_c)`` was averaged over."""
    gyro_rate_rad_s: tuple[float, float] = (0.0, 0.0)
    """Gyro roll / pitch rate of the current sample (before the bias removal)."""
    check_gyro_rates: list[tuple[float, float]] = field(default_factory=list)
    """Gyro roll / pitch rates of every CHECK sample (bias estimate, spec P3, B1')."""
    check_gyro_times_s: list[float] = field(default_factory=list)
    """Sample times of ``check_gyro_rates`` (the B1' window is the last ``T_b``)."""
    gyro_bias_rad_s: tuple[float, float] | None = None
    """Gyro roll / pitch bias removed from the rate attitude; ``None`` = not removed."""
    gyro_bias_estimate: GyroBiasEstimate | None = None
    """B1' result at the end of CHECK (meta)."""
    is_seal_band_measured: bool = False
    """H5a / D5: the first probe round has set ``F_band``."""
    skips_probe_after_reanchor: bool = False
    """H5a: the trim after a completed REANCHOR goes from DONE to READY without a probe."""
    is_reference_update_pending: bool = False
    """GE1'-b: a DONE / READY entry waits for the gate to refresh the shadow reference."""
    does_last_probe_accept_support: bool = False
    """GE1'-b: the last probe round found four grounded legs and nothing to re-ground."""
    support_reference_loads_N: NDArray[np.float64] | None = None
    """Cylinder forces at the last GE1' reference (D7 load change, K-3 / K-6)."""
    is_load_reference_pending: bool = False
    """Spec 110.1: a DONE / READY entry waits for the gate and 0.5 s without commands to store
    the load baseline of the P-4 D5 sum check and the E-5 drift (no probe condition)."""
    last_nonzero_command_t_s: float | None = None
    """Time of the last period whose output command was not all zero (standstill gate)."""
    is_geometry_valid: bool = False
    """GE1'-c standstill gate of the last period."""
    crawler_attitude_rad: tuple[float, float] | None = None
    """``(phi_c, theta_c)``: mean filtered attitude at the end of CHECK (A1, A4)."""
    requested_target: AttitudeTarget | None = None
    """Target judged at the end of CHECK."""
    active_target: AttitudeTarget | None = None
    """Accepted final target ``(phi_t, theta_t)``; ``None`` before acceptance or in IDLE."""
    reference: AttitudeTarget | None = None
    """Ramped reference ``(phi_r, theta_r)`` of the attitude loop (R1)."""
    target_code: TargetCode | None = None
    """Code of the last target decision."""
    target_checks: list[TargetCheck] = field(default_factory=list)
    touch_start_sample: int = 0
    """Sample count at TOUCH entry (the free-air window counts from there)."""
    reanchor_anchor_pitch_rad: float | None = None
    """H2: pitch the pads were last anchored at (``theta_crawler`` or the target pitch of the
    last completed REANCHOR)."""
    reanchor_outcomes: list[str] = field(default_factory=list)
    """Outcome of every REANCHOR decision of the run (U3 may re-arm it)."""
    last_reading: _Reading | None = None
    floor_estimate_touch: FloorPlaneEstimate | None = None
    """X9 shadow floor estimate (B) at the end of TOUCH."""
    locked_pressure_reported: set[int] = field(default_factory=set)
    """Legs whose READY reading went above the locked pressure limit (reported once)."""
    last_cylinder_force_N: NDArray[np.float64] | None = None
    last_forces: PressureForces | None = None
    """R6-P: the force readings of the last period (bands use lower / upper)."""
    last_nonzero_output_m_s: NDArray[np.float64] = field(
        default_factory=lambda: np.zeros(LEG_COUNT)
    )
    """U62: last nonzero command per leg (a retraction asks for a lock tail)."""
    lock_tail_speeds: dict[int, list[float]] = field(default_factory=dict)
    """U62: remaining tail speeds per leg."""
    lock_tail_settle_until_s: float | None = None
    lock_tail_count: int = 0
    is_ready_reference_refreshed: bool = False
    """J-7 (b): the GE1' reference was refreshed since the READY entry."""
    last_support_trigger: tuple[float, str] | None = None
    support_repeat_latched: set[str] = field(default_factory=set)
    support_triggers: list[dict[str, Any]] = field(default_factory=list)
    """J-7: every acted GE2 trigger (time, condition, key, lift vote)."""
    zero_calibration: ZeroCalibration | None = None
    """E-3: the round trip of the current CHECK."""
    previous_zero_calibration: ZeroCalibration | None = None
    """The round trip of the CHECK before an IDLE -> CHECK restart (76.4 (3) b)."""
    calibration_oil_temperature_C: float | None = None
    """E-5: oil temperature when the calibration ended (``None`` = no signal)."""
    oil_temperature_C: float | None = None
    applied_output_m_s: NDArray[np.float64] = field(default_factory=lambda: np.zeros(LEG_COUNT))
    """R8: the command output last period (acting now); ``previous_output_m_s`` with d = 0."""
    output_queue: deque[NDArray[np.float64]] = field(default_factory=deque)
    """R8: computed commands waiting for their output period (``d`` entries)."""
    guard_m_s: NDArray[np.float64] | None = None
    """R8: the F_min guard's share of the leg speeds this period (increment-limit direction)."""
    twist_stiffness_scale: float | None = None
    """R8 P-5: bounded median probe-measured / nominal ``S_ii``; ``None`` before an update."""
    twist_stiffness_raw_ratio: float | None = None
    """P-R8-7: unbounded median ratio of the last probe round (``None``: under 3 legs)."""
    twist_stiffness_leg_count: int | None = None
    """P-R8-7: legs with a stiffness ratio in the last probe round (``None`` before a round)."""
    above_counts: NDArray[np.int64] = field(
        default_factory=lambda: np.zeros(LEG_COUNT, dtype=np.int64)
    )
    below_counts: NDArray[np.int64] = field(
        default_factory=lambda: np.zeros(LEG_COUNT, dtype=np.int64)
    )
    """R8 sample confirmation: consecutive raw ABOVE / BELOW samples per leg."""
    relevel_low_count: int = 0
    """R8 (c): consecutive READY samples below the P5 threshold."""
    load_estimate_history: deque[NDArray[np.float64]] = field(default_factory=deque)
    """R-5: lower load estimates of the last periods (the controller sets the length)."""
    reapproach_low_counts: NDArray[np.int64] = field(
        default_factory=lambda: np.zeros(LEG_COUNT, dtype=np.int64)
    )
    """P-R8-12: consecutive samples below the lift-off level per leg."""
    is_reapproach_armed: NDArray[np.bool_] = field(
        default_factory=lambda: np.ones(LEG_COUNT, dtype=bool)
    )
    """P-R8-12: off after a re-approach without contact, until the leg reads ``F_min``."""
    active_reapproaches: dict[int, _Reapproach] = field(default_factory=dict)
    reapproach_history: list[_Reapproach] = field(default_factory=list)
    """Every re-approach of the run, the active ones included (meta)."""
    reapproach_last_end_s: float | None = None
    """P-S8-16: end time of the last re-approach (any outcome); ``None`` before the first."""
    reapproach_last_sign: float = 0.0
    """P-S8-16: ``sign(n_j)`` of the leg of the last re-approach (its diagonal)."""
    reapproach_strong_counts: tuple[int, ...] = NO_REAPPROACH_STRONG_COUNTS
    """P-S8-16 RT 1: consecutive watched low samples below ``opposite_strong_level_N`` per
    leg. A tuple, not an array, so that the class-level default also serves run states
    unpickled from older code."""
    command_components: dict[str, NDArray[np.float64]] | None = None
    """P-R8-14 / P-R8-15: parts of this period's command; ``None`` before the first period."""
    raw_output_m_s: NDArray[np.float64] = field(default_factory=lambda: np.zeros(LEG_COUNT))
    """P-R8-15: this period's command before the :class:`OutputLimit` stages."""
    output_limit_flags: dict[str, NDArray[np.bool_]] = field(
        default_factory=lambda: _no_output_limits()
    )
    """P-R8-15: per :class:`OutputLimit`, the legs whose speed that stage changed."""
    touch_twist: _TouchTwistState | None = None
    """C4; ``None`` until the first TOUCH sample and with the setting off."""
    is_vector_ramp_done: bool = False
    """G1: a LEVEL period with a command passed the increment limit uncut."""
    soil: _SoilState | None = None
    """Soil response state (spec rev. 57 285); ``None`` in run states unpickled from older
    code, which only run with the soil response off."""
    # P-S8-24 (immutable defaults: class attributes for run states pickled before it)
    fault_reground: FaultRegroundRun | None = None
    """The FAULT_REGROUND of the run (``None`` before one)."""
    fault_reground_history: deque[RegroundSample] | None = None
    """Readings of the last periods (FAULT_REGROUND on only; created on the first read)."""
    reground_tilt_history: deque[tuple[float, float]] | None = None
    """Mean raw tilt of the last periods (FAULT_REGROUND abort 2, 323.9 ④)."""
    leg_lock_pressures_Pa: list[tuple[float, float] | None] | None = None
    """Per leg (head, rod) reading of the first command-free sample of its current lock,
    ``None`` while it moves (FAULT_REGROUND cue (b))."""
    # P-S8-26 (immutable default: a class attribute for run states pickled before it)
    free_air_capped_legs: frozenset[int] = frozenset()
    """Legs whose TOUCH free-air reference was capped (their event is recorded once)."""
    # P-S8-27 (immutable defaults: class attributes for run states pickled before them)
    touch_dip_counts: tuple[int, ...] = (0, 0, 0, 0)
    """Samples below the touchdown level in a row each TOUCH latch candidate waited over."""
    touch_dip_held_samples: tuple[int, ...] = (0, 0, 0, 0)
    """All dip samples held per leg (meta ``touch.dip_held_samples``)."""
    # K-2 (immutable defaults: class attributes for run states pickled before them)
    touch_creep_loads_N: tuple[tuple[float, ...], ...] = ((), (), (), ())
    """Last ``TouchCreepLatchSettings.latch_window`` TOUCH touchdown loads per leg."""
    touch_creep_seen_strokes_m: tuple[float | None, ...] = (None, None, None, None)
    """Motor stroke of each leg at its ``touch_seen`` sample (reference of the stroke cap)."""
    touch_creep_latches: tuple[_TouchCreepLatch, ...] = ()
    """One record per leg K-2 latched (meta ``touch_creep_latch.latches``)."""
    # P-S8-28 (immutable defaults: class attributes for run states pickled before them)
    lift_stroke_limited: bool = False
    """The stroke-budget guard acted since the last LEVEL entry (DONE on the lifted level)."""
    is_lift_guard_warned: bool = False
    """``WARN_LIFT_STROKE_LIMITED`` raised since the last LEVEL entry."""
    lift_guard_mode: LiftGuardMode | None = None
    """What the guard did this period (``None``: nothing)."""
    lift_guard_legs: tuple[int, ...] = ()
    """Legs the guard held back on its last period."""
    lift_guard_hold_since_s: float | None = None
    """Start of the current run of :attr:`LiftGuardMode.HOLD_ALL` periods."""
    lift_guard_shift_periods: int = 0
    lift_guard_hold_periods: int = 0
    """Guard periods per mode over the run (meta ``lift_stroke_guard.mode_counts``)."""
    lift_guard_longest_hold_s: float = 0.0
    """Longest run of hold periods so far (meta ``lift_stroke_guard.hold_s``)."""
    # P-S8-29 (immutable defaults: class attributes for run states pickled before them)
    twist_relax_settled_since_s: float | None = None
    """Start of the unbroken run of LEVEL periods with the attitude and clearance on target
    after the LOC."""
    twist_relax_history: deque[tuple[float, float]] | None = None
    """``(t, |D|)`` of those periods over the last ``window_s``; created on first use."""
    twist_relaxed_load_N: float | None = None
    """Twist load ``D`` of this period when its completion check met the twist condition only
    through the relaxation, else ``None``."""
    twist_relax_done_count: int = 0
    twist_relax_last_D_N: float | None = None
    """Twist load of the last relaxed DONE (meta ``twist_relax``)."""
    # P-S8-30 (immutable defaults: class attributes for run states pickled before them)
    pre_loc_pause_leg: int | None = None
    """Leg watched by the running pre-LOC slowdown; ``None``: no slowdown."""
    pre_loc_pause_since_s: float | None = None
    """Start time of the running slowdown."""
    pre_loc_prev_loads_N: NDArray[np.float64] | None = None
    """Lower load estimates of the last pre-LOC window period (kept outside the window)."""
    pre_loc_pause_count: int = 0
    pre_loc_pause_periods: int = 0
    """Slowdowns started and periods spent in one (meta ``pre_loc_lift_pause``)."""
    # P-S8-31 (immutable defaults: class attributes for run states pickled before them)
    clearance_target_m: float | None = None
    """Effective clearance target of the run once the slope margin applied; ``None`` = the
    configured ``thresholds.clearance_target_m`` (:meth:`C2Controller._clearance_target_m`)."""
    slope_margin_applied_s: float | None = None
    """LOC time at which the slope margin applied (once per run)."""
    slope_margin_settle_rad: tuple[float, float] | None = None
    """Settle attitude (roll, pitch) the margin was judged on."""
    # P-S8-37 R4 (immutable default: class attribute for run states pickled before it)
    flat_soil_margin_applied_s: tuple[float, ...] = ()
    """LOC times at which the R4 flat-soil margin raised the run target (a revocation without
    ``keep_slope_margin_on_revoke`` lets the next LOC apply it again)."""
    # LAS-b K1 (immutable default: class attribute for run states pickled before it)
    flat_soil_order_decisions: tuple[_FlatSoilOrderDecision, ...] = ()
    """One record per LOC at which R4 was evaluated (meta ``order_gate.decisions``)."""
    # P-S8-32 (immutable default: class attribute for run states pickled before it)
    loc_window_restart_count: int = 0
    """Non-empty S-1 windows cleared because of a re-approach (meta)."""
    # P-S8-33 (immutable defaults: class attributes for run states pickled before them)
    loc_revoke_watch: _LocRevokeWatch | None = None
    """Running watch of the last LOC; ``None``: no watch."""
    loc_revokes: tuple[tuple[float, float], ...] = ()
    """(t s, rise N above ``W_hat``) of every revocation of the run."""
    loc_revoke_skips: tuple[float, ...] = ()
    # P-S8-35 (immutable default: class attribute for run states pickled before it)
    diff_sink: _DiffSinkState | None = None
    """Created by the first update with the rule on."""
    """Times the stroke guard withheld a due revocation."""
    # P-S8-36 (immutable defaults: class attributes for run states pickled before them)
    guard_soil_sign: str | None = None
    """Soil sign of the confirmed LOC (``SOIL_SIGN_*``); ``None`` without a sign or a LOC."""
    guard_soil_sign_history: tuple[dict[str, Any], ...] = ()
    """``{t_s, sign}`` at every LOC, ``{t_s, sign: None, cleared: True}`` when a LOC is gone."""
    soil_guard_first_s: float | None = None
    """First guard period with P-S8-36 armed (recorded with ``soil_stop`` off too)."""
    soil_stop_due: tuple[float, tuple[int, ...], LiftGuardMode] | None = None
    """``(t_s, legs, mode)`` of this period's armed guard period; consumed by ``_level``."""
    soil_stop: dict[str, Any] | None = None
    """``{t_s, legs, mode, soil_sign, done_blocked}`` of the stop."""
    soil_stop_preempted: str | None = None
    """Phase that a stroke-end FAULT or the hold limit set in the stop period (kept, no soil
    stop event)."""
    # LAS-b (immutable default: class attribute for run states pickled before it)
    liftoff_slow: _LiftoffSlowState | None = None
    """Created by the first update with the rule on."""
    # S2D rev2 RS2-1 (record only; immutable defaults: class attributes for old pickles)
    soil_mode_starts: tuple[dict[str, Any], ...] = ()
    """``{t_s, push_base_stroke_m, source}`` of every soil-mode start of the run; neither a LOC
    revocation nor a new lifting cycle (TOUCH entry) clears it."""
    soil_deferrals: tuple[_SoilModeDefer, ...] = ()
    """Every acting S2D deferral of the run in start order (the objects are updated as they
    run, so the record holds their end too); kept like ``soil_mode_starts``."""
    # Edition 6 (immutable default: class attribute for run states pickled before it)
    lock_start_b: LockStartB | None = None
    """A(i) / A(ii) / B state and record; created by the first update with a component on."""
    # Edition 7 (immutable default, as above)
    completion_flags: CompletionFlags | None = None
    """The LEVEL completion tests of this period (condition 3 of A(i)-b); None outside a
    LEVEL step."""
    # Edition 8 P-1 (record only; immutable default, as above)
    probe_stiffness_rounds: tuple[dict[str, Any], ...] = ()
    """One entry per finished probe round (:meth:`C2Controller.probe_stiffness_record`)."""
    # Edition 8 records (record only; immutable defaults, as above)
    psw_round_legs: dict[str, dict[str, Any]] | None = None
    """PSW per-leg values of the round being finished (None with the PSW off)."""
    twist_waivers: list[dict[str, Any]] | None = None
    """L-2: every period whose relax test the locked-drift waiver passed (created on use)."""
    twist_waiver_done: list[dict[str, Any]] | None = None
    """L-2: every relaxed DONE whose completion period used the waiver (created on use)."""
    twist_waiver_now: dict[str, Any] | None = None
    """L-2: the waiver entry of this period's completion test (None = not used)."""
    completion_trace: list[tuple[float, int, int, int, int]] | None = None
    """Edition 8 record: ``(t_s, on_target, clearance_done, twist_ok, complete)`` of every
    LEVEL completion test (``twist_ok`` -1 = the strict test only); created on use."""


@dataclass(frozen=True)
class _Reading:
    t_s: float
    cylinder_force_N: NDArray[np.float64]
    rod_stroke_m: NDArray[np.float64]
    """Rod position (oil compression removed): clearance, lift latch, probe."""
    motor_stroke_m: NDArray[np.float64]
    """``stroke_m``, the coordinate the stroke limit acts on (L1 motor position, L2 / machine
    piston position): stroke-end fault and clipping, crawler-zone estimate (R1)."""
    cylinder_force_lowpass_N: NDArray[np.float64]
    """``P_bar``: cylinder force through the crawler-rule low-pass, updated every period."""
    cylinder_force_lower_N: NDArray[np.float64]
    """R6-P lower-bound reading (fallback legs: head minus the rod-side model bound)."""
    cylinder_force_upper_N: NDArray[np.float64]
    head_only_force_N: NDArray[np.float64]
    """``p_h A_p``: the 350 bar check (P-3)."""


# --- controller ----------------------------------------------------------------------------


class C2Controller:
    """C2 levelling controller (design section 14); see the module docstring.

    Args:
        geometry: Machine quantities, usually :meth:`C2Geometry.from_params`.
        config: Gains, filters, thresholds and options; ``None`` = decided design values.
    """

    _fallback_guard_log: list[dict[str, Any]] | None = None
    """Spec 218.10 record (P-S8-13 complement): stretches of periods in which the F_min guard
    acts on a rod-side fallback leg. Class default for controllers pickled before it."""

    def __init__(self, geometry: C2Geometry, config: C2Config | None = None) -> None:
        self.geometry = geometry
        self.config = config if config is not None else C2Config()
        filters = self.config.filters
        period_s = self.config.period_s
        attitude_period_s = self.config.r8.imu_sample_period_s or period_s
        self._attitude = AttitudeEstimator(
            CascadedLowPass(
                filters.attitude_time_constant_s, filters.attitude_stage_count, attitude_period_s
            )
        )
        self._twist_load_filter: CascadedLowPass | None = None
        if filters.twist_load_time_constant_s is not None:
            self._twist_load_filter = CascadedLowPass(
                filters.twist_load_time_constant_s, 1, period_s
            )
        # R-2: extension at which a pad meets a level floor at the crawler bottom.
        self._touch_extension_m = geometry.operating_extension_m(0.0)
        self._completion_filter = CascadedLowPass(filters.completion_time_constant_s, 1, period_s)
        self._clearance_filter = CascadedLowPass(filters.clearance_time_constant_s, 1, period_s)
        self._crawler_rule_force_filter = CascadedLowPass(
            filters.crawler_rule_pressure_time_constant_s, 1, period_s
        )
        self._rate_attitude_window_size = max(
            1, round(self.config.probe.attitude_window_s / period_s)
        )
        self._check_window_size = max(1, round(self.config.target.check_average_s / period_s))
        self._check_clearance_target()
        self._floor_estimator = FloorPlaneEstimator(geometry)
        self._support_shadow = SupportGeometryShadow(
            geometry, self.config.support_pad_stiffness_N_m
        )
        self._pressures = TwoPressureMonitor(
            geometry.head_area_m2,
            geometry.annulus_area_m2,
            geometry.max_speed_m_s,
            geometry.F_min_N,
            period_s,
            self.config.load_estimate,
            self.config.two_pressure,
            geometry.rod_weight_N,
            stroke_max_m=geometry.stroke_max_m,
            retract_lock_rod_pressure_Pa=geometry.rod_lock_pressure_after_retract_Pa,
            counterbalance_lag_tau_s=geometry.counterbalance_lag_tau_s,
            body_mass_kg=geometry.superstructure_mass_kg,
            imu_lever_arm_m=geometry.imu_lever_arm_m,
        )
        self._pressures.set_offset_allowance_N(self.config.pressure_offset_allowance_N)
        self._standstill_gate = StandstillGate(
            self.config.standstill_gate, self.config.target.gyro_noise_std_rad_s, period_s
        )
        self._gyro_bias_window_s = self.config.target.gyro_bias_window_s(period_s)
        self._state = self._new_run_state()

    def _check_clearance_target(self) -> None:
        """Z1 (spec 2.6): the worst accepted target must keep 10 mm of stroke; with the
        P-S8-31 slope margin on, the raised target as well (spec 414.3), and so the R4
        flat-soil target (spec 429.9)."""
        self._check_clearance_target_value(self.config.thresholds.clearance_target_m)
        margin = self.config.slope_clearance_margin
        if margin.enable:
            self._check_clearance_target_value(
                self.config.thresholds.clearance_target_m + margin.margin_m
            )
        if margin.flat_soil_margin_m > 0.0:
            self._check_clearance_target_value(
                self.config.thresholds.clearance_target_m + margin.flat_soil_margin_m
            )

    @staticmethod
    def _check_clearance_target_value(clearance_target: float) -> None:
        worst_stroke = WORST_ACCEPTED_STROKE_M + WORST_STROKE_PER_CLEARANCE * (
            clearance_target - REFERENCE_CLEARANCE_M
        )
        stroke_limit = ENVELOPE_STROKE_MAX_M - CLEARANCE_RULE_STROKE_MARGIN_M
        # P5 / 65.3: c*_max = 50 + (684.8 - 642.2) / 1.005 mm = 92.39 mm, not rounded.
        max_clearance = (
            REFERENCE_CLEARANCE_M
            + (stroke_limit - WORST_ACCEPTED_STROKE_M) / WORST_STROKE_PER_CLEARANCE
        )
        if worst_stroke > stroke_limit:
            raise ValueError(
                f"clearance_target_m {clearance_target:.4f} m above {max_clearance * 1e3:.2f} mm: "
                f"worst accepted stroke {worst_stroke:.4f} m > {stroke_limit:.4f} m; rule A was "
                "derived for the 50 mm target, re-run the envelope (dynamics-expert "
                "run_target_envelope.py)"
            )

    def _new_run_state(self) -> _RunState:
        r8 = self.config.r8
        delay = r8.output_delay_periods
        history_length = 1 if r8.fast_relevel is None else r8.fast_relevel.rate_intervals + 1
        return _RunState(
            seal_band_N=self.config.initial_seal_band_N,
            phase=C2Phase.CHECK,
            rate_attitude_recent=deque(maxlen=self._rate_attitude_window_size),
            check_attitudes=deque(maxlen=self._check_window_size),
            requested_target=self.config.target.target,
            output_queue=deque(np.zeros(LEG_COUNT) for _ in range(delay)),
            load_estimate_history=deque(maxlen=history_length),
            soil=_SoilState(),
        )

    @classmethod
    def from_params(cls, params: Params, config: C2Config | None = None) -> C2Controller:
        """Controller for the machine described by ``params``.

        Args:
            params: Simulation parameters (YAML).
            config: Explicit setting, used unchanged; ``None`` = decided design values with
                ``output_ramp_time_s`` = YAML ``actuator.command_ramp_s`` (0 there means no
                actuator limit, so the controller ramp is turned off as well).
        """
        if config is None:
            command_ramp_s = params.actuator.command_ramp_s
            config = C2Config(output_ramp_time_s=command_ramp_s if command_ramp_s > 0.0 else None)
        return cls(C2Geometry.from_params(params), config)

    # --- Controller protocol ---

    @property
    def period_s(self) -> float:
        """Control period the gains and filters were discretised for (s)."""
        return self.config.period_s

    def reset(self) -> None:
        """Clear filters, integrators, phase and probe bookkeeping; request ``config.target``."""
        self._attitude.reset()
        self._completion_filter.reset()
        self._clearance_filter.reset()
        self._crawler_rule_force_filter.reset()
        if self._twist_load_filter is not None:
            self._twist_load_filter.reset()
        self._floor_estimator.reset()
        self._support_shadow.reset()
        self._standstill_gate.reset()
        self._pressures.reset()
        self._pressures.set_offset_allowance_N(self.config.pressure_offset_allowance_N)
        self._state = self._new_run_state()
        self._fallback_guard_log = None

    def update(self, measurements: Measurements) -> Command:
        """Leg speed command for the next period (design 14.3 order: read, filter, phase, ramp)."""
        state = self._state
        if self.config.diff_sink.enable:
            self._diff_sink_feed_gyro(measurements)
        reading = self._read(measurements)
        self._update_attitude_filters(measurements)
        if self.config.fault_reground.enable:
            self._record_reground_tilt()
        self._watch_oil_temperature(measurements)
        state.last_reading = reading
        state.guard_m_s = None
        state.completion_flags = None
        state.command_components = None
        state.output_limit_flags = _no_output_limits()
        phase_before = state.phase
        reanchor_stage_before = None if state.reanchor is None else state.reanchor.stage
        self._update_lifted_reapproach(reading)
        if self.config.liftoff_approach_slow.enable:
            self._liftoff_slow_state().has_level_step_run = False
        is_lock_start_b_on = self.config.lock_start_b.is_enabled
        if is_lock_start_b_on:
            guard_periods_before = self._lift_guard_period_count()
        leg_speeds = self._phase_command(reading)
        if self.config.liftoff_approach_slow.enable:
            self._finish_liftoff_slow_period(reading.t_s)
        if state.command_components is None:
            self._record_phase_path_command(leg_speeds)
        self._request_lock_tails(reading, phase_before, reanchor_stage_before)
        self._update_support_shadow(reading, phase_before)
        state.rate_attitude_recent.append(state.rate_attitude_rad)
        state.sample_count += 1
        if is_lock_start_b_on:
            leg_speeds = self._apply_lock_start_floors(
                reading, measurements, leg_speeds, guard_periods_before
            )
        slowed_speeds = self._slow_near_stroke_end(reading, leg_speeds)
        self._note_output_limit(OutputLimit.STROKE_END, leg_speeds, slowed_speeds)
        output = self._apply_output_ramp(slowed_speeds)
        if is_lock_start_b_on:
            self._lock_start_b_state().after_output(output)
        moving = output != 0.0
        state.last_nonzero_output_m_s = np.where(moving, output, state.last_nonzero_output_m_s)
        applied = self._delay_output(output)
        if np.any(applied != 0.0):
            state.last_nonzero_command_t_s = measurements.t_s
        state.applied_output_m_s = applied
        if self.config.loc_revoke.enable:
            # After the command (as the L1 wrapper): a revocation acts from the next period.
            self._watch_loc_revoke()
        if self.config.diff_sink.enable:
            self._diff_sink_after_update(measurements.t_s)
        self._clear_guard_soil_sign_without_loc(measurements.t_s)
        return Command(t_s=measurements.t_s, leg_speed_m_s=self._returned_speeds(applied))

    def _returned_speeds(self, applied: NDArray[np.float64]) -> NDArray[np.float64]:
        """The speeds handed to the plant. Clipping here only (user decision 2026-11-04): the
        increment limit, the output queue and the applied output keep the unclipped command,
        so a controller behind a clipping actuator runs as it did without this clip."""
        if not self.config.clip_returned_command:
            return applied
        max_speed = self.geometry.max_speed_m_s
        return np.clip(applied, -max_speed, max_speed)

    def _delay_output(self, output: NDArray[np.float64]) -> NDArray[np.float64]:
        """R8 output buffer: the command of ``d`` periods ago (zero speed before that)."""
        if self.config.r8.output_delay_periods == 0:
            return output
        queue = self._state.output_queue
        queue.append(output.copy())
        return queue.popleft()

    def extend_bound_Pa(self) -> NDArray[np.float64] | None:
        """The ③ bound ``p_hat + delta_m`` per leg of the last update
        (:meth:`TwoPressureMonitor.extend_bound_Pa`; None with the option off). Read only: the
        plant adapters compare it with the plant (``tension_premise.md`` 5.5)."""
        return self._pressures.extend_bound_Pa()

    def locked_model_bound_Pa(self) -> NDArray[np.float64]:
        """The monitor's ④ locked model bound per leg (NaN without an open lock stretch; read
        only, ``tension_premise.md`` 6.4)."""
        return self._pressures.locked_model_bound_Pa()

    def locked_model_bound_sources(self) -> list[str | None]:
        """Source of the ``M_j`` behind each leg's ④ bound (read only)."""
        return self._pressures.locked_model_bound_sources()

    def extend_bound_trace_row(self) -> dict[str, Any] | None:
        """③ revision 5 per-read trace of the last update
        (:meth:`TwoPressureMonitor.extend_bound_trace_row`; None otherwise). Read only."""
        return self._pressures.extend_bound_trace_row()

    def meta(self) -> dict[str, Any]:
        """Name, settings and current friction band (JSON-serialisable, new dict per call)."""
        geometry = self.geometry
        r8 = self.config.r8
        meta: dict[str, Any] = {
            "controller": C2_CONTROLLER_NAME,
            "design": DESIGN_SOURCE,
            "revision": R8_REVISION if r8.is_active else C2_REVISION,
            "period_s": self.config.period_s,
            # P-8: output delay, attitude read time (start IMU only), gain normalisation.
            "timing": {
                "d": r8.output_delay_periods,
                "late_imu": False,
                "delta_s": None,
                "imu_sample_period_s": r8.imu_sample_period_s,
            },
            "r8": r8.to_meta(),
            "twist_gain_stiffness": self._twist_gain_stiffness_meta(),
            "lifted_reapproach": [run.to_meta() for run in self._state.reapproach_history],
            "soil": self._soil_meta(),
            "fault_reground": self._fault_reground_meta(),
            "lift_stroke_guard": self._lift_stroke_guard_meta(),
            "twist_relax": self._twist_relax_meta(),
            "pre_loc_lift_pause": self._pre_loc_lift_pause_meta(),
            "liftoff_approach_slow": self._liftoff_approach_slow_meta(),
            "slope_clearance_margin": self._slope_clearance_margin_meta(),
            "liftoff_window_reapproach": self._liftoff_window_reapproach_meta(),
            "loc_revoke": self._loc_revoke_meta(),
            "diff_sink": self._diff_sink_meta(),
            "touch_twist_hold": self._touch_twist_hold_meta(),
            "touch_creep_latch": self._touch_creep_meta(),
            "locked_pressure_warning_note": (
                QUASI_STATIC_PRESSURE_NOTE if r8.is_instant_sampling else None
            ),
            "contact": str(self.config.contact),
            "initial_seal_band_N": self.config.initial_seal_band_N,
            "seal_band_N": self._state.seal_band_N,
            "output_ramp_time_s": self.config.output_ramp_time_s,
            "clip_returned_command": self.config.clip_returned_command,
            "gains": asdict(self.config.gains),
            "filters": asdict(self.config.filters),
            "thresholds": {
                key: list(value) if isinstance(value, tuple) else value
                for key, value in asdict(self.config.thresholds).items()
            },
            "probe": {key: str(value) if isinstance(value, StrEnum) else value
                      for key, value in asdict(self.config.probe).items()},
            # Spec 86.1 / 86.6 (return condition 1): the H4 direction next to the revision.
            "reanchor_direction": str(self.config.reanchor.direction),
            "reanchor": self._reanchor_meta(),
            "target": self._target_meta(),
            "floor_estimate_touch": (
                None
                if self._state.floor_estimate_touch is None
                else self._state.floor_estimate_touch.to_meta()
            ),
            "touch": {"dip_held_samples": list(self._state.touch_dip_held_samples)},
            "support_geometry": self._support_geometry_meta(),
            "is_geometry_valid": self._state.is_geometry_valid,
            "stationary_gate": self._standstill_gate.to_meta(),
            "rod_stroke_fallback": str(self.config.rod_stroke_fallback),
            "load_estimate": str(self.config.load_estimate),
            "two_pressure": self._pressures.meta(),
            "fallback_guard": [dict(stretch) for stretch in self._fallback_guard_log or []],
            "geometry_judge": {
                "settings": {**asdict(self.config.geometry_judge),
                             "mode": str(self.config.geometry_judge.mode)},
                "is_active": self._is_geometry_judge_active(),
                "triggers": list(self._state.support_triggers),
                "repeat_latched": sorted(self._state.support_repeat_latched),
            },
            "lock_tail": {**asdict(self.config.lock_tail),
                          "mode": str(self.config.lock_tail.mode),
                          "count": self._state.lock_tail_count},
            "probe_correction_sensitivity_N_m": (
                None
                if self.config.probe_correction_sensitivity_N_m is None
                else list(self.config.probe_correction_sensitivity_N_m)
            ),
            "zero_calibration": self._zero_calibration_meta(),
            "geometry": {
                "twist_vector": geometry.twist_vector.tolist(),
                "nominal_pad_stiffness_N_m": geometry.nominal_pad_stiffness_N_m,
                "F_min_N": geometry.F_min_N,
                "max_speed_m_s": geometry.max_speed_m_s,
                "stroke_max_m": geometry.stroke_max_m,
                "head_area_m2": geometry.head_area_m2.tolist(),
                "annulus_area_m2": geometry.annulus_area_m2.tolist(),
                "locked_force_limit_N": geometry.locked_force_limit_N.tolist(),
                "crawler_xy_box_m": [list(bounds) for bounds in CRAWLER_XY_BOX_M],
            },
        }
        if self.config.lock_start_b.is_enabled:  # edition 6: the key only with it on (P6-0)
            meta["lock_start_b"] = self._lock_start_b_meta()
        if self.config.probe_d6.is_enabled:  # edition 7: the key only with it on (P7-0)
            meta["probe_d6_settings"] = self.config.probe_d6.to_meta()
        return meta

    def _twist_gain_stiffness_meta(self) -> dict[str, Any]:
        """P-8 / P-R8-7: gain reference, raw and used scale, denominator, leg count."""
        state = self._state
        scale = self._twist_gain_scale()
        stiffness = self._twist_gain_stiffness_N_m()
        return {
            "reference": str(self.config.r8.twist_gain_reference),
            "measured_scale": state.twist_stiffness_scale,
            "raw_ratio": state.twist_stiffness_raw_ratio,
            "scale_in_use": 1.0 if scale is None else scale,
            "grounded_leg_count": state.twist_stiffness_leg_count,
            "denominator": STIFFNESS_SCALE_DENOMINATOR,
            "denominator_N_m": self.geometry.load_sensitivity_diag_N_m.tolist(),
            "stiffness_N_m": self.geometry.nominal_pad_stiffness_N_m
            if stiffness is None
            else stiffness,
        }

    def _zero_calibration_meta(self) -> dict[str, Any]:
        """E-3 / E-6: settings, the round-trip result, offsets and allowances in use."""
        calibration = self._state.zero_calibration
        return {
            "settings": self.config.zero_calibration.to_meta(),
            "is_active": self.config.zero_calibration.is_enabled,
            "result": None if calibration is None else calibration.to_meta(),
            "offsets_N": self._pressures.zero_offsets_N.tolist(),
            "pressure_offset_allowance_N": self._pressures.offset_allowance_N.tolist(),
            "calibration_oil_temperature_C": self._state.calibration_oil_temperature_C,
        }

    def _target_meta(self) -> dict[str, Any]:
        """T4: target, reference, code, ``(phi_c, theta_c)``, settings and every decision."""
        state = self._state
        settings = self.config.target

        def as_list(target: AttitudeTarget | None) -> list[float] | None:
            return None if target is None else [target.roll_rad, target.pitch_rad]

        crawler = state.crawler_attitude_rad
        return {
            "requested_at_start_rad": as_list(settings.target),
            "slope_limit_mode": str(settings.slope_limit_mode),
            "limits_rad": asdict(settings.limits),
            "acceptance": str(settings.acceptance),
            "check_time_s": settings.check_time_s,
            "check_average_s": settings.check_average_s,
            "check_quiet_after_motion_s": settings.check_quiet_after_motion_s,
            "check_attitude_source": (
                "raw_tilt" if self.config.r8.uses_raw_check_attitude else "filtered"
            ),
            "check_window": None if state.check_window is None else dict(state.check_window),
            "ramp_rad_s": [settings.roll_ramp_rate_rad_s, settings.pitch_ramp_rate_rad_s],
            "crawler_attitude_rad": None if crawler is None else list(crawler),
            "crawler_settle_map": settings.settle_map.to_meta(),
            "floor_estimate_rad": self._last_floor_estimate(),
            "gyro_bias_rad_s": None
            if state.gyro_bias_rad_s is None
            else list(state.gyro_bias_rad_s),
            "gyro_bias": self._gyro_bias_meta(),
            "target_rad": as_list(state.active_target),
            "reference_rad": as_list(state.reference),
            "code": None if state.target_code is None else str(state.target_code),
            "checks": [check.to_meta() for check in state.target_checks],
        }

    def _support_geometry_meta(self) -> dict[str, Any]:
        """GE1' shadow meta plus ``reference_source``.

        ``touch_only`` with the pressure judge (spec 44.4, R5-M): without a probe the refresh
        condition 'last probe four legs grounded' never holds, so the TOUCH-end reference stays
        for the whole run; otherwise the source of the current reference (``None`` before one).
        """
        meta = self._support_shadow.to_meta()
        reference = self._support_shadow.reference
        if self.config.contact is ContactJudge.PRESSURE:
            meta["reference_source"] = "touch_only"
        else:
            meta["reference_source"] = None if reference is None else reference.source
        return meta

    def _gyro_bias_meta(self) -> dict[str, Any]:
        """B1': settings, planned window ``T_b`` and the CHECK result (length, value, accepted)."""
        settings = self.config.target
        estimate = self._state.gyro_bias_estimate
        return {
            "settings": {
                "check_max_s": settings.check_max_s,
                "gyro_noise_std_rad_s": settings.gyro_noise_std_rad_s,
                "gyro_bias_target_std_rad_s": settings.gyro_bias_target_std_rad_s,
                "gyro_bias_max_rate_rms_rad_s": settings.gyro_bias_max_rate_rms_rad_s,
                "gyro_bias_max_rate_rms_window_s": settings.gyro_bias_max_rate_rms_window_s,
                "gyro_bias_max_rate_rms_cap_rad_s": settings.gyro_bias_max_rate_rms_cap_rad_s,
                "gyro_bias_plausible_rad_s": settings.gyro_bias_plausible_rad_s,
            },
            "window_s": self._gyro_bias_window_s,
            "motion_limit_rad_s": settings.gyro_bias_motion_limit_rad_s(self._gyro_bias_window_s),
            "result": None if estimate is None else estimate.to_meta(),
        }

    def _reanchor_meta(self) -> dict[str, Any]:
        """Re-anchoring settings and result (design 17.7 Q9)."""
        state = self._state
        run = state.reanchor
        return {
            "settings": {
                key: list(value) if isinstance(value, tuple) else value
                for key, value in asdict(self.config.reanchor).items()
            },
            "outcome": state.reanchor_outcome,
            "outcomes": list(state.reanchor_outcomes),
            "theta_crawler_rad": state.theta_crawler_rad,
            "anchor_pitch_rad": state.reanchor_anchor_pitch_rad,
            "stop_force_N": None if run is None else list(run.stop_force_N),
            "seal_band_used_N": None if run is None else run.seal_band_used_N,
            "stop_readings_N": (
                None
                if run is None
                else [{"leg": leg, "reading_N": force} for leg, force in run.stop_readings_N]
            ),
            "stop_predicted_readings_N": (
                None
                if run is None
                else [
                    {"leg": leg, "reading_N": force}
                    for leg, force in run.stop_predicted_readings_N
                ]
            ),
        }

    # --- diagnostics ---

    @property
    def computed_output_m_s(self) -> NDArray[np.float64]:
        """Leg speeds computed in the last period, before the output delay (P-R8-6, a copy).

        With ``d = 0`` this is the returned command; with ``d = 1`` it is output next period.
        """
        return self._state.previous_output_m_s.copy()

    @property
    def command_components_m_s(self) -> dict[str, NDArray[np.float64]]:
        """Parts of the command computed in the last period (P-R8-14, P-R8-15; copies).

        Names :data:`COMMAND_COMPONENT_NAMES` -> 4 leg speeds (m/s): ``attitude`` ``A [0, phi,
        theta]``, ``heave`` ``A [z, 0, 0]``, ``twist`` and ``guard`` (the twist-loop and F_min
        guard shares of ``n tau_dot``), ``reapproach`` (twist mode: ``n tau_dot_lift``; leg
        mode: the override minus the other parts on the lifted leg), ``touch_twist`` (C4: ``K
        (tau* - n^T (s - s_te)) n``, before its non-negative limit and rescale) and
        ``phase_path``. In a
        LEVEL period ``phase_path`` is zero; in any other period (CHECK zero calibration, TOUCH,
        PROBE, READY, REANCHOR, a lock tail, FAULT, ...) it holds that phase's command and the
        other parts are zero. Their sum is :attr:`raw_output_m_s` (to rounding). Empty before
        the first period.
        """
        components = self._state.command_components
        if components is None:
            return {}
        return {name: speeds.copy() for name, speeds in components.items()}

    @property
    def raw_output_m_s(self) -> NDArray[np.float64]:
        """Leg speeds of the last period before the :class:`OutputLimit` stages (P-R8-15, a copy).

        LEVEL: the unscaled command (leg-mode re-approach: the lifted leg at its override
        speed); other phases: the phase command before the REANCHOR stroke-end clip, the end
        slowdown and the increment limit or ramp. Where no stage acted
        (:attr:`output_limit_flags` all false) it equals :attr:`computed_output_m_s` to the
        rounding of ``u_prev + (u - u_prev)`` (last bit; exact without limit or ramp).
        """
        return self._state.raw_output_m_s.copy()

    @property
    def output_limit_flags(self) -> dict[str, NDArray[np.bool_]]:
        """Per :class:`OutputLimit` value, the legs that stage changed in the last period
        (P-R8-15, copies; all false before the first period). The output delay is not a
        stage: it is the gap between :attr:`computed_output_m_s` and the issued command."""
        return {name: legs.copy() for name, legs in self._state.output_limit_flags.items()}

    @property
    def phase(self) -> C2Phase:
        """Current phase."""
        return self._state.phase

    @property
    def seal_band_N(self) -> float:
        """Current seal-friction band ``F_band`` of the combined judge (N)."""
        return self._state.seal_band_N

    @property
    def filtered_attitude_rad(self) -> tuple[float, float]:
        """Roll and pitch after the 2nd-order attitude low-pass (rad)."""
        return self._state.roll_rad, self._state.pitch_rad

    @property
    def is_in_crawler_zone(self) -> bool:
        """Crawler-zone latch of LEVEL step 8 (R1): legs may not retract while it is on."""
        return self._state.in_crawler_zone

    @property
    def reanchor_outcome(self) -> str | None:
        """``None`` until decided or while running, then ``completed`` / ``aborted:*`` /
        ``skipped:*``."""
        return self._state.reanchor_outcome

    @property
    def events(self) -> tuple[C2Event, ...]:
        """Events of the run, oldest first."""
        return tuple(self._state.events)

    @property
    def reground_leg(self) -> int | None:
        """Leg (LEG_ORDER index) being re-grounded after a probe round, ``None`` otherwise."""
        reground = self._state.reground
        return None if reground is None else reground.leg

    @property
    def rate_attitude_rad(self) -> tuple[float, float]:
        """Bias-corrected gyro roll / pitch rate integrated since the run start (rad)."""
        return self._state.rate_attitude_rad

    @property
    def support_geometry(self) -> SupportGeometry | None:
        """Last GE1 shadow sample (``None`` before the floor normal is stored)."""
        return self._support_shadow.latest

    @property
    def is_geometry_valid(self) -> bool:
        """GE1'-c standstill gate of the last period (the shadow flags count only then)."""
        return self._state.is_geometry_valid

    @property
    def stationary_gate(self) -> StandstillGateState:
        """GE1'-c gate values of the last period (open flag, command-free time, rates)."""
        return self._standstill_gate.state()

    @property
    def gyro_bias_rad_s(self) -> tuple[float, float] | None:
        """Gyro roll / pitch bias removed since CHECK (``None`` = not removed)."""
        return self._state.gyro_bias_rad_s

    @property
    def gyro_bias_estimate(self) -> GyroBiasEstimate | None:
        """B1' result of CHECK: window, CHECK length, estimate and whether it was accepted."""
        return self._state.gyro_bias_estimate

    @property
    def probe_history(self) -> tuple[tuple[ProbeResult, ...], ...]:
        """Results of every completed probe round, oldest first."""
        return tuple(self._state.probe_history)

    @property
    def target(self) -> AttitudeTarget | None:
        """Accepted final target ``(phi_t, theta_t)``; ``None`` before acceptance or in IDLE."""
        return self._state.active_target

    @property
    def reference(self) -> AttitudeTarget | None:
        """Ramped reference ``(phi_r, theta_r)`` the attitude loop follows."""
        return self._state.reference

    @property
    def target_code(self) -> TargetCode | None:
        """Code of the last target decision."""
        return self._state.target_code

    @property
    def crawler_attitude_rad(self) -> tuple[float, float] | None:
        """``(phi_c, theta_c)`` measured in CHECK."""
        return self._state.crawler_attitude_rad

    @property
    def target_checks(self) -> tuple[TargetCheck, ...]:
        """Every target decision of the run, oldest first."""
        return tuple(self._state.target_checks)

    @property
    def load_bands(self) -> list[LoadBand] | None:
        """Friction-band verdict of the last readings (``None`` before the first update).

        With the R8 sample confirmation a leg is ABOVE / BELOW only after that many
        consecutive raw verdicts, AMBIGUOUS until then.
        """
        raw_bands = self._raw_load_bands()
        confirmation = self.config.r8.confirmation
        if raw_bands is None or not confirmation.is_active:
            return raw_bands
        state = self._state
        confirmed = []
        for band, above, below in zip(
            raw_bands, state.above_counts, state.below_counts, strict=True
        ):
            if band is LoadBand.ABOVE and above < confirmation.above_samples:
                band = LoadBand.AMBIGUOUS
            elif band is LoadBand.BELOW and below < confirmation.below_samples:
                band = LoadBand.AMBIGUOUS
            confirmed.append(band)
        return confirmed

    def _count_band_samples(self) -> None:
        """R8: consecutive raw ABOVE / BELOW verdicts per leg, updated every period."""
        raw_bands = self._raw_load_bands()
        if raw_bands is None or not self.config.r8.confirmation.is_active:
            return
        state = self._state
        is_above = np.array([band is LoadBand.ABOVE for band in raw_bands])
        is_below = np.array([band is LoadBand.BELOW for band in raw_bands])
        state.above_counts = np.where(is_above, state.above_counts + 1, 0)
        state.below_counts = np.where(is_below, state.below_counts + 1, 0)

    def _raw_load_bands(self) -> list[LoadBand] | None:
        """Friction-band verdict of the last reading alone."""
        forces = self._state.last_forces
        if forces is None:
            return None
        bands = self._leg_seal_bands_N()
        lower_bands = classify_load(forces.lower, bands, self.geometry.F_min_N)
        if forces.upper is forces.lower:
            return lower_bands
        # R6-P fallback: ABOVE from the lower bound, BELOW only from the upper bound.
        upper_bands = classify_load(forces.upper, bands, self.geometry.F_min_N)
        return [
            LoadBand.AMBIGUOUS
            if low is LoadBand.BELOW and high is not LoadBand.BELOW
            else low
            for low, high in zip(lower_bands, upper_bands, strict=True)
        ]

    # --- operator input ---

    def request_target(self, target: AttitudeTarget) -> TargetCheck:
        """Ask for a new roll / pitch target (operator setting, not a sensor input).

        READY: judged now with A0-A5 against the last readings; accepted -> the reference
        ramps to it and the run re-levels (REANCHOR re-armed, U3); rejected -> READY and the
        target stay, warning event. IDLE: CHECK restarts and judges it (``PENDING_CHECK``).
        Any other phase: ``REJ_BUSY``, nothing changes.
        """
        state = self._state
        if state.phase is C2Phase.IDLE:
            self._restart_check(target)
            return self._record_check(TargetCheck(target, None, TargetCode.PENDING_CHECK))
        if state.phase is not C2Phase.READY or state.last_reading is None:
            check = self._record_check(TargetCheck(target, None, TargetCode.REJ_BUSY))
            self._add_event(self._last_time_s(), str(TargetCode.REJ_BUSY), is_warning=True)
            return check
        return self._change_target_in_ready(target, state.last_reading)

    def request_probe(self) -> bool:
        """Ask for one more probe round from READY (test-bench / operator entry point).

        Spec rev. 39 205.3 "탐침 반복" episodes (P-S8-2). The controller never calls it, so a
        run without it is unchanged bit for bit. Accepted only in READY with the combined judge
        (the pressure judge has no probe) and no U67 lock tail pending: the next update runs a
        probe round as DONE -> PROBE does (P-R8-11 low-load abort, D5 band widen-only, P-5
        stiffness scale, then READY; a weak leg is re-grounded while the run's round count is
        below ``max_rounds``). Events ``probe_requested`` / ``probe_request_rejected:<phase>``.

        Returns:
            Whether the request was accepted.
        """
        state = self._state
        is_accepted = (
            state.phase is C2Phase.READY
            and self.config.contact is ContactJudge.COMBINED
            and not state.lock_tail_speeds
        )
        if not is_accepted:
            reason = state.phase.value if state.phase is not C2Phase.READY else "busy"
            self._add_event(self._last_time_s(), f"probe_request_rejected:{reason}",
                            is_warning=True)
            return False
        self._add_event(self._last_time_s(), "probe_requested")
        state.phase = C2Phase.PROBE
        state.probe_round = None
        state.reground = None
        return True

    def restore_liftoff_confirmation(self, restored: RestoredLiftoff) -> None:
        """Mark the S-1 lift-off as confirmed in a run state that has no soil state yet.

        Merge compatibility rule (user decision 2026-10-26, control option (다)): a branch
        pickled by the controller before the soil response is restored with the soil
        response on. Its run state has no LOC, so DONE would be refused and the next
        crawler-zone release would start the soil mode. The caller judges the LOC offline
        from the base record and hands it over here. The S-3 bias stays zero, so the
        restored state commands what a soil-on run from the start would have commanded.

        Args:
            restored: Lift-off values judged on the base record.

        Raises:
            ValueError: The soil response is off, the soil state has already confirmed the
                lift-off or entered the soil mode, or ``c_min(t_P)`` is outside the S-3 dead
                zone or (anchor on) below the LOC anchor dead zone (that run would carry a
                corner bias).
        """
        settings = self.config.soil
        if not settings.enable:
            raise ValueError("restore_liftoff_confirmation needs the soil response on")
        soil = self._soil_state()
        if soil.is_liftoff_confirmed or soil.is_soil_mode:
            raise ValueError(
                "restore_liftoff_confirmation needs a soil state without LOC and soil mode, "
                f"got loc={soil.is_liftoff_confirmed} soil_mode={soil.is_soil_mode}"
            )
        if restored.clearance_at_plateau_start_m > settings.corner_bias_deadzone_m:
            raise ValueError(
                f"c_min(t_P) {restored.clearance_at_plateau_start_m:.4f} m is above the S-3 dead "
                f"zone {settings.corner_bias_deadzone_m:.4f} m: the corner bias is not restored"
            )
        c_min_m = restored.clearance_at_plateau_start_m
        if settings.loc_anchor_enable and c_min_m < -settings.loc_anchor_deadzone_m:
            raise ValueError(
                f"c_min(t_P) {c_min_m:.4f} m is below the LOC anchor dead zone "
                f"-{settings.loc_anchor_deadzone_m:.4f} m: the anchor bias is not restored"
            )
        soil.is_liftoff_confirmed = True
        soil.plateau_start_s = float(restored.plateau_start_s)
        soil.liftoff_s = float(restored.liftoff_s)
        soil.weight_estimate_N = float(restored.weight_estimate_N)
        soil.weight_ratio = soil.weight_estimate_N / self._reference_weight_N()
        soil.clearance_at_plateau_start_m = float(restored.clearance_at_plateau_start_m)
        soil.clearance_at_liftoff_m = float(restored.clearance_at_liftoff_m)
        soil.corner_bias_m = np.zeros(LEG_COUNT)
        soil.restored_from = restored.source
        self._add_event(self._last_time_s(), f"{SOIL_EVENT_STATE_RESTORED}:{restored.source}")

    # --- input and filters ---

    def _read(self, measurements: Measurements) -> _Reading:
        state = self._state
        forces = self._pressures.read(
            measurements.t_s,
            np.asarray(measurements.head_pressure_Pa),
            measurements.rod_pressure_Pa,
            state.applied_output_m_s,  # what the legs do now (d = 0: the last output)
            state.phase is C2Phase.READY,
            self._leg_seal_bands_N(),
            stroke_m=measurements.stroke_m,  # P-S8-11 ③ stroke check only (off by default)
            imu_specific_force_z_m_s2=_last_imu_specific_force_z_m_s2(measurements),
            is_crawler_lifted=self._is_crawler_lifted_for_d1(),
            imu_gyro_rad_s=measurements.imu_angular_rate_samples_rad_s,  # lever term
            r5_fallback_ratios=self._r5_fallback_ratio_choice(),
            seal_friction_sum_N=self._seal_friction_sum_N(),
        )
        if self.config.fault_reground.enable:
            self._record_fault_reground_sample(measurements, forces)
        self._take_pressure_events(measurements.t_s)
        force = forces.nominal
        motor_stroke = np.array(measurements.stroke_m)
        if measurements.stroke_corrected_m is not None:
            rod_stroke = np.array(measurements.stroke_corrected_m)
        else:
            rod_stroke = self._rod_stroke_without_sensor(motor_stroke, force)
        # R1 (14.3): P_bar runs in every phase so that it is settled when LEVEL starts.
        force_lowpass = self._crawler_rule_force_filter.update(force)
        state.last_cylinder_force_N = force
        state.last_forces = forces
        self._count_band_samples()
        if self.config.r8.fast_relevel is not None:
            state.load_estimate_history.append(self._load_estimate_N(forces.lower))
        return _Reading(
            measurements.t_s,
            force,
            rod_stroke,
            motor_stroke,
            force_lowpass,
            forces.lower,
            forces.upper,
            forces.head_only,
        )

    def _take_pressure_events(self, t_s: float) -> None:
        """R6-P monitor events; a head-side fault stops the run (FAULT, U45), or first
        re-grounds the lifted legs (FAULT_REGROUND, P-S8-24) when that is on."""
        for name, is_warning in self._pressures.pop_events():
            self._add_event(t_s, name, is_warning=is_warning)
        state = self._state
        fault_legs = self._pressures.head_fault_legs
        if not fault_legs or state.phase in (C2Phase.FAULT, C2Phase.FAULT_REGROUND):
            return
        if self._starts_fault_reground(t_s, fault_legs):
            state.phase = C2Phase.FAULT_REGROUND
            return
        state.phase = C2Phase.FAULT

    def _is_crawler_lifted_for_d1(self) -> bool:
        """Whether D1'' may judge this period (P-S8-23 ②, spec rev. 64 322.1): with the soil
        response on, the LOC and no suspected crawler re-contact; otherwise the phase rule
        (:data:`CRAWLER_LIFTED_PHASES`)."""
        if not self.config.soil.enable:
            return self._state.phase in CRAWLER_LIFTED_PHASES
        if not self._is_liftoff_confirmed():
            return False
        return not self._pressures.is_crawler_recontact_suspected

    def _seal_friction_sum_N(self) -> float:
        """``sum F_s,i`` of the last probe round (re-contact threshold, 322.2); 0 before one."""
        history = self._state.probe_history
        if not history:
            return 0.0
        return float(sum(max(result.seal_friction_estimate_N, 0.0) for result in history[-1]))

    def _leg_seal_bands_N(self) -> NDArray[np.float64]:
        """``F_band`` per leg (U65: at least 13 kN on a rod-side fallback leg)."""
        return self._pressures.leg_seal_bands_N(self._state.seal_band_N)

    def _rod_stroke_without_sensor(
        self, motor_stroke_m: NDArray[np.float64], cylinder_force_N: NDArray[np.float64]
    ) -> NDArray[np.float64]:
        """Rod stroke ``s - F / k_oil`` for a reading without ``stroke_corrected_m``.

        L1 lumps the oil column and the series parts below the piston into one pad stiffness
        split at ``e_op`` (``1 / k_oil(e_op) + 1 / k_s = 1 / k_n``); ``k_oil(e)`` at another
        extension breaks that split by more than 0.5 mm per 50 kN beyond about 0.10 m from
        ``e_op`` (dynamics-expert), so the L1 default keeps ``k_oil(e_op)``.
        """
        fallback = self.config.rod_stroke_fallback
        geometry = self.geometry
        if fallback is RodStrokeFallback.REQUIRED:
            raise ValueError(
                "Measurements.stroke_corrected_m is missing and rod_stroke_fallback is 'required'"
            )
        if fallback is RodStrokeFallback.STROKE_OIL_COLUMN:
            oil_stiffness = geometry.oil_stiffness_N_m(motor_stroke_m)
        else:
            clearance_m = self._clearance_target_m()
            oil_stiffness = geometry.oil_stiffness_N_m(geometry.operating_extension_m(clearance_m))
        return motor_stroke_m - cylinder_force_N / oil_stiffness

    def _filtered_attitude(self, measurements: Measurements) -> AttitudeEstimate:
        """Attitude low-pass on the period mean, or (R8 P-3) on every IMU-rate sample."""
        if self.config.r8.imu_sample_period_s is None:
            estimate = self._attitude.update(measurements.t_s, measurements.specific_force_m_s2)
            self._state.period_mean_raw_tilt_rad = (estimate.roll_raw_rad, estimate.pitch_raw_rad)
            return estimate
        samples = measurements.imu_specific_force_samples_m_s2
        if samples is None:
            raise ValueError(
                "r8.imu_sample_period_s is set: Measurements.imu_specific_force_samples_m_s2 "
                "must carry the IMU-rate samples of the period (spec 139 P-3)"
            )
        sample_period_s = self.config.r8.imu_sample_period_s
        raw_tilts = self._state.period_raw_tilts
        raw_tilts.clear()
        last_index = len(samples) - 1
        for index, sample in enumerate(samples):
            # The last sample of the period closes at t_s (runner box averages, P-3).
            sample_t_s = measurements.t_s - (last_index - index) * sample_period_s
            estimate = self._attitude.update(sample_t_s, sample)
            raw_tilts.append(_RawTilt(sample_t_s, estimate.roll_raw_rad, estimate.pitch_raw_rad))
        return estimate

    def _update_attitude_filters(self, measurements: Measurements) -> None:
        estimate = self._filtered_attitude(measurements)
        completion = self._completion_filter.update([estimate.roll_rad, estimate.pitch_rad])
        state = self._state
        state.roll_rad, state.pitch_rad = estimate.roll_rad, estimate.pitch_rad
        state.completion_roll_rad, state.completion_pitch_rad = map(float, completion)
        # The accelerometer tilt carries the apparent tilt of the rocking (0.3-0.5 deg at C1
        # during a probe in the reduced model, against a 0.024 deg probe response); the gyro
        # does not see it. Sensor axes = body axes, small angles: roll / pitch rate = omega_x, y.
        # Spec P3: the gyro bias (and in the field the earth rate) measured in CHECK is removed.
        roll_rate, pitch_rate = (float(rate) for rate in measurements.angular_rate_rad_s[:2])
        state.gyro_rate_rad_s = (roll_rate, pitch_rate)
        roll_bias, pitch_bias = state.gyro_bias_rad_s or (0.0, 0.0)
        previous_roll, previous_pitch = state.rate_attitude_rad
        period_s = self.config.period_s
        state.rate_attitude_rad = (
            previous_roll + (roll_rate - roll_bias) * period_s,
            previous_pitch + (pitch_rate - pitch_bias) * period_s,
        )
        if self.config.soil.enable:
            self._record_settle_tilt()

    def _target_rad(self) -> tuple[float, float]:
        """Final target ``(phi_t, theta_t)``; level while none is accepted."""
        target = self._state.active_target
        if target is None:
            return 0.0, 0.0
        return target.roll_rad, target.pitch_rad

    def _reference_rad(self) -> tuple[float, float]:
        """Ramped reference ``(phi_r, theta_r)`` (T1); level while none is accepted."""
        reference = self._state.reference
        if reference is None:
            return 0.0, 0.0
        return reference.roll_rad, reference.pitch_rad

    def _completion_deviation_rad(self) -> float:
        """Largest completion-filtered roll / pitch deviation from the active target."""
        state = self._state
        target_roll, target_pitch = self._target_rad()
        return max(
            abs(state.completion_roll_rad - target_roll),
            abs(state.completion_pitch_rad - target_pitch),
        )

    def _load_estimate_N(self, cylinder_force_N: NDArray[np.float64]) -> NDArray[np.float64]:
        """Lower load estimate of the readings (pass ``cylinder_force_lower_N``)."""
        if self.config.contact is ContactJudge.PRESSURE:
            return cylinder_force_N
        return cylinder_force_N - self._leg_seal_bands_N()

    def _zero_speeds(self) -> NDArray[np.float64]:
        return np.zeros(LEG_COUNT)

    # --- phases ---

    def _phase_command(self, reading: _Reading) -> NDArray[np.float64]:
        if self._state.phase is C2Phase.CHECK:
            calibration_speeds = self._zero_calibration_step(reading)
            if not self._check_step(reading):
                return calibration_speeds
        phase = self._state.phase
        if phase is C2Phase.TOUCH:
            return self._touch(reading)
        if phase in (C2Phase.FAULT, C2Phase.IDLE):
            return self._zero_speeds()
        if phase is C2Phase.FAULT_REGROUND:
            return self._fault_reground_step(reading)
        tail_speeds = self._lock_tail_step(reading.t_s)
        if tail_speeds is not None:
            return tail_speeds  # U62: the phase waits for the tail and its settle
        self._advance_reference()
        if phase is C2Phase.REANCHOR:
            reanchor_speeds = self._reanchor_step(reading)
            self._record_phase_path_command(reanchor_speeds)
            clipped_speeds = self._clip_at_stroke_ends(reading, reanchor_speeds)
            self._note_output_limit(OutputLimit.STROKE_END, reanchor_speeds, clipped_speeds)
            return clipped_speeds
        is_reanchor_at_done = not self._is_reanchor_after_probe()
        if phase is C2Phase.DONE and is_reanchor_at_done and not self._is_reanchor_decided():
            # Decided before the re-level check, as the reduced model the design verified.
            skip_reason = self._reanchor_skip_reason(reading)
            if skip_reason is None:
                return self._start_reanchor(reading)
            self._skip_reanchor(reading.t_s, skip_reason)
        if phase is not C2Phase.LEVEL:
            held = self._hold_probe_or_relevel(reading)
            if held is not None:
                return held
        return self._level(reading)

    def _touch(self, reading: _Reading) -> NDArray[np.float64]:
        """Extend each leg until its load holds above the touchdown level (14.4, R1).

        A leg latches as touched once the load condition has held without a break for
        ``touch_hold_s``; a break drops the candidate. Touched and candidate legs stop, a leg
        that has seen the load once approaches at ``touch_approach_speed_fraction`` of ``v_max``
        and the others extend at ``v_max``. With K-2 (``touch_creep_latch.enable``) the latch and
        the speeds of :meth:`_touch_creep_speeds` replace these. All legs touched -> LEVEL.
        """
        state = self._state
        thresholds = self.config.thresholds
        if self.config.touch_twist_hold.enable:
            self._record_touch_twist_load(reading)
        touch_level = thresholds.touch_load_factor * self.geometry.F_min_N
        touchdown_load_N = self._touchdown_load_N(reading)
        bears_touch_load = touchdown_load_N >= touch_level
        was_touched = state.touched.copy()
        if self.config.touch_creep_latch.enable:
            leg_speeds = self._touch_creep_speeds(reading, touchdown_load_N, bears_touch_load)
            self._record_touch_latches(reading, was_touched)
        else:
            leg_speeds = self._touch_hold_speeds(reading, bears_touch_load, was_touched)
        if state.touched.all():
            state.phase = C2Phase.LEVEL
            self._clear_lift_guard_latch()
            self._clear_twist_relax()
            state.theta_crawler_rad = state.pitch_rad
            state.reanchor_anchor_pitch_rad = state.pitch_rad
            state.roll_integral = 0.0
            state.pitch_integral = 0.0
            self._record_floor_estimate(reading.t_s)
            if self.config.touch_twist_hold.enable:
                self._start_touch_twist_hold(reading)
        return leg_speeds

    def _touch_hold_speeds(
        self,
        reading: _Reading,
        bears_touch_load: NDArray[np.bool_],
        was_touched: NDArray[np.bool_],
    ) -> NDArray[np.float64]:
        """The TOUCH latch with the ``touch_hold_s`` hold (R1, P-S8-27) and its leg speeds."""
        state = self._state
        is_waiting = self._update_touch_latches(bears_touch_load, reading.t_s)
        self._record_touch_latches(reading, was_touched)
        self._update_touch_seen(bears_touch_load)
        max_speed = self.geometry.max_speed_m_s
        approach_speed = np.where(
            state.touch_seen,
            self.config.thresholds.touch_approach_speed_fraction * max_speed,
            self._free_extension_speeds(reading),
        )
        return np.where(state.touched | is_waiting, 0.0, approach_speed)

    def _record_touch_latches(self, reading: _Reading, was_touched: NDArray[np.bool_]) -> None:
        """X9: the floor estimator records every leg latched in this period."""
        state = self._state
        for leg in np.flatnonzero(state.touched & ~was_touched):
            self._floor_estimator.record_latch(
                int(leg),
                reading.t_s,
                float(reading.rod_stroke_m[leg]),
                (state.roll_rad, state.pitch_rad),
            )

    def _touch_creep_speeds(
        self,
        reading: _Reading,
        touchdown_load_N: NDArray[np.float64],
        bears_touch_load: NDArray[np.bool_],
    ) -> NDArray[np.float64]:
        """K-2: latch on the load window or the stroke cap; creep after ``touch_seen``.

        The order of the hold path: the latch looks at the legs ``touch_seen`` held before this
        sample, then ``touch_seen`` takes this sample, and the speeds use the updated
        ``touch_seen`` (so the sample that sets it already commands the creep; the first
        touchdown sample of the combined judge, which needs two in a row, keeps the approach
        speed and does not stop). Touched legs stop.
        """
        state = self._state
        self._record_touch_creep_loads(touchdown_load_N)
        for leg in np.flatnonzero(state.touch_seen & ~state.touched):
            self._latch_touch_creep_leg_if_due(int(leg), reading)
        self._update_touch_seen(bears_touch_load)
        self._record_touch_creep_seen_strokes(reading)
        creep_speed = self.config.touch_creep_latch.creep_frac * self.geometry.max_speed_m_s
        approach_speed = np.where(
            state.touch_seen, creep_speed, self._free_extension_speeds(reading)
        )
        return np.where(state.touched, 0.0, approach_speed)

    def _record_touch_creep_loads(self, touchdown_load_N: NDArray[np.float64]) -> None:
        """K-2: keep the last ``latch_window`` touchdown loads per leg (this sample included;
        samples before ``touch_seen`` too)."""
        state = self._state
        window = self.config.touch_creep_latch.latch_window
        loads_N = []
        for leg, leg_loads_N in enumerate(state.touch_creep_loads_N):
            loads_N.append((*leg_loads_N, float(touchdown_load_N[leg]))[-window:])
        state.touch_creep_loads_N = tuple(loads_N)

    def _record_touch_creep_seen_strokes(self, reading: _Reading) -> None:
        """K-2: the motor stroke of each leg on the sample its ``touch_seen`` was set (K2-4)."""
        state = self._state
        seen_strokes_m = list(state.touch_creep_seen_strokes_m)
        for leg in range(LEG_COUNT):
            if state.touch_seen[leg] and seen_strokes_m[leg] is None:
                seen_strokes_m[leg] = float(reading.motor_stroke_m[leg])
        state.touch_creep_seen_strokes_m = tuple(seen_strokes_m)

    def _latch_touch_creep_leg_if_due(self, leg: int, reading: _Reading) -> None:
        """K-2: latch ``leg`` when its load window holds or its creep reached the stroke cap."""
        state = self._state
        settings = self.config.touch_creep_latch
        F_min_N = self.geometry.F_min_N
        window_mean_N, window_min_N = self._touch_creep_window_stats(leg)
        is_load_held = (
            window_mean_N >= settings.latch_mean_factor * F_min_N
            and window_min_N >= settings.latch_min_factor * F_min_N
        )
        seen_stroke_m = state.touch_creep_seen_strokes_m[leg]
        assert seen_stroke_m is not None  # recorded on the touch_seen sample
        creep_travel_m = float(reading.motor_stroke_m[leg]) - seen_stroke_m
        is_capped = creep_travel_m >= settings.cap_m - TOUCH_CREEP_CAP_SLACK_M
        if not (is_load_held or is_capped):
            return
        reason = (
            TouchCreepLatchReason.LOAD_WINDOW if is_load_held
            else TouchCreepLatchReason.STROKE_CAP
        )
        self._add_event(reading.t_s, f"{TOUCH_CREEP_LATCH_EVENT}:{LEG_ORDER[leg]}")
        if reason is TouchCreepLatchReason.STROKE_CAP:
            self._add_event(reading.t_s, f"{TOUCH_CREEP_CAP_EVENT}:{LEG_ORDER[leg]}")
        state.touched[leg] = True
        latch = _TouchCreepLatch(
            leg, reading.t_s, reason, window_mean_N, window_min_N, creep_travel_m
        )
        state.touch_creep_latches = (*state.touch_creep_latches, latch)

    def _touch_creep_window_stats(self, leg: int) -> tuple[float, float]:
        """``(mean, min)`` of the leg's touchdown-load window; ``-inf`` both while not full."""
        loads_N = self._state.touch_creep_loads_N[leg]
        if len(loads_N) < self.config.touch_creep_latch.latch_window:
            return -math.inf, -math.inf
        return float(np.mean(loads_N)), float(min(loads_N))

    def _touch_creep_meta(self) -> dict[str, Any]:
        state = self._state
        return {
            "settings": asdict(self.config.touch_creep_latch),
            "seen_strokes_m": list(state.touch_creep_seen_strokes_m),
            "latches": [latch.to_meta() for latch in state.touch_creep_latches],
        }

    def _free_extension_speeds(self, reading: _Reading) -> NDArray[np.float64] | float:
        """Speed of a leg that has not seen its touch load: ``v_max``, or (R-2) the touch-window
        speed once its motor stroke is within the window of the level-floor touch extension."""
        r8 = self.config.r8
        max_speed = self.geometry.max_speed_m_s
        if r8.touch_window_m is None:
            return max_speed
        window_start_m = self._touch_extension_m - r8.touch_window_m
        is_in_window = reading.motor_stroke_m >= window_start_m
        return np.where(is_in_window, r8.touch_window_speed_fraction * max_speed, max_speed)

    def _record_floor_estimate(self, t_s: float) -> None:
        """X9: shadow floor estimate (B) at the end of TOUCH; meta and an event only."""
        estimate = self._floor_estimator.estimate(self.config.target.limits)
        self._state.floor_estimate_touch = estimate
        if estimate is not None:
            self._add_event(t_s, "floor_estimate_touch")

    def _update_support_shadow(self, reading: _Reading, phase_before: C2Phase) -> None:
        """GE1' (spec 37.3, 38): reference at TOUCH end, gate, conditional refresh, sample.

        The pads are rotated with the filtered attitude, whose lag reads as false pad heights
        while the body turns (spec 32.1); the standstill gate keeps those samples out of the
        flags. Shadow only: nothing here feeds back into a phase or a command.
        """
        state = self._state
        is_touch_end = phase_before is C2Phase.TOUCH and state.phase is not C2Phase.TOUCH
        if is_touch_end:
            estimate = state.floor_estimate_touch
            normal = None if estimate is None else floor_normal(estimate.floor_rad)
            self._store_support_reference(reading, "touch", normal)
        is_geometry_valid = self._update_standstill_gate(reading.t_s)
        self._refresh_support_reference(reading, phase_before, is_geometry_valid)
        self._refresh_load_reference(reading, phase_before, is_geometry_valid)
        newly_held = self._support_shadow.update(
            reading.t_s,
            (state.roll_rad, state.pitch_rad),
            reading.rod_stroke_m,
            reading.cylinder_force_N,
            is_geometry_valid,
        )
        for condition in newly_held:
            self._add_event(reading.t_s, _shadow_event_name(condition))
        self._act_on_support_change(reading, newly_held)

    def _store_support_reference(
        self, reading: _Reading, source: str, normal: NDArray[np.float64] | None = None
    ) -> None:
        state = self._state
        state.support_reference_loads_N = np.array(reading.cylinder_force_N, dtype=float)
        if source == str(C2Phase.READY):
            state.is_ready_reference_refreshed = True
        self._support_shadow.store_reference(
            reading.t_s,
            (state.roll_rad, state.pitch_rad),
            reading.rod_stroke_m,
            reading.cylinder_force_N,
            source,
            normal,
        )

    def _update_standstill_gate(self, t_s: float) -> bool:
        """GE1'-c: bias-removed gyro rates, command-free time and phase -> ``is_geometry_valid``.

        The command of period ``k`` acts until ``t_k + T``, so the command-free time at ``t`` is
        ``t - t_last_nonzero - T``.
        """
        state = self._state
        roll_bias, pitch_bias = state.gyro_bias_rad_s or (0.0, 0.0)
        roll_rate, pitch_rate = state.gyro_rate_rad_s
        last_command_s = state.last_nonzero_command_t_s
        zero_command_s = (
            math.inf if last_command_s is None else t_s - last_command_s - self.config.period_s
        )
        state.is_geometry_valid = self._standstill_gate.update(
            t_s,
            (roll_rate - roll_bias, pitch_rate - pitch_bias),
            zero_command_s,
            state.phase in GEOMETRY_GATE_PHASES,
        )
        return state.is_geometry_valid

    def _refresh_support_reference(
        self, reading: _Reading, phase_before: C2Phase, is_geometry_valid: bool
    ) -> None:
        """GE1'-b: a DONE / READY stay refreshes the reference once, on the first period with
        the gate open, and only after a probe round with four grounded legs and nothing to
        re-ground; otherwise the previous reference stays."""
        state = self._state
        if state.phase not in REFERENCE_UPDATE_PHASES:
            state.is_reference_update_pending = False
            return
        if state.phase is not phase_before:
            state.is_reference_update_pending = True
            if state.phase is C2Phase.READY:
                state.is_ready_reference_refreshed = False
        can_refresh = is_geometry_valid and state.does_last_probe_accept_support
        if state.is_reference_update_pending and can_refresh:
            self._store_support_reference(reading, str(state.phase))
            state.is_reference_update_pending = False

    def _refresh_load_reference(
        self, reading: _Reading, phase_before: C2Phase, is_geometry_valid: bool
    ) -> None:
        """Spec 110.1: the load baseline of P-4 D5 and E-5, apart from the GE1' reference.

        Every DONE / READY entry suspends the old baseline; the first period of the stay with
        the GE1'-c gate open and every leg command zero for ``load_reference_settle_s`` stores
        a new one. No probe condition (a run without probes stores it too), never at the
        TOUCH end, and not while a U67 lock tail is pending (it would move the legs next).
        The monitor stores the mean over ``load_reference_mean_s`` (spec 120); the store time
        does not depend on it.
        """
        state = self._state
        if state.phase not in REFERENCE_UPDATE_PHASES:
            state.is_load_reference_pending = False
            return
        if state.phase is not phase_before:
            state.is_load_reference_pending = True
            self._pressures.suspend_load_reference()
        settle_s = self.config.two_pressure.load_reference_settle_s
        is_command_free = self._pressures.command_free_s >= settle_s - 1e-9
        is_settled = is_command_free and not state.lock_tail_speeds
        if state.is_load_reference_pending and is_geometry_valid and is_settled:
            self._pressures.store_load_reference(
                reading.t_s, reading.cylinder_force_N, str(state.phase)
            )
            state.is_load_reference_pending = False

    def _last_floor_estimate(self) -> list[float] | None:
        checks = self._state.target_checks
        floors = [check.floor_estimate_rad for check in checks if check.floor_estimate_rad]
        return list(floors[-1]) if floors else None

    def _update_touch_latches(
        self, bears_touch_load: NDArray[np.bool_], t_s: float
    ) -> NDArray[np.bool_]:
        """Latch legs whose touchdown load held ``touch_hold_s``; return the waiting candidates.

        A sample below the level drops the candidate, unless the leg is a ``touch_seen``
        candidate within ``touch_hold_dip_samples`` dips in a row (P-S8-27): then it keeps the
        candidate and waits. ``touch_seen`` is the one of the previous sample.
        """
        state = self._state
        hold_s = self.config.thresholds.touch_hold_s
        is_waiting = np.zeros(LEG_COUNT, dtype=bool)
        dip_counts = list(state.touch_dip_counts)
        for leg in range(LEG_COUNT):
            if state.touched[leg]:
                continue
            if not bears_touch_load[leg]:
                if self._holds_touch_dip(leg, dip_counts, t_s):
                    is_waiting[leg] = True
                    continue
                state.touch_candidate_since_s[leg] = None
                dip_counts[leg] = 0
                continue
            dip_counts[leg] = 0
            since_s = state.touch_candidate_since_s[leg]
            if since_s is None:
                since_s = state.touch_candidate_since_s[leg] = t_s
            if t_s - since_s >= hold_s - TOUCH_HOLD_SLACK_S:
                state.touched[leg] = True
            else:
                is_waiting[leg] = True
        state.touch_dip_counts = tuple(dip_counts)
        return is_waiting

    def _holds_touch_dip(self, leg: int, dip_counts: list[int], t_s: float) -> bool:
        """P-S8-27: count a dip of a ``touch_seen`` candidate and say whether it is held.

        ``dip_counts`` is updated in place; the first held dip of a leg records
        ``INFO_TOUCH_DIP_HELD:<leg>``.
        """
        state = self._state
        is_seen_candidate = (
            state.touch_seen[leg] and state.touch_candidate_since_s[leg] is not None
        )
        if not is_seen_candidate:
            return False
        if dip_counts[leg] >= self.config.r8.touch_hold_dip_samples:
            return False
        dip_counts[leg] += 1
        held_samples = list(state.touch_dip_held_samples)
        if held_samples[leg] == 0:
            self._add_event(t_s, f"INFO_TOUCH_DIP_HELD:{LEG_ORDER[leg]}")
        held_samples[leg] += 1
        state.touch_dip_held_samples = tuple(held_samples)
        return True

    def _update_touch_seen(self, bears_touch_load: NDArray[np.bool_]) -> None:
        """Latch ``touch_seen`` after ``touch_seen_samples`` touchdown-load samples in a row
        (combined judge; the pressure judge keeps the one-sample latch)."""
        state = self._state
        state.touch_load_counts = np.where(bears_touch_load, state.touch_load_counts + 1, 0)
        required_samples = 1
        if self.config.contact is not ContactJudge.PRESSURE:
            required_samples = self.config.r8.touch_seen_samples
        state.touch_seen |= state.touch_load_counts >= required_samples

    def _touchdown_load_N(self, reading: _Reading) -> NDArray[np.float64]:
        if self.config.contact is ContactJudge.PRESSURE:
            return reading.cylinder_force_N
        if self.config.r8.touch_free_air_min_travel_m is None:
            return self._touchdown_load_from_touch_entry_N(reading)
        return self._touchdown_load_from_moving_samples_N(reading)

    def _touchdown_load_from_moving_samples_N(self, reading: _Reading) -> NDArray[np.float64]:
        """P-S8-6 (spec rev. 43 213.3.1, U-S8-11): free-air reference from moving samples.

        With ``d = 1`` the first TOUCH samples still hold the CHECK end, where the seal
        friction acts in the retracting direction (-F_s - m g). A median over them makes the
        friction reversal of the first moving sample (2 F_s) look like touchdown load, which
        latched front legs in the air at F_s 8 kN. Only samples whose motor stroke has
        advanced ``touch_free_air_min_travel_m`` since TOUCH entry enter the reference, for
        ``free_air_window_s`` from the leg's first such sample; a leg with fewer than
        ``touch_free_air_min_samples`` of them is not judged (``-inf``).
        """
        state = self._state
        r8 = self.config.r8
        if state.touch_entry_motor_stroke_m is None:
            state.touch_entry_motor_stroke_m = reading.motor_stroke_m.copy()
        travel_m = reading.motor_stroke_m - state.touch_entry_motor_stroke_m
        has_moved = travel_m >= r8.touch_free_air_min_travel_m
        touch_sample = state.sample_count - state.touch_start_sample
        window_s = self.config.thresholds.free_air_window_s
        rod_weight = self._touch_rod_weight_N()
        free_air = np.full(LEG_COUNT, np.nan)
        touchdown_load = np.full(LEG_COUNT, -np.inf)
        for leg in range(LEG_COUNT):
            readings = state.free_air_moving_readings_N[leg]
            if has_moved[leg]:
                first_sample = state.free_air_first_moving_sample[leg]
                if first_sample is None:
                    first_sample = state.free_air_first_moving_sample[leg] = touch_sample
                # As the R7 window: moving sample m closes at (m + 1) T.
                if (touch_sample - first_sample + 1) * self.config.period_s < window_s:
                    readings.append(float(reading.cylinder_force_N[leg]))
            if len(readings) < r8.touch_free_air_min_samples:
                continue
            free_air[leg] = np.median(readings)
            touchdown_load[leg] = reading.cylinder_force_N[leg] - free_air[leg] - rod_weight[leg]
        cap_excess_N = r8.touch_free_air_cap_excess_N
        if cap_excess_N is not None:
            touchdown_load = self._cap_free_air_reference(
                reading, cap_excess_N, free_air, touchdown_load
            )
        state.free_air_force_N = free_air
        return touchdown_load

    def _cap_free_air_reference(
        self,
        reading: _Reading,
        cap_excess_N: Sequence[float],
        free_air_N: NDArray[np.float64],
        touchdown_load_N: NDArray[np.float64],
    ) -> NDArray[np.float64]:
        """P-S8-26 (spec rev. 67 344.3): cut the free-air reference at ``m_rod g + F_s,cap``.

        A moving airborne leg reads at most ``m_rod g + F_s``; a larger median means the
        leg carried ground load inside the window (grounded before TOUCH), which would keep
        its touchdown load below the threshold while it lifts the machine. ``free_air_N`` is
        updated in place to the reference used.
        """
        state = self._state
        rod_weight = self._touch_rod_weight_N()
        cap_N = rod_weight + np.asarray(cap_excess_N, dtype=float)
        capped_load = touchdown_load_N.copy()
        for leg in range(LEG_COUNT):
            # NaN (a leg not judged yet) compares False and stays uncapped.
            if not free_air_N[leg] > cap_N[leg]:
                continue
            free_air_N[leg] = cap_N[leg]
            capped_load[leg] = reading.cylinder_force_N[leg] - cap_N[leg] - rod_weight[leg]
            if leg not in state.free_air_capped_legs:
                state.free_air_capped_legs = state.free_air_capped_legs | {leg}
                self._add_event(reading.t_s, f"INFO_TOUCH_FREE_AIR_CAPPED:{LEG_ORDER[leg]}")
        return capped_load

    def _touch_rod_weight_N(self) -> NDArray[np.float64]:
        """Per-leg ``m_rod g`` from the YAML (front 1047 N, rear 718 N); the scalar threshold
        when the geometry has none (tests)."""
        if self.geometry.rod_weight_N is None:
            return np.full(LEG_COUNT, self.config.thresholds.rod_weight_N)
        return np.asarray(self.geometry.rod_weight_N, dtype=float)

    def _touchdown_load_from_touch_entry_N(self, reading: _Reading) -> NDArray[np.float64]:
        """R7 rule: free-air reference = running median of every TOUCH sample of the window."""
        state = self._state
        # The first sample closes the first control period, so sample k ends at (k + 1) T;
        # counted from TOUCH entry (after CHECK).
        touch_sample = state.sample_count - state.touch_start_sample
        sample_end_s = (touch_sample + 1) * self.config.period_s
        if sample_end_s < self.config.thresholds.free_air_window_s:
            state.free_air_readings.append(reading.cylinder_force_N.copy())
            state.free_air_force_N = np.median(np.array(state.free_air_readings), axis=0)
        # The free-air reading holds the seal-friction offset of the extending leg.
        rod_weight = self.config.thresholds.rod_weight_N
        return reading.cylinder_force_N - state.free_air_force_N - rod_weight

    def _hold_probe_or_relevel(self, reading: _Reading) -> NDArray[np.float64] | None:
        """DONE / PROBE / READY (14.6); ``None`` when a trigger sends the run back to LEVEL."""
        state = self._state
        if self._needs_relevel(reading):
            self._start_relevel()
            return None
        if state.phase is C2Phase.DONE:
            # H5a: the trim after a completed REANCHOR needs no second probe (spec 22.2).
            if self.config.contact is ContactJudge.PRESSURE or state.skips_probe_after_reanchor:
                state.skips_probe_after_reanchor = False
                state.phase = C2Phase.READY
                return self._zero_speeds()
            state.phase = C2Phase.PROBE
        if state.phase is C2Phase.PROBE:
            return self._probe_step(reading)
        self._report_locked_pressure(reading)
        return self._zero_speeds()

    def _report_locked_pressure(self, reading: _Reading) -> None:
        """READY (legs locked): warn once per leg above the locked limit less the sensor margin
        (E-4: 345 bar for 350 bar) and, when set, above the 300 bar pre-warning."""
        state = self._state
        thresholds = self.config.thresholds
        head_area = self.geometry.head_area_m2
        limit_N = self.geometry.locked_force_limit_N
        if thresholds.locked_pressure_warning_margin_Pa:
            limit_N = limit_N - thresholds.locked_pressure_warning_margin_Pa * head_area
        over_limit = reading.head_only_force_N > limit_N
        for leg in np.flatnonzero(over_limit):
            if leg in state.locked_pressure_reported:
                continue
            state.locked_pressure_reported.add(int(leg))
            self._add_event(
                reading.t_s, f"locked_pressure_over_limit:{LEG_ORDER[leg]}", is_warning=True
            )
        prewarning_Pa = thresholds.locked_pressure_prewarning_Pa
        if prewarning_Pa is None:
            return
        for leg in np.flatnonzero(reading.head_only_force_N > prewarning_Pa * head_area):
            name = f"locked_pressure_prewarning:{LEG_ORDER[leg]}"
            if not any(event.name == name for event in state.events):
                self._add_event(reading.t_s, name, is_warning=True)

    def _needs_relevel(self, reading: _Reading) -> bool:
        state = self._state
        thresholds = self.config.thresholds
        if self._completion_deviation_rad() > thresholds.relevel_attitude_rad:
            return True
        if not self._is_low_load_watched():
            state.relevel_low_count = 0
            return self._relevels_for_reapproach(reading.t_s)
        relevel_level_N = self.geometry.F_min_N + thresholds.relevel_load_margin_N
        probed_leg = self._probed_leg()
        predicted_leg = self._leg_falling_below(relevel_level_N, reading.t_s, probed_leg)
        if predicted_leg is not None:
            self._note_probe_abort(reading.t_s, predicted_leg)
            if self.config.lock_start_b.has_event_rules:
                self._start_event_order(predicted_leg, reading)
            return True
        loads = self._load_estimate_N(reading.cylinder_force_lower_N)
        if probed_leg is not None:
            loads = loads.copy()  # the pressure judge returns the reading itself
            loads[probed_leg] = math.inf  # the probe unloads its own leg on purpose
        lowest_leg = int(np.argmin(loads))
        is_low = float(loads[lowest_leg]) < relevel_level_N
        state.relevel_low_count = state.relevel_low_count + 1 if is_low else 0
        if state.relevel_low_count < self.config.r8.confirmation.relevel_samples:
            return self._relevels_for_reapproach(reading.t_s)
        self._note_probe_abort(reading.t_s, lowest_leg)
        return True

    def _is_low_load_watched(self) -> bool:
        """P5 / R-5 watch: READY, and PROBE with P-R8-11, once the machine is lifted."""
        state = self._state
        if not state.is_lifted:
            return False
        if state.phase is C2Phase.READY:
            return True
        return state.phase is C2Phase.PROBE and self.config.r8.probe_abort_on_low_load

    def _probed_leg(self) -> int | None:
        """P-R8-11: the leg the probe (or its re-ground step) moves now; ``None`` outside PROBE
        or before the round has started."""
        state = self._state
        if state.phase is not C2Phase.PROBE:
            return None
        if state.reground is not None:
            return state.reground.leg
        probe_round = state.probe_round
        if probe_round is None or probe_round.is_finished:
            return None
        return probe_round.leg

    def _note_probe_abort(self, t_s: float, leg: int) -> None:
        """P-R8-11 event when the low-load re-level stops a probe (spec 163.1)."""
        if self._state.phase is C2Phase.PROBE:
            self._add_event(t_s, f"probe_aborted_low_load:{LEG_ORDER[leg]}", is_warning=True)

    def _leg_falling_below(
        self, relevel_level_N: float, t_s: float, excluded_leg: int | None
    ) -> int | None:
        """R-5: the leg falling fast whose predicted estimate is lowest below P5, or ``None``.

        The prediction horizon is ``fast_relevel.horizon_periods`` (``None`` = ``1 + d``).
        ``excluded_leg`` (the probed leg) is not watched. With ``fallback_slope =
        "nominal_gap"`` the fall of a qualifying fallback leg is ``D`` (P-S8-22, spec 302.2).
        """
        settings = self.config.r8.fast_relevel
        history = self._state.load_estimate_history
        if settings is None or len(history) < settings.rate_intervals + 1:
            return None
        oldest, previous, latest = history[0], history[-2], history[-1]
        drop_per_period = (oldest - latest) / settings.rate_intervals
        horizon_periods = settings.horizon_periods
        if horizon_periods is None:
            horizon_periods = 1 + self.config.r8.output_delay_periods
        if settings.uses_fallback_slope:
            drop_per_period = self._fallback_slope_drops(
                drop_per_period, horizon_periods, t_s, excluded_leg
            )
        predicted = latest - drop_per_period * horizon_periods
        is_fast = drop_per_period / self.config.period_s > settings.rate_threshold_N_s
        is_falling_now = previous > latest
        triggered = is_fast & is_falling_now & (predicted < relevel_level_N)
        if excluded_leg is not None:
            triggered[excluded_leg] = False
        if not triggered.any():
            return None
        leg = int(np.argmin(np.where(triggered, predicted, np.inf)))
        self._add_event(t_s, f"relevel_predicted:{LEG_ORDER[leg]}", is_warning=True)
        return leg

    def _r5_fallback_ratio_choice(self) -> FallbackRatioChoice | None:
        settings = self.config.r8.fast_relevel
        return None if settings is None else settings.fallback_ratio_choice()

    def _fallback_slope_drops(
        self,
        drop_per_period: NDArray[np.float64],
        horizon_periods: int,
        t_s: float,
        excluded_leg: int | None,
    ) -> NDArray[np.float64]:
        """P-S8-22: :func:`fallback_slope_drops` on the monitor's inputs, with its reports as
        ``INFO_R5_FALLBACK_SLOPE`` events."""
        inputs_by_leg = [self._pressures.r5_fallback_inputs(leg) for leg in range(LEG_COUNT)]
        drops, reports = fallback_slope_drops(
            drop_per_period, inputs_by_leg, self.config.r8.fast_relevel, horizon_periods,
            self.config.period_s, excluded_leg,
        )
        for report in reports:
            self._add_event(t_s, report.event_name)
        return drops

    def _start_relevel(self) -> None:
        """Back to LEVEL keeping the integrators; probe bookkeeping restarts.

        H5a: a re-level probes again before READY, even right after a REANCHOR trim.
        """
        state = self._state
        state.phase = C2Phase.LEVEL
        state.complete_since_s = None
        state.probe_round = None
        state.reground = None
        state.skips_probe_after_reanchor = False
        state.relevel_low_count = 0
        self._clear_lift_guard_latch()
        self._clear_twist_relax()

    # --- lifted-leg re-approach (P-R8-12 leg mode, P-R8-13 twist mode) ---

    def _update_lifted_reapproach(self, reading: _Reading) -> None:
        """Re-approach bookkeeping of one period, before the phase command (spec 172.1, 174.4).

        Ends the re-approaches that held the exit level long enough or reached their travel
        limit, then starts one on a touched leg whose lower load estimate has stayed below the
        lift-off level for the confirmation samples (with ``single_leg`` only while none is
        active). Off, or outside the watched phases, nothing starts.
        """
        settings = self.config.r8.lifted_reapproach
        if not settings.enable:
            return
        state = self._state
        if state.phase not in REAPPROACH_PHASES or not state.is_lifted:
            for leg in list(state.active_reapproaches):
                self._end_reapproach(leg, reading, f"phase:{state.phase}")
            state.reapproach_low_counts[:] = 0
            state.reapproach_strong_counts = NO_REAPPROACH_STRONG_COUNTS
            return
        loads = self._load_estimate_N(reading.cylinder_force_lower_N)
        self._end_finished_reapproaches(reading, loads, settings)
        self._start_reapproaches(reading, loads, settings)

    def _end_finished_reapproaches(
        self,
        reading: _Reading,
        loads_N: NDArray[np.float64],
        settings: LiftedReapproachSettings,
    ) -> None:
        state = self._state
        min_load_N = self.geometry.F_min_N
        exit_level_N = min_load_N + settings.exit_margin_N
        for leg, run in list(state.active_reapproaches.items()):
            travel = float(reading.motor_stroke_m[leg]) - run.start_motor_stroke_m
            if loads_N[leg] >= exit_level_N:
                run.exit_samples_seen += 1
            else:
                run.exit_samples_seen = 0
            required_samples = settings.exit_samples
            if settings.short_run_s is not None:  # edition 8 H3' (spec v8 3.7)
                required_samples = settings.exit_samples_of(reading.t_s, run.start_s,
                                                            run.is_retrigger)
                self._note_exit_test(run, reading, loads_N, required_samples, settings)
            if run.exit_samples_seen >= required_samples:
                self._end_reapproach(leg, reading, "contact")
                self._add_event(reading.t_s, f"leg_reapproach_contact:{LEG_ORDER[leg]}")
                if self.config.lock_start_b.is_enabled:
                    self._end_event_order_on_contact(leg, reading.t_s)
            elif travel > settings.max_travel_m or settings.has_run_too_long(
                reading.t_s, run.start_s
            ):
                self._end_reapproach(leg, reading, "no_contact")
                state.is_reapproach_armed[leg] = False
                self._add_event(
                    reading.t_s,
                    f"WARN_LEG_REAPPROACH_NO_CONTACT:{LEG_ORDER[leg]}",
                    is_warning=True,
                )
        # A leg left on the guard path after a failed re-approach is watched again once it
        # bears F_min, so a deep sink does not restart the same 40 mm search every period.
        state.is_reapproach_armed |= loads_N >= min_load_N

    @staticmethod
    def _note_exit_test(
        run: _Reapproach,
        reading: _Reading,
        loads_N: NDArray[np.float64],
        required_samples: int,
        settings: LiftedReapproachSettings,
    ) -> None:
        """Edition 8 Y8-8 record of one exit test (H3' on; the commands do not read it)."""
        run.exit_required_samples = required_samples
        seen = run.exit_samples_seen
        if settings.exit_samples <= seen < required_samples:
            run.short_run_extended = True
        if seen >= settings.exit_samples and run.ordinary_end_s is None:
            run.ordinary_end_s = float(reading.t_s)
        if seen >= required_samples:
            diagonal = DIAGONAL_PARTNER_LEG[run.leg]
            run.handover_diagonal_load_N = float(loads_N[diagonal])

    def _start_reapproaches(
        self,
        reading: _Reading,
        loads_N: NDArray[np.float64],
        settings: LiftedReapproachSettings,
    ) -> None:
        state = self._state
        lift_off_level_N = settings.load_fraction_of_F_min * self.geometry.F_min_N
        required_samples = settings.samples or self.config.r8.confirmation.relevel_samples
        probed_leg = self._probed_leg()  # the probe unloads its own leg on purpose
        strong_counts = list(state.reapproach_strong_counts)
        for leg in range(LEG_COUNT):
            is_another_leg_active = settings.single_leg and bool(state.active_reapproaches)
            is_watched = (
                state.touched[leg]
                and state.is_reapproach_armed[leg]
                and leg not in state.active_reapproaches
                and leg != probed_leg
                and not is_another_leg_active
            )
            if not is_watched or loads_N[leg] >= lift_off_level_N:
                state.reapproach_low_counts[leg] = 0
                strong_counts[leg] = 0
                continue
            state.reapproach_low_counts[leg] += 1
            is_strong = loads_N[leg] < settings.opposite_strong_level_N
            strong_counts[leg] = strong_counts[leg] + 1 if is_strong else 0
            leg_required_samples = self._reapproach_required_samples(leg, required_samples)
            if state.reapproach_low_counts[leg] < leg_required_samples:
                continue
            if self._defers_reapproach(leg, reading.t_s, strong_counts[leg], settings):
                # The low count keeps rising while a start is deferred, so it equals the
                # requirement only on the first sample of a deferred stretch.
                if state.reapproach_low_counts[leg] == leg_required_samples:
                    self._add_event(reading.t_s, self._deferred_event_name(leg, reading.t_s))
                continue
            if state.reapproach_low_counts[leg] < required_samples:  # B2 (spec 3.3) record
                self._lock_start_b_state().note_early_start(leg, reading.t_s)
            state.reapproach_low_counts[leg] = 0
            strong_counts[leg] = 0
            self._begin_reapproach(leg, reading, settings)
        state.reapproach_strong_counts = tuple(strong_counts)

    def _defers_reapproach(
        self, leg: int, t_s: float, strong_count: int, settings: LiftedReapproachSettings
    ) -> bool:
        """P-S8-16 RT 1 (spec rev. 52 228.3): an other-diagonal start inside the opposite
        window waits for ``opposite_strong_samples`` samples below the strong level. K1: a
        re-trigger waits for ``retrigger_samples`` low samples."""
        if self._is_retrigger_waiting(leg, t_s, settings):
            return True
        state = self._state
        leg_sign = float(np.sign(self.geometry.twist_vector[leg]))
        needs_confirmation = settings.needs_strong_confirmation(
            t_s, state.reapproach_last_end_s, state.reapproach_last_sign, leg_sign
        )
        return needs_confirmation and strong_count < settings.opposite_strong_samples

    def _is_retrigger_waiting(
        self, leg: int, t_s: float, settings: LiftedReapproachSettings
    ) -> bool:
        state = self._state
        if state.reapproach_low_counts[leg] >= settings.retrigger_samples:
            return False
        return settings.is_retrigger(t_s, state.reapproach_last_end_s)

    def _deferred_event_name(self, leg: int, t_s: float) -> str:
        """``leg_reapproach_deferred:<leg>``, with ``:retrigger`` when K1 is what defers it."""
        name = f"{REAPPROACH_DEFERRED_EVENT}:{LEG_ORDER[leg]}"
        if self._is_retrigger_waiting(leg, t_s, self.config.r8.lifted_reapproach):
            return f"{name}:{REAPPROACH_DEFERRED_RETRIGGER_REASON}"
        return name

    def _begin_reapproach(
        self, leg: int, reading: _Reading, settings: LiftedReapproachSettings
    ) -> None:
        state = self._state
        run = _Reapproach(
            leg,
            reading.t_s,
            float(reading.motor_stroke_m[leg]),
            settings.mode,
            is_retrigger=settings.is_retrigger(reading.t_s, state.reapproach_last_end_s),
        )
        state.active_reapproaches[leg] = run
        state.reapproach_history.append(run)
        self._add_event(reading.t_s, f"leg_reapproach_start:{LEG_ORDER[leg]}", is_warning=True)

    def _end_reapproach(self, leg: int, reading: _Reading, outcome: str) -> None:
        state = self._state
        run = state.active_reapproaches.pop(leg)
        run.end_s = reading.t_s
        run.travel_m = float(reading.motor_stroke_m[leg]) - run.start_motor_stroke_m
        run.outcome = outcome
        # P-S8-16: the re-trigger and other-diagonal windows count from here.
        state.reapproach_last_end_s = reading.t_s
        state.reapproach_last_sign = float(np.sign(self.geometry.twist_vector[leg]))

    def _reapproach_speed_factor(self, leg: int) -> float:
        """P-S8-16 RT 2: ``retrigger_speed_factor`` for a re-trigger run, else 1; times the
        P-S8-30 ``reapproach_speed_factor`` inside the pre-LOC window."""
        if not self._state.active_reapproaches[leg].is_retrigger:
            factor = 1.0
        else:
            factor = self.config.r8.lifted_reapproach.retrigger_speed_factor
        pause_settings = self.config.pre_loc_lift_pause
        if pause_settings.enable and self._is_in_pre_loc_window():
            return factor * pause_settings.reapproach_speed_factor
        return factor

    def _reapproaching_legs(self) -> NDArray[np.bool_]:
        legs = np.zeros(LEG_COUNT, dtype=bool)
        legs[list(self._state.active_reapproaches)] = True
        return legs

    def _relevels_for_reapproach(self, t_s: float) -> bool:
        """DONE / PROBE / READY with an active re-approach go back to LEVEL (spec 172.1: the
        transition of P5 and R-5); a probe stop is reported as P-R8-11 does."""
        active_legs = sorted(self._state.active_reapproaches)
        if not active_legs:
            return False
        self._note_probe_abort(t_s, active_legs[0])
        return True

    def _apply_reapproach_speeds(
        self, leg_speeds: NDArray[np.float64], reapproaching: NDArray[np.bool_]
    ) -> NDArray[np.float64]:
        """Leg mode: the re-approaching legs extend at ``speed_fraction v_max``; the others keep
        theirs. Twist mode: unchanged (the re-approach is in ``tau_dot``)."""
        settings = self.config.r8.lifted_reapproach
        if not reapproaching.any() or settings.mode is ReapproachMode.TWIST:
            return leg_speeds
        speeds = leg_speeds.copy()
        speeds[reapproaching] = self._leg_mode_reapproach_speeds()
        # The override is part of the raw command (P-R8-15): the stages it replaces on the
        # lifted legs did not limit them.
        flags = self._state.output_limit_flags
        for limit in (OutputLimit.SPEED_SCALE, OutputLimit.CRAWLER_RULE):
            flags[limit.value] = flags[limit.value] & ~reapproaching
        return speeds

    def _leg_mode_reapproach_speeds(self) -> NDArray[np.float64]:
        """Leg mode: the speed of each re-approaching leg in leg order, ``speed_fraction
        v_max`` times the P-S8-16 factor on a re-trigger run."""
        speed_fraction = self.config.r8.lifted_reapproach.speed_fraction
        legs = sorted(self._state.active_reapproaches)
        fractions = [speed_fraction * self._reapproach_speed_factor(leg) for leg in legs]
        return np.array(fractions) * self.geometry.max_speed_m_s

    def _reapproach_twist_rate(self, reading: _Reading) -> float:
        """Twist mode ``tau_dot_lift = sign(n_j) f v_max / max|n|`` toward the lifted leg ``j``
        (spec 174.4), or zero while a grounded leg this twist retracts reads below ``F_min +
        protect_margin_N`` (lower estimate). A re-trigger run (P-S8-16 RT 2) is slowed by
        ``retrigger_speed_factor``.

        Only the retracted legs (``sign(n_i) != sign(n_j)``, FR and RL for RR) are protected:
        the twist unloads them. The diagonal leg is extended, so its load rises; its rocking
        lift-off (spec 173.1) zeroing ``tau_dot`` would delay the re-contact (reduced plant:
        RR first contact 1.01 -> 1.72 s).
        """
        state = self._state
        lifted_leg = min(state.active_reapproaches)  # single_leg: the only one
        twist_rate = self._lift_twist_rate(reading, lifted_leg)
        if twist_rate is None:
            state.active_reapproaches[lifted_leg].protected_periods += 1
            return 0.0
        # P-S8-16 RT 2: after the protection test; 1.0 (exact) on a first run.
        return twist_rate * self._reapproach_speed_factor(lifted_leg)

    def _lift_twist_rate(self, reading: _Reading, lifted_leg: int) -> float | None:
        """``tau_dot_lift`` toward ``lifted_leg`` before the speed factor, or None while a
        protected grounded leg reads below ``F_min + protect_margin_N`` (shared by the
        re-approach and the edition 6 B3 pre-twist)."""
        settings = self.config.r8.lifted_reapproach
        twist = self.geometry.twist_vector
        loads = self._load_estimate_N(reading.cylinder_force_lower_N)
        is_protected = self._state.touched & (np.sign(twist) != np.sign(twist[lifted_leg]))
        protect_level_N = self.geometry.F_min_N + settings.protect_margin_N
        if np.any(loads[is_protected] < protect_level_N):
            return None
        fastest_leg_speed = settings.twist_speed_fraction * self.geometry.max_speed_m_s
        return math.copysign(1.0, twist[lifted_leg]) * fastest_leg_speed / float(
            np.max(np.abs(twist))
        )

    # --- FAULT_REGROUND (P-S8-24, spec rev. 64 323) ---

    def _record_fault_reground_sample(
        self, measurements: Measurements, forces: PressureForces
    ) -> None:
        """Keep the readings FAULT_REGROUND looks back on and the lock pressures of cue (b)."""
        state = self._state
        settings = self.config.fault_reground
        if state.fault_reground_history is None:
            longest_s = max(settings.target_window_s, settings.faulty_contact_window_s)
            length = max(1, round(longest_s / self.config.period_s))
            state.fault_reground_history = deque(maxlen=length)
        rod = measurements.rod_pressure_Pa
        rod_Pa = None if rod is None else np.array(rod, dtype=float)
        state.fault_reground_history.append(
            RegroundSample(
                t_s=float(measurements.t_s),
                load_reading_N=np.array(forces.nominal, dtype=float),
                load_estimate_N=np.array(self._load_estimate_N(forces.lower), dtype=float),
                rod_pressure_Pa=rod_Pa,
                motor_stroke_m=np.array(measurements.stroke_m, dtype=float),
                imu_f_z_m_s2=self._pressures.imu_specific_force_z_m_s2,
            )
        )
        self._update_leg_lock_pressures(np.asarray(measurements.head_pressure_Pa), rod_Pa)

    def _update_leg_lock_pressures(
        self, head_Pa: NDArray[np.float64], rod_Pa: NDArray[np.float64] | None
    ) -> None:
        """(head, rod) of the first sample with the leg's acting command zero; a move clears
        it. ASSUMPTION: the one sample at the lock stands for ``p_h,lock`` of 323.3 (b)."""
        state = self._state
        if state.leg_lock_pressures_Pa is None:
            state.leg_lock_pressures_Pa = [None] * LEG_COUNT
        locks = state.leg_lock_pressures_Pa
        for leg in range(LEG_COUNT):
            if state.applied_output_m_s[leg] != 0.0:
                locks[leg] = None
            elif locks[leg] is None and rod_Pa is not None:
                locks[leg] = (float(head_Pa[leg]), float(rod_Pa[leg]))

    def _starts_fault_reground(self, t_s: float, fault_legs: list[int]) -> bool:
        """Spec 323.2 entry: on, from a lifted phase, one faulty leg and at least one target.
        A run without a target is still recorded (meta) and stops as FAULT does."""
        settings = self.config.fault_reground
        state = self._state
        if not settings.enable or state.phase not in FAULT_REGROUND_ENTRY_PHASES:
            return False
        if len(fault_legs) != 1 or not state.fault_reground_history:
            return False  # two sensors at once: no frozen reading to trust, stop at once
        run = self._new_fault_reground_run(t_s, tuple(fault_legs))
        state.fault_reground = run
        if not run.targets:
            run.end_s, run.end_reason = t_s, RegroundEnd.NO_TARGET
            return False
        self._pressures.hold_head_readings(list(fault_legs))
        legs = ",".join(LEG_ORDER[target.leg] for target in run.targets)
        self._add_event(t_s, f"{fault_reground.START_EVENT}:{legs}", is_warning=True)
        return True

    def _new_fault_reground_run(
        self, t_s: float, fault_legs: tuple[int, ...]
    ) -> FaultRegroundRun:
        """323.3: healthy legs lifted on the last samples (lowest load first), then the faulty
        leg when one of its cues holds; protected = the other healthy legs (323.9 ④)."""
        settings = self.config.fault_reground
        history = self._state.fault_reground_history
        assert history is not None
        window = fault_reground.window_samples(
            history, settings.target_window_s, self.config.period_s
        )
        residuals_m = self._plane_cue_values_m()
        latest_loads_N = window[-1].load_estimate_N
        healthy_legs = [leg for leg in range(LEG_COUNT) if leg not in fault_legs]
        targets = [
            self._reground_target(leg, (RegroundCue.LOWER_BOUND,), residuals_m)
            for leg in sorted(healthy_legs, key=lambda leg: latest_loads_N[leg])
            if self._is_healthy_leg_lifted(leg)
        ]
        cue_values = {}
        for leg in fault_legs:
            cues, cue_values[LEG_ORDER[leg]] = self._faulty_leg_cues(window, leg, residuals_m)
            if cues:
                targets.append(self._reground_target(leg, cues, residuals_m, is_faulty=True))
        target_legs = {target.leg for target in targets}
        protected = tuple(leg for leg in healthy_legs if leg not in target_legs)
        return FaultRegroundRun(
            fault_s=float(t_s),
            fault_legs=fault_legs,
            targets=targets,
            protected_legs=protected,
            faulty_cue_values=cue_values,
        )

    def _is_healthy_leg_lifted(self, leg: int) -> bool:
        """323.3: lower load estimate below the level on the last ``healthy_lifted_samples``."""
        settings = self.config.fault_reground
        history = list(self._state.fault_reground_history or [])
        recent = history[-settings.healthy_lifted_samples:]
        if len(recent) < settings.healthy_lifted_samples:
            return False
        return all(
            sample.load_estimate_N[leg] < settings.healthy_lifted_level_N for sample in recent
        )

    def _faulty_leg_cues(
        self,
        window: list[RegroundSample],
        leg: int,
        residuals_m: NDArray[np.float64] | None,
    ) -> tuple[tuple[str, ...], dict[str, Any]]:
        """323.3 cues (a) Newton, (b) rod-side rise, (c) plane residual or scaled gap
        (:meth:`_plane_cue_values_m`), (d) own readings before the fault (rev. 65 332.3, when
        on), and their values."""
        settings = self.config.fault_reground
        newton_N = None
        mass_kg = self._pressures.d1_imu_mass_kg()
        if mass_kg is not None and self._is_crawler_lifted_for_d1():
            newton_N = fault_reground.newton_leg_load_N(window, leg, mass_kg)
        rise_Pa, rise_limit_Pa = self._lock_rod_rise_Pa(window, leg)
        plane_m = None if residuals_m is None else float(residuals_m[leg])
        cues = []
        if newton_N is not None and newton_N < self.geometry.F_min_N:
            cues.append(RegroundCue.NEWTON)
        if rise_Pa is not None and rise_limit_Pa is not None and rise_Pa >= rise_limit_Pa:
            cues.append(RegroundCue.ROD_RISE)
        if plane_m is not None and plane_m > settings.plane_cue_threshold_m:
            cues.append(RegroundCue.PLANE)
        plane_key = "plane_gap_m" if settings.plane_gap_scaled else "plane_residual_m"
        values = {
            "newton_load_N": newton_N,
            "mass_kg": mass_kg,
            "rod_rise_Pa": rise_Pa,
            "rod_rise_limit_Pa": rise_limit_Pa,
            plane_key: plane_m,
        }
        if settings.own_pre_fault_cue:
            history = self._state.fault_reground_history or deque()
            pre_fault_N = fault_reground.pre_fault_load_estimates_N(
                history, leg, settings.healthy_lifted_samples
            )
            values["own_pre_fault_N"] = pre_fault_N
            if self._is_lifted_before_fault(pre_fault_N):
                cues.append(RegroundCue.OWN_PRE_FAULT)
        return tuple(str(cue) for cue in cues), values

    def _is_lifted_before_fault(self, pre_fault_N: list[float]) -> bool:
        """Cue (d): every one of the ``healthy_lifted_samples`` readings before the fault sample
        below the healthy lifted level (the healthy-leg rule on the valid readings)."""
        settings = self.config.fault_reground
        if len(pre_fault_N) < settings.healthy_lifted_samples:
            return False
        return all(load_N < settings.healthy_lifted_level_N for load_N in pre_fault_N)

    def _plane_cue_values_m(self) -> NDArray[np.float64] | None:
        """Per-leg value of cue (c) and of the gap estimate: the scaled gap
        ``Delta r_i / (I - P)_ii`` (``plane_gap_scaled``, rev. 65 332.3) or the plane residual
        change (rev. 64)."""
        if self.config.fault_reground.plane_gap_scaled:
            return self._support_shadow.leg_gap_estimates_m()
        return self._support_shadow.leg_residual_changes_m()

    def _lock_rod_rise_Pa(
        self, window: list[RegroundSample], leg: int
    ) -> tuple[float | None, float | None]:
        """323.3 (b): (mean rod reading over the window minus its lock value,
        ``0.5 R_lb(s) p_h,lock``); ``(None, None)`` without a valid rod sensor or lock."""
        locks = self._state.leg_lock_pressures_Pa
        lock = None if locks is None else locks[leg]
        rods = [sample.rod_pressure_Pa for sample in window]
        if lock is None or leg in self._pressures.fallback_legs or any(r is None for r in rods):
            return None, None
        head_lock_Pa, rod_lock_Pa = lock
        stroke_m = float(window[-1].motor_stroke_m[leg])
        ratio = fault_reground.ratio_lower_bound(stroke_m, self.geometry.stroke_max_m)
        rise_Pa = float(np.mean([rod[leg] for rod in rods])) - rod_lock_Pa
        limit_Pa = self.config.fault_reground.faulty_rod_rise_fraction * ratio * head_lock_Pa
        return rise_Pa, limit_Pa

    def _reground_target(
        self,
        leg: int,
        cues: tuple[str, ...],
        residuals_m: NDArray[np.float64] | None,
        *,
        is_faulty: bool = False,
    ) -> RegroundTarget:
        """A target with its travel limit; the gap is the plane cue value when it sees the leg
        up by more than the cue threshold (ASSUMPTION: a smaller value is no estimate)."""
        settings = self.config.fault_reground
        gap_m = None
        if residuals_m is not None and residuals_m[leg] > settings.plane_cue_threshold_m:
            gap_m = float(residuals_m[leg])
        return RegroundTarget(
            leg=leg,
            is_faulty=is_faulty,
            cues=tuple(str(cue) for cue in cues),
            gap_m=gap_m,
            max_travel_m=settings.travel_limit_m(gap_m),
        )

    def _fault_reground_step(self, reading: _Reading) -> NDArray[np.float64]:
        """One FAULT_REGROUND period (323.2): zero on the fault sample, then the abort and
        total-time checks, then the active target (or the next one, or the end)."""
        state = self._state
        run = state.fault_reground
        assert run is not None
        if run.fault_attitude_rad is None:
            run.fault_attitude_rad = self._mean_reground_tilt_rad()
        self._record_filtered_attitude_change(run)
        if reading.t_s == run.fault_s:
            return self._zero_speeds()
        end_reason = self._fault_reground_abort_reason(reading, run)
        if end_reason is None and self._has_reground_run_too_long(reading.t_s, run):
            end_reason = RegroundEnd.TOTAL_TIME
        if end_reason is not None:
            return self._finish_fault_reground(reading, end_reason)
        target = run.active_target
        if target is None:
            if run.next_index >= len(run.targets):
                return self._finish_fault_reground(reading, RegroundEnd.DONE)
            target = self._start_reground_target(reading, run)
        return self._drive_reground_target(reading, target)

    def _record_filtered_attitude_change(self, run: FaultRegroundRun) -> None:
        """Spec rev. 65 332.1 record: the levelling (filtered) attitude against its value on
        the fault sample; the largest change goes to the meta."""
        state = self._state
        attitude_rad = (float(state.roll_rad), float(state.pitch_rad))
        if run.fault_filtered_attitude_rad is None:
            run.fault_filtered_attitude_rad = attitude_rad
        fault_roll_rad, fault_pitch_rad = run.fault_filtered_attitude_rad
        change_rad = max(
            abs(attitude_rad[0] - fault_roll_rad), abs(attitude_rad[1] - fault_pitch_rad)
        )
        run.max_filtered_attitude_change_rad = max(
            run.max_filtered_attitude_change_rad, change_rad
        )

    def _has_reground_run_too_long(self, t_s: float, run: FaultRegroundRun) -> bool:
        limit_s = self.config.fault_reground.max_total_duration_s
        return t_s - run.fault_s >= limit_s - REAPPROACH_WINDOW_TOLERANCE_S

    def _start_reground_target(
        self, reading: _Reading, run: FaultRegroundRun
    ) -> RegroundTarget:
        target = run.targets[run.next_index]
        run.active_index = run.next_index
        run.next_index += 1
        target.start_s = float(reading.t_s)
        target.start_motor_stroke_m = float(reading.motor_stroke_m[target.leg])
        if target.is_faulty:
            target.start_other_sum_N = fault_reground.other_legs_mean_sum_N(
                self._faulty_contact_window(), target.leg
            )
        return target

    def _faulty_contact_window(self) -> list[RegroundSample]:
        history = self._state.fault_reground_history
        assert history is not None
        window_s = self.config.fault_reground.faulty_contact_window_s
        return fault_reground.window_samples(history, window_s, self.config.period_s)

    def _drive_reground_target(
        self, reading: _Reading, target: RegroundTarget
    ) -> NDArray[np.float64]:
        """323.4 / 332.2 order: contact first, then the 323.5 travel and time limits; then,
        with ``all_legs_hold``, the leg stands while its contact condition is being confirmed;
        otherwise the leg extends alone at its speed (the others locked at zero)."""
        settings = self.config.fault_reground
        leg_speeds = self._zero_speeds()
        leg_name = LEG_ORDER[target.leg]
        if self._has_reground_contact(reading, target):
            self._end_reground_target(reading, target, TargetOutcome.CONTACT)
            self._add_event(reading.t_s, f"{fault_reground.CONTACT_EVENT}:{leg_name}")
            return leg_speeds
        limit = self._reground_limit(reading, target)
        if limit is not None:
            self._end_reground_target(reading, target, limit)
            self._add_event(
                reading.t_s,
                f"{fault_reground.LIMIT_EVENT}:{leg_name}:{limit}",
                is_warning=True,
            )
            return leg_speeds
        is_holding = settings.contact_rule is ContactRule.ALL_LEGS_HOLD
        if is_holding and target.contact_samples_seen >= 1:
            return leg_speeds
        speed_fraction = settings.speed_fraction(target.is_faulty)
        leg_speeds[target.leg] = speed_fraction * self.geometry.max_speed_m_s
        return leg_speeds

    def _has_reground_contact(self, reading: _Reading, target: RegroundTarget) -> bool:
        """Counts the samples in a row with the contact condition and says whether they confirm
        the contact (323.4 three healthy / two faulty samples; ``all_legs_hold`` 332.2: the
        four-leg condition on ``hold_confirm_samples``)."""
        settings = self.config.fault_reground
        is_in_contact = self._is_target_at_contact_level(reading, target)
        if settings.contact_rule is ContactRule.ALL_LEGS_HOLD:
            is_in_contact = is_in_contact and self._do_other_legs_carry_load(reading, target)
        if is_in_contact:
            target.contact_samples_seen += 1
            if target.contact_samples_seen == 1:
                target.hold_count += 1
        else:
            target.contact_samples_seen = 0
        return target.contact_samples_seen >= settings.contact_samples(target.is_faulty)

    def _is_target_at_contact_level(self, reading: _Reading, target: RegroundTarget) -> bool:
        """323.4 level of the target itself: healthy sensor - lower load estimate at
        ``F_min`` + 5 kN; faulty sensor - relative Newton load
        ``-(sum_(i != j) F_i(t) - sum_(i != j) F_i(t_0))`` (0.2 s means, no mass) at the same
        level."""
        contact_level_N = self.geometry.F_min_N + self.config.fault_reground.contact_margin_N
        if target.is_faulty:
            assert target.start_other_sum_N is not None
            other_sum_N = fault_reground.other_legs_mean_sum_N(
                self._faulty_contact_window(), target.leg
            )
            return target.start_other_sum_N - other_sum_N >= contact_level_N
        load_N = self._load_estimate_N(reading.cylinder_force_lower_N)[target.leg]
        return bool(load_N >= contact_level_N)

    def _do_other_legs_carry_load(self, reading: _Reading, target: RegroundTarget) -> bool:
        """332.2 other legs: every healthy leg that is neither the target nor faulty reads its
        lower estimate at ``F_min``, and every faulty leg that is not the target has its Newton
        estimate (0.2 s means) at ``F_min`` (skipped without a mass or ``f_z``). A passive
        touch-down of a teetering diagonal lifts the partner, so it fails here."""
        run = self._state.fault_reground
        assert run is not None
        F_min_N = self.geometry.F_min_N
        loads_N = self._load_estimate_N(reading.cylinder_force_lower_N)
        for leg in range(LEG_COUNT):
            if leg == target.leg or leg in run.fault_legs:
                continue
            if loads_N[leg] < F_min_N:
                return False
        mass_kg = self._pressures.d1_imu_mass_kg()
        if mass_kg is None:
            return True
        window = self._faulty_contact_window()
        for leg in run.fault_legs:
            if leg == target.leg:
                continue
            newton_N = fault_reground.newton_leg_load_N(window, leg, mass_kg)
            if newton_N is not None and newton_N < F_min_N:
                return False
        return True

    def _reground_limit(self, reading: _Reading, target: RegroundTarget) -> TargetOutcome | None:
        assert target.start_s is not None and target.start_motor_stroke_m is not None
        travel_m = float(reading.motor_stroke_m[target.leg]) - target.start_motor_stroke_m
        if travel_m >= target.max_travel_m:
            return TargetOutcome.TRAVEL
        duration_limit_s = self.config.fault_reground.max_leg_duration_s
        if reading.t_s - target.start_s >= duration_limit_s - REAPPROACH_WINDOW_TOLERANCE_S:
            return TargetOutcome.TIME
        return None

    def _end_reground_target(
        self, reading: _Reading, target: RegroundTarget, outcome: TargetOutcome
    ) -> None:
        run = self._state.fault_reground
        assert run is not None and target.start_motor_stroke_m is not None
        target.end_s = float(reading.t_s)
        target.travel_m = float(reading.motor_stroke_m[target.leg]) - target.start_motor_stroke_m
        target.outcome = outcome
        run.active_index = None

    def _fault_reground_abort_reason(
        self, reading: _Reading, run: FaultRegroundRun
    ) -> RegroundEnd | None:
        """323.6 conditions 1-5, the first that holds (the protection counts run every
        period). Condition 2 only with ``attitude_abort`` (rev. 65 332.1 turns it off);
        condition 3 sees only non-step faults once the monitor suspends the step rule."""
        is_protected_leg_low = self._is_protected_leg_low(reading, run)
        if is_protected_leg_low:
            return RegroundEnd.PROTECTED_LEG_LOW
        if self.config.fault_reground.attitude_abort and self._has_reground_attitude_moved(run):
            return RegroundEnd.ATTITUDE
        if set(self._pressures.head_fault_legs) - set(run.fault_legs):
            return RegroundEnd.NEW_HEAD_FAULT
        if self._exceeds_reground_pressure_warning(reading, run):
            return RegroundEnd.PRESSURE_WARNING
        if self._is_reground_leg_near_stroke_end(reading, run):
            return RegroundEnd.STROKE_END
        return None

    def _record_reground_tilt(self) -> None:
        """This period's mean raw tilt, kept for the 0.5 s means of abort 2 (323.9 ④); the
        period means of 10 ms samples average to the 0.5 s sample mean."""
        state = self._state
        if state.reground_tilt_history is None:
            window_s = self.config.fault_reground.attitude_window_s
            length = max(1, round(window_s / self.config.period_s))
            state.reground_tilt_history = deque(maxlen=length)
        state.reground_tilt_history.append(self._period_raw_attitude_rad())

    def _mean_reground_tilt_rad(self) -> tuple[float, float]:
        """Mean raw (roll, pitch) over the last ``attitude_window_s`` (this period included)."""
        history = self._state.reground_tilt_history
        if not history:
            return self._period_raw_attitude_rad()
        roll_rad, pitch_rad = np.mean(np.array(history), axis=0)
        return float(roll_rad), float(pitch_rad)

    def _is_protected_leg_low(self, reading: _Reading, run: FaultRegroundRun) -> bool:
        """Abort 1 (323.9 ④): a protected leg below ``F_min`` on ``protect_samples`` (0.5 s)
        samples in a row; a shorter rocking dip goes on."""
        loads_N = self._load_estimate_N(reading.cylinder_force_lower_N)
        required = self.config.fault_reground.protect_samples
        is_low = False
        for leg in run.protected_legs:
            count = run.protect_low_counts.get(leg, 0)
            count = count + 1 if loads_N[leg] < self.geometry.F_min_N else 0
            run.protect_low_counts[leg] = count
            is_low |= count >= required
        return is_low

    def _has_reground_attitude_moved(self, run: FaultRegroundRun) -> bool:
        """Abort 2 (323.9 ④): the 0.5 s mean raw (unfiltered) roll or pitch more than the limit
        from its mean over the 0.5 s up to the fault sample."""
        assert run.fault_attitude_rad is not None
        roll_rad, pitch_rad = self._mean_reground_tilt_rad()
        fault_roll_rad, fault_pitch_rad = run.fault_attitude_rad
        largest_change_rad = max(abs(roll_rad - fault_roll_rad), abs(pitch_rad - fault_pitch_rad))
        return largest_change_rad > self.config.fault_reground.attitude_abort_rad

    def _exceeds_reground_pressure_warning(
        self, reading: _Reading, run: FaultRegroundRun
    ) -> bool:
        """Abort 4: a valid rod-side reading or a healthy head reading above the 345 bar
        warnings (E-4 rod side, the READY locked-pressure warning on the head)."""
        two_pressure = self.config.two_pressure
        rod_warning_Pa = two_pressure.rod_limit_Pa - two_pressure.rod_warning_margin_Pa
        history = self._state.fault_reground_history
        rod_Pa = None if not history else history[-1].rod_pressure_Pa
        fallback_legs = set(self._pressures.fallback_legs)
        head_area = self.geometry.head_area_m2
        head_limit_N = self.geometry.locked_force_limit_N - (
            self.config.thresholds.locked_pressure_warning_margin_Pa * head_area
        )
        for leg in range(LEG_COUNT):
            if rod_Pa is not None and leg not in fallback_legs and rod_Pa[leg] > rod_warning_Pa:
                return True
            if leg not in run.fault_legs and reading.head_only_force_N[leg] > head_limit_N[leg]:
                return True
        return False

    def _is_reground_leg_near_stroke_end(self, reading: _Reading, run: FaultRegroundRun) -> bool:
        """Abort 5: the moving leg at ``s_soft - end margin - stroke_end_abort_margin_m``."""
        target = run.active_target
        if target is None:
            return False
        abort_stroke_m = (
            self.geometry.stroke_soft_max_m
            - STROKE_END_MARGIN_M
            - self.config.fault_reground.stroke_end_abort_margin_m
        )
        return float(reading.motor_stroke_m[target.leg]) >= abort_stroke_m

    def _finish_fault_reground(
        self, reading: _Reading, reason: RegroundEnd
    ) -> NDArray[np.float64]:
        """End: the moving leg (if any) stops with the reason, FAULT holds from now on."""
        state = self._state
        run = state.fault_reground
        assert run is not None
        target = run.active_target
        if target is not None:
            is_time_limit = reason is RegroundEnd.TOTAL_TIME
            outcome = TargetOutcome.TIME if is_time_limit else TargetOutcome.ABORTED
            self._end_reground_target(reading, target, outcome)
            if is_time_limit:
                self._add_event(
                    reading.t_s,
                    f"{fault_reground.LIMIT_EVENT}:{LEG_ORDER[target.leg]}:{outcome}",
                    is_warning=True,
                )
        run.end_s, run.end_reason = float(reading.t_s), reason
        state.phase = C2Phase.FAULT
        if reason.is_abort:
            self._add_event(
                reading.t_s, f"{fault_reground.ABORT_EVENT}:{reason}", is_warning=True
            )
        self._add_event(
            reading.t_s, f"{fault_reground.END_EVENT}:{run.contact_count}/{len(run.targets)}"
        )
        return self._zero_speeds()

    def _fault_reground_meta(self) -> dict[str, Any]:
        run = self._state.fault_reground
        return {
            "settings": self.config.fault_reground.to_meta(),
            "run": None if run is None else run.to_meta(),
        }

    # --- zero calibration (E-3, E-5, E-6) ---

    def _has_check(self) -> bool:
        return self.config.target.check_time_s > 0.0

    def _is_zero_calibration_running(self) -> bool:
        calibration = self._state.zero_calibration
        return calibration is not None and not calibration.is_finished

    def _zero_calibration_step(self, reading: _Reading) -> NDArray[np.float64]:
        """Round-trip speeds of this CHECK period (zero when off or done)."""
        if not self.config.zero_calibration.is_enabled:
            return self._zero_speeds()
        state = self._state
        calibration = state.zero_calibration
        if calibration is None and not self._has_check():
            self._skip_zero_calibration(reading.t_s)
            return self._zero_speeds()
        if calibration is None:
            calibration = self._start_zero_calibration(reading)
            if calibration.is_finished:
                self._apply_zero_calibration(calibration, reading.t_s)
            return self._zero_speeds()
        if calibration.is_finished:
            return self._zero_speeds()
        speeds = calibration.step(reading.t_s, reading.motor_stroke_m, reading.cylinder_force_N)
        if calibration.is_finished:
            self._apply_zero_calibration(calibration, reading.t_s)
        return speeds

    def _new_zero_calibration(self) -> ZeroCalibration:
        return ZeroCalibration(
            self.config.zero_calibration,
            self.geometry.max_speed_m_s,
            self._pressures.rod_weight_N,
            self.geometry.stroke_soft_max_m - self.config.thresholds.stroke_end_clip_margin_m,
        )

    def _skip_zero_calibration(self, t_s: float) -> None:
        """76.4 (3) a: calibration on but no CHECK length -> all legs failed (allowance)."""
        calibration = self._new_zero_calibration()
        calibration.skip_all(t_s, SkipReason.NO_CHECK)
        self._state.zero_calibration = calibration
        self._apply_zero_calibration(calibration, t_s)

    def _reusable_calibrations(self) -> dict[int, LegCalibration]:
        """76.4 (3) b: legs calibrated by an earlier CHECK of this run keep their result."""
        previous = self._state.previous_zero_calibration
        if previous is None or previous.results is None:
            return {}
        return {leg: result for leg, result in enumerate(previous.results)
                if result.is_calibrated}

    def _start_zero_calibration(self, reading: _Reading) -> ZeroCalibration:
        """76.2: a leg already grounded (band ABOVE or ``F_hat > F_min / 2``) is skipped."""
        calibration = self._new_zero_calibration()
        bands = self.load_bands or []
        is_grounded = [
            band is LoadBand.ABOVE or force > 0.5 * self.geometry.F_min_N
            for band, force in zip(bands, reading.cylinder_force_N, strict=True)
        ]
        calibration.start(
            reading.t_s, reading.motor_stroke_m, is_grounded, self._reusable_calibrations()
        )
        self._state.zero_calibration = calibration
        return calibration

    def _apply_zero_calibration(self, calibration: ZeroCalibration, t_s: float) -> None:
        """Offsets from now on; failed legs latch their allowance for the run (76.2)."""
        self._pressures.set_zero_offsets_N(calibration.offsets_N)
        allowance = np.maximum(self.config.pressure_offset_allowance_N, calibration.allowance_N)
        self._pressures.set_offset_allowance_N(allowance)
        reported = {event.name for event in self._state.events}
        for name, is_warning in calibration.events():
            if name not in reported:  # a restarted CHECK does not repeat a run-level warning
                self._add_event(t_s, name, is_warning=is_warning)
        self._state.calibration_oil_temperature_C = self._state.oil_temperature_C

    def _watch_oil_temperature(self, measurements: Measurements) -> None:
        """E-5 (72.1 (5)): ``WARN_PRESSURE_RECAL_DUE`` once when the oil temperature moved
        more than the setting since the calibration (only with a temperature signal)."""
        state = self._state
        state.oil_temperature_C = measurements.oil_temperature_C
        reference = state.calibration_oil_temperature_C
        if reference is None or measurements.oil_temperature_C is None:
            return
        limit_K = self.config.zero_calibration.recalibration_temperature_change_K
        if abs(measurements.oil_temperature_C - reference) <= limit_K:
            return
        if not any(event.name == "WARN_PRESSURE_RECAL_DUE" for event in state.events):
            self._add_event(measurements.t_s, "WARN_PRESSURE_RECAL_DUE", is_warning=True)

    # --- target (revision R3, control/target.py) ---

    def _record_check(self, check: TargetCheck) -> TargetCheck:
        self._state.target_checks.append(check)
        self._state.target_code = check.code
        return check

    def _last_time_s(self) -> float:
        reading = self._state.last_reading
        return 0.0 if reading is None else reading.t_s

    def _restart_check(self, target: AttitudeTarget) -> None:
        """IDLE -> CHECK: measure ``(phi_c, theta_c)`` again and judge ``target`` (spec 2.2)."""
        state = self._state
        state.phase = C2Phase.CHECK
        if state.zero_calibration is not None:
            # 76.4 (3) b: calibrated legs are reused, failed and skipped legs try again; the
            # offsets and allowances stay in force until the new round trip ends.
            state.previous_zero_calibration = state.zero_calibration
            state.zero_calibration = None
        state.check_start_s = None
        state.check_attitudes.clear()
        state.check_raw_tilts.clear()
        state.check_window = None
        state.check_gyro_rates.clear()
        state.check_gyro_times_s.clear()
        state.crawler_attitude_rad = None
        state.requested_target = target
        state.active_target = None
        state.reference = None

    def _check_step(self, reading: _Reading) -> bool:
        """One CHECK period (C1); True when CHECK ended with an accepted target (-> TOUCH)."""
        state = self._state
        if state.check_start_s is None:
            state.check_start_s = reading.t_s
        state.check_attitudes.append((state.roll_rad, state.pitch_rad))
        state.check_gyro_rates.append(state.gyro_rate_rad_s)
        state.check_gyro_times_s.append(reading.t_s)
        uses_raw_tilt = self.config.r8.uses_raw_check_attitude
        if uses_raw_tilt:
            state.check_raw_tilts.extend(state.period_raw_tilts)
        settings = self.config.target
        if reading.t_s - state.check_start_s < settings.check_time_s - CHECK_TIME_SLACK_S:
            return False
        if self._is_zero_calibration_running():
            return False  # E-3: CHECK ends once the round trip is done as well
        if uses_raw_tilt and not self._is_raw_check_window_ready(reading.t_s):
            return False  # P-R8-9: CHECK goes on until the quiet window is full
        estimate = self._estimate_gyro_bias(reading.t_s)
        if estimate is None:
            return False  # B1': CHECK goes on (window shorter than T_b or still moving)
        self._accept_gyro_bias_estimate(estimate, reading.t_s)
        if uses_raw_tilt:
            state.crawler_attitude_rad = self._raw_check_attitude_rad(reading.t_s)
        else:
            # A1-A4 on the last check_average_s of the CHECK, extended or not (spec 34 B1).
            roll, pitch = np.mean(np.array(state.check_attitudes), axis=0)
            state.crawler_attitude_rad = (float(roll), float(pitch))
        requested = state.requested_target or AttitudeTarget()
        check = self._record_check(
            check_target(
                requested,
                state.crawler_attitude_rad,
                settings.limits,
                settings.acceptance,
                settle_map=settings.settle_map,
            )
        )
        if check.accepted is None:
            state.phase = C2Phase.IDLE
            self._add_event(reading.t_s, str(check.code), is_warning=True)
            return False
        if check.is_projected:
            self._add_event(reading.t_s, "WARN_TARGET_PROJECTED", is_warning=True)
        state.active_target = state.reference = check.accepted  # R2: no ramp the first time
        state.phase = C2Phase.TOUCH
        state.touch_start_sample = state.sample_count
        state.touch_dip_counts = (0, 0, 0, 0)
        state.soil = _SoilState()  # P-S9-6: a new lifting cycle
        return True

    def _check_quiet_start_s(self) -> float | None:
        """P-R8-9: last nonzero leg command + ``T_q``; ``-inf`` when no leg has moved, ``None``
        while a nonzero command is still to be output (just computed or in the output buffer)."""
        state = self._state
        is_command_pending = bool(np.any(state.previous_output_m_s != 0.0)) or any(
            np.any(queued != 0.0) for queued in state.output_queue
        )
        if is_command_pending:
            return None
        if state.last_nonzero_command_t_s is None:
            return -math.inf
        return state.last_nonzero_command_t_s + self.config.target.check_quiet_after_motion_s

    def _raw_check_window_size(self) -> int:
        sample_period_s = self.config.r8.imu_sample_period_s or self.config.period_s
        return max(1, round(self.config.target.check_average_s / sample_period_s))

    def _last_raw_check_tilts(self) -> list[_RawTilt]:
        """The last ``check_average_s`` of CHECK raw tilts (fewer early in CHECK)."""
        return self._state.check_raw_tilts[-self._raw_check_window_size() :]

    def _quiet_raw_check_tilts(self, window: list[_RawTilt]) -> list[_RawTilt]:
        quiet_start_s = self._check_quiet_start_s()
        if quiet_start_s is None:
            return []
        return [tilt for tilt in window if tilt.t_s >= quiet_start_s - CHECK_TIME_SLACK_S]

    def _is_raw_check_window_ready(self, t_s: float) -> bool:
        """P-R8-9: a full ``check_average_s`` of raw tilts after the quiet start, or CHECK has
        reached ``check_max_s`` (no further extension)."""
        state = self._state
        check_duration_s = t_s - (state.check_start_s or t_s)
        if check_duration_s >= self.config.target.check_max_s - CHECK_TIME_SLACK_S:
            return True
        window = self._last_raw_check_tilts()
        is_window_long_enough = len(window) == self._raw_check_window_size()
        return is_window_long_enough and len(self._quiet_raw_check_tilts(window)) == len(window)

    def _raw_check_attitude_rad(self, t_s: float) -> tuple[float, float]:
        """P-R8-9 ``(phi_c, theta_c)``: mean raw tilt of the quiet window.

        At ``check_max_s`` without a full quiet window it averages the quiet part of the last
        ``check_average_s``, or that whole window when none of it is quiet; the meta records
        which (``check_window``).
        """
        state = self._state
        window = self._last_raw_check_tilts()
        quiet = self._quiet_raw_check_tilts(window)
        averaged = quiet or window
        roll = float(np.mean([tilt.roll_rad for tilt in averaged]))
        pitch = float(np.mean([tilt.pitch_rad for tilt in averaged]))
        quiet_start_s = self._check_quiet_start_s()
        state.check_window = {
            "t_judged_s": t_s,
            "t_first_sample_s": averaged[0].t_s,
            "t_last_sample_s": averaged[-1].t_s,
            "sample_count": len(averaged),
            "quiet_start_s": (
                quiet_start_s if quiet_start_s is not None and math.isfinite(quiet_start_s)
                else None
            ),
            "last_nonzero_command_t_s": state.last_nonzero_command_t_s,
            "is_quiet_window_full": len(quiet) == len(window),
        }
        return roll, pitch

    def _estimate_gyro_bias(self, t_s: float) -> GyroBiasEstimate | None:
        """B1' (spec 39): the CHECK bias decision, ``None`` while CHECK has to go on.

        The estimate is the mean of the last ``T_b``; it is taken once that window is quiet
        (noise-corrected RMS about its mean <= ``omega_th(T_b)``, per axis), at ``check_max_s``
        at the latest. With ``check_time_s = 0`` the one sample of CHECK is no standstill
        average, so the bias stays unremoved, as in the reduced-model regression runs. With the R4.1
        settings (``check_max_s = check_time_s``, no limits) the window holds every CHECK
        sample, so the bias is the R4.1 CHECK mean bit for bit.
        """
        state = self._state
        settings = self.config.target
        check_duration_s = t_s - (state.check_start_s or t_s)
        window_s = self._gyro_bias_window_s
        if settings.check_time_s <= 0.0:
            return GyroBiasEstimate(GyroBiasOutcome.NO_CHECK, window_s, check_duration_s)
        if check_duration_s < window_s - CHECK_TIME_SLACK_S:
            return None
        statistics = window_statistics(
            state.check_gyro_times_s,
            state.check_gyro_rates,
            t_s,
            window_s,
            settings.gyro_noise_std_rad_s,
        )
        motion_limit = settings.gyro_bias_motion_limit_rad_s(window_s)
        is_quiet = motion_limit is None or max(statistics.motion_rms_rad_s) <= motion_limit
        if not is_quiet and check_duration_s < settings.check_max_s - CHECK_TIME_SLACK_S:
            return None
        plausible_limit = settings.gyro_bias_plausible_rad_s
        is_plausible = plausible_limit is None or (
            max(abs(rate) for rate in statistics.mean_rad_s) <= plausible_limit
        )
        if not is_quiet:
            outcome = GyroBiasOutcome.SKIPPED_MOTION
        elif not is_plausible:
            outcome = GyroBiasOutcome.REJECTED_IMPLAUSIBLE
        else:
            outcome = GyroBiasOutcome.ACCEPTED
        return GyroBiasEstimate(
            outcome,
            window_s,
            check_duration_s,
            statistics.mean_rad_s,
            statistics.motion_rms_rad_s,
            motion_limit,
        )

    def _accept_gyro_bias_estimate(self, estimate: GyroBiasEstimate, t_s: float) -> None:
        """Remove the bias from now on, or warn that it is not removed (U36-a)."""
        state = self._state
        state.gyro_bias_estimate = estimate
        state.gyro_bias_rad_s = estimate.bias_rad_s
        if estimate.outcome is GyroBiasOutcome.SKIPPED_MOTION:
            self._add_event(t_s, "WARN_GYRO_BIAS_SKIPPED", is_warning=True)
        elif estimate.outcome is GyroBiasOutcome.REJECTED_IMPLAUSIBLE:
            self._add_event(t_s, "WARN_GYRO_BIAS_IMPLAUSIBLE", is_warning=True)

    def _change_target_in_ready(self, target: AttitudeTarget, reading: _Reading) -> TargetCheck:
        """READY change (A0-A5); an accepted one ramps the reference and re-levels (U3, U4)."""
        state = self._state
        settings = self.config.target
        crawler = state.crawler_attitude_rad
        assert crawler is not None
        check = check_target(
            target,
            crawler,
            settings.limits,
            settings.acceptance,
            current=state.active_target,
            settle_map=settings.settle_map,
        )
        if check.accepted is not None and not self._is_stroke_feasible(check.accepted, reading):
            check = replace(check, accepted=None, code=TargetCode.REJ_TARGET_STROKE)
        self._record_check(check)
        if check.accepted is None:
            self._add_event(reading.t_s, str(check.code), is_warning=True)
            return check
        if check.is_projected:
            self._add_event(reading.t_s, "WARN_TARGET_PROJECTED", is_warning=True)
        if check.accepted == state.active_target:
            return check
        state.active_target = check.accepted
        self._add_event(reading.t_s, "target_changed")
        self._start_relevel()
        state.reanchor = None  # U3: may re-anchor after the change (H2)
        state.reanchor_outcome = None
        return check

    def _is_stroke_feasible(self, target: AttitudeTarget, reading: _Reading) -> bool:
        """A5: predicted strokes within ``[13 mm, s_max - 13 mm]`` (skipped with ``OFF``)."""
        if self.config.target.acceptance is TargetAcceptance.OFF:
            return True
        state = self._state
        attitude_change = (target.roll_rad - state.roll_rad, target.pitch_rad - state.pitch_rad)
        strokes = self.geometry.predicted_strokes_m(
            reading.motor_stroke_m,
            reading.rod_stroke_m,
            attitude_change,
            self._clearance_target_m(),
            corner_bias_m=self._active_corner_bias_m(),
        )
        upper = self.geometry.stroke_soft_max_m - TARGET_STROKE_MARGIN_M
        return bool(strokes.min() >= TARGET_STROKE_MARGIN_M and strokes.max() <= upper)

    def _advance_reference(self) -> None:
        """R1: move the reference toward the target by one ramp period."""
        state = self._state
        if state.reference is None or state.active_target is None:
            return
        if state.reference == state.active_target:
            return
        settings = self.config.target
        state.reference = ramp_reference(
            state.reference,
            state.active_target,
            self.config.period_s,
            settings.roll_ramp_rate_rad_s,
            settings.pitch_ramp_rate_rad_s,
        )

    def _is_reference_on_target(self) -> bool:
        return self._state.reference == self._state.active_target

    # --- LEVEL ---

    def _level(self, reading: _Reading) -> NDArray[np.float64]:
        """One LEVEL period (:meth:`_level_step`), then the hold bookkeeping of the
        stroke-budget guard (spec rev. 70 369.2): while it holds every leg the attitude
        integrators keep their value of the period start, and a hold of ``hold_limit_s``
        without DONE is a FAULT. Last, an armed guard period of P-S8-36 stops the run
        (spec 427.12.3)."""
        state = self._state
        integrals_at_start = (state.roll_integral, state.pitch_integral)
        state.lift_guard_mode = None
        leg_speeds = self._level_step(reading)
        leg_speeds = self._hold_lift_guard(reading.t_s, integrals_at_start, leg_speeds)
        if state.soil_stop_due is not None:
            leg_speeds = self._stop_on_soil_guard(integrals_at_start, leg_speeds)
        return self._apply_touch_twist_hold(reading, leg_speeds)

    def _record_touch_twist_load(self, reading: _Reading) -> None:
        """C4: one TOUCH sample of ``n^T F``."""
        state = self._state
        if state.touch_twist is None:
            samples = self.config.touch_twist_hold.estimate_samples
            state.touch_twist = _TouchTwistState(twist_loads_N=deque(maxlen=samples))
        twist_load_N = float(self.geometry.twist_vector @ reading.cylinder_force_N)
        state.touch_twist.twist_loads_N.append(twist_load_N)

    def _start_touch_twist_hold(self, reading: _Reading) -> None:
        """C4 at TOUCH -> LEVEL; inside the dead band nothing starts, so the run stays bit for bit
        as with the setting off (a hold on ``tau* = 0`` would still move the strokes)."""
        settings = self.config.touch_twist_hold
        hold = self._state.touch_twist
        assert hold is not None  # this period's TOUCH step recorded a sample
        twist_load_N = float(np.mean(hold.twist_loads_N))
        hold.twist_load_estimate_N = twist_load_N
        if abs(twist_load_N) < settings.deadband_N:
            return
        stiffness_N_m = self.geometry.nominal_pad_stiffness_N_m
        target_m = -twist_load_N / stiffness_N_m
        hold.target_m = float(np.clip(target_m, -settings.cap_m, settings.cap_m))
        hold.start_strokes_m = np.array(reading.motor_stroke_m, dtype=float)
        hold.start_t_s = reading.t_s
        hold.is_holding = True
        self._add_event(reading.t_s, f"{TOUCH_TWIST_HOLD_EVENT}:{hold.target_m * 1e3:.3f}")

    def _apply_touch_twist_hold(
        self, reading: _Reading, leg_speeds: NDArray[np.float64]
    ) -> NDArray[np.float64]:
        """C4: the LEVEL command of a hold period with the twist correction on top of it."""
        hold = self._state.touch_twist
        if hold is None or not hold.is_holding:
            return leg_speeds
        settings = self.config.touch_twist_hold
        twist = self.geometry.twist_vector
        moved_m = np.array(reading.motor_stroke_m, dtype=float) - hold.start_strokes_m
        error_m = hold.target_m - float(twist @ moved_m)
        end_reason = self._touch_twist_hold_end_reason(reading.t_s - hold.start_t_s)
        if end_reason is not None:
            hold.is_holding = False
            hold.end_reason = end_reason
            hold.end_t_s = reading.t_s
            hold.end_error_m = error_m
            return leg_speeds
        correction_m_s = settings.gain_1_s * error_m * twist
        self._state.command_components["touch_twist"] = correction_m_s.copy()
        self._state.raw_output_m_s = self._state.raw_output_m_s + correction_m_s
        return self._non_negative_within_speed_limit(leg_speeds, correction_m_s)

    def _touch_twist_hold_end_reason(self, elapsed_s: float) -> TouchTwistHoldEnd | None:
        if elapsed_s >= self.config.touch_twist_hold.hold_s:
            return TouchTwistHoldEnd.TIME
        if self._state.phase is not C2Phase.LEVEL:
            return TouchTwistHoldEnd.PHASE
        if self._reapproaching_legs().any():
            # A re-approach moves along n itself; the correction would pull against it, also
            # after the re-approach, on the travel it has made.
            return TouchTwistHoldEnd.REAPPROACH
        return None

    def _non_negative_within_speed_limit(
        self, leg_speeds: NDArray[np.float64], correction_m_s: NDArray[np.float64]
    ) -> NDArray[np.float64]:
        """``max(u + correction, 0)`` rescaled to ``v_max``; no leg reverses, so no seal friction
        turns to the retracting side. ``n^T F_s = 0`` holds only while all four legs extend: a
        leg stopped at zero keeps its friction inside the stick band."""
        requested = leg_speeds + correction_m_s
        speeds = np.maximum(requested, 0.0)
        largest = float(np.max(speeds))
        max_speed = self.geometry.max_speed_m_s
        limited = speeds * (max_speed / largest) if largest > max_speed else speeds
        self._note_output_limit(OutputLimit.SPEED_SCALE, requested, limited)
        return limited

    def _touch_twist_hold_meta(self) -> dict[str, Any]:
        hold = self._state.touch_twist
        meta: dict[str, Any] = {"settings": asdict(self.config.touch_twist_hold)}
        if hold is None:
            return meta
        meta.update(
            {
                "twist_load_estimate_N": hold.twist_load_estimate_N,
                "target_m": hold.target_m,
                "start_t_s": hold.start_t_s,
                "end_t_s": hold.end_t_s,
                "end_reason": None if hold.end_reason is None else str(hold.end_reason),
                "end_error_m": hold.end_error_m,
            }
        )
        return meta

    def _hold_lift_guard(
        self,
        t_s: float,
        integrals_at_start: tuple[float, float],
        leg_speeds: NDArray[np.float64],
    ) -> NDArray[np.float64]:
        """HOLD_ALL period: integrators of the period start and the hold time limit."""
        state = self._state
        if state.lift_guard_mode is not LiftGuardMode.HOLD_ALL:
            state.lift_guard_hold_since_s = None
            return leg_speeds
        # A single stopped leg let the attitude loop wind up to 9.8 deg (spec rev. 70 367 GR).
        state.roll_integral, state.pitch_integral = integrals_at_start
        if self._has_lift_guard_hold_expired(t_s):
            return self._fault_on_lift_guard_hold(t_s)
        return leg_speeds

    def _level_step(self, reading: _Reading) -> NDArray[np.float64]:
        """One LEVEL period in the fixed order of design 14.5."""
        if self.config.diff_sink.enable and self._state.phase is C2Phase.LEVEL:
            self._diff_sink_update(reading)  # P-S8-35 decides before this period's command
        if self.config.soil.enable and self._state.phase is C2Phase.LEVEL:
            # S-1 first: a confirmation this period already corrects the clearance below.
            self._update_liftoff_window(reading)
        geometry = self.geometry
        thresholds = self.config.thresholds
        clearance = self._clearance_estimate_m(reading.rod_stroke_m)
        if clearance > thresholds.lifted_clearance_m:
            self._state.is_lifted = True
        roll_rate, pitch_rate = self._attitude_rates()
        filtered_clearance = float(self._clearance_filter.update(clearance))
        heave_error = self._clearance_target_m() - filtered_clearance
        heave_rate = float(
            np.clip(
                self.config.gains.heave_kz_1_s * heave_error,
                -geometry.max_speed_m_s,
                geometry.max_speed_m_s,
            )
        )
        reapproaching = self._reapproaching_legs()
        pre_twist_leg = None
        if self.config.lock_start_b.has(LsbComponent.PRE_TWIST):
            pre_twist_leg = self._update_pre_twist(reading, reapproaching)
        twist_rate = self._twist_channel_rate(
            reading,
            is_held=bool(reapproaching.any()) or pre_twist_leg is not None,
            pre_twist_leg=pre_twist_leg,
        )
        unscaled_speeds = geometry.leg_speeds(heave_rate, roll_rate, pitch_rate, twist_rate)
        leg_speeds = scale_to_speed_limit(unscaled_speeds, geometry.max_speed_m_s)
        self._note_output_limit(OutputLimit.SPEED_SCALE, unscaled_speeds, leg_speeds)
        is_complete = self._update_completion(reading, filtered_clearance)
        if self._is_diff_sink_holding():
            self._state.complete_since_s = None  # P-S8-35: no DONE while the hold runs
            is_complete = False
        if reapproaching.any() or pre_twist_leg is not None:
            # P-R8-12 / P-R8-13: no DONE while a leg is still in the air (edition 6 B3: nor
            # during the pre-twist).
            self._state.complete_since_s = None
            is_complete = False
        relaxed_twist_load_N = self._state.twist_relaxed_load_N
        if is_complete and relaxed_twist_load_N is not None:
            self._report_twist_relaxed_done(reading.t_s, relaxed_twist_load_N)
        if self._update_crawler_zone(reading):
            lifted_speeds = self._lift_without_retracting(leg_speeds)
            self._note_output_limit(OutputLimit.CRAWLER_RULE, leg_speeds, lifted_speeds)
            leg_speeds = lifted_speeds
        leg_speeds = self._apply_reapproach_speeds(leg_speeds, reapproaching)
        if self.config.lock_start_b.has(LsbComponent.EVENT_BLOCK):
            leg_speeds = self._apply_event_order(reading, leg_speeds)  # spec 3.3 B1
        leg_speeds = self._apply_pre_loc_lift_pause(reading, leg_speeds)
        if self.config.liftoff_approach_slow.enable:
            slowed_speeds = self._apply_liftoff_approach_slow(reading, leg_speeds, reapproaching)
            self._note_output_limit(OutputLimit.LIFTOFF_SLOW, leg_speeds, slowed_speeds)
            leg_speeds = slowed_speeds
        if self._is_diff_sink_holding():
            leg_speeds = self._diff_sink_added_speeds(leg_speeds)  # before the P-S8-28 guard
        leg_speeds = self._apply_lift_stroke_guard(reading, leg_speeds)
        self._record_command_components(
            (heave_rate, roll_rate, pitch_rate, twist_rate), unscaled_speeds, reapproaching
        )
        if self._update_stroke_end_fault(reading, leg_speeds):
            self._report_stroke_end_fault(reading, leg_speeds)
            self._state.phase = C2Phase.FAULT
            if self._starts_stroke_end_reground(reading.t_s):
                self._state.phase = C2Phase.FAULT_REGROUND
            stopped_speeds = self._zero_speeds()
            self._note_output_limit(OutputLimit.STROKE_END, leg_speeds, stopped_speeds)
            return stopped_speeds
        clipped_speeds = self._clip_at_stroke_ends(reading, leg_speeds)
        self._note_output_limit(OutputLimit.STROKE_END, leg_speeds, clipped_speeds)
        leg_speeds = clipped_speeds
        if is_complete:
            self._note_level_done(reading, relaxed_twist_load_N)
            self._state.phase = C2Phase.DONE
        return leg_speeds

    def _note_level_done(self, reading: _Reading, relaxed_twist_load_N: float | None) -> None:
        """Edition 7 3.1 record "LEVEL 완료 경로" (``A_ib`` runs only; record only): the
        completion of this DONE period met its twist condition strictly or by the relaxation."""
        if not self.config.lock_start_b.has(LsbComponent.BLIND_FILL):
            return
        path = LevelDonePath.STRICT if relaxed_twist_load_N is None else LevelDonePath.RELAX
        twist_load_N = float(self.geometry.twist_vector @ reading.cylinder_force_N)
        self._lock_start_b_state().note_level_done(float(reading.t_s), path, twist_load_N)

    def _record_command_components(
        self,
        rates: tuple[float, float, float, float],
        unscaled_speeds: NDArray[np.float64],
        reapproaching: NDArray[np.bool_],
    ) -> None:
        """P-R8-14: split this period's unscaled LEVEL command into its named parts.

        ``rates`` = (heave, roll, pitch, ``tau_dot``) as passed to :meth:`C2Geometry.leg_speeds`.
        While a leg re-approaches the whole ``tau_dot`` is the re-approach part (twist mode:
        ``tau_dot_lift``; leg mode: zero); otherwise the guard part is ``_state.guard_m_s``.
        P-R8-15: ``phase_path`` is zero, and the raw command is ``unscaled_speeds`` with the
        leg-mode override on the lifted legs.
        """
        geometry = self.geometry
        heave_rate, roll_rate, pitch_rate, twist_rate = rates
        twist_mode_speeds = geometry.twist_vector * twist_rate
        zeros = self._zero_speeds()
        components = {
            "attitude": geometry.leg_speeds(0.0, roll_rate, pitch_rate, 0.0),
            "heave": geometry.leg_speeds(heave_rate, 0.0, 0.0, 0.0),
            "twist": twist_mode_speeds,
            "guard": zeros.copy(),
            "reapproach": zeros.copy(),
            "touch_twist": zeros.copy(),
            "phase_path": zeros.copy(),
        }
        raw_speeds = unscaled_speeds.copy()
        if reapproaching.any():
            components["twist"] = zeros.copy()
            settings = self.config.r8.lifted_reapproach
            if settings.mode is ReapproachMode.TWIST:
                components["reapproach"] = twist_mode_speeds
            else:
                override_speed = self._leg_mode_reapproach_speeds()
                components["reapproach"][reapproaching] = (
                    override_speed - unscaled_speeds[reapproaching]
                )
                raw_speeds[reapproaching] = override_speed
        elif self._state.guard_m_s is not None:
            components["guard"] = self._state.guard_m_s.copy()
            components["twist"] = twist_mode_speeds - components["guard"]
        self._state.command_components = components
        self._state.raw_output_m_s = raw_speeds

    def _record_phase_path_command(self, leg_speeds: NDArray[np.float64]) -> None:
        """P-R8-15: a period without a LEVEL step; its whole command is ``phase_path`` (TOUCH,
        the CHECK zero calibration, PROBE, REANCHOR, a lock tail; zero in READY, FAULT, IDLE)
        and the LEVEL parts are zero."""
        components = {name: self._zero_speeds() for name in COMMAND_COMPONENT_NAMES}
        components["phase_path"] = np.array(leg_speeds, dtype=float)
        self._state.command_components = components
        self._state.raw_output_m_s = np.array(leg_speeds, dtype=float)

    def _note_output_limit(
        self,
        limit: OutputLimit,
        before_m_s: NDArray[np.float64],
        after_m_s: NDArray[np.float64],
    ) -> None:
        """P-R8-15: mark the legs whose speed the ``limit`` stage changed this period."""
        flags = self._state.output_limit_flags
        flags[limit.value] = flags[limit.value] | (after_m_s != before_m_s)

    def _twist_channel_rate(
        self, reading: _Reading, *, is_held: bool, pre_twist_leg: int | None = None
    ) -> float:
        """``tau_dot`` of this period (twist loop + F_min guard, design 14.5 steps 4-5).

        ``is_held`` (a re-approach is active): the twist and guard terms are dropped. Twist
        mode (P-R8-13, spec 174.4): ``tau_dot_lift`` toward the lifted leg instead. Leg mode
        (P-R8-12): zero, the lifted leg moving alone. The twist low-pass still takes this
        period's reading.
        """
        geometry = self.geometry
        load_estimates_N = self._load_estimate_N(reading.cylinder_force_lower_N)
        rates = twist_rates(
            self._twist_loop_load_N(reading),
            load_estimates_N,
            geometry,
            self.config.gains,
            self.config.thresholds,
            self._twist_gain_stiffness_N_m(),
        )
        if is_held:
            if self.config.r8.lifted_reapproach.mode is not ReapproachMode.TWIST:
                return 0.0
            if pre_twist_leg is not None:  # edition 6 B3 (no formal re-approach yet)
                return self._pre_twist_rate(reading, pre_twist_leg)
            return self._reapproach_twist_rate(reading)
        if rates.is_guard_active:
            self._state.guard_m_s = geometry.twist_vector * rates.guard_m_s
            self._log_fallback_guard(reading, load_estimates_N)
        return rates.total_m_s

    def _log_fallback_guard(
        self, reading: _Reading, load_estimates_N: NDArray[np.float64]
    ) -> None:
        """Spec 218.10 record: the guard acts on the lowest load estimate (:func:`twist_rates`);
        when that leg is a rod-side fallback leg, extend its current stretch (consecutive
        periods) or open a new one. ``head_end_Pa`` is the head reading of the stretch's last
        guarded period, where the guard stopped (compare with ``h*`` of 218.10)."""
        guarded_leg = int(np.argmin(np.asarray(load_estimates_N, dtype=float)))
        if guarded_leg not in self._pressures.fallback_legs:
            return
        if self._fallback_guard_log is None:
            self._fallback_guard_log = []
        period_s = self.config.period_s
        t_s = float(reading.t_s)
        head_force_N = reading.head_only_force_N[guarded_leg]
        head_Pa = float(head_force_N / self.geometry.head_area_m2[guarded_leg])
        stretch = self._last_fallback_guard_stretch(guarded_leg)
        is_continued = stretch is not None and abs(t_s - stretch["t_end_s"] - period_s) < 1e-6
        if not is_continued:
            stretch = {"leg": LEG_ORDER[guarded_leg], "t_start_s": t_s, "periods": 0}
            self._fallback_guard_log.append(stretch)
        stretch["t_end_s"] = t_s
        stretch["periods"] += 1
        stretch["duration_s"] = stretch["periods"] * period_s
        stretch["head_end_Pa"] = head_Pa
        stretch["load_estimate_end_N"] = float(load_estimates_N[guarded_leg])

    def _last_fallback_guard_stretch(self, leg: int) -> dict[str, Any] | None:
        for stretch in reversed(self._fallback_guard_log or []):
            if stretch["leg"] == LEG_ORDER[leg]:
                return stretch
        return None

    def _twist_loop_load_N(self, reading: _Reading) -> float:
        """``n^T P`` of the twist loop: raw, or (R8 C2) through its own low-pass."""
        twist_load = float(self.geometry.twist_vector @ reading.cylinder_force_N)
        if self._twist_load_filter is None:
            return twist_load
        return float(self._twist_load_filter.update(twist_load))

    def _twist_gain_scale(self) -> float | None:
        """Stiffness scale the twist / guard gains are divided by; ``None`` = ``k_nom`` (R7)."""
        r8 = self.config.r8
        if r8.twist_gain_reference is TwistGainReference.NOMINAL:
            return None
        scale = self._state.twist_stiffness_scale
        return r8.pre_probe_stiffness_scale if scale is None else scale

    def _twist_gain_stiffness_N_m(self) -> float | None:
        """Stiffness of the twist / guard gains (P-5); ``None`` = ``k_nom`` unchanged."""
        scale = self._twist_gain_scale()
        if scale is None:
            return None
        return self.geometry.nominal_pad_stiffness_N_m * scale

    def _attitude_rates(self) -> tuple[float, float]:
        state = self._state
        reference_roll, reference_pitch = self._reference_rad()
        roll_error = reference_roll - state.roll_rad
        pitch_error = reference_pitch - state.pitch_rad
        # P2: in the joint mode the upper bound applies to the larger error of both axes.
        joint_error = None
        if self.config.thresholds.integrator_band_mode is IntegratorBandMode.JOINT:
            joint_error = max(abs(roll_error), abs(pitch_error))
        roll_rate, state.roll_integral = self._attitude_pi(
            roll_error, state.roll_integral, joint_error
        )
        pitch_rate, state.pitch_integral = self._attitude_pi(
            pitch_error, state.pitch_integral, joint_error
        )
        return roll_rate, pitch_rate

    def _attitude_pi(
        self, error_rad: float, integral: float, joint_error_rad: float | None = None
    ) -> tuple[float, float]:
        """PI with conditional integration (anti-windup, design 6.2): rate and new integral.

        ``joint_error_rad`` (P2 joint mode) replaces the axis error in the upper-bound test.
        """
        thresholds = self.config.thresholds
        band_low, band_high = thresholds.integrator_band_rad
        upper_test = abs(error_rad) if joint_error_rad is None else joint_error_rad
        if band_low < abs(error_rad) and upper_test < band_high:
            limit = thresholds.integrator_limit_rad_s
            integral = float(np.clip(integral + error_rad * self.config.period_s, -limit, limit))
        gains = self.config.gains
        return gains.attitude_kp_1_s * error_rad + gains.attitude_ki_1_s2 * integral, integral

    def _update_crawler_zone(self, reading: _Reading) -> bool:
        """Crawler-zone latch with hysteresis (14.5 step 8, R1); returns whether it is on.

        The estimate ``c_lr(s - P_bar / k_oil(s))`` low-passes only the oil compression term,
        so the 3 Hz rocking carried by the rod stroke cannot turn the rule into a relay
        (design 16.2), while commanded motion passes without delay.
        """
        state = self._state
        thresholds = self.config.thresholds
        motor_stroke = reading.motor_stroke_m
        compression = reading.cylinder_force_lowpass_N / self.geometry.oil_stiffness_N_m(
            motor_stroke
        )
        slow_clearance = self._clearance_estimate_m(motor_stroke - compression)
        if state.in_crawler_zone and slow_clearance >= thresholds.crawler_zone_release_m:
            state.in_crawler_zone = False
        elif not state.in_crawler_zone and slow_clearance < thresholds.crawler_zone_rearm_m:
            state.in_crawler_zone = True
        if self.config.soil.enable:
            self._hold_crawler_zone_until_liftoff(reading)
        return state.in_crawler_zone

    def _lift_without_retracting(self, leg_speeds: NDArray[np.float64]) -> NDArray[np.float64]:
        """Crawler zone (14.5 step 8): add pure heave so that no leg retracts, then rescale.

        Soil mode (S-2) raises the floor from zero to ``push_speed_fraction v_max``.
        """
        floor_m_s = 0.0
        if self._is_in_soil_mode():
            floor_m_s = self.config.soil.push_speed_fraction * self.geometry.max_speed_m_s
        lifted = leg_speeds + max(0.0, floor_m_s - float(leg_speeds.min()))
        return scale_to_speed_limit(lifted, self.geometry.max_speed_m_s)

    def _update_stroke_end_fault(self, reading: _Reading, leg_speeds: NDArray[np.float64]) -> bool:
        """True once a leg at its stroke end has been asked to extend for the fault time."""
        thresholds = self.config.thresholds
        pushing_at_end = self._legs_pushing_at_stroke_end(reading, leg_speeds)
        state = self._state
        state.stroke_end_steps = state.stroke_end_steps + 1 if pushing_at_end.any() else 0
        return state.stroke_end_steps * self.config.period_s > thresholds.stroke_end_fault_time_s

    def _legs_pushing_at_stroke_end(
        self, reading: _Reading, leg_speeds: NDArray[np.float64]
    ) -> NDArray[np.bool_]:
        thresholds = self.config.thresholds
        at_end = reading.motor_stroke_m >= self.geometry.stroke_soft_max_m - (
            thresholds.stroke_end_fault_margin_m
        )
        return at_end & (leg_speeds > thresholds.stroke_end_fault_speed_m_s)

    def _clip_at_stroke_ends(
        self, reading: _Reading, leg_speeds: NDArray[np.float64]
    ) -> NDArray[np.float64]:
        margin = self.config.thresholds.stroke_end_clip_margin_m
        stroke = reading.motor_stroke_m
        clipped = leg_speeds.copy()
        clipped[(stroke >= self.geometry.stroke_soft_max_m - margin) & (clipped > 0)] = 0.0
        clipped[(stroke <= margin) & (clipped < 0)] = 0.0
        return clipped

    def _update_completion(self, reading: _Reading, filtered_clearance_m: float) -> bool:
        """Completion conditions held for ``done_hold_s`` (14.5 step 11); with the soil response
        never before the lift-off confirmation (S-2)."""
        state = self._state
        state.twist_relaxed_load_N = None
        if self.config.twist_completion_relax.locked_drift_waiver:
            state.twist_waiver_now = None  # edition 8 L-2 record of this period
        if self.config.soil.enable and not self._is_liftoff_confirmed():
            state.complete_since_s = None
            return False
        thresholds = self.config.thresholds
        twist_load = float(self.geometry.twist_vector @ reading.cylinder_force_N)
        # T2: only once the ramped reference has reached the final target.
        is_on_target = (
            self._is_reference_on_target()
            and self._completion_deviation_rad() < thresholds.done_attitude_rad
        )
        # A pure test (no state change): computed once for both branches and the record.
        is_clearance_done = self._is_clearance_done(filtered_clearance_m)
        if self.config.twist_completion_relax.enable and state.phase is C2Phase.LEVEL:
            is_twist_ok = self._is_twist_condition_met(
                reading, twist_load, is_on_target, is_clearance_done
            )
            is_complete_now = is_on_target and is_clearance_done and is_twist_ok
        else:
            is_twist_ok = abs(twist_load) < thresholds.done_twist_N
            is_complete_now = is_on_target and is_clearance_done and is_twist_ok
        state.completion_flags = CompletionFlags(
            is_on_target=bool(is_on_target),
            is_clearance_done=bool(is_clearance_done),
            is_complete=bool(is_complete_now),
        )
        if self.config.has_ed8_changes:  # edition 8 Y8-4 record (completion flags split)
            self._note_completion_trace(reading.t_s, is_on_target, is_clearance_done,
                                        is_twist_ok, is_complete_now)
        if not is_complete_now:
            state.complete_since_s = None
            return False
        if state.complete_since_s is None:
            state.complete_since_s = reading.t_s
            return False
        return reading.t_s - state.complete_since_s >= thresholds.done_hold_s

    def _note_completion_trace(self, t_s: float, is_on_target: bool, is_clearance_done: bool,
                               is_twist_ok: bool, is_complete: bool) -> None:
        """Edition 8 Y8-4 (record only): the completion tests of this period, split."""
        state = self._state
        if state.completion_trace is None:
            state.completion_trace = []
        state.completion_trace.append((float(t_s), int(bool(is_on_target)),
                                       int(bool(is_clearance_done)), int(bool(is_twist_ok)),
                                       int(bool(is_complete))))

    def completion_trace_arrays(self, t_s: NDArray[np.float64]) -> dict[str, NDArray[Any]]:
        """Edition 8 Y8-4: ``ed8_done_flags`` (reads x 4 int8: on target, clearance done, twist
        condition, complete; -1 at a read without a completion test) on the read times
        ``t_s``; empty without the record (read only, for the T4h record)."""
        trace = self._state.completion_trace
        if trace is None:
            return {}
        flags = np.full((len(t_s), 4), -1, dtype=np.int8)
        by_time = {round(entry[0], 6): entry[1:] for entry in trace}
        for row, time_s in enumerate(np.asarray(t_s, dtype=float)):
            entry = by_time.get(round(float(time_s), 6))
            if entry is not None:
                flags[row] = entry
        return {"ed8_done_flags": flags}

    def _is_clearance_done(self, filtered_clearance_m: float) -> bool:
        """Completion clearance: the target within the tolerance, or (spec rev. 70 369.2)
        after the stroke-budget guard acted the lifted level is enough."""
        thresholds = self.config.thresholds
        is_guard_limited = (
            self.config.lift_stroke_guard.enable and self._state.lift_stroke_limited
        )
        if is_guard_limited and filtered_clearance_m >= thresholds.lifted_clearance_m:
            return True
        clearance_error_m = abs(filtered_clearance_m - self._clearance_target_m())
        return clearance_error_m < thresholds.done_clearance_tolerance_m

    # --- relaxed twist completion (P-S8-29) ---

    def _is_twist_condition_met(
        self,
        reading: _Reading,
        twist_load_N: float,
        is_on_target: bool,
        is_clearance_done: bool,
    ) -> bool:
        """Twist condition of a LEVEL completion: ``|D| < done_twist_N`` or the relaxation.

        The relaxation history is updated every LEVEL period, also while ``|D|`` is small.
        """
        is_relax_ok = self._is_twist_relax_ok(
            reading, twist_load_N, is_on_target, is_clearance_done
        )
        if abs(twist_load_N) < self.config.thresholds.done_twist_N:
            return True
        if is_relax_ok:
            self._state.twist_relaxed_load_N = twist_load_N
        return is_relax_ok

    def _is_twist_relax_ok(
        self,
        reading: _Reading,
        twist_load_N: float,
        is_on_target: bool,
        is_clearance_done: bool,
    ) -> bool:
        """P-S8-29: settled attitude and clearance, a twist load that has not risen over the
        window, ``|D| <= max_twist_N`` and (optionally) every lower load at least ``F_min``.

        A break of the attitude or clearance condition (or no LOC yet) restarts the settle time
        and empties the history.
        """
        settings = self.config.twist_completion_relax
        state = self._state
        t_s = float(reading.t_s)
        if not (is_on_target and is_clearance_done and self._is_liftoff_confirmed()):
            self._clear_twist_relax()
            return False
        if state.twist_relax_settled_since_s is None:
            state.twist_relax_settled_since_s = t_s
        history = self._twist_relax_history()
        history.append((t_s, abs(twist_load_N)))
        window_start_s = t_s - settings.window_s - TWIST_RELAX_TIME_TOLERANCE_S
        while history[0][0] < window_start_s:
            history.popleft()
        settled_s = t_s - state.twist_relax_settled_since_s
        if settled_s < settings.settle_s - TWIST_RELAX_TIME_TOLERANCE_S:
            return False
        if not self._is_twist_relax_window_full(history):
            return False
        if not self._has_twist_load_stopped_rising(history):
            if not (settings.locked_drift_waiver and self._is_locked_drift_waived(history)):
                return False
        if abs(twist_load_N) > settings.max_twist_N:
            return False
        if not settings.require_loads_ge_F_min:
            return True
        lower_loads_N = self._load_estimate_N(reading.cylinder_force_lower_N)
        return bool(np.all(lower_loads_N >= self.geometry.F_min_N))

    def _is_twist_relax_window_full(self, history: deque[tuple[float, float]]) -> bool:
        """The history spans the window, one period short at most."""
        window_s = self.config.twist_completion_relax.window_s
        span_s = history[-1][0] - history[0][0]
        return span_s >= window_s - self.config.period_s - TWIST_RELAX_TIME_TOLERANCE_S

    def _has_twist_load_stopped_rising(self, history: deque[tuple[float, float]]) -> bool:
        """``|D|`` now at least ``drop_N`` below the window start, and no rise above the window
        start by more than ``rise_tol_N`` inside the window."""
        settings = self.config.twist_completion_relax
        oldest_twist_N = history[0][1]
        newest_twist_N = history[-1][1]
        largest_twist_N = max(twist_N for _, twist_N in history)
        return (
            newest_twist_N <= oldest_twist_N - settings.drop_N
            and largest_twist_N <= oldest_twist_N + settings.rise_tol_N
        )

    def _is_locked_drift_waived(self, history: deque[tuple[float, float]]) -> bool:
        """Edition 8 L-2 (spec v8 3.8, 16 Y8-10): the "not rising" test is waived when (i) some
        leg has been still under a same-sign sub-hold command for at least the window's periods
        (``LockStartB.still_periods``, counted after each ``apply_floors``; this test runs
        before this period's floors, so it reads the count up to the previous period), (ii)
        the window rise (maximum - start) is at most ``waiver_max_rise_N`` and (iii) ``|D| +
        waiver_margin_N <= max_twist_N``. A waiver is recorded per period."""
        settings = self.config.twist_completion_relax
        lsb = self._state.lock_start_b
        if lsb is None:
            return False
        counts = lsb.still_periods
        need = int(round(settings.window_s / self.config.period_s))
        start_N = history[0][1]
        newest_N = history[-1][1]
        rise_N = max(twist_N for _, twist_N in history) - start_N
        legs = [LEG_ORDER[leg] for leg, count in enumerate(counts) if count >= need]
        if not (legs and rise_N <= settings.waiver_max_rise_N
                and newest_N + settings.waiver_margin_N <= settings.max_twist_N):
            return False
        entry = {"t_s": float(history[-1][0]), "abs_D_N": float(newest_N),
                 "rise_N": float(rise_N), "legs": legs,
                 "still_periods": [int(count) for count in counts]}
        state = self._state
        if state.twist_waivers is None:
            state.twist_waivers = []
        state.twist_waivers.append(entry)
        state.twist_waiver_now = entry
        return True

    def _twist_relax_history(self) -> deque[tuple[float, float]]:
        state = self._state
        if state.twist_relax_history is None:
            state.twist_relax_history = deque()
        return state.twist_relax_history

    def _clear_twist_relax(self) -> None:
        """Settle time and history start again (a break, the TOUCH -> LEVEL entry, a re-level)."""
        state = self._state
        state.twist_relax_settled_since_s = None
        if state.twist_relax_history is not None:
            state.twist_relax_history.clear()

    def _report_twist_relaxed_done(self, t_s: float, twist_load_N: float) -> None:
        """``INFO_TWIST_UNSETTLED:<D kN>`` and the meta counters of a relaxed DONE."""
        state = self._state
        state.twist_relax_done_count += 1
        state.twist_relax_last_D_N = twist_load_N
        self._add_event(t_s, f"{TWIST_RELAX_DONE_EVENT}:{twist_load_N / 1e3:.1f}")
        if state.twist_waiver_now is not None:  # edition 8 L-2 record
            if state.twist_waiver_done is None:
                state.twist_waiver_done = []
            state.twist_waiver_done.append({**state.twist_waiver_now, "done_t_s": float(t_s),
                                            "D_N": float(twist_load_N)})

    def _twist_relax_meta(self) -> dict[str, Any]:
        state = self._state
        meta = {
            "settings": asdict(self.config.twist_completion_relax),
            "n_relaxed_done": state.twist_relax_done_count,
            "last_D_N": state.twist_relax_last_D_N,
        }
        if self.config.twist_completion_relax.locked_drift_waiver:  # edition 8 L-2 record
            meta.update(self.twist_waiver_record())
        return meta

    def twist_waiver_record(self) -> dict[str, Any]:
        """Edition 8 L-2 record (spec v8 16 Y8-10 item 4; record only, read only):
        ``n_waiver_done``, ``waivers`` (the relaxed DONEs that used the waiver: time, ``|D|``,
        window rise, the still legs) and ``n_waiver_periods`` / ``waiver_periods`` (every
        completion test the waiver passed)."""
        state = self._state
        done = list(state.twist_waiver_done or [])
        periods = list(state.twist_waivers or [])
        return {"n_waiver_done": len(done), "waivers": [dict(entry) for entry in done],
                "n_waiver_periods": len(periods),
                "waiver_periods": [dict(entry) for entry in periods]}

    # --- pre-LOC lift slowdown (P-S8-30, spec rev. 73 383) ---

    def _is_in_pre_loc_window(self) -> bool:
        """Soil response on, LEVEL and the lift-off not yet confirmed."""
        return (
            self.config.soil.enable
            and self._state.phase is C2Phase.LEVEL
            and not self._is_liftoff_confirmed()
        )

    def _has_soil_mode_started(self) -> bool:
        soil = self._soil_state()
        return soil.is_soil_mode or soil.soil_mode_start_s is not None

    def _falling_leg_below_on_level(
        self, loads_N: NDArray[np.float64], previous_loads_N: NDArray[np.float64]
    ) -> int | None:
        """Lowest leg among those that fell by ``falling_N`` since the last window period, if it
        reads below the start level; else ``None``."""
        settings = self.config.pre_loc_lift_pause
        drop_N = previous_loads_N - loads_N
        candidate_loads_N = np.where(drop_N >= settings.falling_N, loads_N, np.inf)
        lowest_load_N = float(np.min(candidate_loads_N))
        if not lowest_load_N < settings.on_fraction_of_F_min * self.geometry.F_min_N:
            return None
        return int(np.argmin(candidate_loads_N))

    def _update_pre_loc_pause(self, reading: _Reading) -> None:
        """Start or end the slowdown on this window period's lower load estimates."""
        settings = self.config.pre_loc_lift_pause
        state = self._state
        loads_N = self._load_estimate_N(reading.cylinder_force_lower_N)
        previous_loads_N = state.pre_loc_prev_loads_N
        state.pre_loc_prev_loads_N = loads_N.copy()
        t_s = float(reading.t_s)
        if state.pre_loc_pause_leg is None:
            if previous_loads_N is None:
                return  # first window period: nothing to compare the fall with
            if settings.only_before_soil_mode and self._has_soil_mode_started():
                return
            leg = self._falling_leg_below_on_level(loads_N, previous_loads_N)
            if leg is None:
                return
            state.pre_loc_pause_leg = leg
            state.pre_loc_pause_since_s = t_s
            state.pre_loc_pause_count += 1
            self._add_event(reading.t_s, f"{LIFT_PAUSED_EVENT}:{LEG_ORDER[leg]}")
            return
        watched_load_N = loads_N[state.pre_loc_pause_leg]
        is_recovered = watched_load_N >= settings.off_fraction_of_F_min * self.geometry.F_min_N
        pause_since_s = state.pre_loc_pause_since_s
        has_timed_out = pause_since_s is not None and (
            t_s - pause_since_s >= settings.max_pause_s - PRE_LOC_PAUSE_TIME_TOLERANCE_S
        )
        if is_recovered or has_timed_out:
            state.pre_loc_pause_leg = None
            state.pre_loc_pause_since_s = None

    def _slow_lift(self, leg_speeds: NDArray[np.float64]) -> NDArray[np.float64]:
        """Cut the common positive heave, then raise the mean back to the slow-lift speed; a
        command whose mean is already at or below that speed stays."""
        settings = self.config.pre_loc_lift_pause
        slow_mean_speed = settings.slow_lift_mean_fraction * self.geometry.max_speed_m_s
        if float(np.mean(leg_speeds)) <= slow_mean_speed:
            return leg_speeds
        without_heave = leg_speeds - max(0.0, float(np.min(leg_speeds)))
        return without_heave + max(0.0, slow_mean_speed - float(np.mean(without_heave)))

    def _apply_pre_loc_lift_pause(
        self, reading: _Reading, leg_speeds: NDArray[np.float64]
    ) -> NDArray[np.float64]:
        """P-S8-30: slow the lift while a leg that is being unloaded before the LOC reads low.

        Leaving the window ends a running slowdown; the soil-mode start does not.
        """
        state = self._state
        if not self.config.pre_loc_lift_pause.enable:
            return leg_speeds
        if not self._is_in_pre_loc_window():
            state.pre_loc_pause_leg = None
            state.pre_loc_pause_since_s = None
            return leg_speeds
        self._update_pre_loc_pause(reading)
        if state.pre_loc_pause_leg is None:
            return leg_speeds
        state.pre_loc_pause_periods += 1
        return self._slow_lift(leg_speeds)

    def _pre_loc_lift_pause_meta(self) -> dict[str, Any]:
        state = self._state
        return {
            "settings": asdict(self.config.pre_loc_lift_pause),
            "pauses": state.pre_loc_pause_count,
            "pause_periods": state.pre_loc_pause_periods,
        }

    # --- LAS-b lift-off approach slowdown (las_targeted_rules.md 1.2, rev1 2) ---

    def _liftoff_slow_state(self) -> _LiftoffSlowState:
        state = self._state
        if state.liftoff_slow is None:
            state.liftoff_slow = _LiftoffSlowState()
        return state.liftoff_slow

    def _apply_liftoff_approach_slow(
        self,
        reading: _Reading,
        leg_speeds: NDArray[np.float64],
        reapproaching: NDArray[np.bool_],
    ) -> NDArray[np.float64]:
        """LAS-b right after the P-S8-30 stage: start (once per run), end check, then the
        scale to the slow mean.

        Every LEVEL step stores its ``rho`` as the next period's ``rho_{k-1}``, before and
        after the start. An ending period keeps its command, unless a ``sum`` / ``time`` end
        starts the end ramp (``end_ramp_periods`` >= 1, las_revA_targeted_rules.md 1.3), which
        acts from the end period on.
        """
        slow = self._liftoff_slow_state()
        slow.has_level_step_run = True
        slow.has_loc_been_seen = slow.has_loc_been_seen or self._is_liftoff_confirmed()
        loads_N = np.asarray(self._load_estimate_N(reading.cylinder_force_lower_N), dtype=float)
        is_reapproaching = bool(np.any(reapproaching))
        rho, lightest_leg = diagonal_deficit_ratio(loads_N)
        should_start = slow.is_armed and self._liftoff_slow_start_gates_hold(
            loads_N, rho, leg_speeds, is_reapproaching
        )
        rho_before = slow.previous_rho
        slow.previous_rho = rho
        if should_start:
            slow.is_armed = False
            slow.is_active = True
            slow.start_s = float(reading.t_s)
            slow.start_leg = lightest_leg
            slow.start_rho = float(rho)
            slow.start_rho_prev = rho_before
            self._add_event(reading.t_s, f"{LIFTOFF_SLOW_EVENT}:{LEG_ORDER[lightest_leg]}")
        if slow.is_ramp_running:
            return self._liftoff_ramp_period(reading.t_s, leg_speeds, is_reapproaching)
        if not slow.is_active:
            return leg_speeds
        reason = self._liftoff_slow_end_reason(loads_N, is_reapproaching, float(reading.t_s))
        if reason is not None:
            self._end_liftoff_slow(reading.t_s, reason)
            if self._should_start_liftoff_ramp(reason):
                slow.ramp_step = 1
                slow.ramp_start_factor = slow.last_scale_factor
                return self._ramped_liftoff_speeds(reading.t_s, leg_speeds)
            return leg_speeds
        slow.active_periods += 1
        return self._scaled_to_liftoff_slow_mean(leg_speeds)

    def _should_start_liftoff_ramp(self, reason: LiftoffSlowEnd) -> bool:
        """Rules 1.3: only a ``sum`` / ``time`` end whose last acted period was scaled."""
        ramp_periods = self.config.liftoff_approach_slow.end_ramp_periods
        is_quiet_end = reason in (LiftoffSlowEnd.SUM, LiftoffSlowEnd.TIME)
        return (
            ramp_periods >= 1
            and is_quiet_end
            and self._liftoff_slow_state().last_scale_factor < 1.0
        )

    def _liftoff_ramp_period(
        self, t_s: float, leg_speeds: NDArray[np.float64], is_reapproaching: bool
    ) -> NDArray[np.float64]:
        """A LEVEL period of a running ramp: the cancels of rules 1.3 in their order, then
        the ramp scale."""
        cancel = self._liftoff_ramp_cancel_reason(is_reapproaching)
        if cancel is not None:
            self._end_liftoff_ramp(t_s, cancel)
            return leg_speeds
        return self._ramped_liftoff_speeds(t_s, leg_speeds)

    def _liftoff_ramp_cancel_reason(self, is_reapproaching: bool) -> LiftoffRampEnd | None:
        """``loc``, ``phase`` (the LEVEL step outside LEVEL), ``soil``, ``reapproach``,
        ``zone``; the ``phase`` cancel of a period without a LEVEL step is in
        :meth:`_finish_liftoff_slow_period`."""
        slow = self._liftoff_slow_state()
        if slow.has_loc_been_seen:
            return LiftoffRampEnd.LOC
        if self._state.phase is not C2Phase.LEVEL:
            return LiftoffRampEnd.PHASE
        if self._has_soil_mode_started():
            return LiftoffRampEnd.SOIL
        if is_reapproaching:
            return LiftoffRampEnd.REAPPROACH
        settings = self.config.liftoff_approach_slow
        if not settings.require_soil_response and not self._state.in_crawler_zone:
            return LiftoffRampEnd.ZONE
        return None

    def _ramped_liftoff_speeds(
        self, t_s: float, leg_speeds: NDArray[np.float64]
    ) -> NDArray[np.float64]:
        """``u max(lambda_m, gamma v_max / mean(u))`` when the mean is above ``gamma v_max``,
        else ``u``; the same scale on every leg, so the attitude / twist ratios stay."""
        slow = self._liftoff_slow_state()
        ramp_periods = self.config.liftoff_approach_slow.end_ramp_periods
        assert slow.ramp_start_factor is not None  # set when the ramp started
        ramp_factor = liftoff_ramp_factor(slow.ramp_start_factor, slow.ramp_step, ramp_periods)
        slow_mean_m_s = (
            self.config.liftoff_approach_slow.slow_mean_fraction * self.geometry.max_speed_m_s
        )
        mean_m_s = float(np.mean(leg_speeds))
        output = leg_speeds
        if mean_m_s > slow_mean_m_s:
            output = leg_speeds * max(ramp_factor, slow_mean_m_s / mean_m_s)
            slow.ramp_scaled_periods += 1
        slow.ramp_periods_applied += 1
        slow.ramp_step += 1
        if slow.ramp_step > ramp_periods:
            self._end_liftoff_ramp(t_s, LiftoffRampEnd.DONE)
        return output

    def _end_liftoff_ramp(self, t_s: float, reason: LiftoffRampEnd) -> None:
        slow = self._liftoff_slow_state()
        slow.ramp_end_s = float(t_s)
        slow.ramp_end_reason = reason
        self._add_event(t_s, f"{LIFTOFF_SLOW_RAMP_END_EVENT}:{reason}")

    def _liftoff_slow_start_gates_hold(
        self,
        loads_N: NDArray[np.float64],
        rho: float,
        leg_speeds: NDArray[np.float64],
        is_reapproaching: bool,
    ) -> bool:
        """S1 .. S8 of rules 1.2 with S7' of rev1 2 (``rho`` of this period against the stored
        ``rho_{k-1}``; no previous LEVEL period = not rising)."""
        settings = self.config.liftoff_approach_slow
        slow = self._liftoff_slow_state()
        is_window_open = (
            (self.config.soil.enable or not settings.require_soil_response)
            and self._state.phase is C2Phase.LEVEL
            and not slow.has_loc_been_seen
            and not self._has_soil_mode_started()
            and self._state.in_crawler_zone
            and not is_reapproaching
        )
        if not is_window_open:
            return False
        previous_rho = slow.previous_rho
        is_twist_rising = (
            previous_rho is not None and rho >= settings.rho_on and rho > previous_rho
        )
        is_sum_heavy = (
            float(np.sum(loads_N)) >= settings.sum_on_fraction_W * self._reference_weight_N()
        )
        is_leg_light = (
            float(np.min(loads_N))
            < settings.light_leg_fraction_of_F_min * self.geometry.F_min_N
        )
        is_fast = (
            float(np.mean(leg_speeds))
            > settings.slow_mean_fraction * self.geometry.max_speed_m_s
        )
        return is_sum_heavy and is_leg_light and is_twist_rising and is_fast

    def _liftoff_slow_end_reason(
        self, loads_N: NDArray[np.float64], is_reapproaching: bool, t_s: float
    ) -> LiftoffSlowEnd | None:
        """The end table of rules 1.2 in its order; the ``sum`` count is updated here (active
        periods only, back to 0 on a period below the level)."""
        settings = self.config.liftoff_approach_slow
        slow = self._liftoff_slow_state()
        if slow.has_loc_been_seen:
            return LiftoffSlowEnd.LOC
        if self._state.phase is not C2Phase.LEVEL:
            return LiftoffSlowEnd.PHASE
        if self._has_soil_mode_started():
            return LiftoffSlowEnd.SOIL
        if is_reapproaching:
            return LiftoffSlowEnd.REAPPROACH
        if not settings.require_soil_response and not self._state.in_crawler_zone:
            return LiftoffSlowEnd.ZONE  # spec 436.9.4: the ABL stand-in of loc / soil
        if float(np.sum(loads_N)) >= settings.sum_off_fraction_W * self._reference_weight_N():
            slow.sum_periods += 1
        else:
            slow.sum_periods = 0
        if (
            slow.sum_periods >= settings.off_periods
            and slow.active_periods >= settings.min_active_periods
        ):
            return LiftoffSlowEnd.SUM
        assert slow.start_s is not None  # active implies started
        if t_s - slow.start_s >= settings.max_s - LIFTOFF_SLOW_TIME_TOLERANCE_S:
            return LiftoffSlowEnd.TIME
        return None

    def _scaled_to_liftoff_slow_mean(
        self, leg_speeds: NDArray[np.float64]
    ) -> NDArray[np.float64]:
        """``u gamma v_max / mean(u)`` when the mean is above ``gamma v_max``, else ``u``; the
        scale used is kept as the ramp's ``lambda_0``."""
        slow = self._liftoff_slow_state()
        slow_mean_m_s = (
            self.config.liftoff_approach_slow.slow_mean_fraction * self.geometry.max_speed_m_s
        )
        mean_m_s = float(np.mean(leg_speeds))
        if mean_m_s <= slow_mean_m_s:
            slow.last_scale_factor = 1.0
            return leg_speeds
        slow.scaled_periods += 1
        scale = slow_mean_m_s / mean_m_s
        slow.last_scale_factor = scale
        return leg_speeds * scale

    def _end_liftoff_slow(self, t_s: float, reason: LiftoffSlowEnd) -> None:
        slow = self._liftoff_slow_state()
        slow.is_active = False
        slow.end_s = float(t_s)
        slow.end_reason = reason
        self._add_event(t_s, f"{LIFTOFF_SLOW_END_EVENT}:{reason}")

    def _finish_liftoff_slow_period(self, t_s: float) -> None:
        """After the phase command: a period without a LEVEL step forgets ``rho_{k-1}`` and
        ends a running slowdown, then a running end ramp (both reason ``phase``)."""
        slow = self._liftoff_slow_state()
        if slow.has_level_step_run:
            return
        slow.previous_rho = None
        if slow.is_active:
            self._end_liftoff_slow(t_s, LiftoffSlowEnd.PHASE)
        if slow.is_ramp_running:
            self._end_liftoff_ramp(t_s, LiftoffRampEnd.PHASE)

    def _liftoff_approach_slow_meta(self) -> dict[str, Any]:
        slow = self._state.liftoff_slow
        meta: dict[str, Any] = {"settings": asdict(self.config.liftoff_approach_slow)}
        if slow is None:
            return meta
        meta.update(
            {
                "start_s": slow.start_s,
                "start_leg": None if slow.start_leg is None else LEG_ORDER[slow.start_leg],
                "start_rho": slow.start_rho,
                "start_rho_prev": slow.start_rho_prev,
                "end_s": slow.end_s,
                "end_reason": None if slow.end_reason is None else str(slow.end_reason),
                "active_periods": slow.active_periods,
                "scaled_periods": slow.scaled_periods,
                "ramp": {
                    "n_r": self.config.liftoff_approach_slow.end_ramp_periods,
                    "start_factor": slow.ramp_start_factor,
                    "periods_applied": slow.ramp_periods_applied,
                    "scaled_periods": slow.ramp_scaled_periods,
                    "end_t_s": slow.ramp_end_s,
                    "end_reason": (
                        None if slow.ramp_end_reason is None else str(slow.ramp_end_reason)
                    ),
                },
            }
        )
        return meta

    # --- stroke-budget guard and stroke-end FAULT (P-S8-28, spec rev. 70 369.2 .. 369.4) ---

    def _apply_lift_stroke_guard(
        self, reading: _Reading, leg_speeds: NDArray[np.float64]
    ) -> NDArray[np.float64]:
        """Keep an extending leg below ``s_g`` once the lift-off is confirmed (369.2).

        Shift every leg down by the fastest guarded leg's speed when the crawler is clear
        enough (the attitude and twist parts stay), otherwise stop every leg; the hold of the
        attitude integrators and its time limit are in :meth:`_level`.
        """
        settings = self.config.lift_stroke_guard
        if not settings.enable or self._state.phase is not C2Phase.LEVEL:
            return leg_speeds
        if not self._is_liftoff_confirmed():
            return leg_speeds
        guarded = self._lift_guarded_legs(reading, leg_speeds)
        if not guarded.any():
            return leg_speeds
        mode = self._lift_guard_mode(reading)
        if mode is LiftGuardMode.SHIFT_DOWN:
            guarded_speeds = leg_speeds - float(leg_speeds[guarded].max())
        else:
            guarded_speeds = self._zero_speeds()
        self._record_lift_guard_period(reading.t_s, guarded, mode)
        return guarded_speeds

    def _lift_guarded_legs(
        self, reading: _Reading, leg_speeds: NDArray[np.float64]
    ) -> NDArray[np.bool_]:
        """Legs extending that would reach ``s_g`` within ``lookahead_periods``."""
        settings = self.config.lift_stroke_guard
        guard_stroke_m = (
            self.geometry.stroke_soft_max_m - STROKE_END_MARGIN_M - settings.extra_margin_m
        )
        lookahead_s = settings.lookahead_periods * self.config.period_s
        predicted_stroke_m = reading.motor_stroke_m + np.maximum(leg_speeds, 0.0) * lookahead_s
        return (leg_speeds > 0.0) & (predicted_stroke_m >= guard_stroke_m)

    def _lift_guard_mode(self, reading: _Reading) -> LiftGuardMode:
        """Shift down only outside the crawler zone with the clearance estimate above the
        lifted level plus the margin; a lower crawler must not be set down again."""
        lifted_m = self.config.thresholds.lifted_clearance_m
        margin_m = self.config.lift_stroke_guard.shift_clearance_margin_m
        if self._state.in_crawler_zone:
            return LiftGuardMode.HOLD_ALL
        if self._clearance_estimate_m(reading.rod_stroke_m) <= lifted_m + margin_m:
            return LiftGuardMode.HOLD_ALL
        return LiftGuardMode.SHIFT_DOWN

    def _record_lift_guard_period(
        self, t_s: float, guarded: NDArray[np.bool_], mode: LiftGuardMode
    ) -> None:
        """Latch, legs, counts and the first warning of this LEVEL entry."""
        state = self._state
        state.lift_stroke_limited = True
        state.lift_guard_mode = mode
        state.lift_guard_legs = tuple(int(leg) for leg in np.flatnonzero(guarded))
        if mode is LiftGuardMode.SHIFT_DOWN:
            state.lift_guard_shift_periods += 1
        else:
            state.lift_guard_hold_periods += 1
        if not state.is_lift_guard_warned:
            state.is_lift_guard_warned = True
            legs = _leg_names(state.lift_guard_legs)
            self._add_event(t_s, f"{LIFT_GUARD_WARNING_EVENT}:{legs}", is_warning=True)
        self._note_soil_guard_period(t_s, mode)

    def _clear_lift_guard_latch(self) -> None:
        """LEVEL entry: the guard latch and its warning start again."""
        state = self._state
        state.lift_stroke_limited = False
        state.is_lift_guard_warned = False

    def _has_lift_guard_hold_expired(self, t_s: float) -> bool:
        """A hold period: track the run of holds and say whether it reached the limit while
        the phase is still LEVEL (a DONE in this period wins)."""
        state = self._state
        if state.lift_guard_hold_since_s is None:
            state.lift_guard_hold_since_s = float(t_s)
        held_s = t_s - state.lift_guard_hold_since_s
        state.lift_guard_longest_hold_s = max(state.lift_guard_longest_hold_s, held_s)
        if state.phase is not C2Phase.LEVEL:
            return False
        hold_limit_s = self.config.lift_stroke_guard.hold_limit_s
        return held_s >= hold_limit_s - REAPPROACH_WINDOW_TOLERANCE_S

    def _fault_on_lift_guard_hold(self, t_s: float) -> NDArray[np.float64]:
        """``FAULT_LIFT_STROKE_LIMIT:<legs>`` -> FAULT, or first the stroke-end re-ground."""
        legs = _leg_names(self._state.lift_guard_legs)
        return self._enter_lift_guard_fault(t_s, f"{LIFT_GUARD_FAULT_EVENT}:{legs}")

    def _enter_lift_guard_fault(self, t_s: float, event_name: str) -> NDArray[np.float64]:
        """The guard FAULT handling: event, FAULT, the U-S8-79 re-ground of the lifted legs."""
        state = self._state
        self._add_event(t_s, event_name, is_warning=True)
        state.phase = C2Phase.FAULT
        if self._starts_stroke_end_reground(t_s):
            state.phase = C2Phase.FAULT_REGROUND
        return self._zero_speeds()

    # --- soil guard stop (P-S8-36 SGS, spec 427.9 / 427.12.3) ---

    def _is_soil_stop_scope_met(self) -> bool:
        """P-S8-36 is armed: ``"soil_sign"`` needs the latched soil sign of the LOC,
        ``"any_loc"`` (spec 427.12.5) any confirmed LOC. A revoked or missing LOC disarms both
        (the latch is cleared; the guard itself runs only after a confirmed LOC)."""
        if self.config.lift_stroke_guard.soil_stop_scope == SOIL_STOP_SCOPE_ANY_LOC:
            return self._is_liftoff_confirmed()
        return self._state.guard_soil_sign is not None

    def _note_soil_guard_period(self, t_s: float, mode: LiftGuardMode) -> None:
        """An armed guard period: record its first time; with ``soil_stop`` the stop is due in
        this period (:meth:`_level` acts after the LEVEL step)."""
        state = self._state
        if not self._is_soil_stop_scope_met() or state.soil_stop is not None:
            return
        if state.soil_guard_first_s is None:
            state.soil_guard_first_s = float(t_s)
        if self.config.lift_stroke_guard.soil_stop and state.soil_stop_due is None:
            state.soil_stop_due = (float(t_s), state.lift_guard_legs, mode)

    def _stop_on_soil_guard(
        self, integrals_at_start: tuple[float, float], leg_speeds: NDArray[np.float64]
    ) -> NDArray[np.float64]:
        """Spec 427.12.3: the due stop through the guard FAULT handling, with the attitude
        integrators of the period start and DONE blocked. A FAULT that the LEVEL step already
        raised in this period (stroke end, hold limit) is kept without the soil event."""
        state = self._state
        due = state.soil_stop_due
        state.soil_stop_due = None
        if due is None:
            return leg_speeds
        if state.phase in (C2Phase.FAULT, C2Phase.FAULT_REGROUND):
            state.soil_stop_preempted = state.phase.name.lower()
            return leg_speeds
        t_s, guarded_legs, mode = due
        legs = _leg_names(guarded_legs)
        state.soil_stop = {
            "t_s": round(t_s, 2),
            "legs": legs,
            "mode": str(mode),
            "soil_sign": state.guard_soil_sign,
            "done_blocked": state.phase is C2Phase.DONE,
        }
        state.roll_integral, state.pitch_integral = integrals_at_start
        state.complete_since_s = None
        return self._enter_lift_guard_fault(t_s, f"{LIFT_GUARD_SOIL_STOP_EVENT}:{legs}")

    def _latch_guard_soil_sign(self, t_s: float) -> None:
        """Every confirmed LOC judges the soil sign again (spec 427.12.1 item 3)."""
        state = self._state
        if not self._is_liftoff_confirmed():
            return
        state.guard_soil_sign = self._loc_soil_sign_reason()
        entry = {"t_s": round(float(t_s), 2), "sign": state.guard_soil_sign}
        state.guard_soil_sign_history = (*state.guard_soil_sign_history, entry)

    def _clear_guard_soil_sign_without_loc(self, t_s: float) -> None:
        """After every update: a LOC that is gone (revoked) clears the latch; the next LOC
        judges again."""
        state = self._state
        if state.guard_soil_sign is None or self._is_liftoff_confirmed():
            return
        state.guard_soil_sign = None
        entry = {"t_s": round(float(t_s), 2), "sign": None, "cleared": True}
        state.guard_soil_sign_history = (*state.guard_soil_sign_history, entry)

    def _report_stroke_end_fault(
        self, reading: _Reading, leg_speeds: NDArray[np.float64]
    ) -> None:
        """369.3: ``FAULT_STROKE_END:<legs>`` with the legs pushing at the end (when named)."""
        if not self.config.lift_stroke_guard.name_stroke_end_fault:
            return
        pushing = self._legs_pushing_at_stroke_end(reading, leg_speeds)
        legs = _leg_names(tuple(int(leg) for leg in np.flatnonzero(pushing)))
        self._add_event(reading.t_s, f"{STROKE_END_FAULT_EVENT}:{legs}", is_warning=True)

    def _starts_stroke_end_reground(self, t_s: float) -> bool:
        """369.4 (U-S8-79): a stroke-end FAULT in LEVEL re-grounds the healthy legs whose lower
        estimate read below 0 N on the last two samples, each over ``stroke_end_travel_m``.

        A run without a target is still recorded (``no_target``) and the FAULT stays. There is
        no faulty sensor, so no head reading is held.
        """
        settings = self.config.fault_reground
        state = self._state
        if not (settings.enable and settings.stroke_end_entry):
            return False
        if not state.fault_reground_history:
            return False
        run = self._new_fault_reground_run(t_s, ())
        run.trigger = RegroundTrigger.STROKE_END
        for target in run.targets:
            # The plane-gap estimate reads a non-planar floor as too small a gap (rev. 70 R).
            target.max_travel_m = settings.stroke_end_travel_m
        state.fault_reground = run
        if not run.targets:
            run.end_s, run.end_reason = t_s, RegroundEnd.NO_TARGET
            return False
        legs = _leg_names(tuple(target.leg for target in run.targets))
        self._add_event(t_s, f"{fault_reground.START_EVENT}:{legs}", is_warning=True)
        return True

    def _lift_stroke_guard_meta(self) -> dict[str, Any]:
        state = self._state
        shift_periods = state.lift_guard_shift_periods
        hold_periods = state.lift_guard_hold_periods
        return {
            "settings": asdict(self.config.lift_stroke_guard),
            "periods": shift_periods + hold_periods,
            "mode_counts": {
                str(LiftGuardMode.SHIFT_DOWN): shift_periods,
                str(LiftGuardMode.HOLD_ALL): hold_periods,
            },
            "hold_s": state.lift_guard_longest_hold_s,
            # P-S8-36 (spec 427.12.3); the switch itself is ``settings.soil_stop``.
            "soil_stop_enabled": self.config.lift_stroke_guard.soil_stop,
            "soil_sign": state.guard_soil_sign,
            "soil_sign_history": [
                dict(entry)
                for entry in state.guard_soil_sign_history[:SOIL_SIGN_HISTORY_META_LIMIT]
            ],
            "soil_guard_first_s": (
                None if state.soil_guard_first_s is None else round(state.soil_guard_first_s, 2)
            ),
            "soil_stop": None if state.soil_stop is None else dict(state.soil_stop),
            "soil_stop_preempted": state.soil_stop_preempted,
        }

    # --- soil response S-1 .. S-5 (spec rev. 57 282.4 / 285) ---

    def _soil_state(self) -> _SoilState:
        state = self._state
        if state.soil is None:
            state.soil = _SoilState()
        return state.soil

    def _is_liftoff_confirmed(self) -> bool:
        return self._soil_state().is_liftoff_confirmed

    def _is_in_soil_mode(self) -> bool:
        """S-2 is acting: soil mode started and no lift-off confirmed yet."""
        if not self.config.soil.enable:
            return False
        soil = self._soil_state()
        return soil.is_soil_mode and not soil.is_liftoff_confirmed

    def _active_corner_bias_m(self) -> NDArray[np.float64] | None:
        """S-3 bias ``b_k`` in force, ``None`` when off or zero (commands stay bit for bit)."""
        if not self.config.soil.enable:
            return None
        soil = self._soil_state()
        return soil.corner_bias_m if soil.has_corner_bias else None

    def _clearance_corners_m(self, rod_stroke_m: ArrayLike) -> NDArray[np.float64]:
        """Crawler-corner clearance of the control paths: ``c_k``, or ``c_k - b_k`` (S-3)."""
        corners = self.geometry.clearance_corners_m(rod_stroke_m)
        bias = self._active_corner_bias_m()
        return corners if bias is None else corners - bias

    def _clearance_estimate_m(self, rod_stroke_m: ArrayLike) -> float:
        return float(np.min(self._clearance_corners_m(rod_stroke_m)))

    def _reference_weight_N(self) -> float:
        """``W_ref``: YAML superstructure mass times g (S-1 plausibility, S-5 record)."""
        mass_kg = self.geometry.superstructure_mass_kg
        if mass_kg is None:
            mass_kg = BODY_MASS_WITHOUT_YAML_KG
        return mass_kg * STANDARD_GRAVITY_M_S2

    def _period_raw_attitude_rad(self) -> tuple[float, float]:
        """Mean raw tilt of this period; without IMU-rate samples the raw tilt of the
        period-mean specific force (P-S9-4 asks for a raw tilt, not the filtered attitude)."""
        state = self._state
        tilts = state.period_raw_tilts
        if not tilts:
            return state.period_mean_raw_tilt_rad
        roll = float(np.mean([tilt.roll_rad for tilt in tilts]))
        pitch = float(np.mean([tilt.pitch_rad for tilt in tilts]))
        return roll, pitch

    def _record_settle_tilt(self) -> None:
        """P-S9-4 without CHECK: the settle attitude is the mean raw tilt of the first
        ``settle_tilt_samples`` TOUCH periods (with CHECK it is the CHECK attitude)."""
        soil = self._soil_state()
        if self._has_check() or soil.settle_attitude_rad is not None:
            return
        if self._state.phase is not C2Phase.TOUCH:
            return
        soil.settle_tilts.append(self._period_raw_attitude_rad())
        if len(soil.settle_tilts) >= self.config.soil.settle_tilt_samples:
            roll, pitch = np.mean(soil.settle_tilts, axis=0)
            soil.settle_attitude_rad = (float(roll), float(pitch))

    def _settle_attitude_rad(self) -> tuple[float, float] | None:
        if self._has_check():
            return self._state.crawler_attitude_rad
        return self._soil_state().settle_attitude_rad

    def _is_plateau_period(self) -> bool:
        """S-1 window condition on the output applied during the period before this sample:
        no leg retracting and the mean speed at least the window fraction of ``v_max``."""
        applied = np.asarray(self._state.applied_output_m_s, dtype=float)
        min_mean_m_s = self.config.soil.plateau_mean_speed_fraction * self.geometry.max_speed_m_s
        return bool(np.all(applied >= 0.0) and float(np.mean(applied)) >= min_mean_m_s)

    def _plateau_tail(self) -> list[_PlateauSample] | None:
        """Shortest tail of the window spanning ``plateau_window_m`` of mean motor stroke."""
        window = self._soil_state().window
        span_m = self.config.soil.plateau_window_m
        last_stroke_m = window[-1].mean_motor_stroke_m
        if last_stroke_m - window[0].mean_motor_stroke_m < span_m:
            return None
        start = len(window) - 1
        while start > 0 and last_stroke_m - window[start].mean_motor_stroke_m < span_m:
            start -= 1
        return list(window)[start:]

    def _plateau_rise_N(self, tail: list[_PlateauSample]) -> float:
        """Load-sum rise over ``plateau_window_m`` of a first-order fit on the mean stroke
        (end-point difference below three samples)."""
        strokes_m = np.array([sample.mean_motor_stroke_m for sample in tail])
        loads_N = np.array([sample.load_sum_N for sample in tail])
        if len(tail) >= 3:
            slope_N_m = float(np.polyfit(strokes_m - strokes_m.mean(), loads_N, 1)[0])
        else:
            slope_N_m = (loads_N[-1] - loads_N[0]) / max(strokes_m[-1] - strokes_m[0], 1e-9)
        return slope_N_m * self.config.soil.plateau_window_m

    def _update_liftoff_window(self, reading: _Reading) -> None:
        """S-1 (P-S9-2): one LEVEL period of the load-sum plateau window before the LOC."""
        soil = self._soil_state()
        if soil.is_liftoff_confirmed:
            return
        self._start_window_record(float(reading.t_s))
        if self._is_window_held_by_reapproach(reading.t_s):
            return
        if not self._is_plateau_period():
            soil.window.clear()
            return
        soil.window.append(
            _PlateauSample(
                t_s=float(reading.t_s),
                mean_motor_stroke_m=float(np.mean(reading.motor_stroke_m)),
                load_sum_N=float(np.sum(reading.cylinder_force_N)),
                corner_clearance_m=self.geometry.clearance_corners_m(reading.rod_stroke_m),
                raw_attitude_rad=self._period_raw_attitude_rad(),
            )
        )
        tail = self._plateau_tail()
        if tail is None:
            return
        settings = self.config.soil
        rise_N = self._plateau_rise_N(tail)
        mean_load_N = float(np.array([sample.load_sum_N for sample in tail]).mean())
        soil.last_tail_ok = True
        soil.last_rise_N = float(rise_N)
        soil.last_tail_mean_load_N = mean_load_N
        is_flat = rise_N <= settings.plateau_rise_max_N
        if is_flat and mean_load_N >= settings.plausibility_fraction * self._reference_weight_N():
            self._confirm_liftoff(reading.t_s, tail, mean_load_N)

    def _start_window_record(self, t_s: float) -> None:
        """S2D record (no command effect): the last update's rise becomes ``R_{k-1}`` when it
        was the previous period; this update's values start empty."""
        soil = self._soil_state()
        max_gap_s = SOIL_DEFER_PREVIOUS_PERIOD_FACTOR * self.config.period_s
        is_previous_period = soil.window_t_s is not None and t_s - soil.window_t_s <= max_gap_s
        soil.prev_rise_N = soil.last_rise_N if soil.last_tail_ok and is_previous_period else None
        soil.window_t_s = t_s
        soil.last_tail_ok = False
        soil.last_rise_N = None
        soil.last_tail_mean_load_N = None

    def _is_window_held_by_reapproach(self, t_s: float) -> bool:
        """P-S8-32 LWa (spec 419.2): with a re-approach active this period the window takes
        no sample and is cleared (one event per non-empty window cleared)."""
        if self.config.liftoff_window_reapproach.mode is not LiftoffWindowReapproach.RESTART:
            return False
        active_legs = sorted(self._state.active_reapproaches)
        if not active_legs:
            return False
        window = self._soil_state().window
        if window:
            self._state.loc_window_restart_count += 1
            names = ",".join(LEG_ORDER[leg] for leg in active_legs)
            self._add_event(t_s, f"{LOC_WINDOW_RESTART_EVENT}:{names}")
        window.clear()
        return True

    def _liftoff_window_reapproach_meta(self) -> dict[str, Any]:
        return {
            "mode": str(self.config.liftoff_window_reapproach.mode),
            "restarts": self._state.loc_window_restart_count,
        }

    def _corner_bias_m(self, sample: _PlateauSample) -> NDArray[np.float64]:
        """S-3 raw ``b_k = c_k(t_P) - (rho_k - min rho)``: at ``t_P`` the last corner has just
        left the rut, and the body attitude change since the settle lifted corner ``k`` by
        ``rho_k = y_k d_phi - x_k d_theta``."""
        settle_rad = self._settle_attitude_rad()
        if settle_rad is None:
            settle_rad = sample.raw_attitude_rad
        roll_change = sample.raw_attitude_rad[0] - settle_rad[0]
        pitch_change = sample.raw_attitude_rad[1] - settle_rad[1]
        corners_xy = self.geometry.crawler_corners_xy_m
        corner_rise = corners_xy[:, 1] * roll_change - corners_xy[:, 0] * pitch_change
        return sample.corner_clearance_m - (corner_rise - corner_rise.min())

    def _confirm_liftoff(
        self, t_s: float, tail: list[_PlateauSample], mean_load_N: float
    ) -> None:
        """LOC: store ``t_P``, ``W_hat`` and the S-3 bias, end soil mode, report (S-5); then
        the P-S8-33 watch starts."""
        soil = self._soil_state()
        settings = self.config.soil
        plateau_start = tail[0]
        soil.is_liftoff_confirmed = True
        soil.is_soil_mode = False
        soil.liftoff_s = float(t_s)
        soil.plateau_start_s = plateau_start.t_s
        soil.weight_estimate_N = mean_load_N
        soil.weight_ratio = mean_load_N / self._reference_weight_N()
        soil.clearance_at_plateau_start_m = float(plateau_start.corner_clearance_m.min())
        soil.clearance_at_liftoff_m = float(tail[-1].corner_clearance_m.min())
        raw_bias_m = self._corner_bias_m(plateau_start)
        soil.corner_bias_raw_m = raw_bias_m
        bias_m = np.maximum(raw_bias_m, 0.0)  # never raise a corner's clearance estimate
        # User decision 2026-10-26 (n-1): whether the bias applies is judged on the
        # stroke-based c_min(t_P), not on max b_k. b_k carries the IMU attitude change, and an
        # attitude error alone (filter lag 0.4 deg x 2.7 m crawler width = 19 mm) must not
        # switch the bias on. c_min(t_P) > dead zone implies max b_k > dead zone (b_k = c_k at
        # the lowest-rise corner), so this only drops biases the old rule would have applied.
        if soil.clearance_at_plateau_start_m <= settings.corner_bias_deadzone_m:
            bias_m = np.zeros(LEG_COUNT)
        anchor_bias_m = self._loc_anchor_bias_m(raw_bias_m, soil.clearance_at_plateau_start_m)
        soil.is_loc_anchor_applied = anchor_bias_m is not None
        if anchor_bias_m is not None:
            bias_m = anchor_bias_m
        soil.corner_bias_m = bias_m
        self._add_event(t_s, SOIL_EVENT_LIFTOFF_CONFIRMED)
        if soil.is_loc_anchor_applied:
            values_mm = ",".join(f"{value:.1f}" for value in _corner_values_in_leg_order_mm(bias_m))
            self._add_event(t_s, f"{SOIL_EVENT_LOC_ANCHOR}:{values_mm}")
        elif soil.has_corner_bias:
            self._add_event(t_s, f"{SOIL_EVENT_CLEARANCE_BIAS}:{_corner_values_mm(bias_m)}")
        low, high = settings.weight_record_range
        if not low <= soil.weight_ratio <= high:
            self._add_event(
                t_s, f"{SOIL_EVENT_WEIGHT_MISMATCH}:{soil.weight_ratio:.3f}", is_warning=True
            )
        self._apply_slope_clearance_margin(t_s)
        if self.config.loc_revoke.enable:
            self._start_loc_revoke_watch()
        if self.config.diff_sink.enable:
            self._diff_sink_note_loc(t_s)
        self._latch_guard_soil_sign(t_s)

    # --- LOC revocation (P-S8-33 L1gs, spec 424.10 / 424.10.2) ---

    def _start_loc_revoke_watch(self) -> None:
        state = self._state
        soil = self._soil_state()
        settings = self.config.loc_revoke
        if not soil.is_liftoff_confirmed or len(state.loc_revokes) >= settings.max_revokes:
            return
        if settings.soil_gate and not self._has_loc_soil_sign():
            return
        if state.last_reading is None:
            return  # a LOC forced before any update (benches): no LOC stroke to watch from
        state.loc_revoke_watch = _LocRevokeWatch(
            stroke_loc_m=float(np.mean(state.last_reading.motor_stroke_m)),
            weight_estimate_N=float(soil.weight_estimate_N),
        )

    def _watch_loc_revoke(self) -> None:
        """One period of the P-S8-33 watch, after the command of the period."""
        state = self._state
        watch = state.loc_revoke_watch
        if watch is None:
            return
        settings = self.config.loc_revoke
        reading = state.last_reading
        mean_stroke_m = float(np.mean(reading.motor_stroke_m))
        if (
            not self._soil_state().is_liftoff_confirmed
            or state.phase is not C2Phase.LEVEL
            or mean_stroke_m - watch.stroke_loc_m >= settings.watch_m
        ):
            state.loc_revoke_watch = None  # first DONE, LOC gone or watch_m past the LOC
            return
        t_s = float(reading.t_s)
        watch.loads.append((t_s, float(np.sum(reading.cylinder_force_N))))
        window_start_s = t_s - settings.mean_s + LOC_REVOKE_TIME_MATCH_S
        mean_load_N = float(np.mean([load for t, load in watch.loads if t > window_start_s]))
        rise_limit_N = max(
            settings.rise_N, settings.rise_fraction_W * self._reference_weight_N()
        )
        if mean_load_N > watch.weight_estimate_N + rise_limit_N:
            watch.periods_above += 1
        else:
            watch.periods_above = 0
        if watch.periods_above < settings.confirm_periods:
            return
        if settings.stroke_guard and self._is_revoke_stroke_guarded(reading):
            state.loc_revoke_watch = None  # record only: the stroke budget keeps this LOC
            state.loc_revoke_skips = (*state.loc_revoke_skips, t_s)
            self._add_event(t_s, f"{LOC_REVOKE_SKIPPED_EVENT}:stroke")
            return
        self._revoke_loc(t_s, mean_load_N - watch.weight_estimate_N)

    def _has_loc_soil_sign(self) -> bool:
        """L1-g at the LOC: the soil mode started, or ``c_min(t_P)`` and the settle tilt above
        their gate values (the P-S8-31 sign; a level rigid floor never has it)."""
        return self._loc_soil_sign_reason() is not None

    def _loc_soil_sign_reason(self) -> str | None:
        """Which part of the L1-g soil sign holds (:data:`SOIL_SIGN_SOIL_MODE` first,
        then :data:`SOIL_SIGN_CLEARANCE_TILT`); ``None`` without a sign."""
        soil = self._soil_state()
        if soil.soil_mode_start_s is not None:
            return SOIL_SIGN_SOIL_MODE
        settings = self.config.loc_revoke
        c_min_at_P_m = soil.clearance_at_plateau_start_m
        settle_rad = self._settle_attitude_rad()
        if c_min_at_P_m is None or settle_rad is None:
            return None
        is_tilted = max(abs(settle_rad[0]), abs(settle_rad[1])) > settings.gate_tilt_min_rad
        if c_min_at_P_m > settings.gate_min_clearance_at_P_m and is_tilted:
            return SOIL_SIGN_CLEARANCE_TILT
        return None

    def _is_revoke_stroke_guarded(self, reading: _Reading) -> bool:
        """L1-s: the largest motor stroke is within ``stroke_margin_m`` of the lift guard
        stroke (the P-S8-28 ``s_g``)."""
        guard_stroke_m = (
            self.geometry.stroke_soft_max_m
            - STROKE_END_MARGIN_M
            - self.config.lift_stroke_guard.extra_margin_m
        )
        limit_m = guard_stroke_m - self.config.loc_revoke.stroke_margin_m
        return float(np.max(reading.motor_stroke_m)) >= limit_m

    def _revoke_loc(self, t_s: float, rise_N: float) -> None:
        """Back to "lift-off not confirmed": a new S-1 window; the S-3 bias, LOC anchor and
        ``W_hat`` are found again at the next LOC (soil mode by S-2), and so is the P-S8-31
        margin unless ``keep_slope_margin_on_revoke`` keeps the first one."""
        soil = self._soil_state()
        soil.is_liftoff_confirmed = False
        soil.is_soil_mode = False
        soil.soil_mode_start_stroke_m = None
        soil.window.clear()
        soil.corner_bias_m = np.zeros(LEG_COUNT)
        soil.corner_bias_raw_m = None
        soil.is_loc_anchor_applied = False
        soil.liftoff_s = None
        soil.plateau_start_s = None
        soil.weight_estimate_N = None
        soil.weight_ratio = None
        soil.clearance_at_plateau_start_m = None
        soil.clearance_at_liftoff_m = None
        state = self._state
        if not self.config.loc_revoke.keep_slope_margin_on_revoke:
            # P-S8-31 once per confirmed LOC (spec 424.10), not once per run.
            state.clearance_target_m = None
            state.slope_margin_applied_s = None
            state.slope_margin_settle_rad = None
        state.loc_revokes = (*state.loc_revokes, (float(t_s), float(rise_N)))
        state.loc_revoke_watch = None
        self._add_event(t_s, f"{LOC_REVOKE_EVENT}:{rise_N / 1e3:.1f}", is_warning=True)

    def _loc_revoke_meta(self) -> dict[str, Any]:
        state = self._state
        return {
            "settings": asdict(self.config.loc_revoke),
            "revokes": len(state.loc_revokes),
            "t_revoke_s": [t_s for t_s, _ in state.loc_revokes],
            "rise_N": [rise_N for _, rise_N in state.loc_revokes],
            "t_skip_s": list(state.loc_revoke_skips),
        }

    # --- differential pad sinking (P-S8-35 DSb75, spec 424.11 / 424.11.1 / 424.11.2) ---

    def _diff_sink_state(self) -> _DiffSinkState:
        state = self._state
        if state.diff_sink is None:
            state.diff_sink = _DiffSinkState()
        return state.diff_sink

    def _is_diff_sink_holding(self) -> bool:
        return self.config.diff_sink.enable and self._diff_sink_state().hold is not None

    def _diff_sink_feed_gyro(self, measurements: Measurements) -> None:
        """Gyro roll rates of the period into the 1 s window (IMU samples, else the mean)."""
        samples = measurements.imu_angular_rate_samples_rad_s
        if samples is not None and len(samples):
            rolls = np.asarray(samples, dtype=float)[:, 0]
            sample_s = self.config.r8.imu_sample_period_s or self.config.period_s
        else:
            rolls = np.asarray(measurements.angular_rate_rad_s, dtype=float)[:1]
            sample_s = self.config.period_s
        sink = self._diff_sink_state()
        if sink.gyro_roll is None:  # the first period fixes the 1 s length
            sink.gyro_roll = deque(maxlen=round(DIFF_SINK_SIGNAL_WINDOW_S / sample_s))
        sink.gyro_roll.extend(float(roll) for roll in rolls)

    def _diff_sink_note_loc(self, t_s: float) -> None:
        """The first LOC of the run opens the watch; the gate is decided there once."""
        sink = self._diff_sink_state()
        if sink.first_loc_s is not None or not self._soil_state().is_liftoff_confirmed:
            return
        sink.first_loc_s = float(t_s)
        sink.is_gate_open = self._has_loc_soil_sign() and self._is_diff_sink_settle_level()

    def _is_diff_sink_settle_level(self) -> bool:
        max_tilt_rad = self.config.diff_sink.gate_max_settle_tilt_rad
        if max_tilt_rad is None:
            return True
        settle_rad = self._settle_attitude_rad()
        if settle_rad is None:
            return False
        return max(abs(settle_rad[0]), abs(settle_rad[1])) <= max_tilt_rad

    def _diff_sink_rates_m_s(self) -> NDArray[np.float64] | None:
        """``r_a`` (front, rear) [m/s]: the 1 s least-squares slope difference of the axis's
        motor strokes minus ``w_a`` times the 1 s mean gyro roll rate."""
        sink = self._diff_sink_state()
        if len(sink.strokes) < DIFF_SINK_SIGNAL_PERIODS or not sink.gyro_roll:
            return None
        times_s = np.array([t_s for t_s, _ in sink.strokes])
        strokes_m = np.array([strokes for _, strokes in sink.strokes])
        centred_t = times_s - times_s.mean()
        slopes_m_s = centred_t @ (strokes_m - strokes_m.mean(axis=0)) / (centred_t @ centred_t)
        roll_rate = float(np.mean(sink.gyro_roll))
        front_w_m, rear_w_m = self.config.diff_sink.track_w_m
        return np.array([slopes_m_s[0] - slopes_m_s[1] - front_w_m * roll_rate,
                         slopes_m_s[2] - slopes_m_s[3] - rear_w_m * roll_rate])

    def _diff_sink_stroke_limit_m(self) -> float:
        guard_stroke_m = (
            self.geometry.stroke_soft_max_m
            - STROKE_END_MARGIN_M
            - self.config.lift_stroke_guard.extra_margin_m
        )
        return guard_stroke_m - self.config.diff_sink.stroke_margin_m

    def _diff_sink_update(self, reading: _Reading) -> None:
        """One LEVEL period of the watch, before the period's command."""
        settings = self.config.diff_sink
        sink = self._diff_sink_state()
        sink.strokes.append((float(reading.t_s), np.array(reading.motor_stroke_m, dtype=float)))
        if sink.is_watch_over or sink.first_loc_s is None or not sink.is_gate_open:
            return
        rates = self._diff_sink_rates_m_s()
        if rates is None:
            return
        is_stroke_limited = (
            float(np.max(reading.motor_stroke_m)) >= self._diff_sink_stroke_limit_m()
        )
        if sink.hold is not None:
            self._diff_sink_check_release(reading.t_s, rates, is_stroke_limited)
            return
        if is_stroke_limited:
            sink.above_periods = 0
            return
        is_above = float(np.abs(rates).max()) > settings.threshold_m_s
        sink.above_periods = sink.above_periods + 1 if is_above else 0
        if sink.above_periods >= round(settings.confirm_s / self.config.period_s):
            self._diff_sink_hold(reading.t_s, rates)

    def _diff_sink_hold(self, t_s: float, rates: NDArray[np.float64]) -> None:
        sink = self._diff_sink_state()
        axis = int(np.argmax(np.abs(rates)))
        is_left_sinking = rates[axis] > 0.0  # r > 0: the left side sinks
        legs = DIFF_SINK_LEFT_LEGS if is_left_sinking else DIFF_SINK_RIGHT_LEGS
        rate_mm_s = abs(float(rates[axis])) * 1e3
        names = ",".join(LEG_ORDER[leg] for leg in legs)
        sink.hold = _DiffSinkHold(
            t_start_s=float(t_s), axis=axis, sign=1.0 if rates[axis] > 0 else -1.0, legs=legs
        )
        sink.above_periods = 0
        sink.below_periods = 0
        sink.events.append({"t_s": round(float(t_s), 2), "axis": axis, "legs": names,
                            "r_mm_s": round(rate_mm_s, 2)})
        self._add_event(t_s, f"{DIFF_SINK_HOLD_EVENT}:{names}:{rate_mm_s:.1f}")

    def _diff_sink_check_release(
        self, t_s: float, rates: NDArray[np.float64], is_stroke_limited: bool
    ) -> None:
        """Release order: reversed (first), settled, time, stroke."""
        settings = self.config.diff_sink
        sink = self._diff_sink_state()
        hold = sink.hold
        if float(rates[hold.axis]) * hold.sign < -settings.release_m_s:
            self._diff_sink_release(t_s, "reversed")
            return
        hold.periods += 1
        is_settled = bool(np.all(np.abs(rates) < settings.release_m_s))
        sink.below_periods = sink.below_periods + 1 if is_settled else 0
        period_s = self.config.period_s
        if sink.below_periods >= round(settings.release_s / period_s):
            self._diff_sink_release(t_s, "settled")
        elif hold.periods >= round(settings.max_s / period_s):
            self._diff_sink_release(t_s, "time")
        elif is_stroke_limited:
            self._diff_sink_release(t_s, "stroke")

    def _diff_sink_release(self, t_s: float, reason: str) -> None:
        sink = self._diff_sink_state()
        sink.hold = None
        sink.below_periods = 0
        sink.events.append({"t_s": round(float(t_s), 2), "release": reason})
        self._add_event(t_s, f"{DIFF_SINK_RELEASE_EVENT}:{reason}")

    def _diff_sink_added_speeds(self, leg_speeds: NDArray[np.float64]) -> NDArray[np.float64]:
        """Each axis sinking the way of the hold adds ``min(gain |r_a|, cap v_max)`` to its
        sinking leg; every other leg keeps the controller command."""
        settings = self.config.diff_sink
        hold = self._diff_sink_state().hold
        speeds = np.array(leg_speeds, dtype=float)
        rates = self._diff_sink_rates_m_s()
        if rates is None:
            return speeds
        cap_m_s = settings.add_cap_fraction * self.geometry.max_speed_m_s
        for axis, (left, right) in enumerate(DIFF_SINK_AXIS_LEGS):
            rate = float(rates[axis])
            if rate * hold.sign <= 0.0:
                continue
            leg = left if rate > 0 else right
            speeds[leg] += min(settings.gain * abs(rate), cap_m_s)
        return speeds

    def _diff_sink_after_update(self, t_s: float) -> None:
        """A hold ends when the phase leaves LEVEL; the first DONE ends the watch."""
        sink = self._diff_sink_state()
        if sink.hold is not None:
            sink.hold_periods += 1
            if self._state.phase is not C2Phase.LEVEL:
                self._diff_sink_release(t_s, "done")
        if self._state.phase is C2Phase.DONE:
            sink.is_watch_over = True

    def _diff_sink_meta(self) -> dict[str, Any]:
        sink = self._state.diff_sink
        meta: dict[str, Any] = {"settings": asdict(self.config.diff_sink)}
        if sink is None:
            return meta
        meta.update(
            {
                "first_loc_s": sink.first_loc_s,
                "gate_open": sink.is_gate_open,
                "events": [dict(event) for event in sink.events],
                "active_s": round(sink.hold_periods * self.config.period_s, 2),
            }
        )
        return meta

    # --- slope clearance margin (P-S8-31, spec 414.2 / 417.5) ---

    def _clearance_target_m(self) -> float:
        """Clearance target of this run: the configured one, raised by P-S8-31 after it fired."""
        effective_m = self._state.clearance_target_m
        if effective_m is None:
            return self.config.thresholds.clearance_target_m
        return effective_m

    def _is_slope_margin_due(self, settle_rad: tuple[float, float] | None) -> bool:
        """Spec 414.2 (2) and 417.5: every condition of the margin, right after the LOC."""
        settings = self.config.slope_clearance_margin
        if not settings.enable or self._state.slope_margin_applied_s is not None:
            return False
        if settle_rad is None:
            return False
        if max(abs(settle_rad[0]), abs(settle_rad[1])) <= settings.tilt_min_rad:
            return False
        soil = self._soil_state()
        if settings.require_soil_use and not (
            soil.soil_mode_start_s is not None or soil.has_corner_bias
        ):
            return False
        if settings.min_clearance_at_P_m is not None:
            c_min_at_P_m = soil.clearance_at_plateau_start_m
            if c_min_at_P_m is None or c_min_at_P_m <= settings.min_clearance_at_P_m:
                return False
        return True

    def _is_flat_soil_margin_due(self, settle_rad: tuple[float, float] | None) -> bool:
        """Spec 429.9 R4 conditions, judged after P-S8-31 (same rule as the wrapper's
        ``p37_floor_twist.is_flat_soil_margin_due``)."""
        settings = self.config.slope_clearance_margin
        if settings.flat_soil_margin_m <= 0.0:
            return False
        has_used_soil_mode = self._soil_state().soil_mode_start_s is not None
        has_run_target = self._state.clearance_target_m is not None
        if not has_used_soil_mode or has_run_target or settle_rad is None:
            return False
        return max(abs(settle_rad[0]), abs(settle_rad[1])) <= settings.tilt_min_rad

    def _apply_slope_clearance_margin(self, t_s: float) -> None:
        """At every confirmed LOC: P-S8-31 (spec 414.2 (3)) raises this run's clearance target
        by ``margin_m``; where it does not, R4 (spec 429.9) may raise it by
        ``flat_soil_margin_m``. One event each."""
        settle_rad = self._settle_attitude_rad()
        if self._is_slope_margin_due(settle_rad):
            self._raise_target_for_slope(t_s, settle_rad)
            return
        is_r4_due = self._is_flat_soil_margin_due(settle_rad)
        would_block = is_r4_due and self._is_flat_soil_order_blocked()
        is_gate_on = self.config.slope_clearance_margin.flat_soil_margin_order_gate
        is_applied = is_r4_due and not (is_gate_on and would_block)
        if is_applied:
            self._raise_target_for_flat_soil(t_s)
        elif is_r4_due:
            self._add_event(t_s, FLAT_SOIL_MARGIN_ORDER_SKIP_EVENT)
        self._note_flat_soil_order_decision(t_s, is_r4_due, would_block, is_applied)

    def _flat_soil_order_periods(self) -> tuple[int | None, int | None]:
        """(``n_P``, ``n_S``): plateau start of this LOC and latest soil-mode start in whole
        control periods (``None`` when the time is unknown)."""
        soil = self._soil_state()
        period_s = self.config.period_s
        n_P = None if soil.plateau_start_s is None else round(soil.plateau_start_s / period_s)
        n_S = None if soil.soil_mode_start_s is None else round(soil.soil_mode_start_s / period_s)
        return n_P, n_S

    def _is_flat_soil_order_blocked(self) -> bool:
        """LAS-b K1 1.1: blocked unless ``n_P > n_S`` with both known."""
        n_P, n_S = self._flat_soil_order_periods()
        return n_P is None or n_S is None or n_P <= n_S

    def _note_flat_soil_order_decision(
        self, t_s: float, is_r4_due: bool, would_block: bool, is_applied: bool
    ) -> None:
        """Record the K1 decision of a LOC at which R4 was evaluated: R4 on and the soil mode
        used (rules 7: a LOC without a soil mode or with the slope margin is not evaluated).
        Kept with the gate off too (shadow record)."""
        soil = self._soil_state()
        if self.config.slope_clearance_margin.flat_soil_margin_m <= 0.0:
            return
        if soil.soil_mode_start_s is None:
            return
        n_P, n_S = self._flat_soil_order_periods()
        decision = _FlatSoilOrderDecision(
            t_loc_s=float(t_s),
            t_P_s=soil.plateau_start_s,
            t_S_s=soil.soil_mode_start_s,
            n_P=n_P,
            n_S=n_S,
            is_r4_due_without_gate=is_r4_due,
            would_block=would_block,
            is_applied=is_applied,
        )
        state = self._state
        state.flat_soil_order_decisions = (*state.flat_soil_order_decisions, decision)

    def _raise_target_for_flat_soil(self, t_s: float) -> None:
        state = self._state
        target_m = (
            self.config.thresholds.clearance_target_m
            + self.config.slope_clearance_margin.flat_soil_margin_m
        )
        state.clearance_target_m = target_m
        state.flat_soil_margin_applied_s = (*state.flat_soil_margin_applied_s, float(t_s))
        self._add_event(t_s, f"{FLAT_SOIL_MARGIN_EVENT}:{target_m * 1e3:.0f}")

    def _raise_target_for_slope(self, t_s: float, settle_rad: tuple[float, float] | None) -> None:
        state = self._state
        target_m = (
            self.config.thresholds.clearance_target_m
            + self.config.slope_clearance_margin.margin_m
        )
        state.clearance_target_m = target_m
        state.slope_margin_applied_s = float(t_s)
        state.slope_margin_settle_rad = settle_rad
        self._add_event(t_s, f"{SLOPE_MARGIN_EVENT}:{target_m * 1e3:.0f}")

    def _slope_clearance_margin_meta(self) -> dict[str, Any]:
        state = self._state
        settle_rad = state.slope_margin_settle_rad
        return {
            "settings": asdict(self.config.slope_clearance_margin),
            "is_applied": state.slope_margin_applied_s is not None,
            "t_applied_s": state.slope_margin_applied_s,
            "clearance_target_m": self._clearance_target_m(),
            "settle_attitude_deg": (
                None if settle_rad is None else [math.degrees(value) for value in settle_rad]
            ),
            "flat_soil_margin_applied": bool(state.flat_soil_margin_applied_s),
            "flat_soil_margin_t_s": list(state.flat_soil_margin_applied_s),
            "order_gate": {
                "enabled": self.config.slope_clearance_margin.flat_soil_margin_order_gate,
                "decisions": [decision.to_meta() for decision in state.flat_soil_order_decisions],
            },
        }

    def _loc_anchor_bias_m(
        self, raw_bias_m: NDArray[np.float64], c_min_m: float
    ) -> NDArray[np.float64] | None:
        """Spec rev. 70 369.1 ②: ``b_k = b_k^raw + loc_anchor_offset_m`` (signed, every corner)
        when the anchor is on and ``c_min(t_P) < -loc_anchor_deadzone_m``; else ``None``.

        The opposite case of the S-3 bias: there the stroke estimate overstates the
        clearance (ruts), here a non-planar pad floor makes it understate it.
        """
        settings = self.config.soil
        if not settings.loc_anchor_enable:
            return None
        if not c_min_m < -settings.loc_anchor_deadzone_m:
            return None
        return np.asarray(raw_bias_m, dtype=float) + settings.loc_anchor_offset_m

    def _hold_crawler_zone_until_liftoff(self, reading: _Reading) -> None:
        """S-2 / S-4: before the LOC a released crawler-zone latch is held on (soil mode);
        ``max_push_m`` of mean motor stroke in soil mode raises the S-4 FAULT. S2D may defer
        the soil mode at the release (latch held, no soil mode) until it expires or the LOC."""
        soil = self._soil_state()
        t_s = reading.t_s
        if soil.is_liftoff_confirmed:
            self._end_soil_mode_defers(t_s, SoilDeferEnd.LOC)
            return
        state = self._state
        mean_stroke_m = float(np.mean(reading.motor_stroke_m))
        if self._continue_soil_mode_defer(t_s, mean_stroke_m):
            return
        if not state.in_crawler_zone:
            if not soil.is_soil_mode:
                if self._enter_soil_mode_defer(t_s, mean_stroke_m):
                    return
                self._start_soil_mode(t_s, mean_stroke_m, SOIL_MODE_SOURCE_RELEASE)
            state.in_crawler_zone = True
        if not soil.is_soil_mode or soil.soil_mode_start_stroke_m is None:
            return
        soil.push_m = mean_stroke_m - soil.soil_mode_start_stroke_m
        if soil.push_m > self.config.soil.max_push_m:
            # As the reference rules: this period's command still goes out, FAULT holds next.
            self._add_event(reading.t_s, SOIL_EVENT_LIFTOFF_UNCONFIRMED, is_warning=True)
            state.phase = C2Phase.FAULT

    def _start_soil_mode(self, t_s: float, push_base_stroke_m: float, source: str) -> None:
        """S-2 soil mode from this period; the S-4 push is measured from ``push_base_stroke_m``
        (this period's mean stroke, or the S2D deferral start). ``source`` names the start
        (``SOIL_MODE_SOURCE_*``) in the run's start history (S2D rev2 RS2-1, record only)."""
        soil = self._soil_state()
        soil.is_soil_mode = True
        soil.soil_mode_start_s = float(t_s)
        soil.soil_mode_start_stroke_m = push_base_stroke_m
        state = self._state
        start = {"t_s": float(t_s), "push_base_stroke_m": push_base_stroke_m, "source": source}
        state.soil_mode_starts = (*state.soil_mode_starts, start)
        self._add_event(t_s, SOIL_EVENT_MODE_START)

    # --- S2D soil-mode deferral (s2_soil_defer_rules.md 1.2, appendix A.1) ---

    def _is_soil_defer_evaluated(self) -> bool:
        settings = self.config.soil
        return settings.mode_defer_periods >= 1 or settings.mode_defer_shadow

    def _has_window_tail_now(self, t_s: float) -> bool:
        """The S-1 window had a 10 mm tail in this period's update."""
        soil = self._soil_state()
        return soil.last_tail_ok and soil.window_t_s == float(t_s)

    def _soil_defer_rise_limit_N(self) -> float:
        settings = self.config.soil
        return settings.mode_defer_rise_factor * settings.plateau_rise_max_N

    def _soil_defer_entry_failures(self, t_s: float) -> list[str]:
        """The S2D entry conditions 1 .. 5 that fail this period (empty = defer)."""
        settings = self.config.soil
        soil = self._soil_state()
        failures = []
        if settings.mode_defer_periods < 1:
            failures.append("periods_zero")
        if not self._has_window_tail_now(t_s):
            return [*failures, "no_tail"]
        if soil.last_rise_N > self._soil_defer_rise_limit_N():
            failures.append("rise_large")
        if soil.prev_rise_N is None or not soil.last_rise_N < soil.prev_rise_N:
            failures.append("rise_not_falling")
        load_floor_N = settings.plausibility_fraction * self._reference_weight_N()
        if soil.last_tail_mean_load_N < load_floor_N:
            failures.append("load_low")
        return failures

    def _soil_defer_check_record(self, t_s: float, failures: list[str]) -> dict[str, Any]:
        """One entry evaluation (record only). ``rise_delta_N`` = ``R_k - R_{k-1}`` (rev1
        RS1-3: nearly flat entries are counted in the judgement, not judged)."""
        soil = self._soil_state()
        mean_load_N = soil.last_tail_mean_load_N if self._has_window_tail_now(t_s) else None
        has_both_rises = soil.last_rise_N is not None and soil.prev_rise_N is not None
        return {
            "t_s": float(t_s),
            "entered": not failures,
            "shadow": self.config.soil.mode_defer_shadow,
            "failures": list(failures),
            "tail_ok": self._has_window_tail_now(t_s),
            "rise_N": soil.last_rise_N,
            "prev_rise_N": soil.prev_rise_N,
            "rise_delta_N": soil.last_rise_N - soil.prev_rise_N if has_both_rises else None,
            "mean_load_N": mean_load_N,
            "mean_load_over_W": (
                None if mean_load_N is None else mean_load_N / self._reference_weight_N()
            ),
        }

    def _enter_soil_mode_defer(self, t_s: float, mean_stroke_m: float) -> bool:
        """At a latch release without soil mode: start a deferral when every entry condition
        holds. Returns True when the deferral acts (latch held, no soil mode this period)."""
        if not self._is_soil_defer_evaluated():
            return False
        soil = self._soil_state()
        failures = self._soil_defer_entry_failures(t_s)
        check = self._soil_defer_check_record(t_s, failures)
        soil.defer_checks = (*soil.defer_checks, check)
        if failures:
            return False
        deferral = _SoilModeDefer(
            start_s=float(t_s), start_stroke_m=mean_stroke_m, rise_delta_N=check["rise_delta_N"]
        )
        if self.config.soil.mode_defer_shadow:
            soil.shadow_defer = deferral  # record only: the soil mode starts as without S2D
            return False
        soil.defer = deferral
        state = self._state
        state.soil_deferrals = (*state.soil_deferrals, deferral)
        state.in_crawler_zone = True
        self._add_event(t_s, SOIL_EVENT_MODE_DEFER)
        return True

    def _soil_defer_end_reason(
        self, deferral: _SoilModeDefer, t_s: float, mean_stroke_m: float
    ) -> SoilDeferEnd | None:
        """Expiry in the rules' order (periods, stroke, rise, window); None = keep deferring."""
        settings = self.config.soil
        if deferral.periods >= settings.mode_defer_periods:
            return SoilDeferEnd.PERIODS
        if mean_stroke_m - deferral.start_stroke_m >= settings.mode_defer_stroke_m:
            return SoilDeferEnd.STROKE
        if not self._has_window_tail_now(t_s):
            return SoilDeferEnd.WINDOW
        soil = self._soil_state()
        if soil.prev_rise_N is None:
            return SoilDeferEnd.WINDOW  # the previous period had no tail: the window was emptied
        is_rising = soil.last_rise_N >= soil.prev_rise_N
        if soil.last_rise_N > self._soil_defer_rise_limit_N() or is_rising:
            return SoilDeferEnd.RISE
        return None

    def _continue_soil_mode_defer(self, t_s: float, mean_stroke_m: float) -> bool:
        """One period of a running deferral (and of its shadow record). Returns True while the
        deferral keeps acting; on expiry the soil mode starts with the deferral-start stroke as
        the S-4 push base and False is returned (the S-4 check follows)."""
        soil = self._soil_state()
        shadow = soil.shadow_defer
        if shadow is not None and shadow.is_active:
            self._advance_soil_defer(shadow, t_s, mean_stroke_m)
        deferral = soil.defer
        if deferral is None or not deferral.is_active:
            return False
        self._state.in_crawler_zone = True
        reason = self._advance_soil_defer(deferral, t_s, mean_stroke_m)
        if reason is None:
            return True
        self._start_soil_mode(t_s, deferral.start_stroke_m, SOIL_MODE_SOURCE_EXPIRY)
        self._add_event(t_s, f"{SOIL_EVENT_MODE_DEFER_END}:{reason}")
        return False

    def _advance_soil_defer(
        self, deferral: _SoilModeDefer, t_s: float, mean_stroke_m: float
    ) -> SoilDeferEnd | None:
        """Count one more deferral period, or end the deferral with its expiry reason."""
        reason = self._soil_defer_end_reason(deferral, t_s, mean_stroke_m)
        if reason is None:
            deferral.periods += 1
        else:
            deferral.end_s = float(t_s)
            deferral.end_reason = reason
        return reason

    def _end_soil_mode_defers(self, t_s: float, reason: SoilDeferEnd) -> None:
        """End a running deferral and its shadow record (the LOC came first)."""
        soil = self._soil_state()
        shadow = soil.shadow_defer
        if shadow is not None and shadow.is_active:
            shadow.end_s = float(t_s)
            shadow.end_reason = reason
        deferral = soil.defer
        if deferral is None or not deferral.is_active:
            return
        deferral.end_s = float(t_s)
        deferral.end_reason = reason
        self._add_event(t_s, f"{SOIL_EVENT_MODE_DEFER_END}:{reason}")

    def _soil_defer_meta(self) -> dict[str, Any]:
        settings = self.config.soil
        soil = self._soil_state()
        return {
            "settings": {
                "mode_defer_periods": settings.mode_defer_periods,
                "mode_defer_stroke_m": settings.mode_defer_stroke_m,
                "mode_defer_rise_factor": settings.mode_defer_rise_factor,
                "mode_defer_shadow": settings.mode_defer_shadow,
            },
            "deferral": None if soil.defer is None else soil.defer.to_meta(),
            "shadow": None if soil.shadow_defer is None else soil.shadow_defer.to_meta(),
            "checks": [dict(check) for check in soil.defer_checks],
        }

    def _soil_meta(self) -> dict[str, Any]:
        """P-S9-7 meta ``soil`` (JSON-serialisable)."""
        settings = self.config.soil
        meta: dict[str, Any] = {"settings": settings.to_meta()}
        if not settings.enable:
            return meta
        soil = self._soil_state()
        raw_bias = soil.corner_bias_raw_m
        settle = self._settle_attitude_rad()
        meta.update(
            {
                "loc": soil.is_liftoff_confirmed,
                "soil_mode": soil.is_soil_mode,
                "t_P_s": soil.plateau_start_s,
                "t_loc_s": soil.liftoff_s,
                "W_hat_N": soil.weight_estimate_N,
                "W_ratio": soil.weight_ratio,
                "W_ref_N": self._reference_weight_N(),
                "corner_order": list(CRAWLER_CORNER_NAMES),
                "bias_corner_m": soil.corner_bias_m.tolist(),
                "bias_corner_raw_m": None if raw_bias is None else raw_bias.tolist(),
                "clearance_at_P_m": soil.clearance_at_plateau_start_m,
                "clearance_at_loc_m": soil.clearance_at_liftoff_m,
                "settle_attitude_rad": None if settle is None else [float(a) for a in settle],
                "soil_mode_t_s": soil.soil_mode_start_s,
                "soil_mode_start_stroke_m": soil.soil_mode_start_stroke_m,
                "defer": self._soil_defer_meta(),
                "mode_starts": [dict(start) for start in self._state.soil_mode_starts],
                "deferrals": [deferral.to_meta() for deferral in self._state.soil_deferrals],
                "push_m": soil.push_m,
                "restored_from": soil.restored_from,
                "loc_anchor_applied": soil.is_loc_anchor_applied,
                "loc_anchor_bias_mm": (
                    dict(zip(LEG_ORDER, _corner_values_in_leg_order_mm(soil.corner_bias_m),
                             strict=True))
                    if soil.is_loc_anchor_applied
                    else None
                ),
            }
        )
        return meta

    # --- REANCHOR (revision R2, design 17) ---

    def _is_reanchor_decided(self) -> bool:
        state = self._state
        return state.reanchor is not None or state.reanchor_outcome is not None

    def _add_event(self, t_s: float, name: str, *, is_warning: bool = False) -> None:
        self._state.events.append(C2Event(t_s, name))
        if is_warning:
            logger.warning("C2 t=%.2f s: %s", t_s, name)

    def _reanchor_skip_reason(self, reading: _Reading) -> str | None:
        """Why the first DONE does not re-anchor (design 17.2.2), ``None`` when it does."""
        state = self._state
        settings = self.config.reanchor
        if not settings.enable:
            return "disabled"
        if settings.direction is ReanchorDirection.OFF:
            return "direction_off"
        # H1 / H2: relative pitch between the target and the pitch the pads are anchored at
        # (theta_crawler at first; equal to the former |theta_crawler| rule for a level target).
        anchor_pitch = state.reanchor_anchor_pitch_rad
        _, target_pitch = self._target_rad()
        theta_min = settings.theta_min_rad - REANCHOR_THETA_SLACK_RAD
        if anchor_pitch is None or abs(target_pitch - anchor_pitch) < theta_min:
            return "theta_below_min"
        # Spec 82.5 (C): theta > 0 = nose down, so anchor - target < 0 is a relative nose-up
        # slope, where H4 raises the rod lateral load transient instead of relieving it.
        is_relative_nose_up = anchor_pitch - target_pitch < 0.0
        if settings.direction is ReanchorDirection.NOSE_DOWN_ONLY and is_relative_nose_up:
            return "nose_up"
        if not state.is_lifted:
            return "not_lifted"
        rear_legs = (LEG_ORDER.index("RL"), LEG_ORDER.index("RR"))
        if any(leg in rear_legs for leg in self._pressures.fallback_legs):
            return "rod_sensor_fallback"  # U65: no trustworthy rear stop reading
        if state.in_crawler_zone:
            return "crawler_zone"
        margin = settings.stroke_end_margin_m
        stroke = reading.motor_stroke_m
        if margin > 0.0 and (
            (stroke < margin).any() or (stroke > self.geometry.stroke_soft_max_m - margin).any()
        ):
            return "stroke_margin"
        return None

    def _skip_reanchor(self, t_s: float, reason: str) -> None:
        self._state.reanchor_outcome = f"skipped:{reason}"
        self._state.reanchor_outcomes.append(self._state.reanchor_outcome)
        self._add_event(t_s, f"reanchor_skipped:{reason}")

    def reanchor_stop_forces_N(self, seal_band_N: float) -> tuple[float, ...]:
        """``P_stop,k = max(S_k, floor_abs, F_min + F_band + margin)`` per step (design 17.2.3).

        Args:
            seal_band_N: ``F_band`` at the start of the sequence.

        Returns:
            Stop readings of the target leg, one per step of ``stair_N``.
        """
        settings = self.config.reanchor
        floor_N = self.geometry.F_min_N + seal_band_N + settings.floor_margin_N
        return tuple(max(stair, settings.floor_abs_N, floor_N) for stair in settings.stair_N)

    def reanchor_direction(self, target_leg: int) -> NDArray[np.float64]:
        """Twist-mode direction ``-sgn(n_j) n / max|n|`` that unloads leg ``target_leg``.

        ``A^T n = 0``, so the rigid-body attitude does not change; the fastest leg moves at 1.
        """
        twist = self.geometry.twist_vector
        return -math.copysign(1.0, twist[target_leg]) * twist / np.max(np.abs(twist))

    def _start_reanchor(self, reading: _Reading) -> NDArray[np.float64]:
        """Fix the stop thresholds, enter REANCHOR / WAIT and run its first period."""
        self._enter_reanchor(reading)
        return self._reanchor_step(reading)

    def _enter_reanchor(self, reading: _Reading) -> None:
        """Fix the stop thresholds with the ``F_band`` of now and enter REANCHOR / WAIT."""
        state = self._state
        seal_band = state.seal_band_N
        state.reanchor = _ReanchorRun(
            stop_force_N=self.reanchor_stop_forces_N(seal_band),
            seal_band_used_N=seal_band,
            stage_start_s=reading.t_s,
        )
        state.phase = C2Phase.REANCHOR
        self._add_event(reading.t_s, "reanchor_started")

    def _reanchor_speed_m_s(self) -> float:
        return self.config.reanchor.speed_fraction * self.geometry.max_speed_m_s

    def _reanchor_target(self, step: int) -> int:
        targets = self.config.reanchor.targets
        return LEG_ORDER.index(targets[step % len(targets)])

    def _reanchor_attitude_is_bad(self) -> bool:
        return self._completion_deviation_rad() > self.config.reanchor.attitude_abort_rad

    def _reanchor_step(self, reading: _Reading) -> NDArray[np.float64]:
        """One REANCHOR period (design 17.2.3, checks in the order of 17.7 Q5)."""
        run = self._state.reanchor
        assert run is not None
        t_s = reading.t_s
        if run.stage is _ReanchorStage.WAIT:
            if self._reanchor_attitude_is_bad():
                return self._finish_reanchor(t_s, "aborted:attitude_wait")
            if t_s < run.stage_start_s + self.config.reanchor.wait_s:
                return self._zero_speeds()
            run.stage = _ReanchorStage.MOVE  # the first move starts in this period
        if run.stage is _ReanchorStage.ABORT_RETURN:
            assert run.abort_outcome is not None
            return self._return_or_finish(run, t_s, run.abort_outcome)
        if run.step >= len(run.stop_force_N):
            return self._finish_reanchor(t_s, "completed")
        if self._reanchor_attitude_is_bad():
            return self._abort_reanchor(run, t_s, "attitude")
        if run.stage is _ReanchorStage.MOVE:
            return self._reanchor_move(run, reading)
        if run.stage is _ReanchorStage.HOLD:
            return self._reanchor_hold(run, reading)
        if run.stage is _ReanchorStage.RETURN:
            leg_speeds = self._return_speeds(run)
            if leg_speeds is not None:
                return leg_speeds
            self._enter_reanchor_stage(run, _ReanchorStage.HOLD2, t_s)
            return self._zero_speeds()
        return self._reanchor_hold2(run, t_s)

    def _enter_reanchor_stage(self, run: _ReanchorRun, stage: _ReanchorStage, t_s: float) -> None:
        run.stage = stage
        run.stage_start_s = t_s
        if stage is _ReanchorStage.MOVE:
            run.stop_history_N.clear()  # R-1: the unloading rate of the new step only

    def _reanchor_move(self, run: _ReanchorRun, reading: _Reading) -> NDArray[np.float64]:
        """Unload the target leg along the twist mode until its reading reaches ``P_stop,k``."""
        settings = self.config.reanchor
        target = self._reanchor_target(run.step)
        load_estimate = self._load_estimate_N(reading.cylinder_force_lower_N)
        lowest_other_load = float(np.delete(load_estimate, target).min())
        if lowest_other_load < self.geometry.F_min_N + settings.other_margin_N:
            return self._abort_reanchor(run, reading.t_s, "other_low")
        if np.max(np.abs(run.commanded_m)) >= settings.max_step_stroke_m:
            return self._abort_reanchor(run, reading.t_s, "stroke_cap")
        # E-6: the stop is a lower-bound judgement (the allowance is 0 unless set or failed).
        target_reading = float(
            reading.cylinder_force_N[target] - self._pressures.offset_allowance_N[target]
        )
        judged_reading = self._predicted_stop_reading(run, target_reading)
        if judged_reading <= run.stop_force_N[run.step]:
            run.stop_readings_N.append((LEG_ORDER[target], target_reading))
            run.stop_predicted_readings_N.append((LEG_ORDER[target], judged_reading))
            self._enter_reanchor_stage(run, _ReanchorStage.HOLD, reading.t_s)
            return self._zero_speeds()
        leg_speeds = self.reanchor_direction(target) * self._reanchor_speed_m_s()
        run.commanded_m = run.commanded_m + leg_speeds * self.config.period_s
        return leg_speeds

    def _predicted_stop_reading(self, run: _ReanchorRun, target_reading_N: float) -> float:
        """R-1: ``P - r_hat (1 + d)``, ``r_hat`` = mean unloading per period of this step.

        Never above the reading (``r_hat`` is clipped at 0), so the reading's own stop stays
        in force when the prediction fails (spec 99.3). The reading itself with R-1 off.
        """
        settings = self.config.reanchor
        if settings.stop_predictor is StopPredictor.OFF:
            return target_reading_N
        history = run.stop_history_N
        history.append(target_reading_N)
        del history[: -(settings.stop_predictor_intervals + 1)]
        if len(history) < 2:
            return target_reading_N
        drop_per_period = (history[0] - history[-1]) / (len(history) - 1)
        horizon_periods = 1 + self.config.r8.output_delay_periods
        return target_reading_N - max(drop_per_period, 0.0) * horizon_periods

    def _reanchor_hold(self, run: _ReanchorRun, reading: _Reading) -> NDArray[np.float64]:
        """Keep the target unloaded; any leg below the guard aborts (17.2.5)."""
        settings = self.config.reanchor
        lowest_load = float(self._load_estimate_N(reading.cylinder_force_lower_N).min())
        if lowest_load < self.geometry.F_min_N + settings.hold_guard_margin_N:
            return self._abort_reanchor(run, reading.t_s, "hold_low")
        if reading.t_s - run.stage_start_s >= settings.hold_s - REANCHOR_HOLD_SLACK_S:
            # RETURN ends on the commanded travel, not on time, so its start time is not kept.
            run.stage = _ReanchorStage.RETURN
        return self._zero_speeds()

    def _reanchor_hold2(self, run: _ReanchorRun, t_s: float) -> NDArray[np.float64]:
        """After the return: wait, then start the next step (the last one ends a period later)."""
        if t_s - run.stage_start_s >= self.config.reanchor.hold2_s - REANCHOR_HOLD_SLACK_S:
            run.step += 1
            run.commanded_m = np.zeros(LEG_COUNT)
            self._enter_reanchor_stage(run, _ReanchorStage.MOVE, t_s)
        return self._zero_speeds()

    def _return_speeds(self, run: _ReanchorRun) -> NDArray[np.float64] | None:
        """Drive ``c_k`` back to zero at the re-anchoring speed; ``None`` once it is there.

        The last period scales the speed by ``lambda = |c_k|_inf / (v_r T) < 1`` so that the
        commanded travel ends exactly at zero.
        """
        largest = float(np.max(np.abs(run.commanded_m)))
        if largest < REANCHOR_RETURN_DONE_M:
            return None
        speed = self._reanchor_speed_m_s()
        period_s = self.config.period_s
        last_period_scale = min(1.0, largest / (speed * period_s))
        leg_speeds = -run.commanded_m / largest * speed * last_period_scale
        run.commanded_m = run.commanded_m + leg_speeds * period_s
        return leg_speeds

    def _return_or_finish(self, run: _ReanchorRun, t_s: float, outcome: str) -> NDArray[np.float64]:
        leg_speeds = self._return_speeds(run)
        if leg_speeds is None:
            return self._finish_reanchor(t_s, outcome)
        return leg_speeds

    def _abort_reanchor(self, run: _ReanchorRun, t_s: float, reason: str) -> NDArray[np.float64]:
        """Hard abort (17.2.5): start returning the commanded travel in this period, then trim."""
        outcome = f"aborted:{reason}"
        run.abort_outcome = outcome
        run.stage = _ReanchorStage.ABORT_RETURN
        self._add_event(t_s, f"reanchor_{outcome}", is_warning=True)
        return self._return_or_finish(run, t_s, outcome)

    def _finish_reanchor(self, t_s: float, outcome: str) -> NDArray[np.float64]:
        """Latch the outcome and go back to LEVEL to trim (design 17.7 Q7)."""
        state = self._state
        state.reanchor_outcome = outcome
        state.reanchor_outcomes.append(outcome)
        state.phase = C2Phase.LEVEL
        state.complete_since_s = None
        state.probe_round = None
        state.reground = None
        if outcome == "completed":
            _, state.reanchor_anchor_pitch_rad = self._target_rad()  # H2: anchored here now
            # H5a: the probe ran before REANCHOR; the trim goes to READY without another one.
            state.skips_probe_after_reanchor = self._is_reanchor_after_probe()
            self._add_event(t_s, "reanchor_completed")
        elif outcome == "aborted:attitude_wait":  # the other aborts were reported when raised
            self._add_event(t_s, f"reanchor_{outcome}", is_warning=True)
        return self._zero_speeds()

    def _note_band_beyond_reanchor(self, t_s: float) -> None:
        """Event when a probe widened ``F_band`` past the band the stops used (17.7 Q8)."""
        run = self._state.reanchor
        if run is None or run.is_band_exceeded:
            return
        if self._state.seal_band_N > run.seal_band_used_N:
            run.is_band_exceeded = True
            self._add_event(t_s, "reanchor_band_exceeded", is_warning=True)

    # --- PROBE ---

    def _probe_speed_m_s(self) -> float:
        return self.config.probe.speed_fraction * self.geometry.max_speed_m_s

    def _probe_reading(self, reading: _Reading) -> ProbeReading:
        state = self._state
        head_Pa = None
        if self.config.probe_d6.retract_position_target:  # edition 7 (i-b) need_ub only
            head_Pa = reading.head_only_force_N / self.geometry.head_area_m2
        return ProbeReading(
            t_s=reading.t_s,
            cylinder_force_N=reading.cylinder_force_lower_N,
            rod_stroke_m=reading.rod_stroke_m,
            motor_stroke_m=reading.motor_stroke_m,
            rate_attitude_rad=state.rate_attitude_rad,
            filtered_attitude_rad=(state.roll_rad, state.pitch_rad),
            head_pressure_Pa=head_Pa,
        )

    def _probe_d6_round_arguments(self) -> dict[str, Any]:
        """Edition 7 ``ProbeRound`` arguments (empty with ``probe_d6`` off: the round of
        edition 6). ``need_ub`` is the ③ tracker's retract need (spec 3.2)."""
        settings = self.config.probe_d6
        if not settings.is_enabled:
            return {}
        geometry = self.geometry
        gate = LineFillGateParams()

        def need_ub_m(leg: int, head_ub_Pa: float, stroke_m: float) -> float:
            need_m, _ = retract_need_upper_bound(
                gate, head_ub_Pa, stroke_m, float(geometry.head_area_m2[leg]),
                float(geometry.annulus_area_m2[leg]), float(geometry.stroke_max_m))
            return need_m

        return {"d6": settings, "retract_need_ub_m": need_ub_m}

    def _probe_step(self, reading: _Reading) -> NDArray[np.float64]:
        """One period of the probe (``ground_contact.ProbeRound``): legs in LEG_ORDER."""
        state = self._state
        if state.reground is not None:
            return self._reground_step(state.reground, reading)
        probe_reading = self._probe_reading(reading)
        if state.probe_round is None:
            geometry = self.geometry
            state.probe_round = ProbeRound(
                start=probe_reading,
                settings=self.config.probe,
                max_speed_m_s=geometry.max_speed_m_s,
                period_s=self.config.period_s,
                load_sensitivity_diag_N_m=geometry.load_sensitivity_diag_N_m,
                attitude_sensitivity_rad_m=geometry.attitude_sensitivity_rad_m,
                recent_rate_attitude_rad=state.rate_attitude_recent,
                load_band_limits_N=(self._leg_seal_bands_N(), geometry.F_min_N),
                stroke_max_m=geometry.stroke_soft_max_m,
                previous_results=state.probe_history[-1] if state.probe_history else (),
                retract_first_legs=self._pressures.fallback_legs,
                correction_sensitivity_N_m=self.config.probe_correction_sensitivity_N_m,
                start_load_bands=(
                    self.load_bands if self.config.r8.confirmation.is_active else None
                ),
                **self._probe_d6_round_arguments(),
            )
            state.probe_round_count += 1
        probe_round = state.probe_round
        skipped_before = len(probe_round.skipped_legs)
        leg_speeds = probe_round.step(probe_reading)
        if len(probe_round.skipped_legs) > skipped_before:
            self._add_event(reading.t_s, "probe_skipped:stroke_margin", is_warning=True)
        if probe_round.is_finished:
            self._finish_probe_round(probe_round, reading)
        return leg_speeds

    def _finish_probe_round(self, probe_round: ProbeRound, reading: _Reading) -> None:
        """Set F_band, then re-ground a weak leg or go on (READY, or REANCHOR first: H5a)."""
        state = self._state
        settings = self.config.probe
        d6 = self.config.probe_d6
        if d6.witness and d6.is_witness_record_only:  # edition 8 R2: the witness as a record
            witness = D6Witness(witness_m=d6.witness_m, warn_rounds=d6.not_opened_warn_rounds,
                                is_record_only=True)
            self._pressures.probe_round_finished(probe_round.results, witness)
        elif d6.witness:  # edition 7 3.2
            witness = D6Witness(witness_m=d6.witness_m, warn_rounds=d6.not_opened_warn_rounds)
            self._pressures.probe_round_finished(probe_round.results, witness)
        else:
            self._pressures.probe_round_finished(probe_round.results)
        results = self._fallback_probe_results(tuple(probe_round.results), reading)
        state.probe_history.append(results)
        state.probe_round = None
        self._update_seal_band(results)
        self._update_twist_stiffness_scale(results, reading.t_s)
        self._record_probe_stiffness(results, reading.t_s)
        self._note_band_beyond_reanchor(reading.t_s)

        weakest = self._leg_to_reground(results, reading)
        is_every_leg_grounded = all(result.is_grounded for result in results)
        state.does_last_probe_accept_support = weakest is None and is_every_leg_grounded
        if weakest is None or state.probe_round_count >= settings.max_rounds:
            self._leave_probe(reading)
            return
        leg = weakest.leg_index
        missing_load = self.geometry.F_min_N + settings.reground_load_margin_N
        missing_load -= weakest.load_estimate_N
        load_step = max(missing_load, settings.reground_min_load_step_N)
        target = float(reading.rod_stroke_m[leg]) + load_step / float(
            self.geometry.load_sensitivity_diag_N_m[leg]
        )
        state.reground = _Reground(leg, target)

    def _fallback_probe_results(
        self, results: tuple[ProbeResult, ...], reading: _Reading
    ) -> tuple[ProbeResult, ...]:
        """U65: a rod-side fallback leg's head-only midpoint and seal-friction estimate are not
        used; its load is the lower-bound reading (model bound removed), no friction share."""
        fallback = set(self._pressures.fallback_legs)
        if not fallback:
            return results
        return tuple(
            replace(
                result,
                load_estimate_N=float(reading.cylinder_force_lower_N[result.leg_index]),
                seal_friction_estimate_N=0.0,
            )
            if result.leg_index in fallback
            else result
            for result in results
        )

    def _update_seal_band(self, results: tuple[ProbeResult, ...]) -> None:
        """D5: ``F_band`` from the round's largest seal-friction estimate + margin.

        ``measured_first`` (R5, spec 22.4): the first round of the run replaces the start value
        (at least ``seal_band_min_N``), later rounds only widen it; ``widen_only`` (R4.1):
        every round only widens it.
        """
        state = self._state
        settings = self.config.probe
        largest_friction = max(result.seal_friction_estimate_N for result in results)
        measured_band = largest_friction + settings.seal_band_margin_N
        is_first_measurement = not state.is_seal_band_measured
        if settings.seal_band_rule is SealBandRule.MEASURED_FIRST and is_first_measurement:
            state.seal_band_N = max(settings.seal_band_min_N, measured_band)
        else:
            state.seal_band_N = max(state.seal_band_N, measured_band)
        state.is_seal_band_measured = True

    def _update_twist_stiffness_scale(
        self, results: tuple[ProbeResult, ...], t_s: float
    ) -> None:
        """P-5 / rev. 31 149 P-R8-2, P-R8-3: median measured / head-only nominal ``S_ii``.

        The denominator is ``C2Geometry.load_sensitivity_diag_N_m`` (``k_nom``, the reference
        of ``pre_probe_stiffness_scale``); the U63 C1 values stay for the probe midpoint and
        friction corrections only. Under ``MIN_STIFFNESS_SCALE_LEGS`` legs the stiffness cue
        calls grounded keep the previous scale. Every round replaces the scale (no filter).
        """
        r8 = self.config.r8
        if r8.twist_gain_reference is not TwistGainReference.MEASURED_SII:
            return
        nominal = self.geometry.load_sensitivity_diag_N_m
        if self.config.probe.scale_mid_min_piston_travel_m is not None:
            ratios = self._psw_scale_ratios(results)  # edition 8 PSW (spec v8 3.3)
        else:
            ratios = [
                result.incremental_stiffness_N_m / nominal[result.leg_index]
                for result in results
                if _is_stiffness_scale_leg(result)
            ]
        state = self._state
        state.twist_stiffness_leg_count = len(ratios)
        if len(ratios) < MIN_STIFFNESS_SCALE_LEGS:
            state.twist_stiffness_raw_ratio = None
            return
        raw_ratio = float(np.median(ratios))
        state.twist_stiffness_raw_ratio = raw_ratio
        warning_low, warning_high = r8.stiffness_warning_range
        if not warning_low <= raw_ratio <= warning_high:
            self._add_event(
                t_s, f"WARN_PROBE_STIFFNESS_OUT_OF_RANGE:{raw_ratio:.3f}", is_warning=True
            )
        state.twist_stiffness_scale = _bounded(
            raw_ratio, r8.measured_stiffness_scale_min, r8.measured_stiffness_scale_max
        )

    def _psw_scale_ratios(self, results: tuple[ProbeResult, ...]) -> list[float]:
        """Edition 8 PSW: ``K1_sc / k_nom`` of the legs that are scale legs now and have a
        finite ``K1_sc`` above the grounded fraction of ``k_nom``; the per-leg values are kept
        for the P-1 record (the only reader of the PSW fields of the results)."""
        nominal = self.geometry.load_sensitivity_diag_N_m
        grounded_ratio = self.config.probe.grounded_stiffness_ratio
        ratios = []
        legs: dict[str, dict[str, Any]] = {}
        for result in results:
            k_nom = float(nominal[result.leg_index])
            scale_k = float(result.scale_stiffness_N_m)
            is_scale_leg = (_is_stiffness_scale_leg(result) and math.isfinite(scale_k)
                            and scale_k > grounded_ratio * k_nom)
            if is_scale_leg:
                ratios.append(scale_k / k_nom)
            legs[LEG_ORDER[result.leg_index]] = {
                "scale_k_N_m": _finite_or_none(scale_k),
                "scale_ratio": _finite_or_none(scale_k / k_nom),
                "scale_mid_shift_periods": result.scale_mid_shift_periods,
                "moved_by_mid_m": _finite_or_none(float(result.moved_by_mid_m)),
                "is_psw_scale_leg": bool(is_scale_leg),
            }
        self._state.psw_round_legs = legs
        return ratios

    def _record_probe_stiffness(self, results: tuple[ProbeResult, ...], t_s: float) -> None:
        """Edition 8 P-1 (record only, after :meth:`_update_twist_stiffness_scale`): K1,
        ``k_nom`` and their ratio per leg, the median, the warning and the scale of the round.

        ``raw_ratio`` / ``scale_leg_count`` are the state the update left (None with the
        nominal reference or under ``MIN_STIFFNESS_SCALE_LEGS`` legs); ``scale_in_use`` None =
        ``k_nom`` (the nominal reference). Non-finite values are written as None.
        """
        state = self._state
        r8 = self.config.r8
        nominal = self.geometry.load_sensitivity_diag_N_m
        legs = {}
        for result in results:
            k_nom = float(nominal[result.leg_index])
            k1 = float(result.incremental_stiffness_N_m)
            legs[LEG_ORDER[result.leg_index]] = {
                "k1_N_m": _finite_or_none(k1),
                "k_nom_N_m": k_nom,
                "ratio": _finite_or_none(k1 / k_nom),
                "is_grounded_by_stiffness": result.is_grounded_by_stiffness,
                "is_skipped": result.is_skipped,
                "is_reversed": result.is_reversed,
                "is_scale_leg": _is_stiffness_scale_leg(result),
                "t_move_start_s": _finite_or_none(result.t_move_start_s),
                "t_first_hold_end_s": _finite_or_none(result.t_first_hold_end_s),
            }
        psw_legs = state.psw_round_legs  # edition 8 PSW: this round's values (None = off)
        if psw_legs is not None:
            for name, values in psw_legs.items():
                legs[name].update(values)
            state.psw_round_legs = None
        raw_ratio = state.twist_stiffness_raw_ratio
        warning_low, warning_high = r8.stiffness_warning_range
        entry = {
            "round": state.probe_round_count,
            "t_s": float(t_s),
            "reference": str(r8.twist_gain_reference),
            "legs": legs,
            "scale_leg_count": state.twist_stiffness_leg_count,
            "raw_ratio": raw_ratio,
            "warning_range": [warning_low, warning_high],
            "is_warned": raw_ratio is not None and not warning_low <= raw_ratio <= warning_high,
            "twist_stiffness_scale": state.twist_stiffness_scale,
            "scale_in_use": self._twist_gain_scale(),
        }
        state.probe_stiffness_rounds = (*state.probe_stiffness_rounds, entry)

    def probe_stiffness_record(self) -> list[dict[str, Any]]:
        """Edition 8 P-1: one entry per finished probe round (record only, read only)."""
        rounds = self._state.probe_stiffness_rounds
        return [{**entry, "legs": {name: dict(leg) for name, leg in entry["legs"].items()},
                 "warning_range": list(entry["warning_range"])} for entry in rounds]

    def _is_reanchor_after_probe(self) -> bool:
        """H5a: REANCHOR is decided after the probe (combined judge only; the pressure judge has
        no probe and decides at the first DONE as before)."""
        return self.config.reanchor.after_probe and self.config.contact is ContactJudge.COMBINED

    def _leave_probe(self, reading: _Reading) -> None:
        """End of the probe: READY, or (H5a, first time) the REANCHOR decision."""
        state = self._state
        if not self._is_reanchor_after_probe() or self._is_reanchor_decided():
            state.phase = C2Phase.READY
            return
        skip_reason = self._reanchor_skip_reason(reading)
        if skip_reason is not None:
            self._skip_reanchor(reading.t_s, skip_reason)
            state.phase = C2Phase.READY
            return
        self._enter_reanchor(reading)

    def _leg_to_reground(
        self, results: tuple[ProbeResult, ...], reading: _Reading
    ) -> ProbeResult | None:
        """Leg the probe round re-grounds, ``None`` for READY (design 14.6, spec P1).

        Weak = judged ungrounded or below ``F_min + 5 kN`` (skipped legs never). R4.1 default
        (``RegroundRule.LOAD_FIRST``, spec 21.2 Q2): a leg whose midpoint load estimate is
        below ``F_min + 5 kN`` first, the lowest estimate, whatever the verdict. Otherwise:
        stiffness-only verdict (design) the first weak leg in LEG_ORDER; combined verdict
        (spec 10.1) the ungrounded leg with the smallest reading (else the lightest weak leg);
        when all four are judged ungrounded (and none is light) nothing is re-grounded and
        ``probe_unresolved`` is reported.
        """
        guard_level = self.geometry.F_min_N + self.config.thresholds.guard_margin_N
        # A leg skipped by the stroke guard (P6) is near its stroke end: never re-ground it.
        weak = [
            r
            for r in results
            if not r.is_skipped and (not r.is_grounded or r.load_estimate_N < guard_level)
        ]
        if not weak:
            return None
        if self.config.probe.reground_rule is RegroundRule.LOAD_FIRST:
            # Q2 (spec 21.2): the midpoint load estimate cancels the seal friction, so a lifted
            # leg reads about -W_rod whatever the other cues say; it goes first.
            light = [r for r in weak if r.load_estimate_N < guard_level]
            if light:
                return min(light, key=lambda result: result.load_estimate_N)
        if not self.config.probe.use_combined_verdict:
            return weak[0]
        ungrounded = [result for result in results if not result.is_grounded]
        if len(ungrounded) == LEG_COUNT:
            self._add_event(reading.t_s, "probe_unresolved", is_warning=True)
            return None
        candidates = [result for result in weak if not result.is_grounded] or weak
        return min(candidates, key=lambda result: reading.cylinder_force_N[result.leg_index])

    def _reground_step(self, reground: _Reground, reading: _Reading) -> NDArray[np.float64]:
        """Extend the weak leg to its target stroke, then re-level (and probe again)."""
        state = self._state
        leg_speeds = self._zero_speeds()
        if reading.rod_stroke_m[reground.leg] < reground.target_stroke_m:
            leg_speeds[reground.leg] = self._probe_speed_m_s()
            return leg_speeds
        state.reground = None
        state.phase = C2Phase.LEVEL
        state.complete_since_s = None
        return leg_speeds

    # --- lock tails (U62, R-H4') ---

    def _request_lock_tails(
        self,
        reading: _Reading,
        phase_before: C2Phase,
        reanchor_stage_before: _ReanchorStage | None,
    ) -> None:
        """Ask for a tail on the grounded legs whose last move was a retraction when a long lock
        starts: DONE or READY entry, REANCHOR stop (HOLD entry). Brief zeros inside LEVEL and
        lifted legs ask for none (spec 63.3)."""
        settings = self.config.lock_tail
        state = self._state
        if not settings.enable or state.lock_tail_speeds:
            return
        if settings.mode is RetractTailMode.READY_HEAVE:
            self._request_ready_heave(reading, phase_before)
            return
        phase = state.phase
        enters_lock = phase is not phase_before and phase in (C2Phase.DONE, C2Phase.READY)
        run = state.reanchor
        enters_hold = (
            run is not None
            and run.stage is _ReanchorStage.HOLD
            and reanchor_stage_before is not _ReanchorStage.HOLD
        )
        if not (enters_lock or enters_hold):
            return
        grounded = (
            reading.cylinder_force_lower_N - self._leg_seal_bands_N() >= self.geometry.F_min_N
        )
        room = reading.motor_stroke_m + settings.tail_m <= self.geometry.stroke_max_m - (
            self.config.thresholds.stroke_end_clip_margin_m
        )
        retracted_last = state.last_nonzero_output_m_s < 0.0
        legs = np.flatnonzero(grounded & room & retracted_last)
        if legs.size == 0:
            return
        speeds = self._tail_speeds()
        state.lock_tail_speeds = {int(leg): list(speeds) for leg in legs}
        state.lock_tail_settle_until_s = None
        state.lock_tail_count += 1
        self._add_event(reading.t_s, "lock_tail:" + ",".join(LEG_ORDER[leg] for leg in legs))

    def _request_ready_heave(self, reading: _Reading, phase_before: C2Phase) -> None:
        """U67: on READY entry after a retraction, all four legs extend ``tail_m`` together."""
        state = self._state
        if state.phase is not C2Phase.READY or phase_before is C2Phase.READY:
            return
        if not np.any(state.last_nonzero_output_m_s < 0.0):
            return  # already locked after an extension
        tail_m = self.config.lock_tail.tail_m
        overshoot_margin_m = self.config.lock_tail.end_overshoot_margin_m
        guard_m = self.geometry.stroke_soft_max_m - STROKE_END_MARGIN_M
        if np.any(reading.motor_stroke_m + tail_m + overshoot_margin_m > guard_m):
            self._add_event(reading.t_s, "WARN_TAIL_SKIPPED:stroke_margin", is_warning=True)
            return
        speeds = self._tail_speeds()
        state.lock_tail_speeds = {leg: list(speeds) for leg in range(LEG_COUNT)}
        state.lock_tail_settle_until_s = None
        state.lock_tail_count += 1
        self._add_event(reading.t_s, "ready_heave_tail")

    def _tail_speeds(self) -> list[float]:
        settings = self.config.lock_tail
        speed = settings.speed_fraction * self.geometry.max_speed_m_s
        if self.config.r8.increment_limit is not None:
            return self._tail_speeds_within_increment_limit(speed)
        periods = max(1, math.ceil(settings.tail_m / (speed * self.config.period_s) - 1e-9))
        return [settings.tail_m / (periods * self.config.period_s)] * periods

    def _tail_speeds_within_increment_limit(self, speed_m_s: float) -> list[float]:
        """Spec 99.3 ``ready_heave``: rise by the increment limit to ``speed_m_s`` (e.g. 0.1 ->
        0.2 -> 0.25 ``v_max`` with 0.1 per period), the last period closing ``tail_m``."""
        limit = self.config.r8.increment_limit
        assert limit is not None
        tail_m = self.config.lock_tail.tail_m
        period_s = self.config.period_s
        step_m_s = limit.fraction_per_period * self.geometry.max_speed_m_s
        speeds: list[float] = []
        travel_m = 0.0
        while travel_m < tail_m * (1.0 - 1e-9):
            ramp_speed = step_m_s * (len(speeds) + 1)
            speed = min(speed_m_s, ramp_speed, (tail_m - travel_m) / period_s)
            speeds.append(speed)
            travel_m += speed * period_s
        return speeds

    def _lock_tail_step(self, t_s: float) -> NDArray[np.float64] | None:
        """Tail speeds of this period, zero while settling, ``None`` once done (or none)."""
        state = self._state
        if not state.lock_tail_speeds:
            return None
        leg_speeds = self._zero_speeds()
        moving = False
        for leg, remaining in state.lock_tail_speeds.items():
            if remaining:
                leg_speeds[leg] = remaining.pop(0)
                moving = True
        if moving:
            return leg_speeds
        if state.lock_tail_settle_until_s is None:
            state.lock_tail_settle_until_s = t_s + self.config.lock_tail.settle_s
        if t_s < state.lock_tail_settle_until_s - CHECK_TIME_SLACK_S:
            return leg_speeds
        state.lock_tail_speeds = {}
        state.lock_tail_settle_until_s = None
        return None

    # --- GE2 (R6-G, J-7) ---

    def _is_geometry_judge_active(self) -> bool:
        """U59: GE2 acts only with the combined judge; the pressure judge stays shadow."""
        is_active = self.config.geometry_judge.mode is GeometryJudge.ACTIVE
        return is_active and self.config.contact is ContactJudge.COMBINED

    def _support_trigger_key(self, condition: str) -> str:
        """Same leg and sign: ``G1L:<leg>`` / ``G1S:<leg>``, ``G2+`` / ``G2-`` (37.3)."""
        if condition != "G2":
            return condition
        latest = self._support_shadow.latest
        is_positive = latest is not None and latest.nonplanarity_delta_m > 0.0
        return "G2+" if is_positive else "G2-"

    def _act_on_support_change(self, reading: _Reading, conditions: list[str]) -> None:
        """J-7: READY re-level + probe on a held GE2 cue (the probe verdict stays first).

        (b) G1-S / G2 only after the first reference refresh of the READY stay (G1-L lift
        votes any time); (c) the same key again within ``repeat_window_s`` raises
        ``WARN_SUPPORT_CHANGE_REPEAT`` and latches the key (operator to confirm); (d) the
        conditions come from gate-open samples only (shadow rule). D7: ``WARN_CONTACT_CONFLICT``
        (G1-L on a leg the band calls ABOVE) and ``WARN_GEOMETRY_PRESSURE_MISMATCH`` (G1-S
        without a matching load change).
        """
        state = self._state
        if not conditions or state.phase is not C2Phase.READY:
            return
        if not self._is_geometry_judge_active():
            return
        for condition in conditions:
            kind, _, leg_name = condition.partition(":")
            if kind not in ("G1L", "G1S", "G2"):
                continue  # FLOOR_NONPLANAR is information
            if kind != "G1L" and not state.is_ready_reference_refreshed:
                self._add_event(reading.t_s, f"INFO_SUPPORT_TRIGGER_BEFORE_REFRESH:{condition}")
                continue
            key = self._support_trigger_key(condition)
            if key in state.support_repeat_latched:
                continue
            last = state.last_support_trigger
            window_s = self.config.geometry_judge.repeat_window_s
            if last is not None and last[1] == key and reading.t_s - last[0] <= window_s:
                state.support_repeat_latched.add(key)
                self._add_event(reading.t_s, f"WARN_SUPPORT_CHANGE_REPEAT:{key}", is_warning=True)
                continue
            self._support_conflicts(reading, kind, leg_name)
            state.last_support_trigger = (reading.t_s, key)
            state.support_triggers.append(
                {"t_s": reading.t_s, "condition": condition, "key": key,
                 "is_lift_vote": kind == "G1L"}
            )
            self._add_event(reading.t_s, f"WARN_SUPPORT_CHANGED:{condition}", is_warning=True)
            self._start_relevel()
            return

    def _support_conflicts(self, reading: _Reading, kind: str, leg_name: str) -> None:
        """D7 (K-3, K-6, spec 49.4): geometry / pressure disagreements, warnings only."""
        if not leg_name:
            return
        leg = LEG_ORDER.index(leg_name)
        bands = self._leg_seal_bands_N()
        if kind == "G1L":
            lower = reading.cylinder_force_lower_N[leg] - bands[leg]
            if lower >= self.geometry.F_min_N:
                self._add_event(reading.t_s, f"WARN_CONTACT_CONFLICT:{leg_name}", is_warning=True)
            return
        reference_loads = self._state.support_reference_loads_N
        if reference_loads is None:
            return
        change = np.asarray(reading.cylinder_force_N, dtype=float) - reference_loads
        limit = self.config.geometry_judge.mismatch_load_change_N
        if abs(float(change[leg])) < limit:
            self._add_event(
                reading.t_s, f"WARN_GEOMETRY_PRESSURE_MISMATCH:{leg_name}", is_warning=True
            )

    # --- edition 6 lock-start floors and event order (lock_start_b.py) ---

    def _lock_start_b_state(self) -> LockStartB:
        """The run's A / B state, created on first use (only with a component on)."""
        state = self._state
        if state.lock_start_b is None:
            geometry = self.geometry
            limit = self.config.r8.increment_limit
            cylinders = CylinderGeometry(
                head_area_m2=np.asarray(geometry.head_area_m2, dtype=float),
                annulus_area_m2=np.asarray(geometry.annulus_area_m2, dtype=float),
                stroke_max_m=float(geometry.stroke_max_m),
                max_speed_m_s=float(geometry.max_speed_m_s),
                period_s=self.config.period_s,
                increment_limit_m_s=(
                    None if limit is None
                    else limit.fraction_per_period * float(geometry.max_speed_m_s)
                ),
            )
            state.lock_start_b = LockStartB(self.config.lock_start_b, cylinders)
            if self.config.twist_completion_relax.locked_drift_waiver:  # edition 8 L-2
                state.lock_start_b.counts_still_periods = True
            if self.config.has_ed8_changes:  # edition 8 Y8-4 record
                state.lock_start_b.records_ed8 = True
        return state.lock_start_b

    def _lift_guard_period_count(self) -> int:
        state = self._state
        return state.lift_guard_shift_periods + state.lift_guard_hold_periods

    def _apply_lock_start_floors(
        self,
        reading: _Reading,
        measurements: Measurements,
        leg_speeds: NDArray[np.float64],
        guard_periods_before: int,
    ) -> NDArray[np.float64]:
        """Spec 3.1 / 3.2 on this period's command (the A(i) floor and the A(ii) dead-beat
        fill, the stage between the phase command and the stroke-end slowdown); also ends a B
        episode whose LEVEL is over."""
        lsb = self._lock_start_b_state()
        state = self._state
        if lsb.event_leg is not None and state.phase is not C2Phase.LEVEL:
            lsb.end_event_order(reading.t_s, BEnd.PHASE)
        if state.phase is not C2Phase.LEVEL:
            lsb.end_pre_twist(reading.t_s, B3End.PHASE)  # no-op without a pre-twist
            lsb.clear_protect_block()
        is_guard_period = self._lift_guard_period_count() != guard_periods_before
        protected = self._floor_protected_legs(reading, leg_speeds, is_guard_period)
        inputs = self._floor_inputs(reading, measurements, leg_speeds, protected)
        floored = lsb.apply_floors(inputs)
        floored = self._keep_lift_guard_priority(reading, leg_speeds, floored)
        for t_s, name in lsb.events:
            self._add_event(t_s, name)
        return floored

    def _floor_inputs(
        self,
        reading: _Reading,
        measurements: Measurements,
        leg_speeds: NDArray[np.float64],
        protected: NDArray[np.bool_],
    ) -> FloorInputs:
        state = self._state
        no_fill_phases = (C2Phase.FAULT, C2Phase.FAULT_REGROUND, C2Phase.IDLE)
        rod_Pa = measurements.rod_pressure_Pa
        return FloorInputs(
            t_s=float(reading.t_s),
            is_level=state.phase is C2Phase.LEVEL,
            is_fill_phase=state.phase not in no_fill_phases,
            is_fault=state.phase is C2Phase.FAULT or self._is_fault_stop_period(),
            requested_m_s=np.array(leg_speeds, dtype=float),
            acting_m_s=np.array(state.applied_output_m_s, dtype=float),
            previous_output_m_s=np.array(state.previous_output_m_s, dtype=float),
            stroke_m=np.array(reading.motor_stroke_m, dtype=float),
            head_Pa=np.array(measurements.head_pressure_Pa, dtype=float),
            rod_Pa=None if rod_Pa is None else np.array(rod_Pa, dtype=float),
            protected=protected,
            fallback_legs=frozenset(int(leg) for leg in self._pressures.fallback_legs),
            **self._blind_fill_inputs(reading),
        )

    def _blind_fill_inputs(self, reading: _Reading) -> dict[str, Any]:
        """Edition 7 A(i)-b inputs (empty without ``A_ib``: the edition 6 inputs unchanged).

        Condition 3 reads the same completion tests and relax limit as ``_update_completion``
        (Q7-C1); the protection reads the lower load estimate B3 uses (``_load_estimate_N``).
        """
        if not self.config.lock_start_b.has(LsbComponent.BLIND_FILL):
            return {}
        geometry = self.geometry
        return {
            "completion": self._state.completion_flags,
            "twist_load_N": float(geometry.twist_vector @ reading.cylinder_force_N),
            "twist_limit_N": float(self.config.twist_completion_relax.max_twist_N),
            "lower_load_N": self._load_estimate_N(reading.cylinder_force_lower_N),
            "force_N": np.array(reading.cylinder_force_N, dtype=float),
            "F_min_N": float(geometry.F_min_N),
            "twist_vector": np.array(geometry.twist_vector, dtype=float),
        }

    def _floor_protected_legs(
        self, reading: _Reading, leg_speeds: NDArray[np.float64], is_guard_period: bool
    ) -> NDArray[np.bool_]:
        """Spec 3.1 priority: legs the floors leave as they are in this period - all legs in a
        stroke-budget guard period, the legs the crawler-zone rule or the stroke-end clipping
        changed, and an extending leg at the clipping stroke."""
        if is_guard_period:
            return np.ones(LEG_COUNT, dtype=bool)
        flags = self._state.output_limit_flags
        protected = flags[OutputLimit.CRAWLER_RULE.value] | flags[OutputLimit.STROKE_END.value]
        margin_m = self.config.thresholds.stroke_end_clip_margin_m
        stroke = reading.motor_stroke_m
        protected = protected | ((stroke >= self.geometry.stroke_soft_max_m - margin_m)
                                 & (leg_speeds > 0.0))
        return protected | ((stroke <= margin_m) & (leg_speeds < 0.0))

    def _keep_lift_guard_priority(
        self,
        reading: _Reading,
        leg_speeds: NDArray[np.float64],
        floored: NDArray[np.float64],
    ) -> NDArray[np.float64]:
        """A raised extension must not reach the guard stroke the guard did not see (spec 3.1
        priority): such a leg keeps its command of before the floors."""
        settings = self.config.lift_stroke_guard
        if not settings.enable or self._state.phase is not C2Phase.LEVEL:
            return floored
        if not self._is_liftoff_confirmed():
            return floored
        newly_guarded = self._lift_guarded_legs(reading, floored) & ~self._lift_guarded_legs(
            reading, leg_speeds
        )
        return np.where(newly_guarded, leg_speeds, floored)

    def _start_event_order(self, leg: int, reading: _Reading) -> None:
        """Spec 3.3: an R-5 ``relevel_predicted:<leg>`` re-level starts the B1 episode and the
        B3 pre-twist (each when on)."""
        lsb = self._lock_start_b_state()
        if lsb.settings.has(LsbComponent.EVENT_BLOCK):
            lsb.start_event_order(leg, reading.t_s)
        if lsb.settings.has(LsbComponent.PRE_TWIST) and self._may_start_pre_twist(leg, reading):
            lsb.start_pre_twist(leg, reading.t_s)

    def _may_start_pre_twist(self, leg: int, reading: _Reading) -> bool:
        """B3 keeps the re-approach start conditions it does not replace: the twist mode, the
        single-leg rule, a touched and armed leg not re-approaching, the K1 re-trigger wait (the
        R-5 prediction already leaves out the probed leg)."""
        settings = self.config.r8.lifted_reapproach
        state = self._state
        if not settings.enable or settings.mode is not ReapproachMode.TWIST:
            return False
        if settings.single_leg and state.active_reapproaches:
            return False
        if not (state.touched[leg] and state.is_reapproach_armed[leg]):
            return False
        return not self._is_retrigger_waiting(leg, reading.t_s, settings)

    def _update_pre_twist(
        self, reading: _Reading, reapproaching: NDArray[np.bool_]
    ) -> int | None:
        """B3 in the LEVEL step (before the twist rate): a formal re-approach takes over (also
        one that starts on the read of the R-5 prediction: the pre-twist then never acts), else
        the release, period, protection and commanded-travel checks; the leg it acts on in this
        period (None = no pre-twist)."""
        lsb = self._lock_start_b_state()
        leg = lsb.pre_twist_leg
        if leg is None:
            return None
        if reapproaching.any():
            reason = B3End.HANDOVER if reapproaching[leg] else B3End.OTHER_REAPPROACH
            lsb.end_pre_twist(reading.t_s, reason)
            return None
        lsb.update_pre_twist(reading.t_s, self._is_pre_twist_released(leg))
        if lsb.pre_twist_leg is None:
            return None
        rate = self._pre_twist_rate(reading, leg)
        if self._is_pre_twist_protected(reading, leg, rate):
            lsb.end_pre_twist(reading.t_s, B3End.PROTECT)
            return None
        # Spec revision 5: the commanded travel of the fastest leg of the twist.
        fastest_n = float(np.max(np.abs(self.geometry.twist_vector)))
        travel_m = fastest_n * abs(rate) * self.config.period_s
        max_travel_m = self.config.r8.lifted_reapproach.max_travel_m
        if not lsb.command_pre_twist(reading.t_s, travel_m, max_travel_m):
            return None
        return leg

    def _is_pre_twist_protected(self, reading: _Reading, leg: int, rate: float) -> bool:
        """B3 protection (dynamics review): a touched leg the pre-twist unloads reads below
        ``F_min + b3_protect_margin_N``; with ``b3_protect_predictive`` the lower estimate less
        twice the load this period's twist takes off (``k_tw |n_p| (n^T n) |tau_dot| T``) below
        ``F_min + b3_predictive_margin_N``."""
        settings = self.config.lock_start_b
        twist = self.geometry.twist_vector
        loads_N = self._load_estimate_N(reading.cylinder_force_lower_N)
        unloaded = self._state.touched & (np.sign(twist) != np.sign(twist[leg]))
        if not unloaded.any():
            return False
        F_min_N = self.geometry.F_min_N
        if not settings.b3_protect_predictive:
            return bool(np.any(loads_N[unloaded] < F_min_N + settings.b3_protect_margin_N))
        load_step_N = (settings.b3_twist_stiffness_N_m * np.abs(twist) * float(twist @ twist)
                       * abs(rate) * self.config.period_s)
        predicted_N = loads_N - 2.0 * load_step_N
        return bool(np.any(predicted_N[unloaded]
                           < F_min_N + settings.b3_predictive_margin_N))

    def _pre_twist_rate(self, reading: _Reading, leg: int) -> float:
        """B3 ``tau_dot_lift`` toward ``leg``: the re-approach formula and protection, times the
        RT 2 re-trigger factor, at most 1 (spec revision 5, control-expert: no P-S8-30 pre-LOC
        speed-up; the 44 kN protection and the stats s31 exposure assume a factor of 1)."""
        twist_rate = self._lift_twist_rate(reading, leg)
        if twist_rate is None:
            return 0.0
        settings = self.config.r8.lifted_reapproach
        factor = 1.0
        if settings.is_retrigger(reading.t_s, self._state.reapproach_last_end_s):
            factor = settings.retrigger_speed_factor
        return twist_rate * min(factor, 1.0)

    def _is_pre_twist_released(self, leg: int) -> bool:
        """B3 release period (stats s30, user decision 2026-11-23): the leg's lower load
        estimate is at or above P5 (``F_min`` + the re-level margin) and not below the previous
        period's. Computed every LEVEL period from the R-5 estimate history (the R-5
        prediction itself runs only in READY / PROBE)."""
        history = self._state.load_estimate_history
        if len(history) < 2:
            return False
        latest, previous = float(history[-1][leg]), float(history[-2][leg])
        relevel_level_N = self.geometry.F_min_N + self.config.thresholds.relevel_load_margin_N
        return latest >= relevel_level_N and latest >= previous

    def _apply_event_order(
        self, reading: _Reading, leg_speeds: NDArray[np.float64]
    ) -> NDArray[np.float64]:
        """B1 (spec 3.3) in the LEVEL step: no retraction of the predicted leg and of the legs
        with a low re-approach count, until the predicted leg reads ``F_min`` + margin."""
        lsb = self._lock_start_b_state()
        leg = lsb.event_leg
        if leg is None:
            return leg_speeds
        loads_N = self._load_estimate_N(reading.cylinder_force_lower_N)
        exit_level_N = self.geometry.F_min_N + lsb.settings.b1_exit_margin_N
        lsb.update_event_exit(reading.t_s, float(loads_N[leg]), exit_level_N)
        return lsb.blocked_retract_speeds(leg_speeds, self._state.reapproach_low_counts)

    def _end_event_order_on_contact(self, leg: int, t_s: float) -> None:
        """Spec 3.3: the predicted leg's re-approach ended with contact (B1 ends)."""
        lsb = self._lock_start_b_state()
        if lsb.event_leg == leg:
            lsb.end_event_order(t_s, BEnd.CONTACT)

    def _reapproach_required_samples(self, leg: int, default_samples: int) -> int:
        """B2 (option): fewer start samples for the predicted leg; ``default_samples``
        otherwise."""
        if not self.config.lock_start_b.has_event_rules:
            return default_samples
        return self._lock_start_b_state().required_samples(leg, default_samples)

    def _lock_start_b_meta(self) -> dict[str, Any]:
        settings = self.config.lock_start_b
        lsb = self._state.lock_start_b
        return {"settings": settings.to_meta(),
                "record": None if lsb is None else lsb.record()}

    def lock_start_b_trace_arrays(self, t_s: NDArray[np.float64]) -> dict[str, NDArray[Any]]:
        """The ``lsb_*`` per-read arrays on the read times ``t_s``; empty with every component
        off (read only, for the T4h record)."""
        lsb = self._state.lock_start_b
        if not self.config.lock_start_b.is_enabled or lsb is None:
            return {}
        return lsb.trace_arrays_at(t_s)

    def lock_start_b_record(self) -> dict[str, Any] | None:
        """The run's ``lsb_record`` (None with every component off; read only)."""
        if not self.config.lock_start_b.is_enabled:
            return None
        return self._lock_start_b_state().record()

    def blind_block_record(self) -> dict[str, Any] | None:
        """Edition 8 P-2: the A(i)-b block reasons of the run (None without ``A_ib``; record
        only, read only)."""
        if not self.config.lock_start_b.has(LsbComponent.BLIND_FILL):
            return None
        return self._lock_start_b_state().blind_block_record()

    def blind_block_trace_arrays(self, t_s: NDArray[np.float64]) -> dict[str, NDArray[Any]]:
        """Edition 8 P-2: ``lsb_ib_block`` on the read times ``t_s``; empty without ``A_ib``
        (read only, for the T4h record)."""
        if not self.config.lock_start_b.has(LsbComponent.BLIND_FILL):
            return {}
        return self._lock_start_b_state().blind_block_arrays_at(t_s)

    # --- output ---

    def _slow_near_stroke_end(
        self, reading: _Reading, leg_speeds: NDArray[np.float64]
    ) -> NDArray[np.float64]:
        """Spec 99.3 end approach: an extending leg within the window below the end-margin
        stroke (``soft end - 10 mm``) moves at most ``end_slowdown_speed_fraction v_max``; the
        whole vector is scaled, so the decomposition stays (design 6.1)."""
        r8 = self.config.r8
        if r8.end_slowdown_window_m is None:
            return leg_speeds
        window_start_m = (
            self.geometry.stroke_soft_max_m - STROKE_END_MARGIN_M - r8.end_slowdown_window_m
        )
        speed_limit = r8.end_slowdown_speed_fraction * self.geometry.max_speed_m_s
        is_too_fast = (reading.motor_stroke_m >= window_start_m) & (leg_speeds > speed_limit)
        if not is_too_fast.any():
            return leg_speeds
        return leg_speeds * (speed_limit / float(leg_speeds[is_too_fast].max()))

    def _apply_output_ramp(self, leg_speeds: NDArray[np.float64]) -> NDArray[np.float64]:
        """``u_out = u_prev + clip(u - u_prev, +-v_max T / ramp)`` (design 14.7), or the R8
        increment limit (skipped by a FAULT stop).

        P-R8-15: a leg whose change the clip cut is flagged :attr:`OutputLimit.INCREMENT`.
        An unclipped leg is not flagged even where ``u_prev + (u - u_prev)`` rounds to the
        last bit of ``u``.
        """
        state = self._state
        ramp_time_s = self.config.output_ramp_time_s
        requested_change = leg_speeds - state.previous_output_m_s
        if self.config.r8.increment_limit is not None and self._is_fault_stop_period():
            # Rev. 31 P-R8-5: a FAULT (head-side fault or stroke-end fault) stops in one
            # period instead of 4 increments (0.4 s); the amplifier ramp and the valve lag
            # smooth the step. The output delay d still applies.
            output = self._zero_speeds()
        elif self.config.r8.increment_limit is not None:
            limited_change = self._limited_increment(leg_speeds)
            if self.config.touch_twist_hold.vector_ramp and self.config.lock_start_b.is_enabled:
                limited_change = self._vector_ramp_outside_lock_start(
                    leg_speeds, requested_change, limited_change
                )
            elif self.config.touch_twist_hold.vector_ramp:
                limited_change = self._vector_ramp_increment(
                    leg_speeds, requested_change, limited_change
                )
            self._note_output_limit(OutputLimit.INCREMENT, requested_change, limited_change)
            output = state.previous_output_m_s + limited_change
        elif ramp_time_s is None:
            output = leg_speeds.copy()
        else:
            max_step = self.geometry.max_speed_m_s * self.config.period_s / ramp_time_s
            step = np.clip(requested_change, -max_step, max_step)
            self._note_output_limit(OutputLimit.INCREMENT, requested_change, step)
            output = state.previous_output_m_s + step
        state.previous_output_m_s = output
        return output

    def _is_fault_stop_period(self) -> bool:
        """FAULT, or the fault sample of FAULT_REGROUND (spec 323.2: every leg 0 in one period;
        the re-ground moves after it take the increment limit)."""
        state = self._state
        if state.phase is C2Phase.FAULT:
            return True
        run = state.fault_reground
        if state.phase is not C2Phase.FAULT_REGROUND or run is None:
            return False
        return state.last_reading is not None and state.last_reading.t_s == run.fault_s

    def _limited_increment(self, leg_speeds: NDArray[np.float64]) -> NDArray[np.float64]:
        """R8 (spec 99.3 / 99.4): ``|du| <= f v_max`` per leg and period; a leg whose change has
        the sign of this period's F_min guard term takes the guard fraction."""
        limit = self.config.r8.increment_limit
        assert limit is not None
        max_speed = self.geometry.max_speed_m_s
        change = leg_speeds - self._state.previous_output_m_s
        max_change = np.full(LEG_COUNT, limit.fraction_per_period * max_speed)
        guard = self._state.guard_m_s
        if guard is not None:
            is_guard_direction = np.sign(change) == np.sign(guard)
            is_guard_direction &= guard != 0.0
            max_change[is_guard_direction] = limit.guard_fraction_per_period * max_speed
        return np.clip(change, -max_change, max_change)

    def _vector_ramp_outside_lock_start(
        self,
        leg_speeds: NDArray[np.float64],
        requested_change: NDArray[np.float64],
        limited_change: NDArray[np.float64],
    ) -> NDArray[np.float64]:
        """G2 with the edition 6 rules on (hydraulics review 7, spec revision 5 conditions): the
        common-ratio ramp sees the legs the A rules raised at their command before the rules,
        so a cut fill request does not slow the other legs; a raised leg takes its own per-leg
        (symmetric) increment limit. A period in which G2 acted with a raised leg is recorded
        (``lsb_g2_split``)."""
        lsb = self._lock_start_b_state()
        raised = lsb.last_raised
        if not raised.any():
            return self._vector_ramp_increment(leg_speeds, requested_change, limited_change)
        base_speeds = np.where(raised, lsb.last_input_m_s, leg_speeds)
        base_change = base_speeds - self._state.previous_output_m_s
        base_per_leg = self._limited_increment(base_speeds)
        base_limited = self._vector_ramp_increment(base_speeds, base_change, base_per_leg)
        lsb.note_g2_split(bool(np.any(base_limited != base_per_leg)))
        return np.where(raised, limited_change, base_limited)

    def _vector_ramp_increment(
        self,
        leg_speeds: NDArray[np.float64],
        requested_change: NDArray[np.float64],
        limited_change: NDArray[np.float64],
    ) -> NDArray[np.float64]:
        """G2: ``requested_change`` times one common ratio instead of the per-leg
        ``limited_change`` when the two differ in twist by at least ``ramp_twist_tol_m_s``.

        Compares with the common-ratio increment, not with zero: four legs cut to one value have
        no twist of their own, yet they erase the twist the command asks for.

        Runs in LEVEL until a period with a command is not cut; a zero command (the TOUCH -> LEVEL
        period) does not end it. The ratio is the smallest of the cut legs, so no limit is passed.
        """
        state = self._state
        if state.is_vector_ramp_done or state.phase is not C2Phase.LEVEL:
            return limited_change
        is_cut = np.abs(requested_change) > np.abs(limited_change) + VECTOR_RAMP_CUT_TOLERANCE_M_S
        if not is_cut.any():
            if np.any(leg_speeds != 0.0):
                state.is_vector_ramp_done = True
            return limited_change
        cut_ratios = np.abs(limited_change[is_cut]) / np.abs(requested_change[is_cut])
        common_ratio_change = requested_change * float(np.min(cut_ratios))
        twist_difference_m_s = self.geometry.twist_vector @ (limited_change - common_ratio_change)
        if abs(float(twist_difference_m_s)) < self.config.touch_twist_hold.ramp_twist_tol_m_s:
            return limited_change
        is_every_moving_leg_cut = bool(np.all(is_cut[requested_change != 0.0]))
        if is_every_moving_leg_cut and np.all(cut_ratios == cut_ratios[0]):
            # Already one ratio: ``requested * ratio`` could only change the last bits.
            return limited_change
        return common_ratio_change
