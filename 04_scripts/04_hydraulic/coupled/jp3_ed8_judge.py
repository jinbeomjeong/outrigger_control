"""436.9 edition 8 path 1 judges at the judge commit T8 (``jp3_remedy_spec_v8_rules.md``,
sha256 35f9eba8...: 5, 6, 7, 9, 10, 12 P8-2; l1ref).

The run commit C8 (56849248) runs the lines; this tool, at T8 (a child of C8 that changes only
judge tools of ``04_scripts`` and ``05_tests``), judges them. The counting rules are in
``jp3_ed8_rules.py``; the per-line readings (436.8 path 1 metrics, the J items with the
edition 6 readings (1) .. (3) and the edition 7 J7, the V0 grid comparison, FAULT, J-P3 and
the ③ rev 7 condition) are the edition 7 judge's (``jp3_ed7_judge.py``, brought from the
edition 7 judge commit 60ebb4a4) with the edition 8 tags.

T8''' (``control_d1_settings.md`` 4, D-1 / D-1b): J-P3 judges the edition 8 settings of spec
3.6 / 5.1 / 5.2 / 9 (:data:`ED8_JP3_JUDGED_SETTINGS`) and reads VBN0 / VBKN0 as ③ off
(:data:`ED8_P3_OFF_SETTINGS`). The shared tuples of ``j_p3_inputs.py`` (a run path module of C8,
byte-identical) get these names only inside :func:`ed8_jp3_settings`, around each J-P3 read of
:func:`jp3_of`; outside it they are the C8 tuples.

Sub-commands (every one writes ``--out``, a new path, never overwritten):

``census``    Spec 5 on ``census_keys_ed8.json`` (1043 lines, pinned sha256) and the
              ``run_v5 ed8_keys`` lines of the census step:
              C-J (i) VBN against V0 (J1 .. J11, readings (1) .. (3), J7 of edition 7, no
              stiffness exception), (ii) LSN against VBN (L-a, L-b, L-c, L-e: line counts, not
              merged), (iii) J-P3; C-S the four judged settings against V0 (stiffness
              exception, R15 reading (b)), the six record settings reported; C-D J-P3a (line
              and condition reads) and FAULT on 24 lines, the VBN lines against V0 counted in
              the C-G cell; C-G the V0 opportunity lines against V0, FAULT 0, J-P3. The units
              (base pass, treatment fail, layer of 6.3) are merged once over the census
              (6.2) and counted per stage and layer (allowance 0; an empty layer is
              ``not_applicable``). Records (never read by a status; ``census`` and
              ``heldout`` also carry the stats Q-2 cells ``records.jx`` with the J11
              opportunity reasons and the R2 witness sums, ``stage5`` the Q-3
              ``aa_shape_record``): merged-unit members, L-2 waiver lines, the
              deadlock signature, the selection-used / other cells (``--selection-keys``,
              pinned sha256, made by ``ed8_selection_keys.py``; matched by setting and plain
              job, the file's expected counts asserted: 0 or another count = setting_defect).
``stage5``    Spec 7.3 / 7.4 / 7.5 on the three stage 5 V0 outputs, in this order:
              ``ed8_heldout_v0`` (678), ``ed8_heldout_aa2`` (339), ``ed8_heldout_aa3`` (339),
              each exactly its batch jobs (another file count, a missing, repeated or extra
              line: not judgeable). Every line first gets the V0 identity (control-expert
              decision 1.3: tag ``final_C4G2_LAS_K1``, no options, no ③ record, none of
              ``V0_ABSENT_KEYS``; a problem = setting_defect); only without identity or
              completeness problems: the first alias against the stored V0 grid runs of the
              slot's cluster, layers, A/A pairs judged with the C-J (i) items (the candidate V0
              as the treatment, the condition V0 as the base; J11 scoped by the candidate's
              own setting V0 = "입력 없음", a record - control-expert NB-1 decision 1.4;
              ``aa_item_scope``, ``aa_j11_states``), and the ``ho_k_selection`` record
              (``status`` frozen / stop / not_judgeable).
``heldout``   Spec 7.3 (the stage 5 first aliases left out, then the second alias), 7.5,
              7.6 on the stage 8 VBN lines with the frozen
              ``ho_k_selection.json`` (sha256 given) and the census rows (their hashes):
              per-layer failures <= k (C-J (i) items), FAULT 0 and J-P3 on every line.
``cases``     P8-2: ``ed8_cases`` (E and F x VBN, LSN1 .. LSN4): identity, J-P3 judged rows
              10, no J-P3 breach, no ③ rev 7 condition breach.
``l1ref``     The four L1 reference runs (``L1_VBN0``, ``L1_VBN``, ``L1a_VBN0``,
              ``L1a_VBN``): the edition 7 ``l1ref`` reading with the edition 8 tags.
``aa-candidates``  Edition 9 design (not a judgement): per held-out slot the A/A candidate
              of ``--rule-set`` (its index in ``aa_order`` and whether a stage 5 batch ran it),
              so the slots whose candidate was never run can be listed for a run.

Edition 9 implementation (436.9 판 9, not sealed; ``ed9_design/control_d1_rule/report.md``,
``ed9_design/stats_aa_j7/report.md``, edition 8 closing judgement 4.1):

* Slot identity (closing 4.1, every place of its table): a G' slot and a held-out unit are
  ``rules.slot_id(source, slot)``; stage 5 and 8 assert one record per key-file line.
* ``--rule-set`` (``census``, ``stage5``, ``heldout``, ``aa-candidates``, and since T9''
  ``cases`` / ``l1ref``; :data:`RULE_SETS`; the gate ``t8`` of ``jp3_ed8_gate_judge.py`` too):
  ``cases --rule-set ed9`` reads the ``run_v5 ed9_cases`` lines (C9'' run commit, ``_CM`` tags,
  ``d1_settings``, the identity sidecar batch); ``l1ref --rule-set ed9`` the four L1 runs of
  ``R79_D1_BATCH=ed9_l1ref`` (the ``_CM`` tags, the r79 ``d1_settings`` record, each run's
  ``<stem>.d1_switch.json``, :func:`r79_batch_problems`) and every run's key set against its
  pinned key file (``--l1-keys-12b`` / ``--l1-keys-12a``, :func:`l1_key_check`: another count
  or key set is a ``setting_defect``, a key file not given is not judgeable).
  ``ed8`` = the T8'''' readings (default); ``ed8_j7a`` = ``ed8`` with the J7 closed list;
  ``ed9`` = the J7 closed list, the base-layer A/A pair (first candidate, no retry), the
  same-shape candidate order and C-m lines: the run commit C9'' (:data:`ED9_RUN_COMMIT`), the
  ``_CM`` V0 and treatment tags, the ``d1_settings`` record and the batch sidecar
  (:func:`batch_switch_problems`), the ``ed9_*`` stage 5 batches, and the census V0 base of
  ``run_v5 ed9_census_v0`` (``census --v0 <its output> --v0-step-done <.done>``; exactly the
  100 V0 jobs of ``run_v5`` ``main``, :func:`check_census_v0_rerun`). The rule document is a
  placeholder (:data:`ED9_SPEC_SHA256`): a reading whose spec sha is not 64 hex digits is a
  ``setting_defect`` unless ``--design-reading`` is given (:func:`spec_problem`; the pre-seal
  measurement, recorded as ``design_reading``). The J7 closed list
  (:data:`J7_CLOSED_LIST`) turns a J7 failure of a listed one-off warning into a record in
  every comparison that counts J7 (C-J (i), C-J (ii) L-a, C-S judged and record settings,
  the A/A pairs, G'), each with its ``j7_closed_list_flips`` record.
* Stage 5 record mode: ``aa_breakdown`` (x, n per layer and per source, phase, shape and item
  group, :data:`ITEM_GROUPS`) in every ``stage5`` report. A J4 failure is in ``fault`` when the
  candidate's final phase starts with ``fault`` (control ``control_r3_check/report.md`` 6: the
  candidate metric's ``final``; the producer sentence ``final <V0> -> <candidate>`` read after
  ``->`` without it).
* ``stage5 --same-shape-rows <jsonl> --same-shape-step-done <done>``: the ``run_v5``
  ``ed9_heldout_same_shape`` output (the first same-shape candidates no edition 8 batch ran),
  exactly that batch's jobs, which must be this tool's ``aa-candidates`` list; without it an
  ``ed9`` slot whose candidate was not run makes stage 5 not judgeable.

======  ==================  ====================================================================
exit    status              meaning
======  ==================  ====================================================================
0       ``pass``            no failure, no setting defect, no not-judgeable reason
                            (``frozen`` for ``stage5``)
1       ``failed``          a counted failure (the other reasons kept); ``stop`` for ``stage5``
2       ``setting_defect``  no failure; an identity defect, a pinned input or step record that
                            is not the sealed one, a layer input missing (6.3)
2       ``not_judgeable``   no failure, no defect; a missing line / pair / record key, 0 judged
                            rows or units, an existing ``--out``
3       ``error``           a tool error (every unexpected exception)
======  ==================  ====================================================================
Status order (spec 10): failed > setting_defect > not_judgeable > pass.

Usage (dynamics-dev ``python.exe -I -B``, the judge worktree root; ``--out`` outside the judge
worktree and every run step folder):
  python -I -B 04_scripts/04_hydraulic/coupled/jp3_ed8_judge.py census --keys
      <keys_seal_41e107e9/census_keys_ed8.json> --rows <census_a1/census.jsonl> --step-done
      <j9_runs/<C8>/census.done> --v0 <v5/main.jsonl> --grid-keys <confirm_b_grid192.json>
      --grid-root <main checkout> --selection-keys <selection_keys.json> --out <report.json>
  python -I -B ... stage5 --keys <heldout_g_ed8.json> --v0-rows <ho_v0_a1/ed8_heldout_v0.jsonl>
      [--v0-rows <aa2 jsonl> ...] --step-done <ho_v0.done> [--step-done ...] --grid-keys <..>
      --grid-root <..> --out <ho_k_selection.json>
  python -I -B ... heldout --keys <heldout_g_ed8.json> --rows <heldout_a1/heldout.jsonl>
      --step-done <heldout.done> --v0-rows <ed8_heldout_v0.jsonl> --v0-step-done <ho_v0.done>
      --selection <ho_k_selection.json> --selection-sha256 <sha> --census-rows <census.jsonl>
      --census-step-done <census.done> --out <report.json>
  python -I -B ... cases --rows <impl_cases_a1/ed8_cases.jsonl> --step-done <..> --out ..
  python -I -B ... l1ref --rows <L1_VBN0.json> ... --step-done <l1ref.done> --out ..
The stdout's last line is JSON with ``status`` and the report path (no judged values).
"""
from __future__ import annotations

import argparse
import contextlib
import json
import math
import re
import sys
import traceback
from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
for _path in (HERE, ROOT / "03_src"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import jp3_ed8_gate_judge as gate  # noqa: E402
import jp3_ed8_rules as rules  # noqa: E402

EXIT_OF_STATUS = {**gate.EXIT_OF_STATUS, "frozen": gate.EXIT_PASS, "stop": gate.EXIT_FAILED}
ED8_TAG = "final_C4G2_P3X_LAS_K1_LSB_ED8"
ED8_P3_OFF_TAG = "final_C4G2_LAS_K1_LSB_ED8"
"""Spec 3.6 / Y8-2: the ③-on judged tag and the ③-off tag (VBN0, VBKN0)."""
CJ_LABEL = {"VBN": "VB", **{f"LSN{n}": f"LS{n}" for n in "1234"}}
"""C-J: the 436.8 table labels of the edition 8 j9_main settings (VBN against V0, LSN
against VBN)."""
V0_LABEL = "V0"
TREATMENT_LABEL = "VB"
PINNED_SHA256 = {
    "census_keys": "278b332f694405d5f9be432467e294b64492d5ffd638a76986e819460c88c535",
    "heldout_keys": "a18b5818734f1b10840c903fb9e4b5c140f619705048344f9ea48d16d3142ee5",
    "v0": "9ad749907c34c9e9efb77579a8ab6e3b1f86cdc32d36162c0029005ca545b29e",
    "grid_keys": "4e80e69bd2233b994853ae3f60ed0749f2c39c7dbb6390bc012b016efa5cf85b",
    "selection_keys": "3f3753d92fa150ef83a8af38c7d490d2ba705efc08c513976b63b9b31af19e4a",
}
"""Spec 5.1 / 7.2 and the header table: the inputs only the judge reads (another sha256 is a
setting defect)."""
CASE_ROWS = 10
R15_ROW = "R15"
R15_WORSENING_ITEM = "J2"
BASE_FAIL_STATES = ("fail",)
"""Spec 6.1 "기준 통과" of a C-J / C-S / G' unit (an interpretation kept in one place): the V0
line of the unit has no own J-item failure of these states (``jp3_j9main_judge.
own_item_failures``; FLAG / record / undetermined do not fail the base). The R15 J2 failure of
V0 is the worsening rule's (reading (b)) and never fails the base."""
FAILING_KINDS = ("fail", "stop")


class NotJudgeable(gate.NotJudgeable):
    """An input defect (exit 2, ``not_judgeable``)."""


class SettingDefect(gate.SettingDefect):
    """An input or record that is not the sealed / recorded one (exit 2)."""


# ------------------------------------------------------------------------------ edition 7 reuse
V0_SETTING = "V0"
V0_CONTROLLER_TAG = "final_C4G2_LAS_K1"
"""Control-expert decision 2026-11-26 1.3 (audit B-3): a stage 5 V0 line is the v5 default
controller (spec 3.6 "기존 설정 그대로")."""
V0_ABSENT_KEYS = ("lsb_components", "lsb_settings", "lsb_record", "probe_d6_settings",
                  "probe_d6_record", "probe_stiffness_record", "ib_block_record", "ed8_settings",
                  "ed8_record", "lock_window_alignment")
"""Keys a V0 line has not (absent or None): an edition 6 / 7 / 8 controller or record switch
mixed in otherwise; ``lock_window_alignment`` (control-expert NB-1 decision N-A) is the
premise of the A/A J11 reading (:data:`AA_OWN_SETTING_ITEMS`)."""
AA_OWN_SETTING_ITEMS = {"J11": "V0"}
"""Control-expert NB-1 decision 2026-11-27 1.4: in the stage 5 A/A pairs J11 is scoped by the
line's own setting (V0, a record setting: no ``lock_window_alignment`` block = "입력 없음", a
record), the table label ``VB`` stays for J1 .. J10, SA-4 and R15."""
AA_ITEM_SCOPE = {"items": "C-J (i) J1..J11", "own_setting_items": dict(AA_OWN_SETTING_ITEMS),
                 "structural_no_input": ["J9", "J11"],
                 "basis": "control_nb1_decision.md 1.4"}

# ------------------------------------------------------------------------------ edition 9 rules
J7_CLOSED_LIST = ("WARN_D1_IMU_GYRO_MISSING", "WARN_D1_IMU_INPUT_MISSING")
"""J7 A (user decision 2026-11-28, decision_log 4 "436.9 판 9 설계 방향"): the closed list of
one-off D1'' input warnings (``two_pressure.py`` ``_event_once`` at most once per line, no
command or state depends on them). A J7 failure whose event name is listed is a record; a
warning outside the list still fails. Never widened after the seal (stats 1.2)."""


@dataclass(frozen=True)
class RuleSet:
    """One reading of the A/A pairs and of J7 (``--rule-set``).

    Attributes:
        name: The CLI name.
        pairing: ``rules.PAIRING_OWN_LAYER`` (edition 8 7.4) or ``rules.PAIRING_BASE_LAYER``.
        is_same_shape_order: The A/A candidate order keeps only the candidates of the
            condition's shape (stats 3.1; a no-op for ``a_phase`` and ``c_fs`` slots).
        is_j7_closed_list: :data:`J7_CLOSED_LIST` failures are records.
        is_d1_median: The lines ran with C-m on (``_CM`` tags and the ``d1_settings`` record;
            control ``control_cm_switch/report.md`` 1.5); a line of the other state is an
            identity defect.
        run_commit: The run commit every ``.done`` names.
        spec_sha256: The sealed rule document of the reading.
        stage5_batches: The ``run_v5`` batches of the three stage 5 outputs, in order.
        rule_document: The rule document the report ``rule`` strings name.
        judge_label: The judge commit label the report ``rule`` strings end with.
    """

    name: str
    pairing: str
    is_same_shape_order: bool
    is_j7_closed_list: bool
    is_d1_median: bool = False
    run_commit: str = gate.RUN_COMMIT
    spec_sha256: str = gate.SPEC_V8_SHA256
    stage5_batches: tuple[str, ...] = ("ed8_heldout_v0", "ed8_heldout_aa2", "ed8_heldout_aa3")
    rule_document: str = "jp3_remedy_spec_v8_rules.md"
    judge_label: str = "T8"

    def rule_text(self, sections: str) -> str:
        """A report ``rule`` string: ``<document> <sections>, <judge label>`` (the edition 8
        readings keep their T8'''' strings byte for byte)."""
        return f"{self.rule_document} {sections}, {self.judge_label}"

    @property
    def v0_tag(self) -> str:
        """The V0 controller tag of the reading (``final_C4G2_LAS_K1`` / ``..._CM``)."""
        return _cm_tag(V0_CONTROLLER_TAG) if self.is_d1_median else V0_CONTROLLER_TAG

    @property
    def treatment_tags(self) -> tuple[str, str]:
        """(③-on, ③-off) edition 8 treatment tags of the reading (spec v8 3.6; ``_CM``
        before ``_ED8`` with C-m)."""
        if not self.is_d1_median:
            return ED8_TAG, ED8_P3_OFF_TAG
        return _cm_tag(ED8_TAG), _cm_tag(ED8_P3_OFF_TAG)


def _cm_tag(tag: str) -> str:
    from outrigger_sim.hydraulics.v5_options import with_d1_median_tag

    return with_d1_median_tag(tag)


ED9_RUN_COMMIT = "a756d5cc0d3656bc3fde6eabe9a33903310dcecb"
"""Edition 9 run commit C9'' candidate (C9' 15d3a4a4 plus the C-m batch switch on the r79 path:
``ed9_12a`` / ``ed9_12b`` / ``ed9_l1ref``, Q9-1 (a), user decision 2026-11-28; C9' added the
treated-arm batches and the C-m-needs-soil gate to C9 86121e8f). Every ``.done`` of the ed9
reading names it. A new run commit needs a new judge commit (this constant)."""
ED9_CASES_BATCH = "ed9_cases"
ED9_T8_BATCH = "ed9_t8"
ED9_L1REF_BATCH = "ed9_l1ref"
"""The edition 9 batches of ``cases``, the gate ``t8`` and ``l1ref`` (``run_v5.D1_MEDIAN_BATCHES``,
``run_v5.ED9_R79_BATCHES``)."""
D1_SWITCH_SUFFIX = ".d1_switch.json"
"""``las_t3_dg3.D1_SWITCH_SUFFIX``: the batch sidecar of an r79 run (``<stem>.d1_switch.json``)."""
ED9_SPEC_SHA256 = "<ED9_SPEC_SHA256>"
"""The sealed edition 9 rule document: **a placeholder** (no edition 9 rule is sealed yet). A
reading whose spec is not 64 hex digits is a setting defect (audit M-7) unless the run asks
``--design-reading`` (the pre-seal measurement R4, recorded as ``design_reading: true``)."""
ED9_RULE_DOCUMENT = "jp3_remedy_spec_v9_rules.md"
"""The edition 9 rule document name of the ``rule`` strings (expected name; the sealed sha is
:data:`ED9_SPEC_SHA256`)."""
SEALED_SHA256_PATTERN = re.compile(r"[0-9a-f]{64}")
ED9_STAGE5_BATCHES = ("ed9_heldout_v0", "ed9_heldout_aa2", "ed9_heldout_aa3")
"""``run_v5.ED9_HELDOUT_V0_BATCH`` and ``ED9_HELDOUT_AA_BATCHES`` (the C-m batches)."""
RULE_SETS = {
    "ed8": RuleSet("ed8", rules.PAIRING_OWN_LAYER, False, False),
    "ed8_j7a": RuleSet("ed8_j7a", rules.PAIRING_OWN_LAYER, False, True),
    "ed9": RuleSet("ed9", rules.PAIRING_BASE_LAYER, True, True, is_d1_median=True,
                   run_commit=ED9_RUN_COMMIT, spec_sha256=ED9_SPEC_SHA256,
                   stage5_batches=ED9_STAGE5_BATCHES, rule_document=ED9_RULE_DOCUMENT,
                   judge_label="T9"),
}
"""``ed8``: T8'''' with the slot identity fixed (the default); ``ed8_j7a``: the edition 9 smoke
step "J7 A on the edition 8 pairs" (C8 lines); ``ed9``: the edition 9 design (not sealed; C9
lines with C-m on)."""
DEFAULT_RULE_SET = "ed8"
ITEM_GROUPS = {
    "fault": "J7 of a new FAULT_* event, or J4 with the candidate ending in a FAULT phase",
    "j7_unlisted_warning": "J7 of a WARN_* event outside J7_CLOSED_LIST",
    "end_state": "J4 otherwise (the candidate ends elsewhere than V0, no FAULT)",
    "continuous": "J2, J3, J5, J6, J10 and J8 (a count, marked continuous_count)",
    "closed_list_warning": "J7 of a J7_CLOSED_LIST warning (failure direction, failed or "
                           "recorded)",
    "other": "J1, J9, J11 and any other failed item"}
"""Stage 5 record mode item groups (stats ``stats_impl_check/report.md`` 2): a pair counts
once in each group its failed or recorded items fall in (overlapping), and once in the first
group of :data:`ITEM_GROUP_PRIORITY` it shows (exclusive)."""
ITEM_GROUP_PRIORITY = ("fault", "j7_unlisted_warning", "end_state", "continuous",
                       "closed_list_only", "other")
"""Stats 2: the exclusive attribution order; ``closed_list_only`` = a pair whose only group is
``closed_list_warning`` (it failed under the edition 8 reading)."""
CONTINUOUS_ITEMS = frozenset({"J2", "J3", "J5", "J6", "J10"})
COUNT_ITEMS = frozenset({"J8"})
"""J8 (sign changes) is a count; it is put in ``continuous`` (stats 2) and marked apart."""
ED8_SETTINGS_EXPECTED = {
    "probe_k1_scale_settings": {"scale_mid_min_piston_travel_m": 5e-05},
    "r8": {"stiffness_warning_range": [0.8, 3.6],
           "lifted_reapproach": {"short_run_s": 0.5, "short_run_exit_samples": 4}},
    "twist_completion_relax": {"locked_drift_waiver": True, "waiver_max_rise_N": 2500.0,
                               "waiver_margin_N": 500.0}}
"""Spec 3.3, 3.4, 3.7, 3.8 values of the top-level ``ed8_settings`` of a run_v5 edition 8 line
(``verdict_runs.ed8_settings_meta``; control-expert decision 4.2, audit R-2)."""
ED8_SETTINGS_REL_TOL = 1e-12


def _matches(found, expected) -> bool:
    """Exact match, floats within :data:`ED8_SETTINGS_REL_TOL` (bools and ints exact)."""
    if isinstance(expected, dict):
        return (isinstance(found, dict) and set(found) == set(expected)
                and all(_matches(found[key], value) for key, value in expected.items()))
    if isinstance(expected, list):
        return (isinstance(found, list) and len(found) == len(expected)
                and all(_matches(a, b) for a, b in zip(found, expected, strict=True)))
    if isinstance(expected, float) and not isinstance(found, bool):
        return (isinstance(found, int | float)
                and math.isclose(found, expected, rel_tol=ED8_SETTINGS_REL_TOL, abs_tol=0.0))
    return type(found) is type(expected) and found == expected


def ed8_settings_problems(row: Mapping, expected: Mapping, *, whole_options: bool) -> list[str]:
    """R-2 / A-4: a run_v5 edition 8 line (``whole_options``) carries the top-level
    ``ed8_settings`` of :data:`ED8_SETTINGS_EXPECTED`; an r79 line carries the setting's
    ``hydraulic_options.ed8_settings`` switches (line or T4h meta). Lines of a setting without
    edition 8 options are not checked here."""
    switches = (expected.get("hydraulic_options") or {}).get("ed8_settings")
    if not switches:
        return []
    if whole_options:
        found = row.get("ed8_settings")
        if found is None:
            return ["ed8_settings missing (spec 3.6)"]
        return [] if _matches(found, ED8_SETTINGS_EXPECTED) else [
            "ed8_settings differ from spec 3.3 / 3.4 / 3.7 / 3.8"]
    found = (row.get("hydraulic_options") or {}).get("ed8_settings")
    if found is None:
        return ["hydraulic_options.ed8_settings missing (line and T4h meta)"]
    return [] if _matches(found, switches) else ["hydraulic_options.ed8_settings differ"]


D1_SETTINGS_KEY = "d1_settings"
D1_SETTINGS_ON = {"imu_residual_median_check": True}
"""``verdict_runs.D1_SETTINGS_KEY`` and its only value (the line record of C-m on)."""


def d1_switch_problems(row: Mapping, rule_set: RuleSet) -> list[str]:
    """Edition 9 (control 1.5, stats 3 condition 4): the line's C-m record is the reading's
    (``d1_settings`` exactly on with C-m, absent without)."""
    found = row.get(D1_SETTINGS_KEY)
    if rule_set.is_d1_median:
        return [] if found == D1_SETTINGS_ON else [f"{D1_SETTINGS_KEY} {found!r} is not C-m on"]
    return [] if found is None else [f"{D1_SETTINGS_KEY} {found!r} on a line without C-m"]


def v0_identity_problems(row: Mapping, rule_set: RuleSet | None = None) -> list[str]:
    """Control-expert decision 1.3 on one stage 5 V0 line (the tag and the C-m record of
    ``rule_set``, the edition 8 reading by default)."""
    rule_set = rule_set or RULE_SETS[DEFAULT_RULE_SET]
    problems = []
    setting = (row.get("job") or {}).get("setting")
    if setting != V0_SETTING:
        problems.append(f"job.setting {setting!r} is not V0 (stage 5 runs V0 only)")
    if row.get("controller_tag") != rule_set.v0_tag:
        problems.append(f"controller_tag {row.get('controller_tag')!r} is not "
                        f"{rule_set.v0_tag}")
    problems += d1_switch_problems(row, rule_set)
    for name in ("hydraulic_options", "hydraulics_record"):
        if row.get(name) is not None:
            problems.append(f"{name} is not null (no ③ record, no v5 options on V0)")
    if row.get("head_only_declared") is True:
        problems.append("head_only_declared true")
    present = [name for name in V0_ABSENT_KEYS if row.get(name) is not None]
    if present:
        problems.append(f"keys of a later controller or record: {present}")
    return problems


@contextlib.contextmanager
def ed8_identity(rule_set: RuleSet | None = None) -> Iterator[None]:
    """The edition 7 identity reading with the edition 8 tags of ``rule_set`` (``_CM`` before
    ``_ED8`` with C-m; restored after; the ③ rev 7 record identity, ``rule_revision`` 7 and
    edition 10902ffd, is unchanged in edition 8), plus the ``ed8_settings`` checks of
    :func:`ed8_settings_problems`, the C-m record (:func:`d1_switch_problems`, run_v5 lines)
    and the r79 view that also takes ``hydraulic_options.ed8_settings`` from the T4h meta."""
    import jp3_ed7_judge as ed7

    rule_set = rule_set or RULE_SETS[DEFAULT_RULE_SET]
    saved = (ed7.ED7_TAG, ed7.ED7_P3_OFF_TAG, ed7.ed7_identity_problems,
             ed7.r79_identity_view)
    base_problems, base_view = ed7.ed7_identity_problems, ed7.r79_identity_view

    def problems(row, expected, *, whole_options=True):
        found = (base_problems(row, expected, whole_options=whole_options)
                 + ed8_settings_problems(row, expected, whole_options=whole_options))
        # a run_v5 line; an r79 view carries the line record only in a C-m reading (C9'')
        if whole_options or rule_set.is_d1_median:
            found += d1_switch_problems(row, rule_set)
        return found

    def view(row, meta):
        out = base_view(row, meta)
        options = dict(out.get("hydraulic_options") or {})
        meta_switches = ((meta or {}).get("hydraulic_options") or {}).get("ed8_settings")
        if options.get("ed8_settings") is None and meta_switches is not None:
            options["ed8_settings"] = meta_switches
            out["hydraulic_options"] = options
        if rule_set.is_d1_median:  # the r79 line record of C9'' (r79_sensor_screen)
            out[D1_SETTINGS_KEY] = row.get(D1_SETTINGS_KEY)
        return out

    ed7.ED7_TAG, ed7.ED7_P3_OFF_TAG = rule_set.treatment_tags
    ed7.ed7_identity_problems, ed7.r79_identity_view = problems, view
    try:
        yield
    finally:
        (ed7.ED7_TAG, ed7.ED7_P3_OFF_TAG, ed7.ed7_identity_problems,
         ed7.r79_identity_view) = saved


ED8_JP3_JUDGED_SETTINGS = ("VBN", "LSN1", "LSN2", "LSN3", "LSN4", "VBKN", "VBNslow", "VBNfast",
                           "VBNc005", "VBNc04")
"""Spec v8 3.6:154-157, 5.1, 5.2, 9:332 (``control_d1_settings.md`` 1): the ③-on settings J-P3
judges - VBN and LSN1 .. LSN4 (C-J (iii), P8-2), the four judged sensitivity settings (C-S; VBN
and VBNslow on the C-D lines), VBKN (12b judges its own J-P3; kept here like edition 6 VBKL and
edition 7 VBKM). The six record sensitivity settings (VBNb069 .. VBNd15) are ③ on but recorded
apart, never judged."""
ED8_P3_OFF_SETTINGS = ("VBN0", "VBKN0")
"""Spec v8 3.6:155, 157: VBN / VBKN with ③ off, never a J-P3 row (edition 6 VBL0 / VBKL0,
edition 7 VBM0 / VBKM0)."""


def _with_names(names: tuple[str, ...], added: tuple[str, ...]) -> tuple[str, ...]:
    """``names`` with the ``added`` names it lacks at the end (no name twice)."""
    return (*names, *(name for name in added if name not in names))


@contextlib.contextmanager
def ed8_jp3_settings() -> Iterator[None]:
    """``j_p3_inputs.REV5_JUDGED_SETTINGS`` and ``P3_OFF_SETTINGS`` with the edition 8 names
    for one J-P3 read; the original tuple objects are restored afterwards (also on an
    exception). ``j_p3_inputs.py`` itself stays the C8 bytes (P8-11)."""
    import j_p3_inputs

    saved = (j_p3_inputs.REV5_JUDGED_SETTINGS, j_p3_inputs.P3_OFF_SETTINGS)
    try:
        j_p3_inputs.REV5_JUDGED_SETTINGS = _with_names(saved[0], ED8_JP3_JUDGED_SETTINGS)
        j_p3_inputs.P3_OFF_SETTINGS = _with_names(saved[1], ED8_P3_OFF_SETTINGS)
        yield
    finally:
        j_p3_inputs.REV5_JUDGED_SETTINGS, j_p3_inputs.P3_OFF_SETTINGS = saved


IDENTITY_EXCEPTIONS = (KeyError, TypeError, ValueError)


def identity_defects(rows: Iterable[Mapping], rule_set: RuleSet | None = None) -> list[dict]:
    """Spec 9 / 10 identity of every line: a V0 line by :func:`v0_identity_problems`, any
    other against its ``run_v5`` setting (edition 8 tags and ``ed8_settings``), both with the
    tags and the C-m record of ``rule_set`` (edition 8 by default). An identity function that
    raises for one line makes that line's problem (control-expert A-5), never a tool error."""
    import jp3_ed7_judge as ed7

    rule_set = rule_set or RULE_SETS[DEFAULT_RULE_SET]
    out = []
    with ed8_identity(rule_set):
        for row in rows:
            setting = (row.get("job") or {}).get("setting")
            try:
                if setting == V0_SETTING:
                    problems = v0_identity_problems(row, rule_set)
                else:
                    problems = ed7.ed7_identity_problems(row, ed7.setting_identity(setting))
            except (ed7.SettingDefect, ed7.NotJudgeable, *IDENTITY_EXCEPTIONS) as exc:
                problems = [f"identity not computable: {exc}"]
            if problems:
                out.append({"job": row.get("job"), "problems": problems})
    return out


def jp3_of(rows: list[dict], folders: tuple[Path, ...]) -> dict:
    """J-P3 (path 1, line by line, never merged) and the ③ rev 7 condition of the lines with
    their basis lists (0 judged rows or no condition read: not judgeable). The J-P3 rows are
    read with the edition 8 setting names (:func:`ed8_jp3_settings`); ``J-P3_judged_settings``
    is a record of them (no status reads it)."""
    import jp3_ed7_judge as ed7

    with ed8_jp3_settings():
        jp3 = ed7.jp3_of_rows(rows, folders)
    condition = ed7.condition_judgement(rows, folders)
    failures, defects, unjudged = ed7.jp3_basis(jp3, None)
    cond_failures, cond_defects, cond_unjudged = ed7.condition_basis(condition)
    return {"J-P3": jp3, "J-P3_judged_rows": ed7.jp3_judged_rows(jp3),
            "J-P3_judged_settings": list(ED8_JP3_JUDGED_SETTINGS),
            "rev7_condition": condition,
            "basis": {"failures": failures + cond_failures,
                      "setting_defects": defects + cond_defects,
                      "not_judgeable": unjudged + cond_unjudged}}


# ------------------------------------------------------------------------------ base and items
def is_base_pass(v0_metric: Mapping) -> bool:
    """Spec 6.1 "기준 통과" (:data:`BASE_FAIL_STATES`)."""
    import jp3_j9main_judge as base

    for entry in base.own_item_failures(dict(v0_metric)):
        if v0_metric.get("row") == R15_ROW and entry["item"] == R15_WORSENING_ITEM:
            continue
        if entry["state"] in BASE_FAIL_STATES:
            return False
    return True


def _j7_event_of_text(text: str) -> str:
    """The event name of an ``ed7._item_text`` text of a J7 item (``"J7 fail: <detail>"``)."""
    import jp3_ed7_rules as rules7

    return rules7.j7_event_name(str(text).split(": ", 1)[-1])


def apply_j7_closed_list(table: dict) -> list[tuple[str, dict]]:
    """J7 A on a ``_full_items`` (or ``unit_table``) table, in place: a J7 failure whose event
    name is in :data:`J7_CLOSED_LIST` becomes a record (``j7_closed_list``). Returns the
    changed items with their setting."""
    import jp3_ed7_rules as rules7

    changed = []
    for setting, part in table.items():
        for item in part["items"]:
            if item["item"] != "J7" or item["kind"] != "fail":
                continue
            if rules7.j7_event_name(str(item["detail"])) not in J7_CLOSED_LIST:
                continue
            item["kind"] = "record"
            item["j7_closed_list"] = True
            changed.append((setting, item))
    return changed


FAULT_PHASE_PREFIX = "fault"
"""``C2Phase.FAULT`` / ``FAULT_REGROUND`` (``fault`` / ``fault_reground``) start with this."""
J4_TRANSITION_ARROW = "->"


def j4_candidate_phase(detail: str) -> str:
    """The candidate's final phase of a J4 detail: the producer sentence
    ``final <V0 phase> -> <candidate phase>`` (``judge_stage1_r5.J_fails``) after ``->``, else
    the word after ``final``."""
    text = str(detail).strip()
    if J4_TRANSITION_ARROW in text:
        return text.rsplit(J4_TRANSITION_ARROW, 1)[-1].strip()
    words = text.split()
    if len(words) >= 2 and words[0].lower() == "final":
        return words[1]
    return text


def _is_fault_phase(phase: object) -> bool:
    return str(phase).strip().lower().startswith(FAULT_PHASE_PREFIX)


def _group_of_item(text: str, candidate_final: object = None) -> set[str]:
    """The :data:`ITEM_GROUPS` of one failed item text (``ed7._item_text`` form); a J4 is
    ``fault`` when the candidate ends in a FAULT phase (``candidate_final``, the candidate
    metric's ``final``; without it the phase of :func:`j4_candidate_phase`)."""
    name = str(text).split(" ", 1)[0]
    detail = str(text).split(": ", 1)[-1]
    if name == "J7":
        event = _j7_event_of_text(text)
        if event in J7_CLOSED_LIST:
            return {"closed_list_warning"}
        if event.startswith("FAULT"):
            return {"fault"}
        if event.startswith("WARN"):
            return {"j7_unlisted_warning"}
        return {"other"}
    if name == "J4":
        phase = j4_candidate_phase(detail) if candidate_final is None else candidate_final
        return {"fault"} if _is_fault_phase(phase) else {"end_state"}
    if name in CONTINUOUS_ITEMS:
        return {"continuous"}
    if name in COUNT_ITEMS:
        return {"continuous", "continuous_count"}
    return {"other"}


def flip_record(changed_items: Iterable[tuple[str, Mapping]], is_applied: bool) -> dict:
    """Record of one comparison (user decision 2026-11-28 "비교마다 목록 경고 플립 기록 칸"):
    the J7 closed-list items made records (the warning is on the treatment side only) and the
    (setting, row, phase) units they fall in (:func:`apply_j7_closed_list` pairs)."""
    items = list(changed_items)
    units = {(setting, item.get("row"), str(item.get("phase"))) for setting, item in items}
    return {"applied": bool(is_applied), "items": len(items), "units": len(units)}


def flip_record_of_units(units: Mapping, is_applied: bool) -> dict:
    """:func:`flip_record` of the ``units`` of :func:`unit_item_verdicts`."""
    counts = [len(unit.get("closed_list_records") or []) for unit in units.values()]
    return {"applied": bool(is_applied), "items": sum(counts),
            "units": sum(count > 0 for count in counts)}


def item_groups(failed_items: Iterable[str], closed_list_records: Iterable[str],
                candidate_final: object = None) -> list[str]:
    """The overlapping :data:`ITEM_GROUPS` of one pair: its failed item texts and its J7
    closed-list records (a record is the failure direction: the warning is on the candidate
    only, ``j7_items_ed7``); ``candidate_final`` = the candidate metric's ``final`` (J4)."""
    groups = {"closed_list_warning"} if list(closed_list_records) else set()
    for text in failed_items:
        groups |= _group_of_item(text, candidate_final)
    return sorted(groups)


def exclusive_group(groups: Iterable[str]) -> str | None:
    """The first group of :data:`ITEM_GROUP_PRIORITY` a pair shows (None: no group)."""
    present = set(groups)
    if present == {"closed_list_warning"}:
        return "closed_list_only"
    for name in ITEM_GROUP_PRIORITY:
        if name in present:
            return name
    return None


def unit_item_verdicts(treatment: list[dict], references: list[dict], *,
                       own_setting_items: Mapping[str, str] | None = None,
                       j7_closed_list: bool = False) -> dict:
    """The C-J (i) items of every treatment metric (label :data:`TREATMENT_LABEL`) against the
    reference metric of the same (row, phase) (label :data:`V0_LABEL`): J1 .. J11 with the
    edition 7 J7 and reading (1), S8 SA-4 and the R15 worsening (both R15 phases).

    ``own_setting_items`` (item -> setting; only ``{"J11": ...}`` is read, the stage 5 A/A
    pairs, :data:`AA_OWN_SETTING_ITEMS`): the table's J11 items are dropped and J11 is made
    again per treatment metric with that setting (``judge_stage1_4368.j11_items``); a ``stop``
    fails, ``not_judgeable`` is not judgeable, a ``record`` goes to ``own_setting_records``.
    None: the census and G' reading, unchanged.

    ``j7_closed_list`` (J7 A, :func:`apply_j7_closed_list`): the listed J7 failures become
    records, kept per unit in ``closed_list_records``; False is the T8'''' reading.

    Returns:
        ``units``: ``(row, phase)`` -> ``failed_items`` / ``not_judgeable_items`` /
        ``own_setting_records`` / ``closed_list_records``; ``no_reference``: the (row, phase)
        without a reference; ``r15``: the worsening entry.
    """
    import jp3_ed6_judge as ed6
    import jp3_ed7_judge as ed7
    import jp3_j9main_judge as base
    import judge_stage1_4368 as path1

    own = dict(own_setting_items or {})
    unknown = sorted(set(own) - {"J11"})
    if unknown:
        raise ValueError(f"own_setting_items other than J11: {unknown}")
    rows_by = path1._by_setting(list(treatment) + list(references))
    table = base._full_items(rows_by, (TREATMENT_LABEL,), V0_LABEL)
    ed7.replace_j7(table, rows_by, V0_LABEL)
    ed6.apply_reading_1(table, rows_by, V0_LABEL)
    closed_list = apply_j7_closed_list(table) if j7_closed_list else []
    if own:
        table[TREATMENT_LABEL]["items"] = [item for item in table[TREATMENT_LABEL]["items"]
                                           if item["item"] not in own]
        for metric in treatment:
            table[TREATMENT_LABEL]["items"] += [
                {"row": metric["row"], "phase": metric["phase"], **item}
                for item in path1.j11_items({**metric, "setting": own["J11"]})]
    s8 = ed6.s8_items(rows_by, (TREATMENT_LABEL,))
    r15 = base.r15_worsening(rows_by)
    units: dict[tuple[str, str], dict] = {
        (m["row"], str(m["phase"])): {"failed_items": [], "not_judgeable_items": [],
                                      "own_setting_records": [], "closed_list_records": []}
        for m in treatment}
    for _, item in closed_list:
        unit = units.get((item["row"], str(item["phase"])))
        if unit is not None:
            unit["closed_list_records"].append(ed7._item_text(item))
    for item in table[TREATMENT_LABEL]["items"]:
        unit = units.get((item["row"], str(item["phase"])))
        if unit is not None and own and item["item"] in own and item["kind"] == "record":
            unit["own_setting_records"].append({"item": item["item"], "state": "record",
                                                "detail": item["detail"]})
    entries = list(table[TREATMENT_LABEL]["items"]) + s8["failures"] + s8["stops"]
    for item in entries:
        unit = units.get((item["row"], str(item["phase"])))
        if unit is not None and item["kind"] in FAILING_KINDS:
            unit["failed_items"].append(ed7._item_text(item))
    for item in list(table[TREATMENT_LABEL]["items"]) + s8["not_judgeable"]:
        unit = units.get((item["row"], str(item["phase"])))
        if unit is not None and item["kind"] == "not_judgeable":
            unit["not_judgeable_items"].append(ed7._item_text(item))
    for (row, _), unit in units.items():
        if row != R15_ROW:
            continue
        if r15["failures"]:
            unit["failed_items"].append("R15 worsening (J2, reading (b))")
        elif r15["state"] in base.R15_UNJUDGEABLE_STATES:
            unit["not_judgeable_items"].append(f"R15 worsening: {r15['state']}")
    return {"units": units, "no_reference": table[TREATMENT_LABEL]["no_reference"],
            "r15": r15}


# ------------------------------------------------------------------------------ inputs
def pinned(path: Path, name: str) -> dict:
    return gate.pinned_input(path, PINNED_SHA256[name], name)


def sealed_lines(path: Path, name: str) -> tuple[dict, dict]:
    """A sealed key file (pinned sha256, ``expected_lines`` lines) and its input record."""
    record = pinned(path, name)
    document = json.loads(Path(path).read_text(encoding="utf-8"))
    if len(document["lines"]) != document["expected_lines"]:
        raise SettingDefect(f"{Path(path).name}: {len(document['lines'])} lines, "
                            f"{document['expected_lines']} expected")
    return document, record


def match_rows(key_jobs: list[dict], rows: list[dict]) -> tuple[list, list[str]]:
    """One result line per key job (``run_v5.job_key``); an error line is kept (its unit has no
    hash, 6.2 (f)); a missing, repeated or extra line is a problem (not judgeable)."""
    import run_v5

    by_key: dict[str, list[dict]] = {}
    for row in rows:
        by_key.setdefault(run_v5.job_key(row.get("job") or {}), []).append(row)
    matched, problems, wanted = [], [], set()
    for job in key_jobs:
        key = run_v5.job_key(job)
        wanted.add(key)
        found = by_key.get(key) or []
        if len(found) != 1:
            problems.append(f"{key}: {len(found)} result lines")
            matched.append(None)
            continue
        matched.append(found[0])
    extra = sum(len(lines) for key, lines in by_key.items() if key not in wanted)
    if extra:
        problems.append(f"{extra} result lines without a key line")
    return matched, problems


def v0_rows_by_job(v0_path: Path) -> dict[str, dict]:
    """The stored V0 main lines by plain job key (setting, mask, ``t4h_dir`` left out)."""
    import ed8_key_lists as keys
    import jp3_j9main_judge as base

    rows = base.stored_v0_rows(v0_path, PINNED_SHA256["v0"])
    return {keys.plain_job_key(row["job"]): row for row in rows}


def rerun_v0_rows_by_job(v0_path: Path) -> dict[str, dict]:
    """Edition 9 (user decision 2026-11-28): the ``run_v5 ed9_census_v0`` lines (C-m on) by
    plain job key, in place of the stored main lines; an error line or a repeated job is a
    not-judgeable reason."""
    import ed8_key_lists as keys

    out: dict[str, dict] = {}
    for row in gate.read_rows(v0_path):
        if "error" in row:
            raise NotJudgeable(f"{Path(v0_path).name}: an error line")
        key = keys.plain_job_key(row["job"])
        if key in out:
            raise NotJudgeable(f"{Path(v0_path).name}: job {key} twice")
        out[key] = row
    return out


CENSUS_V0_RERUN_LINES = 100
"""``run_v5 ed9_census_v0``: the V0 jobs of the ``main`` batch (the stored ``v5/main.jsonl``
V0 100 lines)."""


def check_census_v0_rerun(v0_by_job: Mapping[str, Mapping]) -> dict:
    """Control ``control_r3_check/report.md`` 7 condition 2: the rerun census V0 base holds
    exactly the :data:`CENSUS_V0_RERUN_LINES` V0 jobs of ``run_v5`` ``main``, setting V0 only
    (a missing job would otherwise show only as "no base" in C-J / C-S).

    Raises:
        SettingDefect: Another count, a job outside the ``main`` V0 jobs, a missing one or a
            line of another setting.
    """
    import ed8_key_lists as keys
    import run_v5

    expected = {keys.plain_job_key(job) for job in run_v5.batch_jobs("main")
                if job["setting"] == V0_SETTING}
    found = set(v0_by_job)
    settings = sorted({str((row.get("job") or {}).get("setting")) for row in v0_by_job.values()})
    problems = []
    if len(expected) != CENSUS_V0_RERUN_LINES:
        problems.append(f"run_v5 main has {len(expected)} V0 jobs, "
                        f"{CENSUS_V0_RERUN_LINES} expected")
    if len(found) != CENSUS_V0_RERUN_LINES:
        problems.append(f"{len(found)} census V0 lines, {CENSUS_V0_RERUN_LINES} expected")
    if found != expected:
        problems.append(f"census V0 job set: {len(expected - found)} missing, "
                        f"{len(found - expected)} outside the main V0 jobs")
    if settings != [V0_SETTING]:
        problems.append(f"census V0 line settings {settings}")
    if problems:
        raise SettingDefect("; ".join(problems))
    return {"lines": len(found), "job_set": "run_v5 main V0", "setting": V0_SETTING}


class GridStore:
    """The stored V0 grid files of the key pairs (read once each, under ``--grid-root``)."""

    def __init__(self, root: Path) -> None:
        self.root = Path(root)
        self._documents: dict[str, dict] = {}

    def document(self, name: str) -> dict:
        if name not in self._documents:
            path = self.root / name
            if not path.is_file():
                raise NotJudgeable(f"stored grid file missing: {name}")
            self._documents[name] = json.loads(path.read_text(encoding="utf-8"))
        return self._documents[name]

    def starts(self, pair: Mapping) -> list | None:
        import ed8_key_lists as keys

        try:
            return keys.grid_run_starts(self.document(pair["file"]), dict(pair))
        except keys.LayerInputError as exc:
            raise SettingDefect(f"layer input: {exc}") from exc


def layer_of(job: Mapping, starts: list | None) -> str:
    """Spec 6.3 layer (``ed8_key_lists.stratum_of``); an unreadable input is a setting
    defect."""
    import ed8_key_lists as keys

    try:
        return keys.stratum_of(dict(job), starts)
    except keys.LayerInputError as exc:
        raise SettingDefect(f"layer input: {exc}") from exc


# ------------------------------------------------------------------------------ census stages
def _unit(stage: str, setting: str, job: Mapping, row: Mapping | None, *, base_pass: bool,
          treatment_fail: bool, layer: str, metric_row: str) -> dict:
    import jp3_ed7_judge as ed7

    phase = ed7.phase_of(job)
    commands = None if row is None or "error" in row else row.get("commands_sha256")
    return {"id": f"{stage} {setting} {metric_row} {phase}", "stage": stage, "setting": setting,
            "row": metric_row, "phase": phase, "commands_sha256": commands,
            "base_pass": base_pass, "treatment_fail": treatment_fail, "layer": layer,
            "job": dict(job), "line": None if commands is None else row}


def _basis() -> dict:
    return {"failures": [], "setting_defects": [], "not_judgeable": []}


def _extend(basis: dict, other: Mapping, prefix: str) -> None:
    for name in ("failures", "setting_defects", "not_judgeable"):
        basis[name] += [f"{prefix}: {text}" for text in other[name]]


def cj_stage(pairs: list[tuple[dict, dict | None]], v0_by_job: Mapping[str, dict],
             folders: tuple[Path, ...], *, j7_closed_list: bool = False) -> dict:
    """C-J (5.2): the VBN units (i), the LSN line counts (ii) and J-P3 (iii); J7 A on (i)
    and on the J7 of (ii) L-a with ``j7_closed_list`` (user decision 2026-11-28: every
    comparison that counts J7), with the record ``j7_closed_list_flips`` per comparison."""
    import ed8_key_lists as keys
    import jp3_ed6_judge as ed6
    import jp3_ed7_judge as ed7
    import jp3_j9main_judge as base
    import judge_stage1_4368 as path1

    basis = _basis()
    rows = [row for _, row in pairs if row is not None and "error" not in row]
    metrics = [ed7.metric_of(row, folders, CJ_LABEL[row["job"]["setting"]]) for row in rows]
    v0_rows = [v0_by_job.get(keys.plain_job_key(line["job"])) for line, _ in pairs]
    if any(row is None for row in v0_rows):
        basis["not_judgeable"].append(f"C-J: {v0_rows.count(None)} lines without a V0 line")
    v0_unique = {keys.plain_job_key(row["job"]): row for row in v0_rows if row is not None}
    v0_metrics = [ed7.metric_of(row, folders, V0_LABEL) for row in v0_unique.values()]
    rows_by = path1._by_setting(metrics + v0_metrics)
    j_vs_v0 = base._full_items(rows_by, (TREATMENT_LABEL,), V0_LABEL)
    ls_vs_vb = base._full_items(rows_by, path1.LS_SETTINGS, TREATMENT_LABEL)
    ed7.replace_j7(ls_vs_vb, rows_by, TREATMENT_LABEL)
    ed6.apply_reading_1(ls_vs_vb, rows_by, TREATMENT_LABEL)
    ed7.replace_j7(j_vs_v0, rows_by, V0_LABEL)
    ed6.apply_reading_1(j_vs_v0, rows_by, V0_LABEL)
    ls_changed = apply_j7_closed_list(ls_vs_vb) if j7_closed_list else []
    flips = {"ii_LSN_vs_VBN": flip_record(ls_changed, j7_closed_list)}
    groups = ed7._j9main_items(j_vs_v0, ls_vs_vb, rows_by)
    l_counts = {"L-a": len(groups["L-a"]), "L-b": len(groups["L-b"]),
                "L-c": len(groups["L-c"]), "L-e": len(groups["L-e"])}
    basis["failures"] += [f"C-J (ii) {name}: {count}" for name, count in l_counts.items()
                          if count]
    ls_unjudged = [item for item in groups["not_judgeable_items"]
                   if item.get("setting") in path1.LS_SETTINGS]
    if ls_unjudged:
        basis["not_judgeable"].append(f"C-J (ii) not-judgeable items: {len(ls_unjudged)}")
    vb = [m for m in metrics if m["setting"] == TREATMENT_LABEL]
    verdicts = unit_item_verdicts(vb, v0_metrics, j7_closed_list=j7_closed_list)
    flips["i_VBN_vs_V0"] = flip_record_of_units(verdicts["units"], j7_closed_list)
    units = []
    v0_metric_of = {(m["row"], str(m["phase"])): m for m in v0_metrics}
    for (line, row), v0_row in zip(pairs, v0_rows, strict=True):
        if line["job"]["setting"] != "VBN":
            continue
        units.append(_cj_unit(line, row, v0_row, folders, verdicts, v0_metric_of, basis))
    jp3 = jp3_of(rows, folders)
    _extend(basis, jp3["basis"], "C-J (iii)")
    return {"units": units, "L": groups, "L_counts": l_counts, "J-P3": jp3, "basis": basis,
            "rows": rows, "j7_closed_list_flips": flips}


def _cj_unit(line, row, v0_row, folders, verdicts, v0_metric_of, basis) -> dict:
    import ed8_key_lists as keys
    import jp3_ed7_judge as ed7

    layer = layer_of(line["job"], None if v0_row is None else keys.main_line_starts(v0_row))
    if row is None or "error" in row:
        return _unit("C-J", "VBN", line["job"], row, base_pass=False, treatment_fail=False,
                     layer=layer, metric_row=str(line["job"].get("case")))
    metric = ed7.metric_of(row, folders, TREATMENT_LABEL)
    key = (metric["row"], str(metric["phase"]))
    unit = verdicts["units"].get(key) or {"failed_items": [],
                                          "not_judgeable_items": ["no unit verdict"]}
    no_reference = {(str(row_name), str(phase)) for row_name, phase in verdicts["no_reference"]}
    if unit["not_judgeable_items"] or key in no_reference:
        basis["not_judgeable"].append(f"C-J (i) {key}: not judgeable")
    v0_metric = v0_metric_of.get(key)
    base_pass = v0_metric is not None and is_base_pass(v0_metric)
    return {**_unit("C-J", "VBN", line["job"], row, base_pass=base_pass,
                    treatment_fail=bool(unit["failed_items"]), layer=layer,
                    metric_row=metric["row"]), "failed_items": unit["failed_items"]}


def cs_stage(pairs: list[tuple[dict, dict | None]], v0_by_job: Mapping[str, dict],
             folders: tuple[Path, ...], *, j7_closed_list: bool = False) -> dict:
    """C-S (5.2): the 184 judged units against V0 (the edition 7 sensitivity readings: J7
    stiffness exception on the ten settings, R15 reading (b)); the record settings
    reported. J-P3 of the judged lines. ``j7_closed_list``: J7 A on the judged and the record
    settings (after the stiffness exception), recorded in ``j7_closed_list_flips``."""
    import ed8_key_lists as keys
    import jp3_ed7_judge as ed7
    import run_v5

    basis = _basis()
    rows = [row for _, row in pairs if row is not None and "error" not in row]
    own = [ed7.metric_of(row, folders, row["job"]["setting"]) for row in rows]
    v0_rows = {}
    for line, _ in pairs:
        found = v0_by_job.get(keys.plain_job_key(line["v0_pair"]["job"]))
        if found is None:
            basis["not_judgeable"].append(f"C-S: no V0 line for {line['job']}")
            continue
        v0_rows[keys.plain_job_key(found["job"])] = found
    v0_metrics = [ed7.metric_of(row, folders, V0_LABEL) for row in v0_rows.values()]
    settings = (*run_v5.ED8_SENSITIVITY_SETTINGS, *run_v5.ED8_SENSITIVITY_RECORD_SETTINGS)
    judged = ed7.unit_table(own, v0_metrics, settings)
    if any(part["no_reference"] for part in judged["table"].values()):
        basis["not_judgeable"].append("C-S: a line without its V0 pair")
    changed = apply_j7_closed_list(judged["table"]) if j7_closed_list else []
    judged_settings = set(run_v5.ED8_SENSITIVITY_SETTINGS)
    judged_changed = [pair for pair in changed if pair[0] in judged_settings]
    record_changed = [pair for pair in changed if pair[0] not in judged_settings]
    flips = {"judged_vs_V0": flip_record(judged_changed, j7_closed_list),
             "record_vs_V0": flip_record(record_changed, j7_closed_list)}
    verdicts = ed7.unit_verdicts(own, judged)
    v0_metric_of = {(m["row"], str(m["phase"])): m for m in v0_metrics}
    units, records = [], []
    for line, row in pairs:
        setting = line["job"]["setting"]
        v0_row = v0_by_job.get(keys.plain_job_key(line["v0_pair"]["job"]))
        layer = layer_of(line["job"],
                         None if v0_row is None else keys.main_line_starts(v0_row))
        if row is None or "error" in row:
            if line["role"] == "judged_vs_V0":
                units.append(_unit("C-S", setting, line["job"], row, base_pass=False,
                                   treatment_fail=False, layer=layer,
                                   metric_row=str(line["job"].get("case"))))
            continue
        metric = ed7.metric_of(row, folders, setting)
        key = (metric["row"], str(metric["phase"]))
        verdict = verdicts[(setting, *key)]
        if line["role"] != "judged_vs_V0":
            records.append({"setting": setting, "row": key[0], "phase": key[1],
                            "verdict": verdict["verdict"]})
            continue
        if verdict["verdict"] == ed7.VERDICT_MISSING:
            basis["not_judgeable"].append(f"C-S {setting} {key}: not judgeable")
        v0_metric = v0_metric_of.get(key)
        units.append({**_unit("C-S", setting, line["job"], row,
                              base_pass=v0_metric is not None and is_base_pass(v0_metric),
                              treatment_fail=verdict["verdict"] == ed7.VERDICT_FAIL,
                              layer=layer, metric_row=metric["row"]),
                      "failed_items": verdict["failed_items"]})
    judged_rows = [row for line, row in pairs
                   if line["role"] == "judged_vs_V0" and row is not None and "error" not in row]
    jp3 = jp3_of(judged_rows, folders)
    _extend(basis, jp3["basis"], "C-S")
    return {"units": units, "record_settings": records, "J-P3": jp3, "basis": basis,
            "j7_stiffness_exempt": judged["j7_exempt"], "rows": rows,
            "j7_closed_list_flips": flips}


def grid_line_values(line: Mapping, row: Mapping | None, root: Path) -> dict:
    """The V0 grid comparison (edition 7 6.3) and FAULT of one C-D / C-G line."""
    import jp3_ed6_judge as ed6
    import jp3_ed7_judge as ed7

    if row is None or "error" in row:
        return {"v0_verdict": ed7.VERDICT_MISSING, "fault_reasons": None}
    values = ed7.v0_grid_comparison(row, line["v0_pair"], root)
    missing = ed6.missing_keys(dict(row), ed6.GRID_REQUIRED_KEYS)
    values["fault_reasons"] = None if missing else ed6.fault_reasons(dict(row))
    values["fault_missing_keys"] = missing
    return values


def grid_unit(stage: str, line: Mapping, row: Mapping | None, values: Mapping,
              grid: GridStore, basis: dict) -> dict:
    import jp3_ed7_judge as ed7

    layer = layer_of(line["job"], grid.starts(line["v0_pair"]))
    if values["v0_verdict"] == ed7.VERDICT_MISSING and row is not None and "error" not in row:
        basis["not_judgeable"].append(f"{stage} V0 comparison not made: "
                                      f"{values.get('v0_reason')}")
    return _unit(stage, line["job"]["setting"], line["job"], row,
                 base_pass=bool(values.get("v0_opportunity")),
                 treatment_fail=values["v0_verdict"] == ed7.VERDICT_FAIL, layer=layer,
                 metric_row=line["job"].get("case", "?"))


def fault_basis(stage: str, values: Iterable[Mapping], basis: dict) -> list[dict]:
    """FAULT 0 (spec 5.2): a line with FAULT reasons fails, a line without the keys is not
    judgeable (never "no FAULT")."""
    faults = []
    for value in values:
        if value["fault_reasons"] is None:
            basis["not_judgeable"].append(f"{stage}: a line without the FAULT keys")
        elif value["fault_reasons"]:
            faults.append(dict(value))
    if faults:
        basis["failures"].append(f"{stage} FAULT lines: {len(faults)}")
    return faults


def cd_stage(pairs: list[tuple[dict, dict | None]], folders: tuple[Path, ...],
             grid_keys: Mapping, grid: GridStore) -> dict:
    """C-D (5.2): 24 lines J-P3a (line and condition reads) and FAULT; the VBN lines against
    V0 become units (counted in the C-G cell); VBNslow lines are records."""
    import jp3_ed7_judge as ed7

    basis = _basis()
    rows = [row for _, row in pairs if row is not None and "error" not in row]
    if len(rows) != len(pairs):
        basis["not_judgeable"].append(f"C-D: {len(pairs) - len(rows)} lines missing or error")
    d_values = ed7.d_lines_of(rows, folders, dict(grid_keys), grid.root)
    for value in d_values.values():
        reads = [value.get("condition_breach_reads"), value.get("line_jp3a_breach_reads")]
        if any(read is None for read in reads):
            basis["not_judgeable"].append("C-D: a line without J-P3a reads")
        elif any(reads):
            basis["failures"].append("C-D J-P3a breach")
    fault_basis("C-D", d_values.values(), basis)
    units = []
    for line, row in pairs:
        if line["job"]["setting"] != "VBN":
            continue
        values = d_values.get(str((row or {}).get("t4h_file"))) or {
            "v0_verdict": ed7.VERDICT_MISSING}
        units.append(grid_unit("C-D", line, row, values, grid, basis))
    jp3 = jp3_of(rows, folders)
    _extend(basis, jp3["basis"], "C-D")
    return {"units": units, "lines": d_values, "J-P3": jp3, "basis": basis, "rows": rows}


def cg_stage(pairs: list[tuple[dict, dict | None]], folders: tuple[Path, ...],
             grid: GridStore) -> dict:
    """C-G (5.2): the V0 opportunity lines against V0 (U832 counted), FAULT 0 on all, J-P3."""
    basis = _basis()
    values = [grid_line_values(line, row, grid.root) for line, row in pairs]
    fault_basis("C-G", values, basis)
    units = [grid_unit("C-G", line, row, value, grid, basis)
             for (line, row), value in zip(pairs, values, strict=True)]
    rows = [row for _, row in pairs if row is not None and "error" not in row]
    jp3 = jp3_of(rows, folders)
    _extend(basis, jp3["basis"], "C-G")
    return {"units": units, "J-P3": jp3, "basis": basis, "rows": rows}


# ------------------------------------------------------------------------------ records (stats)
JX_ITEMS = frozenset({"J9", "J11"})
"""Stats NB-1 Q-2 (user decision 2026-11-27, a record only): the treatment-arm absolute items
the stage 5 A/A floor cannot have (control-expert NB-1 decision 2.1, follow-up 1)."""
JX_RULE = ("stats_nb1.md Q-2 (record, never a judgement; the status and k never change by "
           "it): merged units after the second alias, per layer")
FALLBACK_REASON_EVENT = "INFO_ROD_PRESSURE_FAULT_REASON"
FALLBACK_REASONS = ("D1", "D1_stuck", "D2", "D3", "D4", "D6")
"""Control-expert NB-1 follow-up 2.3: the reason tokens of a rod sensor fallback."""
LEG_NAMES = ("FL", "FR", "RL", "RR")


def _item_names(texts: Iterable[str]) -> set[str]:
    """The item names of ``ed7._item_text`` texts (``"J9 fail: ..."`` -> ``J9``)."""
    return {str(text).split(" ", 1)[0] for text in texts}


def fallback_reasons(line: Mapping, legs: Iterable[str]) -> set[str]:
    """The reason tokens of the fallback legs of one line (``INFO_ROD_PRESSURE_FAULT_REASON:
    <leg>:<reason>`` events; a token outside :data:`FALLBACK_REASONS` or a leg without the
    event is ``unknown``)."""
    by_leg: dict[str, str] = {}
    for event in line.get("events") or []:
        parts = str(event[1] if len(event) > 1 else "").split(":")
        if parts[0] == FALLBACK_REASON_EVENT and len(parts) >= 3:
            token = parts[2].strip().split(" ", 1)[0]
            by_leg.setdefault(parts[1], token if token in FALLBACK_REASONS else "unknown")
    return {by_leg.get(leg, "unknown") for leg in legs}


def witness_sums(lines: Iterable[Mapping]) -> dict:
    """R2 witness record (follow-up 2.3): per leg the sums of ``probe_d6_record``
    ``not_opened_rounds`` and ``would_warn`` over the lines, and the lines without a record
    or with another form (counted apart, never as 0)."""
    out = {"not_opened_rounds": dict.fromkeys(LEG_NAMES, 0),
           "would_warn": dict.fromkeys(LEG_NAMES, 0), "lines_with_record": 0,
           "lines_without_record": 0, "lines_other_form": 0}
    for line in lines:
        record = line.get("probe_d6_record")
        if record is None:
            out["lines_without_record"] += 1
            continue
        rounds = record.get("not_opened_rounds") if isinstance(record, Mapping) else None
        warns = record.get("would_warn") if isinstance(record, Mapping) else None
        if not (isinstance(rounds, list) and isinstance(warns, list)
                and len(rounds) == len(warns) == len(LEG_NAMES)):
            out["lines_other_form"] += 1
            continue
        out["lines_with_record"] += 1
        for leg, opened, warned in zip(LEG_NAMES, rounds, warns, strict=True):
            out["not_opened_rounds"][leg] += int(opened)
            out["would_warn"][leg] += bool(warned)
    return out


def jx_line_counts(lines: Iterable[Mapping]) -> dict:
    """``j9_judged_lines`` (a J9 input: ``m2_clipped_steps_post_lift`` present),
    ``j11_opportunity_lines`` (fallback legs in ``lock_window_alignment``) with their reason
    tokens (``j11_opportunity_by_reason``: a line counts once per reason of its fallback
    legs), ``j11_not_judgeable_lines`` (J11 of a stop setting not judgeable) and the R2
    witness sums (:func:`witness_sums`) of treatment lines."""
    import judge4368_common as common

    lines = list(lines)
    counts = {"j9_judged_lines": 0, "j11_opportunity_lines": 0, "j11_not_judgeable_lines": 0,
              "j11_opportunity_by_reason": dict.fromkeys((*FALLBACK_REASONS, "unknown"), 0)}
    for line in lines:
        hydraulics = line.get("hydraulics_record") or {}
        counts["j9_judged_lines"] += hydraulics.get("m2_clipped_steps_post_lift") is not None
        block = line.get("lock_window_alignment")
        legs = common.fallback_legs_of(block) if isinstance(block, dict) else []
        if legs:
            counts["j11_opportunity_lines"] += 1
            for reason in fallback_reasons(line, legs):
                counts["j11_opportunity_by_reason"][reason] += 1
        state = common.assess_j11(block, TREATMENT_LABEL)["state"]
        counts["j11_not_judgeable_lines"] += state == common.NOT_JUDGEABLE
    counts["probe_d6_witness"] = witness_sums(lines)
    return counts


def jx_record(merged: Iterable[Mapping], unit_info: Mapping[str, Mapping], cell_of) -> dict:
    """Stats Q-2 cells: per ``cell_of(merged unit)`` the merged units whose failing members'
    failed items are a non-empty subset of {J9, J11} (``jx_only_units``) or hold J9 / J11
    (``jx_any_units``), and :func:`jx_line_counts` over the members' lines.

    ``unit_info``: unit id -> ``failed_items``, ``base_pass``, ``treatment_fail``, ``line``.
    """
    cells: dict[str, dict] = {}
    for unit in merged:
        cell = cells.setdefault(cell_of(unit), {"jx_only_units": 0, "jx_any_units": 0,
                                                "_lines": []})
        members = [unit_info[uid] for uid in unit["members"] if uid in unit_info]
        cell["_lines"] += [member["line"] for member in members if member.get("line")]
        if not unit["failure"]:
            continue
        names = set().union(*(_item_names(member["failed_items"]) for member in members
                              if member["base_pass"] and member["treatment_fail"]))
        cell["jx_only_units"] += bool(names) and names <= JX_ITEMS
        cell["jx_any_units"] += bool(names & JX_ITEMS)
    return {key: {"jx_only_units": cell["jx_only_units"], "jx_any_units": cell["jx_any_units"],
                  **jx_line_counts(cell["_lines"])}
            for key, cell in sorted(cells.items())}


def jx_statement(failures: int, jx_only: int, k: int) -> dict:
    """The record sentence "F - jx_only_units <= k 여부" (판정 아님)."""
    return {"F": failures, "jx_only_units": jx_only, "k": k,
            "F_minus_jx_only_within_k": failures - jx_only <= k,
            "note": "record only (판정 아님): the judgement and k are unchanged"}


SHAPE_FIELDS = ("depth_m", "ramp_s")
DEFAULT_RE1BF_SHAPE = (0.030, 0.05)
"""``r67.EVENTS["RE1bF"]`` (depth, ramp): the effective shape of a twin without one."""
SHAPE_SEVERITY = {"harsher": "depth_c >= depth_o and ramp_c <= ramp_o, one of them strict",
                  "milder": "depth_c <= depth_o and ramp_c >= ramp_o, one of them strict",
                  "same": "equal shapes", "not_comparable": "any other pair"}
"""Control-expert NB-1 follow-up 3.3 (a record, never a judgement): the dominance order of the
candidate shape (c) against the condition shape (o)."""


def shape_severity(candidate: tuple[float, float], condition: tuple[float, float]) -> str:
    """:data:`SHAPE_SEVERITY` of one A/A pair."""
    depth_c, ramp_c = candidate
    depth_o, ramp_o = condition
    if candidate == condition:
        return "same"
    if depth_c >= depth_o and ramp_c <= ramp_o:
        return "harsher"
    if depth_c <= depth_o and ramp_c >= ramp_o:
        return "milder"
    return "not_comparable"


def effective_shape(job: Mapping) -> tuple[float, float]:
    """The twin's (``depth_m``, ``ramp_s``), else the RE1bF default
    (:data:`DEFAULT_RE1BF_SHAPE`)."""
    twin = job.get("twin") or {}
    if any(twin.get(name) is None for name in SHAPE_FIELDS):
        return DEFAULT_RE1BF_SHAPE
    return float(twin["depth_m"]), float(twin["ramp_s"])


def aa_shape_record(lines: Iterable[Mapping], slots: Iterable[Mapping],
                    selection: Mapping) -> dict:
    """Stats Q-3 record (user decision 2026-11-27): the decided A/A pairs (state ``pair`` of
    a slot whose condition passes) whose candidate's event shape differs from the
    condition's, by :func:`shape_severity`, with their A/A failures. Slots are matched by
    :func:`line_slot_id` (closing 4.1) and the candidate is read from the slot's own order
    (``aa_jobs``, the same-shape order under ``ed9``)."""
    slot_of = {slot["slot"]: slot for slot in slots}
    out = {name: {"pairs": 0, "failures": 0}
           for name in ("harsher", "milder", "not_comparable")}
    for line in lines:
        identity = line_slot_id(line)
        slot = slot_of.get(identity)
        pair = (selection.get("aa_pairs") or {}).get(identity)
        if not pair or pair["state"] != "pair" or slot is None or not slot["base_pass"]:
            continue
        jobs = slot.get("aa_jobs") or line["aa_order"]
        severity = shape_severity(effective_shape(jobs[pair["tries"] - 1]),
                                  effective_shape(line["v0_pair"]["job"]))
        if severity == "same":
            continue
        out[severity]["pairs"] += 1
        out[severity]["failures"] += bool(pair["aa_fail"])
    return {"rule": "stats_nb1.md Q-3, control_nb1_followup.md 3.3 (record)",
            "severity": dict(SHAPE_SEVERITY), **out}


# ------------------------------------------------------------------------------ census
def waiver_lines(rows: Iterable[Mapping]) -> list[dict]:
    """Record: the lines whose L-2 waiver passed a completion test (``ed8_record``)."""
    out = []
    for row in rows:
        waiver = ((row.get(gate.ED8_RECORD_KEY) or {}).get("twist_waiver") or {})
        if waiver.get("n_waiver_done") or waiver.get("n_waiver_periods"):
            out.append({"job": row.get("job"), "n_waiver_done": waiver.get("n_waiver_done"),
                        "n_waiver_periods": waiver.get("n_waiver_periods")})
    return out


def selection_unit_ids(units: Iterable[Mapping], selection_jobs: Iterable[Mapping]) -> list[str]:
    """The census units that are selection-used keys (5.2, 13 13): the same setting and the
    same plain job (control-expert decision 3.3 5; a unit of another setting of the same job
    is not a selection-used unit)."""
    import ed8_key_lists as keys

    wanted = {(job.get("setting"), keys.plain_job_key(job)) for job in selection_jobs}
    return [unit["id"] for unit in units
            if (unit["setting"], keys.plain_job_key(unit["job"])) in wanted]


def selection_units_checked(units: list[Mapping], document: Mapping) -> list[str]:
    """:func:`selection_unit_ids` against the file's ``expected`` counts.

    Raises:
        SettingDefect: No selection-used unit, or another total or stage count than the
            file's ``expected`` (spec 10: an input defect outside the record-failure list).
    """
    found = selection_unit_ids(units, document["jobs"])
    by_unit = {unit["id"]: unit["stage"] for unit in units}
    by_stage = {stage: sum(by_unit[uid] == stage for uid in found) for stage in rules.STAGES}
    expected = document.get("expected") or {}
    if not found:
        raise SettingDefect("selection keys: 0 census units matched")
    if (len(found) != expected.get("unit_matches")
            or by_stage != expected.get("by_stage")):
        raise SettingDefect(f"selection keys: {len(found)} units {by_stage}, expected "
                            f"{expected.get('unit_matches')} {expected.get('by_stage')}")
    return found


def census_selection(units: list[Mapping], document: Mapping) -> tuple[list[str], str | None]:
    """The selection-used units and, when :func:`selection_units_checked` refuses them, the
    defect text (audit M'-1: the defect joins the census basis beside the computed counts, so
    a counted failure still makes the census ``failed``)."""
    try:
        return selection_units_checked(units, document), None
    except SettingDefect as exc:
        return selection_unit_ids(units, document["jobs"]), str(exc)


def census_outcome(stages: Mapping[str, dict], selection_ids: Iterable[str]) -> dict:
    """Merging (6.2), the count cells (5.2) and the status basis of the census."""
    units = [unit for stage in rules.STAGES for unit in stages[stage]["units"]]
    merge = rules.merge_units(units)
    cells = rules.census_cells(merge)
    basis = _basis()
    for stage in rules.STAGES:
        _extend(basis, stages[stage]["basis"], stage)
    for stage, state in cells["stage_status"].items():
        if state == "failed":
            failing = {layer: cell["failures"] for layer, cell in cells["cells"][stage].items()}
            basis["failures"].append(f"{stage} merged failures {failing}")
        elif state == "not_judgeable":
            basis["not_judgeable"].append(f"{stage}: no opportunity or an error unit")
    return {"merge": merge, "cells": cells,
            "selection_cells": rules.selection_used_cells(merge, selection_ids),
            "basis": basis}


def judge_census(args: argparse.Namespace) -> dict:
    """``census`` (module docstring)."""
    import jp3_ed7_judge as ed7

    document, keys_input = sealed_lines(args.keys, "census_keys")
    grid_input = pinned(args.grid_keys, "grid_keys")
    rule_set = RULE_SETS[args.rule_set]
    step = gate.checked_step(args.step_done, [args.rows], rule_set.run_commit)
    if rule_set.is_d1_median:  # the census V0 base re-run with C-m on (ed9_census_v0)
        v0_input = gate.checked_step(args.v0_step_done, [args.v0], rule_set.run_commit)
        v0_by_job = rerun_v0_rows_by_job(args.v0)
        v0_input = {**v0_input, "census_v0_check": check_census_v0_rerun(v0_by_job)}
    else:
        v0_input = pinned(args.v0, "v0")
        v0_by_job = v0_rows_by_job(args.v0)
    selection_input = pinned(args.selection_keys, "selection_keys")
    selection = json.loads(Path(args.selection_keys).read_text(encoding="utf-8"))
    rows = gate.read_rows(args.rows)
    matched, problems = match_rows([line["job"] for line in document["lines"]], rows)
    if problems:
        raise NotJudgeable(f"census lines: {problems[:3]} ({len(problems)} problems)")
    folders = ed7.t4h_folders_of(args.rows, [row for row in rows if "error" not in row])
    grid = GridStore(args.grid_root)
    grid_keys = json.loads(Path(args.grid_keys).read_text(encoding="utf-8"))
    by_stage: dict[str, list] = {stage: [] for stage in rules.STAGES}
    for line, row in zip(document["lines"], matched, strict=True):
        by_stage[line["stage"]].append((line, row))
    is_closed = rule_set.is_j7_closed_list
    stages = {"C-J": cj_stage(by_stage["C-J"], v0_by_job, folders, j7_closed_list=is_closed),
              "C-S": cs_stage(by_stage["C-S"], v0_by_job, folders, j7_closed_list=is_closed),
              "C-D": cd_stage(by_stage["C-D"], folders, grid_keys, grid),
              "C-G": cg_stage(by_stage["C-G"], folders, grid)}
    all_units = [unit for stage in stages.values() for unit in stage["units"]]
    selection_ids, selection_defect = census_selection(all_units, selection)
    outcome = census_outcome(stages, selection_ids)
    if selection_defect is not None:
        outcome["basis"]["setting_defects"].append(selection_defect)
    good_rows = [row for row in rows if "error" not in row]
    checked_rows = good_rows + (list(v0_by_job.values()) if rule_set.is_d1_median else [])
    identity = identity_defects(checked_rows, rule_set)
    if identity:
        outcome["basis"]["setting_defects"].insert(0, f"identity: {len(identity)} lines")
    report = {"rule": rule_set.rule_text("5, 6, 9, 10 (census), path 1"),
              "rule_set": rule_set.name,
              "inputs": {"keys": keys_input, "rows": step, "v0": v0_input,
                         "grid_keys": grid_input,
                         "selection_keys": selection_input},
              "stages": {name: _stage_report(stage) for name, stage in stages.items()},
              "merged_units": outcome["merge"]["merged"],
              "error_units": outcome["merge"]["error_units"],
              "cells": outcome["cells"], "selection_cells": outcome["selection_cells"],
              "selection_units": selection_ids,
              "selection_non_units": [entry for entry in selection.get("entries") or []
                                      if not str(entry.get("census_role")).startswith("unit:")],
              "identity_defects": identity,
              "records": {"waiver_lines": waiver_lines(good_rows),
                          "deadlock": ed7.line_records(good_rows, folders),
                          "jx": census_jx(outcome, all_units)}}
    report["status_basis"] = outcome["basis"]
    report["status"] = rules.status_of(outcome["basis"])
    return report


def unit_info_of(units: Iterable[Mapping]) -> dict[str, dict]:
    """Unit id -> the fields :func:`jx_record` reads (a grid unit fails on its V0
    comparison, never on a J item)."""
    out = {}
    for unit in units:
        failed = unit.get("failed_items")
        if failed is None:
            failed = ["V0-comparison fail"] if unit["treatment_fail"] else []
        out[unit["id"]] = {"failed_items": failed, "base_pass": unit["base_pass"],
                           "treatment_fail": unit["treatment_fail"], "line": unit.get("line")}
    return out


def census_jx(outcome: Mapping, units: Iterable[Mapping]) -> dict:
    """Stats Q-2 cells of the census (count cell and layer) and the record sentence per cell
    (k = the census allowance 0); a record, the census status never reads it."""
    cells = jx_record(outcome["merge"]["merged"], unit_info_of(units),
                      lambda unit: f"{unit['count_cell']} {unit['layer']}")
    for key, cell in cells.items():
        stage, layer = key.split(" ")
        failures = outcome["cells"]["cells"][stage][layer]["failures"]
        cell["statement"] = jx_statement(failures, cell["jx_only_units"],
                                         rules.CENSUS_ALLOWED_FAILURES)
    return {"rule": JX_RULE, "cells": cells}


def _stage_report(stage: Mapping) -> dict:
    out = {key: value for key, value in stage.items() if key not in ("rows", "units")}
    out["units"] = [{k: v for k, v in unit.items() if k not in ("job", "line")}
                    for unit in stage["units"]]
    return out


# ------------------------------------------------------------------------------ G' stage 5
def stored_cluster_hashes(grid_keys: Mapping, grid: GridStore) -> dict[str, set[str]]:
    """Cluster key -> the command hashes of every stored V0 grid run of that cluster (7.3
    first alias: "저장 V0의 같은 군집 본 위상 run")."""
    import ed8_key_lists as keys

    out: dict[str, set[str]] = {}
    for line in grid_keys["lines"]:
        cluster = keys._cluster_of(line["job"])
        stored = grid.document(line["v0_pair"]["file"])
        for result in stored["results"]:
            if result.get("key") != line["v0_pair"]["key"]:
                continue
            runs = result.get("runs") or []
            for run in runs.values() if isinstance(runs, dict) else runs:
                if run.get("commands_sha256"):
                    out.setdefault(cluster.key, set()).add(run["commands_sha256"])
    return out


def aa_pair_verdict(base_row: Mapping, candidate_row: Mapping,
                    folders: tuple[Path, ...], *, j7_closed_list: bool = False) -> dict:
    """7.4 with the control-expert NB-1 reading: the candidate V0 judged as the treatment
    against the condition V0 with the C-J (i) items (the candidate takes the condition's row
    and phase), J11 scoped by the candidate's own setting (:data:`AA_OWN_SETTING_ITEMS`);
    J7 A with ``j7_closed_list``.

    Returns:
        ``fail`` (bool), ``j11_state`` (the J11 record of the candidate, "입력 없음" expected;
        None when J11 made no record) and the record-mode ``groups`` (:func:`item_groups`).

    Raises:
        SettingDefect: The candidate is not a V0 line without options, or the two lines have
            other groups (decision N-B; never reached on the sealed keys).
        NotJudgeable: A not-judgeable item (J7 event list cut, ...) or no reference.
    """
    import jp3_ed7_judge as ed7

    setting = (candidate_row.get("job") or {}).get("setting")
    if setting != V0_SETTING or candidate_row.get("hydraulic_options") is not None:
        raise SettingDefect(f"A/A candidate setting {setting!r} / options: not a V0 line")
    reference = ed7.metric_of(dict(base_row), folders, V0_LABEL)
    treatment = ed7.metric_of(dict(candidate_row), folders, TREATMENT_LABEL)
    if treatment["group"] != reference["group"]:
        raise SettingDefect("A/A pair groups differ")
    treatment["row"], treatment["phase"] = reference["row"], reference["phase"]
    verdicts = unit_item_verdicts([treatment], [reference],
                                  own_setting_items=AA_OWN_SETTING_ITEMS,
                                  j7_closed_list=j7_closed_list)
    unit = verdicts["units"][(reference["row"], str(reference["phase"]))]
    if unit["not_judgeable_items"] or verdicts["no_reference"]:
        raise NotJudgeable(f"A/A pair not judgeable: {unit['not_judgeable_items'][:2]}")
    records = [record["detail"] for record in unit["own_setting_records"]
               if record["item"] == "J11"]
    groups = item_groups(unit["failed_items"], unit["closed_list_records"],
                         treatment.get("final"))
    return {"fail": bool(unit["failed_items"]), "j11_state": records[0] if records else None,
            "groups": groups, "exclusive_group": exclusive_group(groups)}


def aa_item_fail(base_row: Mapping, candidate_row: Mapping, folders: tuple[Path, ...]) -> bool:
    """:func:`aa_pair_verdict` as the pass / fail of the pair."""
    return aa_pair_verdict(base_row, candidate_row, folders)["fail"]


def line_slot_id(line: Mapping) -> str:
    """The slot identity of a held-out key-file line (closing 4.1: (source, slot))."""
    return rules.slot_id(line["source"], line["slot"])


def shape_label(shape: tuple[float, float]) -> str:
    return f"d{shape[0]:g}_r{shape[1]:g}"


def aa_order_of(line: Mapping, rule_set: RuleSet) -> list[tuple[int, dict]]:
    """The A/A candidate order of a key-file line as (index in ``aa_order``, job): the whole
    ``aa_order``, or with :attr:`RuleSet.is_same_shape_order` only the candidates whose
    :func:`effective_shape` is the condition's (stats 3.1; key order kept)."""
    order = list(enumerate(line["aa_order"]))
    if not rule_set.is_same_shape_order:
        return order
    condition_shape = effective_shape(line["v0_pair"]["job"])
    return [(index, job) for index, job in order if effective_shape(job) == condition_shape]


def _slot_record(line: Mapping, candidate_job: Mapping | None) -> dict:
    """Record-mode keys of one slot (:data:`jp3_ed8_rules.BREAKDOWN_DIMENSIONS`)."""
    import jp3_ed7_judge as ed7

    condition_job = line["v0_pair"]["job"]
    record = {"source": line["source"], "phase_condition": ed7.phase_of(condition_job),
              "phase_candidate": "none", "shape": "none"}
    if candidate_job is not None:
        record["phase_candidate"] = ed7.phase_of(candidate_job)
        record["shape"] = (f"{shape_label(effective_shape(condition_job))}->"
                           f"{shape_label(effective_shape(candidate_job))}")
    return record


def slot_inputs(line: Mapping, rows_by: Mapping[str, dict], folders: tuple[Path, ...],
                cluster_hashes: Mapping[str, set[str]],
                rule_set: RuleSet = RULE_SETS[DEFAULT_RULE_SET]) -> dict:
    """One stage 5 slot for ``jp3_ed8_rules.stage5_selection``.

    The slot is :func:`line_slot_id` (source, slot). The candidate layers are this tool's
    6.3 reading of each candidate V0 line (``reapproach_starts``), never a runner value. The
    candidates are :func:`aa_order_of`: with the own-layer pairing the lines run, in that
    order, up to the first one missing (``aa_order_length`` lets the rules refuse a slot
    whose needed tries were not run, stats Q2-c); with the base-layer pairing only the first
    (none when its line was not run: the rules make it ``candidate_not_run``). Only the
    decided candidate is judged (:func:`aa_pair_verdict`, its J11 record in
    ``aa_j11_state``); a candidate run beyond it gets no ``aa_fail``. A missing condition V0
    line is not judgeable."""
    import ed8_key_lists as keys
    import jp3_ed7_judge as ed7
    import run_v5

    identity = line_slot_id(line)
    condition = rows_by.get(run_v5.job_key(line["v0_pair"]["job"]))
    if condition is None or "error" in condition:
        raise NotJudgeable(f"slot {identity}: no condition V0 line")
    layer = layer_of(line["job"], keys.main_line_starts(condition))
    cluster = keys._cluster_of(line["v0_pair"]["job"]).key
    is_alias = condition.get("commands_sha256") in cluster_hashes.get(cluster, set())
    base_metric = ed7.metric_of(dict(condition), folders, V0_LABEL)
    order = aa_order_of(line, rule_set)
    is_base_pairing = rule_set.pairing == rules.PAIRING_BASE_LAYER
    tries = 1 if is_base_pairing else rules.AA_MAX_TRIES
    candidates, is_decided, decided_job = [], False, None
    for _, job in order[:tries]:
        found = rows_by.get(run_v5.job_key(job))
        if found is None:
            break  # the runner did not run it (the rules check the needed tries)
        if "error" in found:
            raise NotJudgeable(f"slot {identity}: an A/A candidate line is an error line")
        same = found.get("commands_sha256") == condition.get("commands_sha256")
        candidate_layer = layer_of(job, keys.main_line_starts(found))
        may_pair = (is_base_pairing or candidate_layer == layer
                    or rules.AA_MATCH_LAYERS == "merged")
        verdict = {"fail": None, "j11_state": None}
        if may_pair and not is_decided:
            is_decided = not (same and rules.AA_SAME_HASH_TRIES_NEXT)
            decided_job = job
            if not same:
                verdict = aa_pair_verdict(condition, found, folders,
                                          j7_closed_list=rule_set.is_j7_closed_list)
        candidates.append({"layer": candidate_layer, "hash_equal": same,
                           "aa_fail": verdict["fail"], "aa_j11_state": verdict["j11_state"],
                           "aa_groups": list(verdict.get("groups") or []),
                           "aa_group_exclusive": verdict.get("exclusive_group")})
    record_job = decided_job
    if record_job is None and order:
        record_job = order[0][1]
    return {"slot": identity, "first_alias": is_alias, "layer": layer,
            "base_pass": is_base_pass(base_metric), "aa_candidates": candidates,
            "aa_order_length": len(order), "aa_jobs": [job for _, job in order],
            "aa_order_indices": [index for index, _ in order],
            "record": _slot_record(line, record_job)}


def aa_j11_states(slots: Iterable[Mapping]) -> dict[str, int]:
    """Stage 5 record: the J11 states of the judged A/A pairs (expected all "입력 없음")."""
    counts: dict[str, int] = {}
    for slot in slots:
        for candidate in slot["aa_candidates"]:
            if candidate["aa_fail"] is None:
                continue
            state = str(candidate.get("aa_j11_state"))
            counts[state] = counts.get(state, 0) + 1
    return counts


def judge_stage5(args: argparse.Namespace) -> dict:
    """``stage5`` (module docstring)."""
    import jp3_ed7_judge as ed7
    import run_v5

    document, keys_input = sealed_lines(args.keys, "heldout_keys")
    grid_input = pinned(args.grid_keys, "grid_keys")
    rule_set = RULE_SETS[args.rule_set]
    if len(args.step_done) != len(args.v0_rows):
        raise NotJudgeable("one --step-done per --v0-rows")
    steps = [gate.checked_step(done, [rows], rule_set.run_commit) for done, rows in
             zip(args.step_done, args.v0_rows, strict=True)]
    row_paths = list(args.v0_rows)
    if (args.same_shape_rows is None) != (args.same_shape_step_done is None):
        raise NotJudgeable("--same-shape-rows and --same-shape-step-done go together")
    if args.same_shape_rows is not None:
        steps.append(gate.checked_step(args.same_shape_step_done, [args.same_shape_rows],
                                       rule_set.run_commit))
        row_paths.append(args.same_shape_rows)
    rows = [row for path in row_paths for row in gate.read_rows(path)]
    basis = _basis()
    # stats 3 condition 1: only the given lines are counted; every one must be of this
    # reading's C-m state, so a stored C8 line is never mixed into the edition 9 count
    identity = identity_defects([row for row in rows if "error" not in row], rule_set)
    if identity:  # (b): never freeze k on lines of another identity
        basis["setting_defects"].append(f"identity: {len(identity)} lines")
    for path, batch in zip(args.v0_rows, rule_set.stage5_batches, strict=False):
        basis["setting_defects"] += batch_switch_problems(path, batch, rule_set)
    if args.same_shape_rows is not None:
        import run_v5

        basis["setting_defects"] += batch_switch_problems(
            args.same_shape_rows, run_v5.ED9_HELDOUT_SAME_SHAPE_BATCH, rule_set)
    basis["not_judgeable"] += stage5_completeness(args.v0_rows, args.keys,  # (c)
                                                  rule_set.stage5_batches)
    if args.same_shape_rows is not None:
        basis["not_judgeable"] += same_shape_completeness(args.same_shape_rows, document,
                                                          args.keys)
    report = {"rule": rule_set.rule_text("7.3 .. 7.5 (stage 5, V0 only)"),
              "rule_set": rule_set.name, "run_commit": rule_set.run_commit,
              "spec_sha256": rule_set.spec_sha256,
              "inputs": {"keys": keys_input, "grid_keys": grid_input, "v0_rows": steps},
              "identity_defects": identity}
    if basis["setting_defects"] or basis["not_judgeable"]:
        return {**report, "status_basis": basis, "status": rules.status_of(basis)}
    rows_by = {run_v5.job_key(row["job"]): row for row in rows}  # 1:1 by (c)
    folders = tuple(folder for path in row_paths
                    for folder in ed7.t4h_folders_of(path, gate.read_rows(path)))
    grid = GridStore(args.grid_root)
    hashes = stored_cluster_hashes(json.loads(Path(args.grid_keys).read_text("utf-8")), grid)
    slots = [slot_inputs(line, rows_by, folders, hashes, rule_set)
             for line in document["lines"]]
    selection = rules.stage5_selection(slots, pairing=rule_set.pairing)
    check_stage5_record_count(selection, len(document["lines"]))
    return {**report, **selection, "status_basis": basis,
            "aa_item_scope": AA_ITEM_SCOPE, "aa_j11_states": aa_j11_states(slots),
            "aa_shape_record": aa_shape_record(document["lines"], slots, selection),
            "j7_closed_list_flips": aa_flip_record(selection, rule_set)}


def aa_flip_record(selection: Mapping, rule_set: RuleSet) -> dict:
    """The A/A record of the user decision 2026-11-28 (per comparison): the decided pairs that
    show a J7 closed-list warning (recorded under J7 A, failed under the edition 8 reading)."""
    pairs = [pair for pair in (selection.get("aa_pairs") or {}).values()
             if pair.get("state") == "pair"]
    shown = sum("closed_list_warning" in (pair.get("aa_groups") or []) for pair in pairs)
    return {"applied": rule_set.is_j7_closed_list, "pairs": len(pairs),
            "pairs_with_closed_list_warning": shown}


class RecordCountError(RuntimeError):
    """The judge's own records do not cover the key file (a tool error, exit 3)."""


def check_stage5_record_count(selection: Mapping, key_lines: int) -> None:
    """Closing 4.1 (2): one slot record per key-file line (``slot_count``, the kept slots'
    ``slot_layers`` plus the first aliases).

    Raises:
        RecordCountError: Another count (a merged identity would hide a slot).
    """
    layered = len(selection.get("slot_layers") or {}) + len(selection.get("first_aliases") or [])
    if selection.get("slot_count") != key_lines or layered != key_lines:
        raise RecordCountError(f"stage 5 records {selection.get('slot_count')} / {layered}, "
                               f"key-file lines {key_lines}")


STAGE5_BATCHES = ("ed8_heldout_v0", "ed8_heldout_aa2", "ed8_heldout_aa3")
"""Control-expert decision A-1 (user decision 2026-11-26: aa2 and aa3 always run): the three
stage 5 outputs, in this order, 678 + 339 + 339 lines."""


def _edition8_role_of(batch: str) -> str:
    """The edition 8 batch of the same jobs (an edition 9 C-m batch runs the same jobs)."""
    import run_v5

    if batch == run_v5.ED9_HELDOUT_V0_BATCH:
        return run_v5.ED8_HELDOUT_V0_BATCH
    return run_v5.ED9_HELDOUT_AA_BATCHES.get(batch, batch)


def batch_switch_problems(path: Path, batch: str, rule_set: RuleSet) -> list[str]:
    """Edition 9 (control 1.3 (2)): the run identity sidecar ``<stem>.identity.json`` of a C-m
    output names its batch and C-m on at the start and the end (the edition 8 reading checks
    nothing here: its stored sidecars predate the record)."""
    if not rule_set.is_d1_median:
        return []
    sidecar = Path(path).with_name(Path(path).stem + ".identity.json")
    if not sidecar.is_file():
        return [f"{sidecar.name} missing (the batch and C-m record of the run)"]
    record = json.loads(sidecar.read_text(encoding="utf-8"))
    problems = []
    for moment in ("start", "end"):
        entries = record.get(moment) or []
        if not entries:
            problems.append(f"{sidecar.name}: no {moment} entry")
        for entry in entries:
            if entry.get("batch") != batch or entry.get("d1_median") is not True:
                problems.append(f"{sidecar.name} {moment}: batch {entry.get('batch')!r}, "
                                f"d1_median {entry.get('d1_median')!r}")
    return problems


def stage5_completeness(paths: list[Path], keys_path: Path,
                        batches: tuple[str, ...] = STAGE5_BATCHES) -> list[str]:
    """A-1: exactly the three stage 5 files, each exactly the jobs of its batch
    (``run_v5.heldout_v0_jobs`` of its edition 8 role) one line each - a missing, repeated or
    extra line, or another file count, is a not-judgeable reason."""
    import run_v5

    if len(paths) != len(batches):
        return [f"{len(paths)} --v0-rows files, {len(batches)} expected "
                f"({', '.join(batches)})"]
    problems = []
    for path, batch in zip(paths, batches, strict=True):
        try:
            jobs = run_v5.heldout_v0_jobs(Path(keys_path), _edition8_role_of(batch))
        except SystemExit as exc:  # the run_v5 key-file refusal
            raise SettingDefect(f"held-out key file for {batch}: {exc}") from exc
        _, found = match_rows(jobs, gate.read_rows(path))
        problems += [f"{batch}: {problem}" for problem in found]
    return problems


def same_shape_completeness(path: Path, document: Mapping, keys_path: Path) -> list[str]:
    """Edition 9: the ``ed9_heldout_same_shape`` output holds exactly the not-run first
    same-shape candidates of the key file, one line each. The job list is this tool's own
    (:func:`aa_candidate_list`) and must be the harness batch's (``run_v5.
    heldout_same_shape_jobs``).

    Raises:
        SettingDefect: The two job lists differ (the harness batch is not this reading).
    """
    import run_v5

    expected = aa_candidate_list(document, RULE_SETS["ed9"])["not_run_jobs"]
    try:
        harness = run_v5.heldout_same_shape_jobs(Path(keys_path))
    except SystemExit as exc:  # the run_v5 key-file refusal
        raise SettingDefect(f"held-out key file for the same-shape batch: {exc}") from exc
    if [run_v5.job_key(job) for job in expected] != [run_v5.job_key(job) for job in harness]:
        raise SettingDefect("the same-shape batch of run_v5 is not the judge's candidate list")
    _, found = match_rows(expected, gate.read_rows(path))
    return [f"{run_v5.ED9_HELDOUT_SAME_SHAPE_BATCH}: {problem}" for problem in found]


# ------------------------------------------------------------------------------ G' stage 8
def judge_heldout(args: argparse.Namespace) -> dict:
    """``heldout`` (module docstring). The unit layers are the frozen stage 5 ones (7.3)."""
    import jp3_ed6_judge as ed6
    import jp3_ed7_judge as ed7
    import run_v5

    document, keys_input = sealed_lines(args.keys, "heldout_keys")
    rule_set = RULE_SETS[args.rule_set]
    selection_input = gate.pinned_input(args.selection, args.selection_sha256, "ho_k_selection")
    selection = json.loads(Path(args.selection).read_text(encoding="utf-8"))
    run_commit = rule_set.run_commit
    steps = {"rows": gate.checked_step(args.step_done, [args.rows], run_commit),
             "v0_rows": gate.checked_step(args.v0_step_done, [args.v0_rows], run_commit),
             "census_rows": gate.checked_step(args.census_step_done, [args.census_rows],
                                              run_commit)}
    rows = gate.read_rows(args.rows)
    matched, problems = match_rows([line["job"] for line in document["lines"]], rows)
    if problems:
        raise NotJudgeable(f"held-out lines: {problems[:3]} ({len(problems)} problems)")
    v0 = {run_v5.job_key(row["job"]): row for row in gate.read_rows(args.v0_rows)}
    census_hashes = {row["commands_sha256"] for row in gate.read_rows(args.census_rows)
                     if row.get("commands_sha256")}
    folders = tuple(ed7.t4h_folders_of(args.rows, [r for r in rows if "error" not in r]))
    folders += tuple(ed7.t4h_folders_of(args.v0_rows, list(v0.values())))
    basis, units, faults = _basis(), [], []
    closed_list_units: dict[str, dict] = {}
    skipped = 0
    for line, row in zip(document["lines"], matched, strict=True):
        identity = line_slot_id(line)
        condition = v0.get(run_v5.job_key(line["v0_pair"]["job"]))
        if row is None or "error" in row or condition is None:
            basis["not_judgeable"].append(f"slot {identity}: a line missing or error")
            skipped += 1
            continue
        reference = ed7.metric_of(dict(condition), folders, V0_LABEL)
        treatment = ed7.metric_of(dict(row), folders, TREATMENT_LABEL)
        treatment["row"], treatment["phase"] = reference["row"], reference["phase"]
        verdicts = unit_item_verdicts([treatment], [reference],
                                      j7_closed_list=rule_set.is_j7_closed_list)
        unit = verdicts["units"][(reference["row"], str(reference["phase"]))]
        closed_list_units[identity] = unit
        if unit["not_judgeable_items"]:
            basis["not_judgeable"].append(f"slot {identity}: not-judgeable items")
        units.append({"id": identity, "slot": identity,
                      "commands_sha256": row.get("commands_sha256"),
                      "base_pass": is_base_pass(reference),
                      "treatment_fail": bool(unit["failed_items"]),
                      "failed_items": unit["failed_items"], "line": row})
        missing = ed6.missing_keys(dict(row), ed6.GRID_REQUIRED_KEYS)
        reasons = None if missing else ed6.fault_reasons(dict(row))
        faults.append({"slot": identity, "fault_reasons": reasons})
    judged = rules.heldout_judgement(units, selection, census_hashes)
    if judged["unit_count"] + skipped != len(document["lines"]):
        raise RecordCountError(f"held-out units {judged['unit_count']}, key-file lines "
                               f"{len(document['lines'])}")
    fault_basis("G'", faults, basis)
    good = [row for row in rows if "error" not in row]
    jp3 = jp3_of(good, folders)
    _extend(basis, jp3["basis"], "G'")
    if judged["status"] == "failed":
        basis["failures"].append(f"G' layers {judged['layers']}")
    elif judged["status"] == "not_judgeable":
        basis["not_judgeable"].append("G': no opportunity after the second alias")
    # stats 3 condition 4: the treatment and the V0 lines both of this reading's C-m state
    identity = identity_defects(good + list(v0.values()), rule_set)
    if identity:
        basis["setting_defects"].insert(0, f"identity: {len(identity)} lines")
    return {"rule": rule_set.rule_text("7.3 .. 7.6 (held-out G'), path 1"),
            "rule_set": rule_set.name,
            "inputs": {"keys": keys_input, "selection": selection_input, **steps},
            **judged, "J-P3": jp3, "identity_defects": identity, "faults": faults,
            "records": {"jx": heldout_jx(judged, units),
                        "j7_closed_list_flips": flip_record_of_units(
                            closed_list_units, rule_set.is_j7_closed_list)},
            "status_basis": basis, "status": rules.status_of(basis)}


def heldout_jx(judged: Mapping, units: Iterable[Mapping]) -> dict:
    """Stats Q-2 cells of G' per layer (merged units after the first and the second alias)
    and the record sentence "F - jx_only_units <= k" per layer (k the recomputed layer k);
    a record, the G' status never reads it."""
    cells = jx_record(judged["merged_units"], unit_info_of(units), lambda unit: unit["layer"])
    for layer, cell in cells.items():
        values = judged["layers"][layer]
        cell["statement"] = jx_statement(values["failures"], cell["jx_only_units"],
                                         values["k"])
    return {"rule": JX_RULE, "cells": cells}


# ------------------------------------------------------------------------------ P8-2, l1ref
def judge_cases(args: argparse.Namespace) -> dict:
    """``cases`` (P8-2)."""
    import jp3_ed7_judge as ed7
    import run_v5

    rule_set = RULE_SETS[args.rule_set]
    step = gate.checked_step(args.step_done, [args.rows], rule_set.run_commit)
    rows = gate.read_rows(args.rows)
    wanted = [run_v5.job_key(job) for job in run_v5.ed8_batch_jobs(run_v5.ED8_CASES_BATCH)]
    _, problems = match_rows([json.loads(key) for key in wanted], rows)
    folders = ed7.t4h_folders_of(args.rows, [row for row in rows if "error" not in row])
    good = [row for row in rows if "error" not in row]
    jp3 = jp3_of(good, folders)
    basis = _basis()
    basis["not_judgeable"] += problems
    _extend(basis, jp3["basis"], "P8-2")
    if jp3["J-P3_judged_rows"] not in (0, CASE_ROWS):
        basis["setting_defects"].append(f"J-P3 judged rows {jp3['J-P3_judged_rows']} != "
                                        f"{CASE_ROWS}")
    head_only = [row["job"] for row in good if row.get("head_only_declared")]
    if head_only:
        basis["setting_defects"].append(f"{len(head_only)} head-only lines")
    identity = identity_defects(good, rule_set)
    if identity:
        basis["setting_defects"].insert(0, f"identity: {len(identity)} lines")
    basis["setting_defects"] += batch_switch_problems(args.rows, ED9_CASES_BATCH, rule_set)
    sections = "12 P9-2 (cases E / F)" if rule_set.is_d1_median else "12 P8-2 (cases E / F)"
    return {"rule": rule_set.rule_text(sections),
            "inputs": {"rows": step}, "rows": len(rows), "identity_defects": identity,
            **{k: v for k, v in jp3.items() if k != "basis"},
            "status_basis": basis, "status": rules.status_of(basis)}


L1_RUNS = {"L1_VBN0": "VBN0", "L1_VBN": "VBN", "L1a_VBN0": "VBN0", "L1a_VBN": "VBN"}


def judge_l1ref(args: argparse.Namespace) -> dict:
    """``l1ref``: the edition 7 reading (erratum 1 1-9) with the edition 8 names and tags."""
    import jp3_ed7_judge as ed7

    rule_set = RULE_SETS[args.rule_set]
    if len(args.rows) != len(L1_RUNS):
        raise NotJudgeable(f"{len(args.rows)} --rows, the four L1 runs expected")
    step = gate.checked_step(args.step_done, list(args.rows), rule_set.run_commit)
    saved = ed7.L1_RUNS
    ed7.L1_RUNS = dict(L1_RUNS)
    try:
        with ed8_identity(rule_set):
            report = ed7.judge_l1ref(list(args.rows), step)
    except ed7.SettingDefect as exc:
        raise SettingDefect(str(exc)) from exc
    except ed7.NotJudgeable as exc:
        raise NotJudgeable(str(exc)) from exc
    finally:
        ed7.L1_RUNS = saved
    sidecar_problems = [problem for path in args.rows
                        for problem in r79_batch_problems(path, ED9_L1REF_BATCH, rule_set)]
    if sidecar_problems:  # the edition 9 batch record of each L1 run (las_t3_dg3 sidecar)
        report["status_basis"]["setting_defects"] += sidecar_problems
    if rule_set.is_d1_median:
        report["l1_key_check"] = l1_key_check(args, rule_set)
        report["status_basis"]["setting_defects"] += report["l1_key_check"]["problems"]
        report["status_basis"]["not_judgeable"] += report["l1_key_check"]["missing"]
    report["status"] = rules.status_of(report["status_basis"])
    report["rule"] = rule_set.rule_text("8 l1ref (edition 7 erratum 1 1-9)")
    return report


L1_KEY_FILE_SHA256 = {
    "l1_keys_12b": "9f815533c0deb44925134465fe90e0f508c1819ae2c4c34bf4f3b651b6a63ca5",
    "l1_keys_12a": "eea8ed0d5f3aa79ecb5cf1cb892fa82f7d4bac780f8b3b17dbd069200765c6af"}
"""The two L1 key files (``prelaunch_j9/ed5_inputs/l1_keys_12b.txt``, 167 keys;
``prelaunch_j9/l1_keys_d3c6c57e.json``, 102 keys; the edition 8 ``common_ed8.ps1`` input
sha256)."""
L1_KEYS_OF_RUN = {"L1_VBN0": "l1_keys_12b", "L1_VBN": "l1_keys_12b",
                  "L1a_VBN0": "l1_keys_12a", "L1a_VBN": "l1_keys_12a"}
CANDIDATE_KEY_PREFIX = "cand="
CANDIDATE_KEY_SEPARATOR = "#"


def _plain_r79_key(key: str) -> str:
    """An r79 line key without its ``cand=<name>#`` prefix (``r79_sensor_screen`` keys)."""
    text = str(key)
    if text.startswith(CANDIDATE_KEY_PREFIX) and CANDIDATE_KEY_SEPARATOR in text:
        return text.split(CANDIDATE_KEY_SEPARATOR, 1)[1]
    return text


def _key_file_keys(path: Path) -> list[str]:
    """The keys of an L1 key file as ``r79_L3L4_final.read_keys_file`` reads them (a stored
    run JSON's ``results[].key`` or one key per line), without the candidate prefix."""
    text = Path(path).read_text(encoding="utf-8")
    if Path(path).suffix == ".json":
        keys = [str(row["key"]) for row in json.loads(text)["results"]]
    else:
        keys = [line.strip() for line in text.splitlines() if line.strip()]
    return [_plain_r79_key(key) for key in keys]


def l1_key_check(args: argparse.Namespace, rule_set: RuleSet) -> dict:
    """Audit ``audit_c9c`` M-6 (user decision 2026-11-29; spec v9 draft 1 12 l1ref "다르면
    멈춤"): every L1 run holds exactly the keys of its key file (pinned sha256), one line each,
    and the run's ``meta.keys_file`` names that file's sha256. A difference is an input defect
    (``setting_defect``: the run is not the planned one; spec 10 "목록 밖 문제는 입력 결함"),
    as the census V0 rerun check (:func:`check_census_v0_rerun`)."""
    problems: list[str] = []
    missing: list[str] = []
    files = {"l1_keys_12b": args.l1_keys_12b, "l1_keys_12a": args.l1_keys_12a}
    expected: dict[str, list[str]] = {}
    for name, path in files.items():
        if path is None:  # an input not given: not judgeable (spec 10), never a pass
            missing.append(f"--{name.replace('_', '-')} not given (the {rule_set.name} key "
                           "check)")
            continue
        gate.pinned_input(path, L1_KEY_FILE_SHA256[name], name)  # raises: missing / other
        expected[name] = _key_file_keys(path)
    runs = {}
    for path in args.rows:
        stem = Path(path).stem
        name = L1_KEYS_OF_RUN.get(stem)
        if name is None or name not in expected:
            continue
        document = json.loads(Path(path).read_text(encoding="utf-8"))
        keys = [_plain_r79_key(line.get("key")) for line in document.get("results") or []]
        meta_sha = ((document.get("meta") or {}).get("keys_file") or {}).get("sha256")
        found = {"lines": len(keys), "expected_lines": len(expected[name]),
                 "same_key_set": set(keys) == set(expected[name]),
                 "repeated_keys": len(keys) - len(set(keys)),
                 "meta_keys_file_sha256_ok": meta_sha == L1_KEY_FILE_SHA256[name]}
        runs[stem] = found
        if not (found["lines"] == found["expected_lines"] and found["same_key_set"]
                and found["repeated_keys"] == 0):
            relation = "equal" if found["same_key_set"] else "not equal"
            problems.append(f"{stem}: {found['lines']} lines for the {found['expected_lines']} "
                            f"keys of {name}, key set {relation}")
        if not found["meta_keys_file_sha256_ok"]:
            problems.append(f"{stem}: meta.keys_file sha256 is not {name}'s")
    return {"rule": "spec v9 draft 1 12 l1ref (167 / 167 / 102 / 102 = the key files)",
            "key_files": {name: {"sha256": L1_KEY_FILE_SHA256[name],
                                 "keys": len(keys)} for name, keys in expected.items()},
            "runs": runs, "problems": problems, "missing": missing}


R79_RULE_SETS = ("ed8", "ed9")
"""The readings of the 12a / 12b wrappers (``jp3_tjr_judge_ed8.py``, ``jp3_12b_judge_ed8.py``;
user decision 2026-11-29): ``ed8`` (the default, the T8'''' reports unchanged) and ``ed9``."""


def reading_markers(rule_set: RuleSet, is_design_reading: bool) -> dict:
    """Audit ``audit_c9c`` M-5: the reading marks of a 12a / 12b edition 9 report
    (``rule_set``, ``run_commit``, ``spec_sha256``, ``design_reading`` only when on), as
    :func:`main` puts them in its reports; empty for the edition 8 reading (its reports keep
    their bytes)."""
    if not rule_set.is_d1_median:
        return {}
    markers = {"rule_set": rule_set.name, "run_commit": rule_set.run_commit,
               "spec_sha256": rule_set.spec_sha256}
    if is_design_reading:
        markers["design_reading"] = True
    return markers


def split_reading_options(argv: list[str]) -> tuple[list[str], str, bool]:
    """``--rule-set <name>`` and ``--design-reading`` of a 12a / 12b wrapper, taken out of the
    arguments before the edition 7 parser sees them.

    Raises:
        SystemExit: A rule set other than :data:`R79_RULE_SETS` or ``--rule-set`` without a
            value (an argument error, exit 2 like argparse).
    """
    rest, name, is_design = [], DEFAULT_RULE_SET, False
    items = iter(argv)
    for item in items:
        if item == "--rule-set":
            name = next(items, "")
            if name not in R79_RULE_SETS:
                print(f"--rule-set must be one of {R79_RULE_SETS}, got {name!r}")
                raise SystemExit(2)
        elif item == "--design-reading":
            is_design = True
        else:
            rest.append(item)
    return rest, name, is_design


def r79_reading_problems(argv: list[str], rule_set: RuleSet, is_design_reading: bool,
                         batch_of_option: Mapping[str, str], *,
                         is_judgement: bool = True) -> list[str]:
    """The edition 9 checks of a 12a / 12b command before anything is judged: the spec seal
    (:func:`spec_problem`; a judgement only, ``is_judgement``) and the ``las_t3_dg3`` sidecar
    of every r79 run file named by an option of ``batch_of_option`` (option -> the batch the
    file's run must name; ``b<j>=<path>`` values read as the path). Empty for the edition 8
    reading."""
    if not rule_set.is_d1_median:
        return []
    problems = []
    spec = spec_problem(rule_set.spec_sha256, is_design_reading) if is_judgement else None
    if spec is not None:
        problems.append(spec)
    for option, value in zip(argv, argv[1:], strict=False):
        batch = batch_of_option.get(option)
        if batch is None:
            continue
        path = Path(value.split("=", 1)[1] if "=" in value else value)
        problems += r79_batch_problems(path, batch, rule_set)
    return problems


def r79_batch_problems(path: Path, batch: str, rule_set: RuleSet) -> list[str]:
    """Edition 9 (C9''): an r79 run of a C-m reading has the ``las_t3_dg3`` sidecar
    ``<stem>.d1_switch.json`` naming ``batch`` with C-m on (the edition 8 reading checks
    nothing: its runs have none)."""
    if not rule_set.is_d1_median:
        return []
    sidecar = Path(path).with_name(Path(path).stem + D1_SWITCH_SUFFIX)
    if not sidecar.is_file():
        return [f"{sidecar.name} missing (the batch and C-m record of the r79 run)"]
    record = json.loads(sidecar.read_text(encoding="utf-8"))
    if record != {"batch": batch, "d1_median": True}:
        return [f"{sidecar.name}: batch {record.get('batch')!r}, "
                f"d1_median {record.get('d1_median')!r}"]
    return []


# ------------------------------------------------------------------------------ edition 9 lists
STAGE5_RUN_INDICES = (0, 1, 2)
"""The ``aa_order`` indices the edition 8 stage 5 batches ran (``ed8_heldout_v0`` index 0,
``ed8_heldout_aa2`` 1, ``ed8_heldout_aa3`` 2; ``run_v5.ED8_HELDOUT_AA_BATCHES``)."""


def aa_candidate_list(document: Mapping, rule_set: RuleSet) -> dict:
    """Per key-file line the decided A/A candidate of ``rule_set`` before any run: the first
    of :func:`aa_order_of` under the base-layer pairing (the own-layer pairing decides on
    the run layers, so it lists its first three). A record of the key file only.

    Returns:
        ``slots`` (identity, source, the candidate ``aa_order`` indices and jobs, whether the
        stage 5 batches ran them), per source counts and ``not_run_jobs`` (the jobs a run must
        add, slot order).
    """
    tries = 1 if rule_set.pairing == rules.PAIRING_BASE_LAYER else rules.AA_MAX_TRIES
    slots, not_run_jobs = [], []
    counts: dict[str, dict[str, int]] = {}
    for line in document["lines"]:
        chosen = aa_order_of(line, rule_set)[:tries]
        indices = [index for index, _ in chosen]
        is_run = bool(chosen) and all(index in STAGE5_RUN_INDICES for index in indices)
        slots.append({"slot": line_slot_id(line), "source": line["source"],
                      "aa_order_indices": indices, "jobs": [job for _, job in chosen],
                      "run_in_stage5": is_run})
        source_counts = counts.setdefault(line["source"], {"slots": 0, "not_run": 0})
        source_counts["slots"] += 1
        if not is_run:
            source_counts["not_run"] += 1
            not_run_jobs += [job for index, job in chosen if index not in STAGE5_RUN_INDICES]
    return {"rule_set": rule_set.name, "slot_count": len(slots), "by_source": counts,
            "not_run_jobs": not_run_jobs, "slots": slots}


def judge_aa_candidates(args: argparse.Namespace) -> dict:
    """``aa-candidates`` (module docstring): a list, never a judgement (``pass`` = written)."""
    document, keys_input = sealed_lines(args.keys, "heldout_keys")
    listing = aa_candidate_list(document, RULE_SETS[args.rule_set])
    if listing["slot_count"] != len(document["lines"]):
        raise RecordCountError(f"{listing['slot_count']} listed, {len(document['lines'])} lines")
    return {"rule": "edition 9 design: stats_aa_j7/report.md 2.2, 3.1 (a list, not a "
                    "judgement)", "inputs": {"keys": keys_input}, **listing,
            "status_basis": _basis(), "status": "pass"}


# ------------------------------------------------------------------------------ CLI
COMMANDS = {"census": judge_census, "stage5": judge_stage5, "heldout": judge_heldout,
            "cases": judge_cases, "l1ref": judge_l1ref, "aa-candidates": judge_aa_candidates}


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    census = commands.add_parser("census")
    for name in ("--keys", "--rows", "--step-done", "--v0", "--grid-keys", "--grid-root",
                 "--selection-keys"):
        census.add_argument(name, type=Path, required=True)
    census.add_argument("--v0-step-done", type=Path, default=None,
                        help="edition 9: the .done of the ed9_census_v0 output given as --v0")
    stage5 = commands.add_parser("stage5")
    for name in ("--keys", "--grid-keys", "--grid-root"):
        stage5.add_argument(name, type=Path, required=True)
    stage5.add_argument("--v0-rows", type=Path, action="append", required=True)
    stage5.add_argument("--step-done", type=Path, action="append", required=True)
    stage5.add_argument("--same-shape-rows", type=Path, default=None,
                        help="edition 9: the ed9_heldout_same_shape output (with ed9 rules)")
    stage5.add_argument("--same-shape-step-done", type=Path, default=None)
    heldout = commands.add_parser("heldout")
    for name in ("--keys", "--rows", "--step-done", "--v0-rows", "--v0-step-done",
                 "--selection", "--census-rows", "--census-step-done"):
        heldout.add_argument(name, type=Path, required=True)
    heldout.add_argument("--selection-sha256", required=True)
    cases = commands.add_parser("cases")
    cases.add_argument("--rows", type=Path, required=True)
    cases.add_argument("--step-done", type=Path, required=True)
    l1ref = commands.add_parser("l1ref")
    l1ref.add_argument("--rows", type=Path, action="append", required=True)
    l1ref.add_argument("--step-done", type=Path, required=True)
    l1ref.add_argument("--l1-keys-12b", type=Path, default=None,
                       help="edition 9: prelaunch_j9/ed5_inputs/l1_keys_12b.txt (pinned)")
    l1ref.add_argument("--l1-keys-12a", type=Path, default=None,
                       help="edition 9: prelaunch_j9/l1_keys_d3c6c57e.json (pinned)")
    candidates = commands.add_parser("aa-candidates")
    candidates.add_argument("--keys", type=Path, required=True)
    for command in (census, stage5, heldout, candidates, cases, l1ref):
        command.add_argument("--rule-set", choices=sorted(RULE_SETS), default=DEFAULT_RULE_SET,
                             help="A/A pairing and J7 reading (edition 9 design; default ed8)")
    for command in (census, stage5, heldout, cases, l1ref):
        command.add_argument("--design-reading", action="store_true",
                             help="a pre-seal measurement of a reading whose spec_sha256 is a "
                                  "placeholder (refused on a sealed spec; audit M-7)")
    for command in (census, stage5, heldout, cases, l1ref, candidates):
        command.add_argument("--out", type=Path, required=True,
                             help="report JSON, a new path outside the judge worktree")
    return parser


JUDGING_COMMANDS = ("census", "stage5", "heldout", "cases", "l1ref")
"""The sub-commands that judge (``aa-candidates`` writes a list, never a judgement)."""


def spec_problem(spec_sha256: str, is_design_reading: bool) -> str | None:
    """Audit ``audit_r3_prerun/report.md`` M-7: a judgement names a sealed rule document (64
    lowercase hex digits). ``--design-reading`` (the pre-seal measurement, R4) is the one way
    to run a reading whose spec is still a placeholder, and it is refused on a sealed spec (a
    sealed judgement never reads as a design reading). None = no problem."""
    is_sealed = SEALED_SHA256_PATTERN.fullmatch(str(spec_sha256)) is not None
    if is_design_reading and is_sealed:
        return "--design-reading on a sealed rule document (a judgement, not a design reading)"
    if not is_design_reading and not is_sealed:
        return (f"spec_sha256 {spec_sha256!r} is not a sealed sha256 (64 hex digits); "
                "--design-reading runs it as a pre-seal measurement")
    return None


def _stopped(exc: Exception, status: str) -> dict:
    name = "setting_defects" if status == "setting_defect" else "not_judgeable"
    return {"status_basis": {**_basis(), name: [str(exc)]}, "status": status}


def main(argv: list[str] | None = None) -> int:
    try:
        args = _parser().parse_args(argv)
        if args.out.exists():
            print(json.dumps({"status": "not_judgeable", "reason": f"{args.out} exists"}))
            return gate.EXIT_STOP
        import jp3_ed7_judge as ed7

        rule_set = RULE_SETS[getattr(args, "rule_set", DEFAULT_RULE_SET)]
        is_design_reading = bool(getattr(args, "design_reading", False))
        problem = None
        if args.command in JUDGING_COMMANDS:
            problem = spec_problem(rule_set.spec_sha256, is_design_reading)
        try:
            if problem is not None:  # nothing judged on an unsealed (or misread) spec
                raise gate.SettingDefect(problem)
            report = COMMANDS[args.command](args)
        except (gate.SettingDefect, rules.RuleInputError, ed7.SettingDefect) as exc:
            report = _stopped(exc, "setting_defect")  # spec 10: an input defect (audit M-2)
        except (gate.NotJudgeable, ed7.NotJudgeable) as exc:
            report = _stopped(exc, "not_judgeable")
        report.update(command=args.command, spec_v8_sha256=gate.SPEC_V8_SHA256,
                      spec_sha256=rule_set.spec_sha256, run_commit=rule_set.run_commit,
                      judge_code=gate.code_identity())
        if is_design_reading:  # only then, so a sealed reading's report keeps its keys
            report["design_reading"] = True
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("x", encoding="utf-8") as handle:
            json.dump(report, handle, indent=1, default=str)
        print(json.dumps({"status": report["status"], "out": str(args.out)}))
        return EXIT_OF_STATUS[report["status"]]
    except SystemExit as exc:  # argparse: an argument error is an input stop, never a fail
        return gate.EXIT_STOP if exc.code else gate.EXIT_PASS
    except Exception:  # noqa: BLE001 - every unexpected exception is a tool error (exit 3)
        traceback.print_exc()
        print(json.dumps({"status": "error"}))
        return gate.EXIT_ERROR


if __name__ == "__main__":
    sys.exit(main())
