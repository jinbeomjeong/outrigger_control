"""Path-2 independent recount for the 436.8 v5 resume verification.

Rules: ``v5_resume_4368_rules.md`` (sha256 9019b405...), addenda ``v5_resume_4368_rules_rev1.md``
(sha256 d9094fda...) and ``v5_resume_4368_rules_rev2.md`` (sha256 497e4614...; the later sheet wins).
rev2 R2-1..R2-9 are applied: would_block without due / applied without due = record conflict (line
undecidable, S-5); absent start_s = not started; L2b / L1-R K1 record fields; open-loop r_vu / r_v;
F<F_min window [t_D, t_D + 8 s]; S-9 on either path; grid family by meta.spec + run event; C-2 fixed rows;
CRLF-only appendix-A difference passes and is disclosed. Later sealed addenda rev3..rev7 are checked
with the same raw-sha rule; rev7 (e81f7d31...) R7-4 sets the G-S conditional-absence table of the SCM
level rows (``GS_CONDITIONAL_R74``) and R7-6 the recorded pool mask (identity record only). rev8
(3ecafaaf...): seal check; R8-3 / R8-3a ``step_series.npz`` ``law_locked`` presence and format on SCM level
rows (G-S: S-11; main run: recorded, a C-5 row without it is undecidable); R8-2 ③ request record
(argv ``--extend-start-tracked``, ``v5_hydraulics.hydraulic_options.extend_start_tracked``) and
``controller_meta.two_pressure.settings.extend_start_rule`` against the tag ③ (S-2), J-P3 scope recorded;
R8-1b dotted ``controller_settings`` key read as one key. rev9 (4cf7843c...): seal check; R9-1
``expect_controller.ok`` false or absent on a Chrono controller row = S-2, in G-S also S-11; R9-2 / R9-3
``law_locked`` format on SCM level rows (``step_series.npz``, ``t_s``) and L2b rows (``pads.npz``, ``t``) the
same way: time column, [N, 4], int8, values in {-1, 0, 1}, 1 ms spacing within 1e-6 s, -1 only before the
first arming with the four legs leaving -1 at the same sample (after-arming -1, whole-run -1, per-leg exit
mismatch = format error); R9-4 LS row = manifest ``rows[].v5_setting`` and S9 ``batch.json``
``cases[].v5_setting`` equal and in LS1..LS4 (``--rows-manifest``; name tokens not used), LS row with a
non-③ tag = S-2; R9-5 / R9-6 missing or malformed ``law_locked``: G-S = S-11 (every SCM level / L2b row),
main run C-5 row = J11 not judgeable + stop (both engines), other rows recorded as "input missing".
rev10 (62a0bd8d...): seal check; R10-1a full batch name (``batch.json`` ``batch`` checked against the
folder-name part, no key = folder name; mismatch / undeterminable / not a manifest batch = unknown);
R10-1b unknown name, 0 or several manifest rows or ``batch.json`` cases for the case = LS not judgeable,
not LS only with one row in each source and no value in both; missing / unreadable manifest = input
error (S-11, exit 2, bundles not judged); R10-2 G-S: name and one row per source, else S-11.
rev11 (9bac4524...): seal check; R11-4 ``chrono --git-at-start``: every row's (open loop included)
``batch.json`` ``cases[].code_at_launch.git.head`` and, where recorded, ``result.json``
``code_state.git_at_start`` head = the judgement git_at_start, absent or different = S-12 (also in G-S);
R11-5 G-S rows get no grade from this tool. R11-1 / R11-2 are in ``p2_t3k.py`` / ``p2_v5j.py``.
rev7 R7-5 (applied 2026-11-13 after rev11): the L2b / L1-R row folder is the last ``batch wall ... -> <folder>``
line of ``<batch>/<case>.log`` (relocated under ``<repo>/07_results`` when that folder has no result.json),
else the unique runner folder of the row's ``--tag`` whose stamp is in the row window (progress.log
START~END, else batch stamp + wall_s) +-2 s; none or several = the row is not judged (S-11).
rev12 (78f1f99b...): seal check; R12-2 Chrono ``code_at_launch.git`` clean / dirty / paths recorded only;
R12-3 ``chrono --git-at-start`` required (also ``--gs``), missing = input error (S-11, exit 2, not judged);
R12-4 open-loop ``result.json`` ``code_state`` recorded only; R12-5 time-window fallback: window START~END
else batch stamp + ``wall_s`` (no ``est_s``) +-2 s, candidates exactly ``S8/<tag>_<stamp>`` (run_S8C) or
``S6/..._<tag>_L1R_<stamp>`` (run_S6C, ``_check_L1R_`` excluded) with ``<--only>/result.json``, 0 or 2+ =
input error (S-11). R12-1 (T4h search for every T4h read) is in ``p2_v5j.py`` u9.
``harness`` after the bbacfd7 G-S (user decision 19, no new rev): a grid run without ``controller_tag`` reads
the tag of its job record ``results[i]`` (rev8 R8-1 "top-level controller_tag"); ``harness --gs`` reports
bundles as ``GS-<bundle>``, skips the rules-5.1 line counts (S-15) and accepts manifest kind ``auto`` for
run_v5 files mixing settings (VB -> VB, LS1..LS4 -> LS, other settings -> V0, no setting = S-11).
``chrono`` after the b9f5707 judgement (decisions 19 and 2026-11-14): criteria_id C-7a / C-7b are C-7 open-loop
rows (rev4, counted as C-7); a V0 open-loop row without a ``v5_hydraulics`` block is normal (5.3, recorded);
OC5PROBE rows (``r4368.role`` probe) get no O-C5 main-row block (5.4, k procedure in ``oc5k``).
rev18 (3693a69c...) R18-1 / rev19 (7f87b8bb...) R19-8 / rev20 (615a8fbd...) R20-4 / rev21 (ecd70949...) R21-3: ``chrono`` also checks the rev16..rev21 seals (``CHRONO_SEALS``, S-1);
the other sub-commands are unchanged (their list is the R4 harness tool's).
R4 (436.8 R4 common block sha256 e451f067..., rules rev25 c0b778fd...; written by a third path-2 author, a new agent
run without the earlier authors' context, only from the R4 handoff for path 2-dyn): RD-2 every sub-command but
``chrono`` checks the original + rev1~rev25 (26 sheets, ``R4_SEALS_EXTRA``); RD-1 5 ``harness`` / ``anchors`` / ``jp``
need ``--expect-head <M4 full hash>`` = ``git rev-parse HEAD`` (else S-12, nothing judged); ``harness``: RD-9 ③-on
line / run count per bundle (0 in H-1 / H-3 / H-4 / H-6 / H-8 / H-9 / H-10 = S-8), RD-8 recorded-state J-P3 input
check of H-1 / H-3 / H-4 (``breach_reads`` not four integers >= 0, or a recorded VB pass without ``breach_reads``
= that line's J-P3 undecidable and the gate marker ``J-P3 입력 형식(RD-8)``), RD-7 stop S-6 list (columns and
notation of RD-7 3, family runs excluded), rev16 R16-5 key-source hash record of unchanged lines (P2-12, never
S-5), rev16 R16-10 2 (c) u6 family by the inner-key ground token, u3 screen files with ``results[]`` read;
``jp``: RD-11 (row set from the two ``batch.json`` cases, fixed 12 = else S-15; strict ``C2Event`` list; base-name
count; shadow lines per run id = 1 else "그림자 판독 불가"; no reuse value while a stop marker is present).
The ``chrono`` / ``oc5k`` / ``openloop`` / ``compare`` code paths are not changed in R4.
R4 B-1 (pre-run audit, user decision 127 (a)): ``harness`` reads the original result files that mix settings /
controllers with manifest kind ``by_setting`` (per line: run_v5 ``job.setting``, u6 b5 ``controller``); rules-5.1
per-kind counts H-1 V0 434 / VB 434 and H-4 IND 242 / IND_LAS 242 are counted over the bundle's files (S-15); outside
G-S a rules-5.1 bundle missing from the manifest is S-15.
R4 supplement 4 (sha de45d301..., user decision 128): u6 controller ABL vs tag ABL_LAS_K1 single match = S-3 (R16-3,
not S-2); H-4 per-kind 242 for C2 (VB) / ABL / IND / IND_LAS; manifest field ``part`` for the H-9 parts (main,
V0-sample, family-F; family-F raw runs read with format grid_json); outside G-S the table-4-2 input files
(``R4_INPUTS``: path, bundle, part, kind, format, per-file count, key sources) must all be in the manifest, exist, and
match (S-15), with no other file in a rules bundle.
R4 supplement 5-1 / 4-3 (user decision 129): ``harness`` reads the tag of a grid run (``grid_json``: H-9 grid,
V0 sample, family-F raw runs) only from ``results[i].controller_tag``; the run's own fields and its ``resume_k1`` block
are not read for the tag (the other ``resume_k1`` checks, 4.2 and the K1 classification, stay on the run).
rev26 (f6591836..., tool commit T26; a new path-2 author that has not read the 436.8 H-3 / H-4 outputs): R26-3
``harness`` reads a u6 stored line by its (``controller``, ``v5.controller_tag``) pair (``U6_PAIR_TAGS``, exact
strings): another pair, a missing field or another controller is S-2 (on those lines it replaces the earlier S-11 and
the R16-3 ABL S-3). ``--tag-mode {4368,imua}`` (default 4368, ``tag_matches``). RD-2: every sub-command checks
rev26 (``seals`` cell ``v5_resume_4368_rules_rev26.md``). B-5
``--data-root``: the D sites (manifest paths, stored / key sources, output relative paths, ``anchors`` v5 root, ``jp``
and Chrono result look-ups) use it; the W sites (seals, HEAD, 03_src, 02_params, tool scripts, Chrono rows manifest)
use ``--repo``. Without ``--data-root`` the behaviour is that of 932f1fb.
v5 paper A-type, P2A (``v5paper_imua_rules_draft_r11.md`` 3.3.1 [정의 A-1]..[A-8] + 3.3.3, a new path-2 author that
has not opened the path-1 code, outputs or branch): ``--tag-mode imua`` expects exactly ``<436.8 tag>_IMUA`` (the
bare tag is S-2; T26 also accepted it), checks every judged line / row's ``imu_sensor`` block against the expected
file cells (``harness_c2`` / ``harness_ind`` / ``chrono_c2``, JSON values, else S-2), judges only H-1 / H-3 / H-4
(``harness``, inputs = the 2.1 folders of ``--imua-ra``, ``imua-manifest`` writes that manifest) and C-5
(``chrono``), counts the [A-3] rows (0 = 판정 불가, other = S-15) and stops other bundles / sub-commands with
``A-4``. ``--allowed-src-changes`` is accepted and recorded only ([A-5]). With ``--tag-mode 4368`` (default) the
output is that of T26' 74c27846 (``test_p2a_imua.py`` compares the two).
P2A r14 (rules draft r14): block comparison = the [A-2] "JSON 값 같음" (``json_value_equal``: true != 1, 1 = 1.0);
sealed A-type inputs by path + sha ([A-6]: ``--imua-expected[-sha256]``, ``--imua-c5-manifest[-sha256]``,
``--allowed-src-changes-sha256``; missing / other sha = S-11, exit 2); imua ``chrono`` takes the rows list of
imua_c5_manifest.json, the tag and attributes of the 436.8 rows-manifest entry of the same case name, the L2b folder
``s8c_check.batch_dir/<--only>`` = the case-log runner line ([A-11]), and stops before any row when ``chrono_c2`` is
null; ``anchors`` under imua writes "해당 없음(A형)" ([A-12] (가)).
Author: dynamics-expert (path 2, user decision 2026-11-13). Written from the rule sentences, the appendix-A original rules they cite and the input key
facts handed over with the task. The path-1 tools (``resume4368_judge.py``, ``u3_judge_k1.py``,
``resume_k1_record.py``, the judging part of ``resume_k1_steps.py``) and every path-1 output were not
opened (rules 9.2).

Sub-commands (rules section in brackets):

  seal      rules / rev1 / appendix-A sha256 (S-1, A-2)
  harness   harness lines: tag (4.1, S-2), options and records (4.2, S-3, RV1-6 applicable,
            RV1-9), K1 classification (7.2, S-5, S-6), stored-hash check of unchanged lines (7.2),
            line counts (5.1 / RV1-2 / RV1-3 / RV1-12, S-15), missing keys (9.3)
  anchors   P-1 / P-2 bit predictions of H-1 against the RV1-5 anchors (S-7, S-5), appendix B sha
  chrono    Chrono rows: tag (4.1, RV1-10 a), forbidden argv / env (4.2), records (4.2, RV1-10 b),
            identity (6, S-4, S-12), K1 classification (7.2), start condition R_c (2, 7.4),
            departure + F_cyl recount from step_series.npz (9.1 C-8, 7.4), O-C5 stop (S-9, S-10),
            G-S key presence mode (11.2, RV1-10 f)
  oc5k      floor-scale procedure of 5.4 recomputed from probe start-condition keys (RV1-10 d, e)
  jp        J_P reuse reading (7.3) straight from controller_events.json and shadow_jp_b0.jsonl
  openloop  C-6 / C-7 values with the ``analyse`` definition of ``openloop_compare.py`` (9.1)
  compare   K-10 comparison of two finished JSON outputs (9.2)

Exit codes: 0 no stop and nothing failed or undecidable; 1 a fail, an undecidable item or a K-10
difference; 2 a stop condition (S-*) or a rules sha mismatch; 3 tool error. The last stdout line is a
JSON summary with ``out_sha256``. Only the stdlib and numpy are used (numpy only for npz files).
"""
from __future__ import annotations

import argparse
import ast
import datetime as _dt
import hashlib
import json
import math
import re
import sys
import traceback
from pathlib import Path

TOOL_NAME = "p2_4368.py"
TOOL_VERSION = "1"

RULES_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368_rules.md"
RULES_SHA = "9019b405b7a196f28a756e7ca91f443f6241a58bd8e1eee0361483066cb19524"
RULES_SEAL_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368_rules.sha256"
REV1_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368_rules_rev1.md"
REV1_SHA = "d9094fda104e25ac7eb7aea44d7c34d8215a839fc3771aa50b224d43082f02c7"
REV1_SEAL_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368_rules_rev1.sha256"
REV2_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368_rules_rev2.md"
REV2_SHA = "497e4614d6780c3201027b3946e3c21da05e2fefe9a3609436bc35ea664c3199"
REV2_SEAL_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368_rules_rev2.sha256"
REV3_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368_rules_rev3.md"
REV3_SHA = "dad8dfa68da7a988971f4d687706465289ec7dd95d09079c92215c64e5eae557"
REV3_SEAL_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368_rules_rev3.sha256"
REV4_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368_rules_rev4.md"
REV4_SHA = "7ea87a30b08a00263c597d42d3450dc56f68952e8d3205604cb2c5bab5dce14b"
REV4_SEAL_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368_rules_rev4.sha256"
REV5_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368_rules_rev5.md"
REV5_SHA = "452a8436c547e4da8d78205556cbb37633842d42cb98c18849cb883d827b3aca"
REV5_SEAL_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368_rules_rev5.sha256"
REV6_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368_rules_rev6.md"
REV6_SHA = "809e563971ea451aba7c9d0787c660bdcab1c495af39c513c8f158e09b4fe6c9"
REV6_SEAL_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368_rules_rev6.sha256"
REV7_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368_rules_rev7.md"
REV7_SHA = "e81f7d31779b0d69a140c9d90aa4684f3c9299e84aec6af06b13d48d58631502"
REV7_SEAL_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368_rules_rev7.sha256"
REV8_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368_rules_rev8.md"
REV8_SHA = "3ecafaaf33d84bb6f34a8cef5401771832a4999e4930f3644caff56eed640e56"
REV8_SEAL_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368_rules_rev8.sha256"
REV9_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368_rules_rev9.md"
REV9_SHA = "4cf7843ce469df511d7b99c7236f0b245afae9fb4ba5ad903e1c2da823a59a6d"
REV9_SEAL_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368_rules_rev9.sha256"
REV10_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368_rules_rev10.md"
REV10_SHA = "62a0bd8dd6644f78bf37d052e884061d8c14e1cc96e2babc72a6ac0618f12c29"
REV10_SEAL_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368_rules_rev10.sha256"
REV11_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368_rules_rev11.md"
REV11_SHA = "9bac452470faf74f921aa7474b3dabad781dac1ba6c3493aff998e69e430617f"
REV11_SEAL_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368_rules_rev11.sha256"
REV12_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368_rules_rev12.md"
REV12_SHA = "78f1f99b1bb27473d6e3317c58af195cc3b477829ca1439f390aeeaf32565140"
REV12_SEAL_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368_rules_rev12.sha256"
# rev26 RD-2 (rev26 2절): every sub-command also checks rev26 (raw sha, LF, no BOM, first token of the .sha256). It is
# not added to R4_SEALS_EXTRA, so the sheet -> sha maps (``r4_rev13_25_sha256``) stay as they were; a successful
# output shows it as the ``seals`` cell named ``REV26_SEAL_CELL``.
REV26_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368_rules_rev26.md"
REV26_SHA = "f6591836a205dd52c698bbb613dbe4d74bfdc4b5a318dcb0d7873e9bb02c3b73"
REV26_SEAL_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368_rules_rev26.sha256"
REV26_SEAL_CELL = "v5_resume_4368_rules_rev26.md"
# R4 RD-2 (R4 common block sha256 e451f067...): the R4 harness tools check the original + rev1~rev25 (26 sheets);
# rev13~rev25 are added here (raw sha = constant = first token of the same-folder .sha256, LF, no BOM). The
# ``chrono`` sub-command keeps its own list (original~rev12 + CHRONO_SEALS): it is not an R4 sub-command (RD-3 2).
R4_SEALS_EXTRA = tuple(
    ("06_analysis/02_control/verif_matrix/v5_resume_4368_rules_rev%d.md" % n, sha,
     "06_analysis/02_control/verif_matrix/v5_resume_4368_rules_rev%d.sha256" % n)
    for n, sha in (
        (13, "383bffc1f2d920dbba5b5a8c0871786a43e983d83e2d5c1e477718257f70973b"),
        (14, "baedeab499133214804167dede4c4674f9edba4e67bd711dd6418a561f60ac3f"),
        (15, "0162561c3866412f06ef3be0b3a62434e4a9ba5a37c9003be4df2f373af545ef"),
        (16, "b38991943a565a020488d1046dd6e0b5c71276cf925715fa5ba844d8819d0683"),
        (17, "9400660e2f228c3bdfaf26b1eb36cf08a753e7ebc49fbcdedc4a8ab4e0b92422"),
        (18, "3693a69c3f04eb6c5b26556ec5997d081e38f8f6fa6a581aee66ba512d122a9e"),
        (19, "7f87b8bb091d23c1bdcd2bf356b732a77bea12c4cfc4853d0ea58f7d239c92b2"),
        (20, "615a8fbd82f4ef93f1ca76b3fb4d5c24a2e602e63a997c7c56119fcc73fb5531"),
        (21, "ecd709495f203eae1769ae42e67b5ae5bf2fb457146b558c12e46d636ed03f9a"),
        (22, "a48a81f9a71091aab40f643d48ae65ba559a5c0c629e02ef3145745a095f9328"),
        (23, "fa72e1726f87f686093e36f2f3f489d5b135df6392de6aae7fe91b8739b56f97"),
        (24, "f475cf77bc610802aa36026394cbe8dbae74745c8889ac203b53a6430e1e1e15"),
        (25, "c0b778fd3f53996a2caed37e373975afea591b3c798784843cb9e7eeaac6f233"),
    ))
R4_BLOCK_SHA = "e451f067db9787c9a8a45b7fc2f3e711970a914b29bc089b37bd94414d259800"   # R4 common block (record)
R2_COMMIT = "b9f5707d7f3f7a26230b25f4edbc1fec587ca612"     # RD-1 5: git_at_start of the harness runs (rev16:40)
R4_CMDS = ("harness", "anchors", "jp")                      # R4 sub-commands: HEAD check (RD-1 5)
EXT_RULE_DOTTED = "two_pressure.extend_start_rule"     # rev8 R8-1b: one key of controller_settings
GRID_SPEC_PRESCRIBED = "rev. 67 (G1 / G2 / G7 reduced screen)"   # rev2 R2-7
GRID_EVENTS_PRESCRIBED = {"G4", "RE1bF", "FS24"}

_V5 = "06_analysis/03_hydraulic/coupled/v5/"
_VM = "06_analysis/02_control/verif_matrix/"
APPENDIX_A = {  # rules appendix A (full sha256)
    _V5 + "v5_criteria.md": "06ed0384fb942cfdf9ab481878ffd5f19d5faab4e6163aa986dcdda5156e080e",
    _V5 + "v5_criteria_rev1.md": "cbfac2b2de571500fbf5410dd5456bfa82d4a05cf25f21c76feb25fab1308fab",
    _V5 + "v5_criteria_rev2.md": "e120474b8ebd721e6edc4fec8eef811ce810006b8c489e38cecbb7ae5caeed77",
    _V5 + "v5_criteria_rev3.md": "7084da25c6129681086efc4fbc5afb315d7b4d424cbed123746ec32b4ea61ec2",
    _V5 + "v5_criteria_rev4.md": "642e96f9cfd20a9c2a016ed128a6ce7d584718e5728d6008640f8703a5acbd72",
    _V5 + "v5_criteria_rev5.md": "945f714660cd3ec7e749151bcd81b1f9da35b6001d7fd9c7e2cfeee21fcd320b",
    _V5 + "v5_criteria_rev6.md": "fd5117031ef460cf4c6aa74807b2e73de984b014abb89a952b593499841da39c",
    _V5 + "v5_criteria_rev7.md": "9ccde7a5a4128317ed832dd2f92cd2368280f18cefa6827f1b1731c6d4e9aab3",
    _V5 + "v5_criteria_rev8.md": "c6ec89f71c1d8de4c06000568c2e5978fd7f9fe58a53defea728f2f4886bb25f",
    _V5 + "v5_criteria_rev9.md": "3c50dda50ca6dca60177f26d91d86c009eeb4f9321f5ffd0c98ddc27cf62e981",
    _V5 + "v5_criteria_rev10.md": "bd65db24f68a6d4c3a8346447a0cbfdd89e97cd07f4b295237127c304174e182",
    _V5 + "v5_criteria_rev11.md": "ca6b5c95d8f544ff8ec5db2e1ec193d2b200df74c2e9c7decdb56b61757e2ecb",
    _V5 + "v5_criteria_rev12.md": "e02d63cc1290383ee85d9a1f3a20c6348224b60999cccaf8d587cf610c5f5eb2",
    _V5 + "v5_criteria_rev12a.md": "e171141dce180fbb48493b9b95503ff3577d16f17cc54061ce3ad6e9efd51458",
    _V5 + "v5_criteria_rev12b.md": "0d17f87e9532d558efcab9fa89648e2790ece9c7568a802fbaa4c7631824e75d",
    _VM + "d1_selection_rules.md": "51dea528e57fa0c4378cda110addb73da20339535e16189452af2d06b60736e9",
    _VM + "d1_selection_rules_rev1.md": "eb730bddae35e76bc2569503605dea714b066fa42de7bc7b98efdde3edb3e868",
    _VM + "u3_u6_rerun_rules.md": "8de318825764114ad14afcec362c87c1e01a2ad47195b8491b1c96056e1960b3",
    _VM + "u3_u6_rerun_rules_rev1.md": "2c5e69213b29fc930c478306676efc72b515d67af08634adab3eba2d05f5f15d",
    _VM + "u3_u6_rerun_rules_rev2.md": "be1584a4448d68a30c4fe9ec613d3d7b3cb0b47169c2f5eff72e9a9ca0776880",
    _VM + "u9_targeted_rules_rev1.md": "644005b706ba46cebba11b975ded474226cc4eab5030ee18e9f91dacd2d14587",
    _VM + "las_targeted_rules.md": "00b48fd834d81b9d499015f2d44380623e9fbcb2f1515913a8fd0589503eaf40",
    _VM + "las_targeted_rules_rev1.md": "0d5f59f8e4a09448b93e0cde42adb7d23c2f99f6b365809876efaa6212d27625",
    _VM + "las_targeted_rules_rev2.md": "6be736cb98cea34e4a606606b4009668bbc1470c8a7db23b6a119ef033c97960",
    _VM + "las_targeted_rules_rev3.md": "956f65c74e36eb8fe921dc6399b0d5f2f04099b7852380362351f658c9791cd1",
    _VM + "las_targeted_rules_rev4.md": "05fbde22009c10b74ddf0df071452a99631bb319c2f482df83be59adfad1de6d",
    _VM + "las_targeted_rules_rev4a.md": "3cbbfb5d8afda9075bf9631accf1b8bee4c1ee02edafa34a7869091175a73b15",
    _VM + "las_targeted_rules_rev4b.md": "add921e4978ef16abcc22dfc88dc25e51a770dc98d2d540526f48cf6ea7a6f3f",
    _VM + "las_targeted_rules_rev4c.md": "7e45993f667382f56aeb1b72bb5e7023ecfe3048a3723ac050cefc3b2a721417",
    _VM + "las_targeted_rules_rev5.md": "879d0e4d715b2e9f4e51257863fc259ccfe48105ca019299547d58dca24949b2",
    _VM + "las_k1_rules_adopt2.md": "fb3a5696f24385e81acc9c564500b5e5a0547db45a5335272e7d18400f1e68e8",
    _VM + "las_k1_rules_adopt_rev1.md": "730dbb3d30dffca6d652953c22b62563141beeee6af6f045d6b2cb59f60deb65",
    _VM + "las_p5r4_k1_judgement.md": "5e9fb33b7419d624d8dc305ad93121be090802cc5c85ea29fbc823e019fc9e2f",
    _VM + "v5_resume_4368_plan_draft.md": "141e4958f39b7c7470bb4c66003877f2af0c14c93300a705eb60988e2a04033d",
}
APPENDIX_B = {  # rev1 appendix B (relative to the v5 folder)
    "d1.jsonl": "9039b36a1a9c4ba5ed63528bb7384773018d4c7377dccbf76b18fbcfda86707f",
    "las/las_T1.jsonl": "3dee4f6b88e71654debd68b3ef5c5f1a9b01f1dba8fcd731d1355ec219d9a85b",
    "las/las_T2.jsonl": "2fe6a54aafdc0c3ffbf1991907ee4e1af85761e1bef2e25bef07dd52ab199efb",
    "las/k1/k1_YP.jsonl": "0d985d5624f0fbb0219ca50d1c839b7db639011d6c2ab14fa9d84cfd197fc2c3",
    "soil_defer/s2d_SC.jsonl": "70e91ec1234d56a918af1b4fc053c3175f0f14ab41e2b5f334890f7dc6cb08aa",
    "overlap_t_a.json": "39bc75cb3aa0b6678d75e9ce06aac39f34fcb3debff0fa872bf640ac6d7c77ce",
    "main.jsonl": "9ad749907c34c9e9efb77579a8ab6e3b1f86cdc32d36162c0029005ca545b29e",
    "dg3/dg3_v4_on.json": "5f912ca0d25d6dfe0114e05bf8c7a083fa542ad3de71e76c472e44a1a351167d",
    "dg3/off/dg3_off.json": "95b81f82d800ae3ccf0dd15e205f12ec4b8795a1dcb482e6e30ed41aa0cfd5ce",
    "noise_vb/r79_VB_L1L2L3.json": "d3c9bba1abd3c1fbc700a26527856e14f7754740192c55a404bc203ef8a763b9",
    "noise_v0/r79_V0_L1L2L3.json": "af6a7ae51abe4b9094db9b21cf49f8770861fb0ed91cb269effb6b2cab9b459a",
    "seedext/r79_VB_seedext.json": "6ddca3d5ce5dc6286c319de13d779bbb419df8fbee2bd13577d04b0f4c2d6f57",
    "seedext/r79_V0_seedext.json": "f2c01d65238cac50da57c26ca33541b9506ff50b14aee80d65f31e1378dabaa8",
    "grid_vb/grid_r67_main.json": "8ef4237dc7658559efa04ac07edc1641fe422cbb55e5fee902fbac94eac13ef7",
    "grid_vb/grid_r67_top.json": "498aa41199b2e4ed3467573c061ab2d6a182ffcd10871fe9bc7420989e6e6412",
    "grid_vb/grid_r69_bottom.json": "ee84750be278a2c284bf1fe614155240c0a4c2b564762862276a007afc9609e9",
    "grid_vb/grid_r69_top.json": "c132fd41f13b8033b25804fbc777408a5d1729f31348af34aadd7fd6dfaad325",
}

# --- numbers (rules 7.6, RV1-11) ---
F_MIN_N = 9414.589            # YAML control.F_min_cylinder_N (rules 2 / 7.4)
G_BAND_N = 2000.0             # F_min + 2000 N (7.4)
EPS_THR = 1e-9                # 7.6 threshold tolerance (unit of the value)
K10_REL = 1e-9                # 9.2 K-10 value tolerance
RC_LIMIT = 1.0                # R_c <= 1 (7.4, 5.4-9)
RC_PHI_DEG, RC_THETA_DEG = 4.4, 3.2   # SL-2 (rules 2)
OC5_TARGET, OC5_TOL, OC5_MAX_PROBES = 0.95, 0.02, 3   # 5.4 procedure values (assumption)
OC5_BASE_DEG = (2.3351, 1.5017)        # 5.4-8
OC5_K1 = {"C-8a": 0.9179, "C-8b": 0.8829}  # RV1-10 d
K_DECIMALS = 4                # RV1-10 d
PROBE_DURATION_S = 7.0        # RV1-10 e
SCM_THREADS = 4               # rules 6
DEPARTURE_FRACTION_W = 0.01   # P3a-2 departure rule (crawler normal < 0.01 W for 0.1 s)
DEPARTURE_HOLD_S = 0.1
TRANSIENT_WINDOW_S = 8.0      # P5r4 judgement 8.2 table window (departure + 8 s)

# --- tags (rules 4.1, RV1-3.2) ---
TAG_V0 = "final_C4G2_LAS_K1"
TAG_VB = "final_C4G2_P3_LAS_K1"
TAG_ABL = "ABL_LAS_K1"
TAG_IND = "IND"
TAG_IND_LAS = "IND_LAS"
TAG_C4OFF_V0 = "final_C4G2_K1"
TAG_C4OFF_VB = "final_C4G2_P3_K1"
KIND_TAG = {
    "V0": TAG_V0, "V0v": TAG_V0, "S6SEED": TAG_V0, "V3": TAG_V0, "H7": TAG_V0, "NOP3": TAG_V0,
    "VB": TAG_VB, "LS": TAG_VB, "H6": TAG_VB,
    "ABL": TAG_ABL, "IND": TAG_IND, "IND_LAS": TAG_IND_LAS,
    "C4OFF_V0": TAG_C4OFF_V0, "C4OFF_VB": TAG_C4OFF_VB,
}
KIND_P3 = {"VB": True, "LS": True, "H6": True, "C4OFF_VB": True, "V0": False, "V0v": False,
           "S6SEED": False, "V3": False, "H7": False, "NOP3": False, "C4OFF_V0": False,
           "ABL": None, "IND": None, "IND_LAS": None}
NO_K1_KINDS = {"IND", "IND_LAS"}   # RV1-6 addendum: applicable false is expected only here
# rev26 R26-3: a u6 stored line passes only when records[].controller is one of these four names and
# records[].v5.controller_tag is exactly the paired string; anything else is S-2 (no suffix stripping)
U6_PAIR_TAGS = {"C2": TAG_VB, "ABL": TAG_ABL, "IND": TAG_IND, "IND_LAS": TAG_IND_LAS}
# rev26 1.1 "모드": --tag-mode 4368 (default, the 436.8 re-judgement) or imua (TA only). v5 paper A-type rules draft
# r11 [정의 A-1] (P2A): under imua the expected tag is the 436.8 tag followed by exactly "_IMUA", nothing else. The
# mode is never written to the output as a key.
TAG_MODE_4368, TAG_MODE_IMUA = "4368", "imua"
TAG_MODES = (TAG_MODE_4368, TAG_MODE_IMUA)
IMUA_TAG_SUFFIX = "_IMUA"

# --- LAS-b preset (spec 436 settings table; 9 values; ABL: require_soil_response False) ---
LAS_PRESET = {"enable": True, "sum_on_fraction_W": 0.6, "light_leg_fraction_of_F_min": 3.5,
              "slow_mean_fraction": 0.16, "sum_off_fraction_W": 0.85, "off_periods": 5, "max_s": 1.5,
              "rho_on": 0.18, "require_soil_response": True}
LAS_EXTRA_ZERO = ("min_active_periods", "end_ramp_periods")   # P5r4 extras: must stay 0 under P0

# --- line counts (5.1 + RV1-2 / RV1-3 / RV1-12) ---
HARNESS_COUNTS = {"H-1": 868, "H-3": 2228, "H-4": 968, "H-5": 14, "H-6": 135, "H-7": 135,
                  "H-8": 3106, "H-9": 1676, "H-10": 440}
C2_FIXED = {"C2-03", "C2-07", "S-01", "S-02"}   # rules 5.2 C-2 fixed rows (rev2 R2-8)
CHRONO_COUNTS = {"C-1": (10, 10), "C-3": (2, 2), "C-4": (4, 4), "C-5": (35, 35), "C-6": (1, 1),
                 "C-7": (2, 2), "C-8a": (1, 1), "C-8b": (1, 1)}

# --- event names (exact, name.split(':', 1)) ---
EV_SKIP_ORDER = "INFO_LOC_FLAT_SOIL_MARGIN_SKIPPED:order"
EV_FLAT = "INFO_LOC_FLAT_SOIL_MARGIN"
EV_SOIL_START = "soil_mode_start"
EV_FAULT_STROKE_END = "FAULT_STROKE_END"

FORBIDDEN_TOKENS = {"K1on", "LASoff", "TCL", "P5r4"}   # 4.2 harness key tokens
CHRONO_FORBIDDEN_ARGV = {"--k1-order-gate", "--las-off", "--las-candidate", "--k1-forced-block",
                         "--k2", "--no-controller-check"}
SCM_FORBIDDEN_ARGV = {"--allow-mixed-hull"}
SCM_FORBIDDEN_ENV = ("OUTRIGGER_HULL_HOOK", "OUTRIGGER_HULL_HOOK_ALLOW_UNVALIDATED")
SHADOW_ENV = "OUTRIGGER_LOC_SHADOW"

SOIL_NAMES = {"G1", "G5", "J1", "J2", "S1", "S2"}
PATCH_TOKEN_RE = re.compile(r"@(FL|FR|RL|RR)(?![A-Za-z0-9])")   # ground patch / prescribed sinkage at a leg
RIGID_GROUPS_H1 = {"H-R-0", "H-R-A", "H-R-A-stop"}     # P-1 rigid 412 (264 + 144 + 4)

PRIORITY = {"stop": 4, "undecidable": 3, "fail": 2, "pass": 1}
MISSING = object()


# ----------------------------------------------------------------- helpers
def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def dig(d, path, default=MISSING):
    cur = d
    for part in path.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return default
    return cur


def first_path(d, paths):
    """(value, path) of the first existing path, else (MISSING, None)."""
    for p in paths:
        v = dig(d, p)
        if v is not MISSING:
            return v, p
    return MISSING, None


def num(x):
    if isinstance(x, bool) or x is None:
        return None
    if isinstance(x, (int, float)) and math.isfinite(float(x)):
        return float(x)
    return None


def fnum(x):
    """Number from a number or an argv string."""
    if isinstance(x, str):
        try:
            x = float(x)
        except ValueError:
            return None
    return num(x)


def t_ge(v, x):
    return v >= x - EPS_THR


def t_lt(v, x):
    return v < x - EPS_THR


def t_gt(v, x):
    return v > x + EPS_THR


def t_absle(v, c, e):
    return abs(v - c) <= e + EPS_THR


def same_value(a, b):
    """K-10 value equality (9.2)."""
    if isinstance(a, bool) or isinstance(b, bool) or a is None or b is None:
        return a is b or a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if not (math.isfinite(a) and math.isfinite(b)):
            return (math.isnan(a) and math.isnan(b)) or a == b
        return abs(a - b) <= K10_REL * max(1.0, abs(a), abs(b))
    return a == b


def combine(statuses):
    best = "pass"
    for s in statuses:
        if PRIORITY.get(s, 3) > PRIORITY[best]:
            best = s
    return best


def job_key(job):
    """run_v5 line key: the job without mask / t4h_dir, sorted JSON (input key fact)."""
    if not isinstance(job, dict):
        return None
    j = {k: v for k, v in job.items() if k not in ("mask", "t4h_dir")}
    return json.dumps(j, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def line_key(rec, controller=None):
    """Line key (input key fact): run_v5 job_key, else key / id / case; '|<controller>' if any."""
    if isinstance(rec.get("job"), dict):
        k = job_key(rec["job"])
    else:
        k = None
        for name in ("key", "id", "case"):
            if isinstance(rec.get(name), str):
                k = rec[name]
                break
    if k is not None:
        c = controller if controller is not None else rec.get("controller")
        if isinstance(c, str) and c:
            k = f"{k}|{c}"
    return k


def tokens(s):
    return [t for t in re.split(r"[|_#=:,+@ /]+", s) if t]


def iter_strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from iter_strings(k)
            yield from iter_strings(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from iter_strings(v)


def forbidden_tokens_in(obj):
    hit = set()
    for s in iter_strings(obj):
        for t in tokens(s):
            if t in FORBIDDEN_TOKENS:
                hit.add(t)
    return sorted(hit)


def event_name_split(name):
    base, _, suffix = name.partition(":")
    return base, suffix


_EV_RE = re.compile(r"^C2Event\(t_s=([^,]+), name=(.+)\)$")


def parse_c2event(s):
    """repr(C2Event) -> (t_s, name); None if the string is not in that form."""
    m = _EV_RE.match(s.strip())
    if not m:
        return None
    try:
        t = float(m.group(1))
        name = ast.literal_eval(m.group(2))
    except (ValueError, SyntaxError):
        return None
    if not isinstance(name, str):
        return None
    return t, name


def resolve_rc(crawler_attitude_deg):
    """SL-2 R_c = |phi_c|/4.4 + |theta_c|/3.2 (rules 2)."""
    if not isinstance(crawler_attitude_deg, (list, tuple)) or len(crawler_attitude_deg) != 2:
        return None
    a, b = num(crawler_attitude_deg[0]), num(crawler_attitude_deg[1])
    if a is None or b is None:
        return None
    return abs(a) / RC_PHI_DEG + abs(b) / RC_THETA_DEG


class Findings:
    """Stops, undecidable items and fails with their place."""

    def __init__(self):
        self.stops = []
        self.undecidable = []
        self.fails = []
        self.records = []

    def stop(self, code, where, why):
        self.stops.append({"code": code, "where": where, "why": why})

    def undec(self, where, why):
        self.undecidable.append({"where": where, "why": why})

    def fail(self, where, why):
        self.fails.append({"where": where, "why": why})

    def note(self, where, what):
        self.records.append({"where": where, "what": what})

    def status(self):
        if self.stops:
            return "stop"
        if self.undecidable:
            return "undecidable"
        if self.fails:
            return "fail"
        return "pass"

    def as_dict(self):
        return {"status": self.status(), "stops": self.stops, "undecidable": self.undecidable,
                "fails": self.fails, "records": self.records,
                "stop_codes": sorted({s["code"] for s in self.stops})}


# ----------------------------------------------------------------- seal (S-1, A-2)
def check_seals(repo, appendix=True, r4=True):
    """Rules + rev1 sha against the constants and the .sha256 files; appendix A sha.
    ``r4`` (default): also rev13~rev25 (R4 RD-2, 26 sheets). The ``chrono`` sub-command passes ``r4=False``.
    rev26 RD-2: rev26 is checked in both cases (item ``rules[REV26_REL]``)."""
    out = {"rules": {}, "appendix_a": {}, "ok": True}
    extra = (R4_SEALS_EXTRA if r4 else ()) + ((REV26_REL, REV26_SHA, REV26_SEAL_REL),)
    if r4:
        out["r4_seal_list"] = "original + rev1~rev25 (RD-2) + rev26 (rev26 RD-2)"
    for rel, want, seal in ((RULES_REL, RULES_SHA, RULES_SEAL_REL), (REV1_REL, REV1_SHA, REV1_SEAL_REL),
                            (REV2_REL, REV2_SHA, REV2_SEAL_REL), (REV3_REL, REV3_SHA, REV3_SEAL_REL),
                            (REV4_REL, REV4_SHA, REV4_SEAL_REL),
                            (REV5_REL, REV5_SHA, REV5_SEAL_REL), (REV6_REL, REV6_SHA, REV6_SEAL_REL),
                            (REV7_REL, REV7_SHA, REV7_SEAL_REL),
                            (REV8_REL, REV8_SHA, REV8_SEAL_REL),
                            (REV9_REL, REV9_SHA, REV9_SEAL_REL),
                            (REV10_REL, REV10_SHA, REV10_SEAL_REL),
                            (REV11_REL, REV11_SHA, REV11_SEAL_REL),
                            (REV12_REL, REV12_SHA, REV12_SEAL_REL)) + extra:   # sealed rules: raw sha only (R2-9, R9-8, R10-3, R11-7, R12-6, RD-2)
        p = repo / rel
        got = sha256_file(p) if p.is_file() else None
        sp = repo / seal
        seal_sha = None
        if sp.is_file():
            first = sp.read_text("utf-8").split()
            seal_sha = first[0].lower() if first else None
        raw = p.read_bytes() if p.is_file() else b""
        ok = got == want and seal_sha == want and not raw.startswith(b"\xef\xbb\xbf") and b"\r\n" not in raw
        out["rules"][rel] = {"sha256": got, "want": want, "seal_file_sha": seal_sha, "ok": ok}
        out["ok"] &= ok
    if appendix:
        for rel, want in APPENDIX_A.items():
            p = repo / rel
            got = sha256_file(p) if p.is_file() else None
            item = {"ok": got == want, "sha256": got}
            if got is not None and got != want:
                # a checkout with core.autocrlf turns LF into CRLF for files without '-text'; the
                # rules list the LF bytes. Accept an EOL-only difference and record it.
                lf = hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
                item["sha256_lf"] = lf
                if lf == want:          # rev2 R2-9: CRLF -> LF only; disclose raw and LF sha
                    item["ok"] = True
                    item["eol_only"] = True
                    item["note"] = "CRLF 변환만 다름"
                    out.setdefault("eol_only", []).append(rel)
            out["appendix_a"][rel] = item
            out["ok"] &= item["ok"]
    return out


# ----------------------------------------------------------------- R4 RD-1 5: HEAD of the judging checkout
_HEX40 = re.compile(r"^[0-9a-f]{40}$")


def git_head(repo):
    """``git rev-parse HEAD`` of ``repo`` (None if git fails)."""
    import subprocess   # noqa: PLC0415
    try:
        r = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True,
                           timeout=60, check=False)
    except (OSError, subprocess.SubprocessError):
        return None
    h = r.stdout.strip().lower()
    return h if r.returncode == 0 and _HEX40.match(h) else None


def head_check(repo, expect):
    """RD-1 5: the judging tool runs on the M4 checkout; ``expect`` must be the full 40-hex M4 hash and equal
    ``git rev-parse HEAD``. Returns dict(ok, expect, head, why); not ok = S-12 (the run is not judged)."""
    out = {"expect": expect, "head": None, "ok": False, "why": None}
    if not isinstance(expect, str) or not _HEX40.match(expect.lower()):
        out["why"] = "--expect-head must be the full 40-hex M4 commit (RD-1 5)"
        return out
    out["head"] = git_head(repo)
    if out["head"] is None:
        out["why"] = "git rev-parse HEAD failed"
    elif out["head"] != expect.lower():
        out["why"] = "HEAD differs from the expected M4 commit"
    else:
        out["ok"] = True
    return out


# ----------------------------------------------------------------- rev26: input root, tag mode, R26-3, seal cell
def data_root_of(args, repo):
    """rev26 2절 '입력 기준' (B-5): the root that relative result inputs are resolved against and that output
    relative paths are made from (D sites). ``--data-root`` when given, else ``repo`` (the 932f1fb behaviour).
    Seals, HEAD, 03_src, tool scripts and 02_params (W sites) always use ``repo``."""
    given = getattr(args, "data_root", None)
    return Path(given) if given else Path(repo)


def tag_mode_of(args):
    """rev26 1.1 "모드": ``--tag-mode`` value, ``4368`` when absent."""
    return getattr(args, "tag_mode", None) or TAG_MODE_4368


def tag_matches(tag, want, tag_mode=TAG_MODE_4368):
    """Expected-tag comparison: under ``--tag-mode 4368`` ``tag`` equals the 436.8 tag ``want`` exactly; under
    ``imua`` (v5 paper A-type rules draft r11 [정의 A-1], P2A) it equals ``want + "_IMUA"`` exactly and the bare
    436.8 tag is S-2 (the T26 reading, which also accepted the bare tag, is replaced). No suffix is stripped."""
    if not isinstance(tag, str) or not isinstance(want, str):
        return False
    if tag_mode == TAG_MODE_IMUA:
        return tag == want + IMUA_TAG_SUFFIX
    return tag == want


def u6_pair_check(rec, tag_mode=TAG_MODE_4368):
    """rev26 R26-3 on one u6 stored line: (ok, why). Reads only ``controller`` and ``v5.controller_tag`` of the line
    (never the file-head ``<controller>.controller_tag`` block). ok only when both are present, the controller is
    C2 / ABL / IND / IND_LAS and the tag is exactly its pair (``tag_matches``); everything else is S-2."""
    controller = rec.get("controller", MISSING) if isinstance(rec, dict) else MISSING
    tag = dig(rec, "v5.controller_tag") if isinstance(rec, dict) else MISSING
    if controller is MISSING or tag is MISSING:
        missing = [n for n, v in (("controller", controller), ("v5.controller_tag", tag)) if v is MISSING]
        return False, f"R26-3: {' and '.join(missing)} missing"
    want = U6_PAIR_TAGS.get(controller) if isinstance(controller, str) else None
    if want is None:
        return False, f"R26-3: controller {controller!r} is not C2 / ABL / IND / IND_LAS"
    if not tag_matches(tag, want, tag_mode):
        return False, f"R26-3: controller {controller!r} with tag {tag!r} (pair tag {want!r})"
    return True, None


def rev26_seal_cell(seals):
    """rev26 RD-2: the ``seals`` cell of a successful output (the rev26 item of ``check_seals``)."""
    return dict(seals["rules"][REV26_REL])


# ----------------------------------------------------------------- v5 paper A-type (rules draft r11, P2A)
# [정의 A-2] imu_sensor block cells of the sealed expected file (1.1): C2 / ABL harness lines, IND / IND_LAS
# harness lines, Chrono C-5 rows. The block of a line must equal its cell as JSON values (keys and values).
IMUA_EXPECTED_REL = "06_analysis/02_control/verif_matrix/v5paper_imua/imua_expected_imu_sensor.json"
IMUA_CELL_HARNESS_C2, IMUA_CELL_HARNESS_IND, IMUA_CELL_CHRONO = "harness_c2", "harness_ind", "chrono_c2"
IMUA_CELL_OF_KIND = {"V0": IMUA_CELL_HARNESS_C2, "VB": IMUA_CELL_HARNESS_C2, "ABL": IMUA_CELL_HARNESS_C2,
                     "IND": IMUA_CELL_HARNESS_IND, "IND_LAS": IMUA_CELL_HARNESS_IND}
# 2.2 table: where a line carries its block (D-1 run_v5 line top level, U-3 / U-6 records under v5)
IMUA_SENSOR_PATH = {"run_v5_jsonl": "imu_sensor", "u3_json": "v5.imu_sensor"}
IMUA_CHRONO_SENSOR_PATH = "controller_meta.imu_sensor"
# [정의 A-4]: the only bundles of imua mode (H-1 lines only, H-3, H-4 + IND_LAS record column, C-5)
IMUA_HARNESS_BUNDLES = ("H-1", "H-3", "H-4")
IMUA_CHRONO_CRITERIA = ("C-5",)
# [정의 A-3]: judged rows of imua mode (H-4: 726 judged + the IND_LAS record column 242 = the 968 lines of 5.1)
IMUA_JUDGED_ROWS = {"H-1": 868, "H-3": 2228, "H-4": 726, "C-5": 35}
IMUA_RECORD_ROWS = {"H-4": 242}
IMUA_SCOPE_CODE = "A-4"            # stop code: a bundle / sub-command outside the imua scope ([정의 A-4])
# 2.1 output name table: A-type result folders of the run commit RA (first 7 hex of RA)
IMUA_RUN_DIR = "06_analysis/02_control/verif_matrix/v5paper_imua/run_{ra7}/"     # H-1 h1_d1.jsonl
IMUA_RERUN_DIR = "06_analysis/02_control/v5_rerun/imua_{ra7}/"                    # H-3 18 + H-4 4 files
IMUA_SCOPE_CMDS = ("harness", "chrono", "seal", "compare", "imua-manifest")      # sub-commands with an imua meaning


def imua_input_table(ra):
    """2.1 table: the A-type harness input files of the run commit ``ra`` with the 436.8 per-file fields (bundle,
    part, kind, format, count) of the supplement-4 table; only the folder differs (``run_<RA7>/``,
    ``v5_rerun/imua_<RA7>/``). Raises ValueError unless ``ra`` is a 40-hex commit."""
    if not isinstance(ra, str) or not _HEX40.match(ra.lower()):
        raise ValueError(f"--imua-ra must be the full 40-hex A-type run commit RA, got {ra!r}")
    ra7 = ra.lower()[:7]
    table = {}
    for rel, want in R4_INPUTS.items():
        if want["bundle"] not in IMUA_HARNESS_BUNDLES:
            continue
        name = rel.rsplit("/", 1)[1]
        folder = (IMUA_RUN_DIR if rel.startswith(_RK) else IMUA_RERUN_DIR).format(ra7=ra7)
        table[folder + name] = dict(want, path=folder + name)
    return table


def imua_expected_path(args, data_root):
    """``--imua-expected`` when given, else ``<data root>/`` + IMUA_EXPECTED_REL (2.1 table: the sealed file sits in
    the main checkout's ``v5paper_imua/`` folder; its W / D place is an open question of the P2A report)."""
    given = getattr(args, "imua_expected", None)
    return Path(given) if given else Path(data_root) / IMUA_EXPECTED_REL


def load_imua_expected(path):
    """The three cells of the expected imu_sensor file: (cells, record). A cell that is absent or not a JSON object
    is None (a line compared with it is S-11: the expected file cannot judge it)."""
    p = Path(path)
    rec = {"path": str(p), "sha256": sha256_file(p) if p.is_file() else None, "cells": {}}
    if not p.is_file():
        rec["error"] = "expected imu_sensor file missing"
        return {}, rec
    doc = json.loads(p.read_text("utf-8"))
    cells = {}
    for name in (IMUA_CELL_HARNESS_C2, IMUA_CELL_HARNESS_IND, IMUA_CELL_CHRONO):
        v = doc.get(name) if isinstance(doc, dict) else None
        cells[name] = v if isinstance(v, dict) else None
        rec["cells"][name] = "object" if isinstance(v, dict) else ("absent" if v is None else type(v).__name__)
    return cells, rec


def json_kind(v):
    """[정의 A-2] JSON type of a value read by ``json``: object, array, string, number, boolean or null (a Python
    bool is a boolean, never a number)."""
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "boolean"
    if isinstance(v, (int, float)):
        return "number"
    if isinstance(v, str):
        return "string"
    if isinstance(v, (list, tuple)):
        return "array"
    if isinstance(v, dict):
        return "object"
    return "other"


def json_value_equal(a, b):
    """[정의 A-2] "JSON 값 같음": same JSON type and: objects have the same key set and equal values per key (order
    free); arrays have the same length and equal values per place; strings are the same string; numbers are equal
    as numbers (1 and 1.0 equal); booleans only equal booleans (true and 1 differ); null only equals null."""
    ka, kb = json_kind(a), json_kind(b)
    if ka != kb or ka == "other":
        return False
    if ka == "object":
        return set(a) == set(b) and all(json_value_equal(a[k], b[k]) for k in a)
    if ka == "array":
        return len(a) == len(b) and all(json_value_equal(x, y) for x, y in zip(a, b, strict=True))
    return a == b


def imu_sensor_check(block, cells, cell_name):
    """[정의 A-2] on one line / row: (code, why) with code None when the block equals its cell by
    ``json_value_equal``, "S-2" when the block is absent or differs, "S-11" when the cell of the expected file is
    missing (for ``chrono_c2`` the chrono sub-command stops before any row, input error)."""
    want = cells.get(cell_name)
    if want is None:
        return "S-11", f"[정의 A-2]: expected cell {cell_name!r} missing in the expected imu_sensor file"
    if block is MISSING or block is None:
        return "S-2", "[정의 A-2]: imu_sensor block missing"
    if not isinstance(block, dict):
        return "S-2", f"[정의 A-2]: imu_sensor is {type(block).__name__}, not an object"
    if not json_value_equal(block, want):
        keys = sorted(k for k in set(block) | set(want)
                      if not json_value_equal(block.get(k, MISSING), want.get(k, MISSING)))
        return "S-2", f"[정의 A-2]: imu_sensor differs from {cell_name!r} in keys {keys}"
    return None, None


# ----------------------------------------------------------------- [정의 A-6] sealed A-type inputs (path + sha)
SEALED_INPUTS = (("imua_expected", "imua_expected_sha256"), ("imua_c5_manifest", "imua_c5_manifest_sha256"),
                 ("allowed_src_changes", "allowed_src_changes_sha256"))


def allowed_sha_problem(args):
    """[정의 A-6] for the HEAD-only tools: ``--allowed-src-changes-sha256`` given and the list file has another raw
    sha256 (or is missing) -> the problem text (input error, exit 2), else None."""
    want = getattr(args, "allowed_src_changes_sha256", None)
    if want is None:
        return None
    path = getattr(args, "allowed_src_changes", None)
    p = Path(path) if path else None
    got = sha256_file(p) if p is not None and p.is_file() else None
    return None if got == want.lower() else f"allowed_src_changes sha256 {got} != sealed {want}"


IMUA_REQUIRED_INPUTS = {"harness": ("imua_expected",), "chrono": ("imua_expected", "imua_c5_manifest")}


def sealed_input_problems(args, required=()):
    """[정의 A-6]: every sealed input given with its sha must have that raw sha256 (else an input error, exit 2). An
    A-type input given in imua mode without its sha is an input error too, and so is a ``required`` input that is
    not given; the allowed list may come without a sha (the J-2 / J-2c runners check it themselves). Returns
    (problems, record)."""
    problems, record = [], {}
    imua = tag_mode_of(args) == TAG_MODE_IMUA
    for path_name, sha_name in SEALED_INPUTS:
        path, want = getattr(args, path_name, None), getattr(args, sha_name, None)
        if path is None and want is None:
            if path_name in required:
                problems.append(f"--{path_name.replace('_', '-')} and its sha256 are required ([정의 A-6])")
            continue
        p = Path(path) if path else None
        got = sha256_file(p) if p is not None and p.is_file() else None
        record[path_name] = {"path": str(p) if p else None, "sha256": got, "want": want}
        if p is None:
            problems.append(f"--{sha_name.replace('_', '-')} without its file argument")
        elif got is None:
            problems.append(f"{path_name}: file missing {p}")
        elif want is not None and got != want.lower():
            problems.append(f"{path_name}: sha256 {got} != sealed {want}")
        elif want is None and imua and path_name != "allowed_src_changes":
            problems.append(f"{path_name}: sealed sha256 not given ([정의 A-6])")
    return problems, record


def allowed_src_record(path):
    """[정의 A-5]: path 2 tools only check HEAD, so ``--allowed-src-changes`` is accepted and recorded (stdout summary;
    the argument pair is in ``argv``). Record: path, sha256, line count and whether the file has the A-5 form (UTF-8,
    LF, one POSIX path per line, sorted, no empty line, final LF). Never a stop."""
    if path is None:
        return None
    p = Path(path)
    rec = {"path": str(p), "exists": p.is_file(), "sha256": None, "n_paths": None, "form_ok": None}
    if not p.is_file():
        return rec
    raw = p.read_bytes()
    rec["sha256"] = hashlib.sha256(raw).hexdigest()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        rec["form_ok"] = False
        return rec
    lines = text.split("\n")
    body = lines[:-1] if text.endswith("\n") else lines
    rec["n_paths"] = len(body)
    rec["form_ok"] = (text.endswith("\n") and "\r" not in text and not raw.startswith(b"\xef\xbb\xbf")
                      and all(x and "\\" not in x and x == x.strip() for x in body) and body == sorted(body))
    return rec


# ----------------------------------------------------------------- tag ③ judgement (4.1)
def load_is_extend_start(repo):
    """``v5_options.is_extend_start_tag`` (rules 4.1: the only allowed ③ judgement)."""
    src = repo / "03_src"
    mod_path = src / "outrigger_sim" / "hydraulics" / "v5_options.py"
    info = {"path": str(mod_path), "sha256": sha256_file(mod_path) if mod_path.is_file() else None}
    try:
        if str(src) not in sys.path:
            sys.path.insert(0, str(src))
        from outrigger_sim.hydraulics import v5_options  # noqa: PLC0415
        info["loaded"] = True
        return v5_options.is_extend_start_tag, info
    except Exception as exc:  # noqa: BLE001
        info["loaded"] = False
        info["error"] = repr(exc)
        return None, info


# ----------------------------------------------------------------- K1 classification (7.2)
def classify_k1(las, order_gate, skipped_count, family, where, fnd, las_absent_ok=False, s6_stop=True):
    """Classification of one line / row from its LAS-b and order-gate blocks.

    ``las``: liftoff_approach_slow dict (MISSING if absent); ``order_gate``: slope_clearance_margin
    .order_gate dict; ``skipped_count``: count of INFO_LOC_FLAT_SOIL_MARGIN_SKIPPED:order (None =
    unreadable); ``las_absent_ok``: C-4 off arm (RV1-10 b 'LAS none')."""
    res = {"class": None, "las_started": None, "blocked": None, "would_block_any": None,
           "would_block_without_r4_due": None, "skipped_order": skipped_count, "family": family}
    if las is MISSING or not isinstance(las, dict):
        if las_absent_ok:
            las_started = False
            res["las"] = "none"
        else:
            fnd.undec(where, "liftoff_approach_slow block missing (9.3)")
            return res
    elif las_absent_ok:
        las_started = False
        res["las"] = "none"
        if las.get("enable") is True or dig(las, "settings.enable") is True:
            fnd.stop("S-3", where, "C-4 off arm with LAS-b enabled")
    else:
        las_started = las.get("start_s") is not None   # key absent = never started (input fact)
    res["las_started"] = las_started
    if not isinstance(order_gate, dict):
        fnd.undec(where, "slope_clearance_margin.order_gate missing (9.3)")
        return res
    if order_gate.get("enabled") is not True:
        fnd.stop("S-3", where, f"order_gate.enabled = {order_gate.get('enabled')!r} (gate-on run expected)")
    decisions = order_gate.get("decisions")
    if not isinstance(decisions, list):
        fnd.undec(where, "order_gate.decisions missing (9.3)")
        return res
    blocked = 0
    wb_any = False
    wb_no_due = 0
    for i, d in enumerate(decisions):
        if not isinstance(d, dict) or "would_block" not in d or "r4_due_without_gate" not in d:
            fnd.undec(where, f"decision {i} lacks would_block / r4_due_without_gate (9.3)")
            return res
        wb = d.get("would_block") is True
        due = d.get("r4_due_without_gate") is True
        if wb:
            wb_any = True
            if due:
                blocked += 1
            else:
                wb_no_due += 1
        if wb and d.get("applied") is True:
            fnd.stop("S-5", where, f"decision {i}: applied and would_block both true")
        if d.get("applied") is True and not due:
            fnd.stop("S-5", where, f"decision {i}: applied without r4_due_without_gate (record conflict, R2-1)")
    res.update(blocked=blocked, would_block_any=wb_any, would_block_without_r4_due=wb_no_due,
               n_decisions=len(decisions))
    if skipped_count is None:
        fnd.undec(where, "INFO_LOC_FLAT_SOIL_MARGIN_SKIPPED:order count unreadable (9.3)")
    elif skipped_count != blocked:
        fnd.stop("S-5", where, f"_SKIPPED:order count {skipped_count} != blocked decisions {blocked}")
    if wb_no_due:
        # rev2 R2-1: record conflict -> the line is undecidable and the bundle stops with S-5
        fnd.undec(where, f"{wb_no_due} decision(s) would_block without r4_due_without_gate (record conflict)")
        fnd.stop("S-5", where, "would_block without r4_due_without_gate (record conflict, R2-1)")
        res["class"] = "record_conflict"
        return res
    prefix = "las_none_" if las_absent_ok else ""
    if blocked == 0 and not las_started:
        res["class"] = prefix + "unchanged"
    elif blocked == 0 and las_started:
        res["class"] = "las"
    elif blocked > 0 and not las_started:
        res["class"] = prefix + "k1_block"
    else:
        res["class"] = "both"
    if blocked > 0 and family in ("uniform", "unresolved"):
        if s6_stop:
            fnd.stop("S-6", where, f"K1 block on a {family} soft-ground line (7.2 / RV1-6)")
        else:   # R4 RD-7 1: family runs are not in the stop S-6 list (decision 122 1); recorded only
            fnd.note(where, f"K1 block on a {family} soft-ground family run (not in the stop S-6 list, RD-7 1)")
    return res


# ----------------------------------------------------------------- ground family (7.2, RV1-6)
def family_from_tokens(strings):
    """rigid / patch / uniform / unresolved from key and ground strings (path-2 rule, RV1-6:
    independent of the path-1 family table)."""
    toks = []
    for s in strings:
        if isinstance(s, str):
            parts = [p for p in s.split("|") if p]
            toks.extend(parts)
    if any(PATCH_TOKEN_RE.search(t) for t in toks):
        # patch (soil@leg, rigid+soil@leg) or prescribed sinkage (c-mid@leg). R4: the '@' must name a leg; slope
        # scale tokens such as 'roll_pos@k0.5' / 'nose_down@k0.875' are not ground tokens (the earlier sheet read
        # any '@' as a patch, which took uniform-soil slope lines out of the S-6 check)
        return "patch"
    if any(t == "rigid" for t in toks):
        return "rigid"
    if any(t in SOIL_NAMES for t in toks):
        return "uniform"
    return "unresolved"


def family_d1(job):
    d1 = job.get("d1") if isinstance(job, dict) else None
    if not isinstance(d1, dict):
        return None
    base, pl, ps, sink = d1.get("base"), d1.get("patch_leg"), d1.get("patch_soil"), d1.get("sink")
    if pl not in (None, "", []) or ps not in (None, "", []) or sink not in (None, "", [], {}):
        return "patch"
    if base == "rigid":
        return "rigid"
    if isinstance(base, str) and base in SOIL_NAMES:
        return "uniform"
    return family_from_tokens([d1.get("key")])


def family_grid(run, file_meta):
    """rev2 R2-7: grid (r67 / r69) runs: meta.spec + run event only, never the key string."""
    spec = file_meta.get("spec") if isinstance(file_meta, dict) else None
    if spec == GRID_SPEC_PRESCRIBED and run.get("event") in GRID_EVENTS_PRESCRIBED:
        return "patch"
    return "unresolved"          # treated as uniform soft (S-6 on a K1 block)


def family_harness(rec, fmt, parent=None, file_meta=None, name=None):
    if fmt == "grid_json":
        return family_grid(rec, file_meta or {})
    if fmt == "u3_json" and isinstance(name, str) and name.startswith("u6_"):
        return family_u6(rec.get("src"))       # rev16 R16-10 2 (c), R4 supplement 2-7: inner key = src
    if fmt == "run_v5_jsonl":
        f = family_d1(rec.get("job"))
        if f is not None:
            return f
        return family_from_tokens([dig(rec, "job.key", None), rec.get("key")])
    strings = []
    for src in (rec, parent or {}):
        for name in ("base", "key", "id", "soil", "soil_model"):
            v = src.get(name)
            if isinstance(v, str):
                strings.append(v)
    return family_from_tokens(strings)


def family_chrono(res, engine):
    if engine in ("L2b", "L1-R"):
        return "rigid"
    args = res.get("args", {}) if isinstance(res.get("args"), dict) else {}
    if args.get("rigid_base") not in (None, "", "none"):
        return "patch"           # mixed: rigid floor + soft patch (C-4, C-8)
    if args.get("soil_patch") not in (None, "", "none") or dig(res, "meta.soil_patch.leg", None) not in (None, ""):
        return "patch"
    if isinstance(args.get("soil"), str) and args.get("soil"):
        return "uniform"
    return "unresolved"


# ----------------------------------------------------------------- record checks (4.2)
def check_las_settings(settings, where, fnd, abl=False):
    if not isinstance(settings, dict):
        fnd.stop("S-3", where, "liftoff_approach_slow.settings missing (4.2 record check)")
        return False
    ok = True
    want = dict(LAS_PRESET)
    if abl:
        want["require_soil_response"] = False
    for k, v in want.items():
        if k not in settings:
            fnd.stop("S-3", where, f"liftoff_approach_slow.settings.{k} missing")
            ok = False
        elif not same_value(settings[k], v) or isinstance(settings[k], bool) != isinstance(v, bool):
            fnd.stop("S-3", where, f"liftoff_approach_slow.settings.{k} = {settings[k]!r} (preset {v!r})")
            ok = False
    for k in LAS_EXTRA_ZERO:
        if k in settings and not same_value(settings[k], 0):
            fnd.stop("S-3", where, f"liftoff_approach_slow.settings.{k} = {settings[k]!r} (P0 preset: 0)")
            ok = False
    extra = sorted(set(settings) - set(want) - set(LAS_EXTRA_ZERO))
    if extra:
        fnd.note(where, f"liftoff_approach_slow.settings extra keys {extra}")
    return ok


# ----------------------------------------------------------------- harness
def harness_records(path, fmt):
    """Yield (rec, parent, index_label) of one harness output file."""
    p = Path(path)
    if fmt == "run_v5_jsonl":
        with open(p, encoding="utf-8") as f:
            for i, line in enumerate(f):     # RD-7 3: physical line number, from 1, blank lines counted
                line = line.strip()
                if line:
                    yield json.loads(line), None, f"line {i + 1}"
        return
    data = json.loads(p.read_text("utf-8"))
    if fmt == "u3_json":
        # wrapper files carry records[]; screen files (study C, D) carry results[] (R4: both read)
        cont = "records" if isinstance(data.get("records"), list) else "results"
        for i, r in enumerate(data.get(cont) or []):
            yield r, data, f"{cont}[{i}]"
    elif fmt == "r79_json":
        for i, r in enumerate(data.get("results", [])):
            yield r, data, f"results[{i}]"
    elif fmt == "grid_json":
        for i, r in enumerate(data.get("results", [])):
            for j, run in enumerate(r.get("runs", [])):
                yield run, r, f"results[{i}].runs[{j}]"
    else:
        raise ValueError(f"unknown format {fmt}")


RESUME_PATHS = {"run_v5_jsonl": ("resume_k1",), "u3_json": ("v5.resume_k1", "resume_k1"),
                "r79_json": ("resume_k1",), "grid_json": ("resume_k1",)}
TAG_PATHS = ("controller_tag", "v5.controller_tag", "v5_hydraulics.controller_tag", "resume_k1.controller_tag")
HASH_PATHS = ("commands_sha256", "v5.commands_sha256", "r79.commands_sha256")


def harness_key(rec, parent, fmt, label):
    if fmt == "grid_json":
        pk = parent.get("key") if isinstance(parent, dict) else None
        k = rec.get("key") or rec.get("id") or rec.get("case")
        if not k:
            k = f"{pk}|{label.split('.')[-1]}" if pk else None
        return k
    return line_key(rec)


def skipped_count_harness(rec, rk):
    """Count of INFO_LOC_FLAT_SOIL_MARGIN_SKIPPED:order: raw event list first, then the line's
    event-name counts, then the resume_k1 event_counts (source recorded)."""
    evs = rec.get("events")
    if isinstance(evs, list) and evs:
        n = 0
        ok = True
        for e in evs:
            name = e if isinstance(e, str) else (e.get("name") if isinstance(e, dict) else None)
            if name is None:
                ok = False
                break
            if name == EV_SKIP_ORDER:
                n += 1
        if ok:
            return n, "events"
    names = rec.get("event_names")
    if isinstance(names, dict):
        v = names.get(EV_SKIP_ORDER)
        if v is None:
            v = names.get(EV_SKIP_ORDER.split(":")[0])
        return int(v or 0), "event_names"
    v = dig(rk, "event_counts.flat_soil_margin_skipped_order", None) if isinstance(rk, dict) else None
    if isinstance(v, int):
        return v, "resume_k1.event_counts"
    return None, None


# ----------------------------------------------------------------- R4 harness layer (RD-4, RD-7, RD-8, RD-9)
EBC_PATHS = ("hydraulics_record.extend_bound_check", "v5.hydraulics_record.extend_bound_check")   # RD-7 3
JP3_RECORDED_PATHS = ("d1.j_p3", "v5.j_p3")        # RD-8: recorded J-P3 state (h1_d1 lines, u3 / u6 items)
RD8_BUNDLES = ("H-1", "H-3", "H-4")                # J-P3 judged from the recorded state (RD-8)
RD8_MARKER = "J-P3 입력 형식(RD-8)"
RD9_BUNDLES = ("H-1", "H-3", "H-4", "H-6", "H-8", "H-9", "H-10")   # VB (③ on) lines in the bundle definition
S6_LIST_BUNDLES = ("H-1", "H-3", "H-4", "H-5", "H-6", "H-7", "H-8", "H-9", "H-10")   # RD-7 1 (decision 122 1)
FAMILY_KO = {"rigid": "강체", "patch": "패치·처방 침하", "uniform": "균일 연약", "unresolved": "균일 연약"}
RUN_V5_KEY_CASE = ("h5_u9_v0.jsonl", "h9_stage1.jsonl", "h10_reuse_rerun.jsonl")
R79_NAMES = ("h6_dg3_v4on.json", "h7_dg3_off.json", "h8_noise_VB.json", "h8_noise_V0.json", "h8_seedext_VB.json",
             "h8_seedext_V0.json", "h9_family_F_VB.json", "h9_family_F_V0.json")
FAMILY_RUN_PREFIX = "h9_family_F"                  # RD-7 1: family runs are in no RD-7 list and no RD-9 count


def breach_reads_format(br):
    """RD-8: ``breach_reads`` is a list of exactly four JSON integers >= 0 (FL, FR, RL, RR); bool is not an
    integer here. Returns (ok, why)."""
    if not isinstance(br, list):
        return False, f"breach_reads is {type(br).__name__}, not a list"
    if len(br) != 4:
        return False, f"breach_reads has {len(br)} elements (4 required)"
    for i, x in enumerate(br):
        if isinstance(x, bool) or not isinstance(x, int):
            return False, f"breach_reads[{i}] = {x!r} is not an integer"
        if x < 0:
            return False, f"breach_reads[{i}] = {x} < 0"
    return True, None


def breach_reads_input(rec):
    """RD-8 / RD-7 3 reading of one line, item or run: dict(present, ok, why, value, mismatch). ``present`` = the
    input field ``extend_bound_check`` (``hydraulics_record``, u3 / u6 items under ``v5.``) has a non-null
    ``breach_reads``; ``mismatch`` = a top-level ``extend_bound_check.breach_reads`` differs (J-P3 undecidable)."""
    ebc, _p = first_path(rec, EBC_PATHS)
    out = {"present": False, "ok": None, "why": None, "value": None, "mismatch": False}
    if not isinstance(ebc, dict) or ebc.get("breach_reads") is None:
        return out
    br = ebc["breach_reads"]
    out.update(present=True, value=br)
    out["ok"], out["why"] = breach_reads_format(br)
    top = rec.get("extend_bound_check")
    if isinstance(top, dict) and "breach_reads" in top and top.get("breach_reads") != br:
        out["mismatch"] = True
    return out


def rel_posix(path, root):
    """RD-7 3: result file relative to ``root`` (the data root, rev26 B-5; the repository root by default) with '/'
    separators; a path outside it stays absolute."""
    try:
        return Path(path).resolve().relative_to(Path(root).resolve()).as_posix()
    except ValueError:
        return Path(path).as_posix()


def rd7_key_setting(rec, parent, fmt, name):
    """RD-7 3 key and setting fields by file form (``None`` when the form is not in the table or the field is
    absent)."""
    def s(v):
        return v if v is not MISSING else None
    if fmt == "run_v5_jsonl":
        if name == "h1_d1.jsonl":
            return s(dig(rec, "job.d1.key")), s(dig(rec, "job.setting"))
        if name in RUN_V5_KEY_CASE:
            return s(dig(rec, "job.case")), s(dig(rec, "job.setting"))
        return None, None
    if fmt in ("r79_json", "grid_json"):
        if name in R79_NAMES or (fmt == "grid_json" and name.startswith("grid_")):
            src = parent if (fmt == "grid_json" and isinstance(parent, dict)) else rec
            return s(dig(src, "key")), s(dig(src, "v5_setting"))
        return None, None
    if fmt == "u3_json":
        if name.startswith("u6_"):
            return s(dig(rec, "case")), s(dig(rec, "v5.v5_setting"))
        if name.startswith("u3_"):
            k = rec.get("key")
            if k is None:
                k = rec.get("id") if isinstance(rec.get("id"), str) else None
            return k, s(dig(rec, "v5.v5_setting"))
    return None, None


def family_u6(src):
    """rev16 R16-10 2 (c) with R4 supplement 2-7: a u6 b5 record is classified by the ground token of its inner
    key, which is the record's ``src`` field (``H1|J1|B|top|flat``, ``g6|G1+J1@RR|top|Fs4``, ``g6r|rigid+J1@FL|...``).
    ``+<soil>@<leg>`` = patch, ``rigid`` = rigid, a soil token alone = uniform; no ground token = unresolved
    (treated as uniform, RV1-6). The main-file ``case`` (``A1-J1``) is a case name, never read."""
    if not isinstance(src, str) or not src:
        return "unresolved"
    toks = [t for t in src.split("|") if t]
    if any(PATCH_TOKEN_RE.search(t) for t in toks):
        return "patch"
    if any(t == "rigid" for t in toks):
        return "rigid"
    if any(t in SOIL_NAMES for t in toks):
        return "uniform"
    return "unresolved"


def norm_key(k):
    """Key of a key-source line: a leading ``cand=<x>#`` is not part of the key (rev3 R3-D1 reading)."""
    if isinstance(k, str) and k.startswith("cand=") and "#" in k:
        return k.split("#", 1)[1]
    return k


def key_source_index(path, fmt, data_root):
    """rev16 R16-5 2 (P2-12): key -> list of ``base.commands_sha256`` (None = no stored hash) of a key source;
    a relative path is under the data root (rev26 B-5)."""
    p = Path(path)
    if not p.is_absolute():
        p = Path(data_root) / p
    idx = {}
    for rec, par, lab in harness_records(p, fmt):
        if "error" in rec:
            continue
        k = norm_key(harness_key(rec, par, fmt, lab))
        h = dig(rec, "base.commands_sha256", None)
        idx.setdefault(k, []).append(h if isinstance(h, str) and h else None)
    return idx, str(p), sha256_file(p)


GS_BUNDLE_PREFIX = "GS-"      # harness --gs: bundle names GS-H-n, rules-5.1 line counts (S-15) skipped
KIND_AUTO = "auto"            # harness --gs: per-line kind from job.setting (run_v5_jsonl)
_EXT_SETTINGS = ("VB",) + ("LS1", "LS2", "LS3", "LS4")


def auto_kind(rec):
    """--gs per-line kind of a run_v5 line: VB -> VB, LS1..LS4 -> LS (③ tag), any other setting -> V0
    (non-③ tag, rules 4.1: V1..V8, V0v, L1, L2 ... read the V0 tag), no setting -> None."""
    st = dig(rec, "job.setting", None)
    if not isinstance(st, str) or not st:
        return None
    if st == "VB":
        return "VB"
    return "LS" if st in _EXT_SETTINGS else "V0"


# R4 B-1 (user decision 127 (a)): the original result files mixing settings / controllers are read as they are;
# manifest kind "by_setting" resolves the kind of each line from its definition field (never from its tag, which is
# then checked against the kind, 4.1 / S-2): run_v5 lines by ``job.setting`` (as ``auto_kind``), u6 b5 records by
# ``controller`` (C2 = VB kind ③ on, ABL, IND). Missing / unknown field = S-11 for that line.
KIND_BY_SETTING = "by_setting"
U6_CONTROLLER_KIND = {"C2": "VB", "ABL": "ABL", "IND": "IND"}
# rules 5.1 per-kind line counts that the bundle total does not show (S-15): H-1 V0 434 + VB 434; H-4 C2 (VB kind),
# ABL, IND and the record column IND_LAS 242 each (main 16 + wide 226, counted over the files of the bundle;
# supplement 4-2, user decision 128 (b))
BUNDLE_KIND_COUNTS = {"H-1": {"V0": 434, "VB": 434}, "H-4": {"VB": 242, "ABL": 242, "IND": 242, "IND_LAS": 242}}

# R4 supplement 4 (sha de45d301..., user decision 128): the harness input files of table 4-2 (the family-F judgement
# input h9_family_F.jsonl is read by path2_v5c, not here). Per file: bundle, part, kind, format, count as yielded by
# the reader (lines / items / grid runs), key sources (R16-5 1). Outside G-S, when the manifest holds a rules-5.1
# bundle, every file below must be in it with these fields and exist, no other file may be in a rules bundle, and
# each file's count must match (4-4, S-15). H-9 parts (manifest field ``part``, default "main"): "main" (h9_stage1 +
# grid, 1,676), "V0-sample" (84 runs), "family-F" (192 runs); a missing part = S-15.
_RK = "06_analysis/03_hydraulic/coupled/v5/resume_k1/"
_LK = "06_analysis/02_control/v5_rerun/las_k1/"
_DG3 = _V5 + "dg3/dg3_v4_on.json"
H9_PARTS = {"main": 1676, "V0-sample": 84, "family-F": 192}
_U3_COUNTS = {"C": 34, "D": 33, "g6": 116, "g8": 516, "h6": 26, "h9": 24, "p3b": 171, "slope": 110, "x426b": 84}


def _r4_inputs():
    t = [(_RK + "h1_d1.jsonl", "H-1", "main", "by_setting", "run_v5_jsonl", 868, None, None)]
    for nm, n in _U3_COUNTS.items():
        for st in ("V0", "VB"):
            t.append((_LK + f"u3_{nm}_{st}.json", "H-3", "main", st, "u3_json", n, None, None))
    t += [(_LK + "u6_b5_main_VB.json", "H-4", "main", "by_setting", "u3_json", 48, None, None),
          (_LK + "u6_b5_wide_VB.json", "H-4", "main", "by_setting", "u3_json", 678, None, None),
          (_LK + "u6_b5_main_VB_IND_LAS.json", "H-4", "main", "IND_LAS", "u3_json", 16, None, None),
          (_LK + "u6_b5_wide_VB_IND_LAS.json", "H-4", "main", "IND_LAS", "u3_json", 226, None, None),
          (_RK + "h5_u9_v0.jsonl", "H-5", "main", "V0", "run_v5_jsonl", 14, None, None),
          (_RK + "h6_dg3_v4on.json", "H-6", "main", "H6", "r79_json", 135, _DG3, None),
          (_RK + "h7_dg3_off.json", "H-7", "main", "H7", "r79_json", 135, None, None),
          (_RK + "h8_noise_VB.json", "H-8", "main", "VB", "r79_json", 1503, _V5 + "noise_vb/r79_VB_L1L2L3.json", _DG3),
          (_RK + "h8_noise_V0.json", "H-8", "main", "V0", "r79_json", 1503, _V5 + "noise_v0/r79_V0_L1L2L3.json", None),
          (_RK + "h8_seedext_VB.json", "H-8", "main", "VB", "r79_json", 50, _V5 + "seedext/r79_VB_seedext.json", None),
          (_RK + "h8_seedext_V0.json", "H-8", "main", "V0", "r79_json", 50, _V5 + "seedext/r79_V0_seedext.json", None),
          (_RK + "h9_stage1.jsonl", "H-9", "main", "V0", "run_v5_jsonl", 908, None, None)]
    for g, nv0 in (("r67_main", 12), ("r67_top", 24), ("r69_bottom", 24), ("r69_top", 24)):
        t.append((_RK + f"h9_grid/grid_{g}.json", "H-9", "main", "VB", "grid_json", 192, None, None))
        t.append((_RK + f"h9_grid_v0_sample/grid_{g}.json", "H-9", "V0-sample", "V0", "grid_json", nv0, None, None))
    t += [(_RK + "h9_family_F_VB.json", "H-9", "family-F", "VB", "grid_json", 96, None, None),
          (_RK + "h9_family_F_V0.json", "H-9", "family-F", "V0", "grid_json", 96, None, None),
          (_RK + "h10_reuse_rerun.jsonl", "H-10", "main", "by_setting", "run_v5_jsonl", 440, None, None)]
    keys = ("path", "bundle", "part", "kind", "format", "count", "key_source", "key_source_override")
    return {row[0]: dict(zip(keys, row)) for row in t}


R4_INPUTS = _r4_inputs()       # resume_k1 20 files + las_k1 22 files; key sources 5 distinct (4-4)


def _rel_entry_path(p, data_root):
    if not p:
        return None
    q = Path(p)
    return rel_posix(q if q.is_absolute() else Path(data_root) / q, data_root)


def r4_input_check(manifest_files, data_root, table=None):
    """Supplement 4-4 on the manifest: (stops [(bundle, why)], record). Every R4_INPUTS file listed once with its
    bundle / part / kind / format / key sources, existing on disk under the data root (rev26 B-5); no other file in
    a rules-5.1 bundle. ``table`` (imua mode): the A-type input table of ``imua_input_table`` instead of
    R4_INPUTS, with the same per-file rule."""
    table = R4_INPUTS if table is None else table
    stops, seen = [], {}
    for e in manifest_files:
        rel = _rel_entry_path(e.get("path"), data_root)
        seen.setdefault(rel, []).append(e)
        if e.get("bundle") in HARNESS_COUNTS and rel not in table:
            stops.append((e.get("bundle"), f"file not in the supplement-4 input table: {rel}"))
    for rel, want in table.items():
        es = seen.get(rel, [])
        if len(es) != 1:
            stops.append((want["bundle"], f"{len(es)} manifest entries for {rel} (exactly one, supplement 4-4)"))
            continue
        e = es[0]
        got = {"bundle": e.get("bundle"), "part": e.get("part", "main"), "kind": e.get("kind"),
               "format": e.get("format"), "key_source": _rel_entry_path(e.get("key_source"), data_root),
               "key_source_override": _rel_entry_path(e.get("key_source_override"), data_root)}
        diff = [k for k, v in got.items() if v != want[k]]
        if diff:
            stops.append((want["bundle"], f"{rel}: manifest {diff} differ from supplement 4-2"))
        for p in (rel, want["key_source"], want["key_source_override"]):
            if p and not (Path(data_root) / p).is_file():
                stops.append((want["bundle"], f"input file missing: {p}"))
    return stops, {"expected_files": len(table),
                   "expected_key_sources": len({v[k] for v in table.values()
                                                for k in ("key_source", "key_source_override") if v[k]})}


def line_kind(rec, fmt):
    """Kind of one line of a ``by_setting`` file (None = the defining field is missing or unknown)."""
    if fmt == "run_v5_jsonl":
        return auto_kind(rec)
    if fmt == "u3_json":
        return U6_CONTROLLER_KIND.get(rec.get("controller"))
    return None


# ----------------------------------------------------------------- harness, imua mode ([정의 A-1]..[A-4])
def imua_harness_setup(args, data_root):
    """Context of an imua ``harness`` run: the A-type input table of ``--imua-ra``, the expected imu_sensor cells and
    a scope Findings. ``stop`` is True when nothing can be judged (no / bad ``--imua-ra``, ``--gs``)."""
    ctx = {"scope": Findings(), "table": {}, "cells": {}, "expected": None, "ra": getattr(args, "imua_ra", None),
           "stop": False}
    if getattr(args, "gs", False):
        ctx["scope"].stop(IMUA_SCOPE_CODE, "--gs", "[정의 A-4]: G-S is not an imua bundle")
        ctx["stop"] = True
    try:
        ctx["table"] = imua_input_table(ctx["ra"])
    except ValueError as exc:
        ctx["scope"].stop("S-11", "--imua-ra", str(exc))
        ctx["stop"] = True
    ctx["cells"], ctx["expected"] = load_imua_expected(imua_expected_path(args, data_root))
    return ctx


def imua_report_block(ctx):
    """Output block ``imua`` of an imua harness / chrono run (record of the inputs of [정의 A-2]..[A-4])."""
    return {"rules": "v5paper_imua_rules_draft_r11.md 3.3.1 [정의 A-1]..[A-4] (path 2, P2A)", "ra": ctx.get("ra"),
            "expected_imu_sensor": ctx["expected"], "input_table_files": len(ctx.get("table") or {}),
            "judged_rows_expected": IMUA_JUDGED_ROWS, "record_rows_expected": IMUA_RECORD_ROWS,
            "scope": ctx["scope"].as_dict()}


def imua_harness_not_judged(ctx, mod_info):
    """imua harness run that judges nothing (scope stop before any bundle): no bundle cell is made."""
    scope = ctx["scope"].as_dict()
    return ({"bundles": {}, "v5_options": mod_info, "stop_codes": scope["stop_codes"], "r4_input_check": None,
             "imua": imua_report_block(ctx)}, scope["status"])


def imua_line_sensor_check(rec, fmt, kind, ctx, where, fnd):
    """[정의 A-2] on one harness line: the block at its 2.2 place against the cell of its kind (C2 / ABL ->
    ``harness_c2``, IND / IND_LAS -> ``harness_ind``); a kind without a cell is S-2."""
    cell = IMUA_CELL_OF_KIND.get(kind)
    if cell is None:
        fnd.stop("S-2", where, f"[정의 A-2]: no expected imu_sensor cell for kind {kind!r}")
        return
    code, why = imu_sensor_check(dig(rec, IMUA_SENSOR_PATH.get(fmt, "imu_sensor")), ctx["cells"], cell)
    if code:
        fnd.stop(code, where, why)


def imua_harness_inputs(manifest_files, data_root, ctx, bundles, fnd_all):
    """[정의 A-4] input check of imua mode: the A-type table (``imua_input_table``) with the supplement-4 per-file
    rule for the bundles that are in the manifest (S-15 on a difference); a scope bundle with no input at all is
    판정 불가 (A-4), not S-15. Returns the input-check record."""
    files = [e for e in manifest_files if e.get("bundle") in IMUA_HARNESS_BUNDLES]
    present = set(bundles)
    table = {rel: v for rel, v in ctx["table"].items() if v["bundle"] in present}
    stops, record = r4_input_check(files, data_root, table=table)
    for bb, why in stops:
        fnd_all.setdefault(bb, Findings()).stop("S-15", bb, why)
        record.setdefault("stops", []).append({"bundle": bb, "why": why})
    for bb, b in bundles.items():
        bad = sorted(set(b.get("parts", {})) - {"main"})
        if bad:
            fnd_all[bb].stop("S-15", bb, f"unknown part(s) {bad} (supplement 4-2)")
    for miss in IMUA_HARNESS_BUNDLES:
        if miss in present:
            continue
        fnd_all.setdefault(miss, Findings()).undec(miss, "[정의 A-4]: bundle input missing (판정 불가)")
        bundles[miss] = {"lines": 0, "classes": {}, "families": {}, "tags": {}, "errors": 0, "missing": 0,
                         "files": [], "missing_from_manifest": True}
    record["table"] = "imua (2.1 folders of RA)"
    return record


def imua_bundle_rows(bundle, b, fnd):
    """[정의 A-3]: judged rows (H-4 without the IND_LAS record column) against the imua table; 0 judged rows is
    판정 불가 (not a pass); a different count is a set-up defect (S-15)."""
    record_rows = b.get("kind_lines", {}).get("IND_LAS", 0) if bundle == "H-4" else 0
    judged = b.get("lines", 0) - record_rows
    b["imua_rows"] = {"judged": judged, "judged_expected": IMUA_JUDGED_ROWS.get(bundle),
                      "record": record_rows if bundle in IMUA_RECORD_ROWS else None,
                      "record_expected": IMUA_RECORD_ROWS.get(bundle)}
    if b.get("missing_from_manifest"):
        return
    if judged == 0:
        fnd.undec(bundle, "[정의 A-3]: 0 judged rows (판정 불가, not a pass)")
    if judged != IMUA_JUDGED_ROWS.get(bundle) or record_rows != IMUA_RECORD_ROWS.get(bundle, 0):
        fnd.stop("S-15", bundle, f"[정의 A-3]: judged {judged} / record {record_rows} rows, imua says "
                                 f"{IMUA_JUDGED_ROWS.get(bundle)} / {IMUA_RECORD_ROWS.get(bundle, 0)}")


def cmd_harness(args, repo):
    manifest = json.loads(Path(args.manifest).read_text("utf-8"))
    is_p3, mod_info = load_is_extend_start(repo)
    data_root = data_root_of(args, repo)      # rev26 B-5: manifest paths, stored / key sources, output paths
    tag_mode = tag_mode_of(args)
    imua = tag_mode == TAG_MODE_IMUA
    imua_ctx = imua_harness_setup(args, data_root) if imua else None
    if imua_ctx is not None and imua_ctx["stop"]:
        return imua_harness_not_judged(imua_ctx, mod_info)
    fnd_all = {}
    files_out = []
    bundles = {}
    s6_rows = []          # R4 RD-7: stop S-6 list (원판 8.2 멈춤 S-6, not the r79 gate S-6)
    for entry in manifest["files"]:
        bundle, kind, fmt = entry["bundle"], entry["kind"], entry["format"]
        if imua and bundle not in IMUA_HARNESS_BUNDLES:
            # [정의 A-4]: no cell for a bundle outside the imua scope; the manifest is a set-up defect
            imua_ctx["scope"].stop(IMUA_SCOPE_CODE, f"manifest:{bundle}:{Path(entry['path']).name}",
                                   "[정의 A-4]: bundle outside the imua scope (H-1, H-3, H-4); no cell made")
            continue
        file_kind = kind
        gs = bool(getattr(args, "gs", False))
        if gs and not bundle.startswith(GS_BUNDLE_PREFIX):
            bundle = GS_BUNDLE_PREFIX + bundle          # G-S: one-key subset, no rules-5.1 line counts
        path = Path(entry["path"])
        if not path.is_absolute():
            path = data_root / path
        fnd = fnd_all.setdefault(bundle, Findings())
        b = bundles.setdefault(bundle, {"lines": 0, "classes": {}, "families": {}, "tags": {},
                                         "errors": 0, "missing": 0, "files": []})
        part = entry.get("part", "main")          # supplement 4-2: H-9 parts; every other file is "main"
        if kind == KIND_AUTO:
            if not gs or fmt != "run_v5_jsonl":
                raise ValueError(f"kind {KIND_AUTO!r} needs --gs and format run_v5_jsonl ({path})")
            want_tag = None
        elif kind == KIND_BY_SETTING:
            if fmt not in ("run_v5_jsonl", "u3_json"):
                raise ValueError(f"kind {KIND_BY_SETTING!r} needs format run_v5_jsonl or u3_json ({path})")
            want_tag = None
        else:
            want_tag = KIND_TAG.get(kind)
            if want_tag is None:
                raise ValueError(f"unknown kind {kind}")
        stored = {}
        if entry.get("stored"):
            sp = Path(entry["stored"])
            if not sp.is_absolute():
                sp = data_root / sp
            for rec, par, lab in harness_records(sp, entry.get("stored_format", fmt)):
                if "error" in rec:
                    continue
                k = harness_key(rec, par, entry.get("stored_format", fmt), lab)
                h, _ = first_path(rec, HASH_PATHS)
                stored.setdefault(k, []).append(h)
        file_meta = json.loads(path.read_text("utf-8")).get("meta", {}) if fmt == "grid_json" else None
        n_file = 0
        classes = {}
        hash_cmp = {"compared": 0, "equal": 0, "differ": [], "no_anchor": 0}
        keys_seen = set()
        # --- R4 per-file set-up
        base_bundle = bundle[len(GS_BUNDLE_PREFIX):] if bundle.startswith(GS_BUNDLE_PREFIX) else bundle
        rel = rel_posix(path, data_root)
        family_run = entry.get("family_run") is True or path.name.startswith(FAMILY_RUN_PREFIX)
        r4b = b.setdefault("r4", {"rd9_p3_on": 0, "family_run_lines": 0,
                                  "rd8": {"breach_reads_bad_format": 0, "jp3_pass_without_breach_reads": 0,
                                          "breach_reads_mismatch": 0, "lines_present": 0, "lines": []},
                                  "key_source": {"compared": 0, "same": 0, "differ": 0, "no_stored_hash": 0,
                                                 "no_key_source_line": 0, "several_key_source_lines": 0,
                                                 "differ_keys": []}})
        ks_idx, ks_files = {}, []
        for ks_name in ("key_source", "key_source_override"):
            if entry.get(ks_name):
                idx, ks_path, ks_sha = key_source_index(entry[ks_name], entry.get(ks_name + "_format", fmt),
                                                        data_root)
                ks_idx[ks_name] = idx
                ks_files.append({"role": ks_name, "path": ks_path, "sha256": ks_sha})
        file_kinds = {}
        for rec, parent, label in harness_records(path, fmt):
            n_file += 1
            key = harness_key(rec, parent, fmt, label)
            where = f"{bundle}:{path.name}:{label}:{key}"
            rd7_key, rd7_setting = rd7_key_setting(rec, parent, fmt, path.name)
            if family_run:
                r4b["family_run_lines"] += 1
            lk = line_kind(rec, fmt) if file_kind == KIND_BY_SETTING else file_kind
            kl = b.setdefault("kind_lines", {})
            kl[str(lk)] = kl.get(str(lk), 0) + 1
            file_kinds[str(lk)] = file_kinds.get(str(lk), 0) + 1
            if key in keys_seen:
                fnd.stop("S-15", where, "duplicate line key")
            keys_seen.add(key)
            if "error" in rec:
                b["errors"] += 1
                fnd.undec(where, f"line has error: {str(rec.get('error'))[:200]}")
                continue
            # forbidden key tokens / wrappers (4.2)
            hit = forbidden_tokens_in([rec.get("job"), rec.get("key"), rec.get("id")])
            if hit:
                fnd.stop("S-3", where, f"forbidden key tokens {hit}")
            k0 = rec.get("key")
            if isinstance(k0, str) and k0.startswith("cand=") and not k0.startswith("cand=current#"):
                fnd.stop("S-3", where, f"candidate token other than 'current' in key {k0.split('|')[0]}")
            # rev26 R26-3: a u6 stored line is checked by its (controller, v5.controller_tag) pair; a failed pair is
            # S-2 (it replaces the earlier S-11 for a missing / unknown controller and the R16-3 ABL S-3)
            is_u6 = fmt == "u3_json" and path.name.startswith("u6_")
            pair_ok, pair_why = u6_pair_check(rec, tag_mode) if is_u6 else (True, None)
            if file_kind == KIND_AUTO:
                # --gs: a file mixing settings is read per line by job.setting (no split input files)
                kind = auto_kind(rec)
                if kind is None:
                    fnd.stop("S-11", where, "--gs auto kind: job.setting missing")
                    continue
                want_tag = KIND_TAG[kind]
                b.setdefault("auto_kinds", {})[kind] = b.setdefault("auto_kinds", {}).get(kind, 0) + 1
            elif file_kind == KIND_BY_SETTING:
                kind = lk
                if kind is None:
                    if pair_ok:
                        fnd.stop("S-11", where, "by_setting kind: job.setting / controller missing or unknown")
                    else:
                        fnd.stop("S-2", where, pair_why)
                    continue
                want_tag = KIND_TAG[kind]
            # tag (4.1)
            if fmt == "grid_json":
                # supplement 4-3 / 5-1 (user decision 129, before rev1 RV1-3.2 "run resume_k1 block"): the tag of a
                # grid run is only the top-level controller_tag of its job record results[i] (rev8 R8-1); the run's
                # own fields, its resume_k1 block and results[i].v5.* are not read; absent / null = S-11 below
                tag = parent.get("controller_tag", MISSING) if isinstance(parent, dict) else MISSING
                tag_path = "results[i].controller_tag"
            elif is_u6:
                tag, tag_path = dig(rec, "v5.controller_tag"), "v5.controller_tag"     # rev26 R26-3
            else:
                tag, tag_path = first_path(rec, TAG_PATHS)
            b["tags"][str(tag if tag is not MISSING else None)] = b["tags"].get(
                str(tag if tag is not MISSING else None), 0) + 1
            if not pair_ok:
                fnd.stop("S-2", where, pair_why)
            elif tag is MISSING or tag is None:
                fnd.stop("S-11", where, "controller_tag missing (RV1-3.2: stop and ask)")
            elif not tag_matches(tag, want_tag, tag_mode):
                fnd.stop("S-2", where, f"tag {tag!r} != expected {want_tag!r} ({kind})")
            elif is_p3 is not None and KIND_P3.get(kind) is not None and is_p3(tag) != KIND_P3[kind]:
                fnd.stop("S-2", where, f"is_extend_start_tag({tag}) = {is_p3(tag)} for kind {kind}")
            if imua:
                imua_line_sensor_check(rec, fmt, kind, imua_ctx, where, fnd)
            # R4 RD-9: ③-on lines / runs by the 4.1 tag reading (family runs not counted)
            p3_on = bool(is_p3 is not None and isinstance(tag, str) and is_p3(tag))
            if p3_on and not family_run:
                r4b["rd9_p3_on"] += 1
            # R4 RD-8: H-1 / H-3 / H-4 J-P3 is the recorded state; the input field is read here
            if base_bundle in RD8_BUNDLES and not family_run:
                rd8 = r4b["rd8"]
                bi = breach_reads_input(rec)
                if bi["present"]:
                    rd8["lines_present"] += 1
                    if not bi["ok"]:
                        rd8["breach_reads_bad_format"] += 1
                        rd8["lines"].append({"result_file": rel, "position": label, "key": rd7_key,
                                             "what": "breach_reads format", "detail": bi["why"]})
                        fnd.undec(where, f"J-P3 undecidable: input format defect (RD-8): {bi['why']}")
                    if bi["mismatch"]:
                        rd8["breach_reads_mismatch"] += 1
                        rd8["lines"].append({"result_file": rel, "position": label, "key": rd7_key,
                                             "what": "top-level breach_reads differs", "detail": None})
                        fnd.undec(where, "J-P3 undecidable: top-level extend_bound_check.breach_reads differs (RD-7 3)")
                elif p3_on:
                    st, _sp = first_path(rec, JP3_RECORDED_PATHS)
                    if st == "pass":
                        rd8["jp3_pass_without_breach_reads"] += 1
                        rd8["lines"].append({"result_file": rel, "position": label, "key": rd7_key,
                                             "what": "recorded J-P3 pass without breach_reads", "detail": None})
                        fnd.undec(where, "J-P3 undecidable: recorded pass without breach_reads (RD-8)")
            if kind in ("H6", "H7"):
                # rev8 R8-1b: the record key is one dotted key, controller_settings["two_pressure.extend_start_rule"]
                cs = rec.get("controller_settings")
                if isinstance(cs, dict) and EXT_RULE_DOTTED in cs:
                    rule = cs[EXT_RULE_DOTTED]
                else:
                    rule, rp = first_path(rec, ("controller_settings.two_pressure.extend_start_rule",
                                                "resume_k1.two_pressure.extend_start_rule"))
                if rule is MISSING:
                    fnd.note(where, "two_pressure.extend_start_rule not in line (RV1-3.2 check not possible)")
                elif (kind == "H6") != (rule == "tracked_bound"):
                    fnd.stop("S-2", where, f"extend_start_rule {rule!r} for {kind}")
            # resume_k1 block
            rk, rk_path = first_path(rec, RESUME_PATHS[fmt])
            if rk is MISSING or not isinstance(rk, dict):
                b["missing"] += 1
                fnd.undec(where, "resume_k1 block missing (9.3)")
                continue
            if rk.get("applicable") is False:
                if kind in NO_K1_KINDS:
                    classes["n/a"] = classes.get("n/a", 0) + 1
                    continue
                fnd.stop("S-3", where, f"resume_k1.applicable false on a {kind} line (gate expected)")
                continue
            if kind in NO_K1_KINDS:
                fnd.note(where, f"resume_k1.applicable {rk.get('applicable')!r} on {kind}")
            # 4.2 record check
            if rk.get("k1_order_gate_request") != "preset":
                fnd.stop("S-3", where, f"k1_order_gate_request = {rk.get('k1_order_gate_request')!r}")
            if rk.get("k1_order_gate_effective") is not True:
                fnd.stop("S-3", where, f"k1_order_gate_effective = {rk.get('k1_order_gate_effective')!r}")
            scm = rk.get("slope_clearance_margin") if isinstance(rk.get("slope_clearance_margin"), dict) else {}
            if dig(scm, "settings.flat_soil_margin_order_gate", None) is not True:
                fnd.stop("S-3", where, "slope_clearance_margin.settings.flat_soil_margin_order_gate not true")
            fsm = num(dig(scm, "settings.flat_soil_margin_m", None))
            las = rk.get("liftoff_approach_slow", MISSING)
            check_las_settings(las.get("settings") if isinstance(las, dict) else None, where, fnd,
                               abl=(kind == "ABL"))
            fam = family_harness(rec, fmt, parent, file_meta, name=path.name)
            b["families"][fam] = b["families"].get(fam, 0) + 1
            sk, sk_src = skipped_count_harness(rec, rk)
            ec = dig(rk, "event_counts.flat_soil_margin_skipped_order", None)
            if sk_src != "resume_k1.event_counts" and isinstance(ec, int) and sk is not None and ec != sk:
                fnd.note(where, f"skipped:order {sk} ({sk_src}) vs resume_k1.event_counts {ec}")
            c = classify_k1(las, scm.get("order_gate", MISSING), sk, fam, where, fnd, s6_stop=not family_run)
            cl = c.get("class") or "undecidable"
            classes[cl] = classes.get(cl, 0) + 1
            # R4 RD-7: stop S-6 list, one row per blocked decision (would_block and r4_due_without_gate) of a
            # uniform soft-ground (or unresolved) line / run; family runs are not listed
            decs = dig(scm, "order_gate.decisions", None)
            if (fam in ("uniform", "unresolved") and not family_run and base_bundle in S6_LIST_BUNDLES
                    and isinstance(decs, list) and c.get("class") in ("k1_block", "both")):
                for kk, d in enumerate(decs):
                    if isinstance(d, dict) and d.get("would_block") is True and d.get("r4_due_without_gate") is True:
                        s6_rows.append({"bundle": base_bundle, "result_file": rel, "position": label, "k": kk,
                                        "key": rd7_key, "setting": rd7_setting, "family": FAMILY_KO[fam],
                                        "t_loc_s": d.get("t_loc_s"), "n_P": d.get("n_P"), "n_S": d.get("n_S"),
                                        "dP": d.get("dP")})
            # R4 rev16 R16-5 2 (P2-12): unchanged lines vs the key source (record, never S-5)
            if cl == "unchanged" and ks_idx:
                kn = norm_key(key)
                src = ks_idx.get("key_source_override", {}) if kn in ks_idx.get("key_source_override", {}) else \
                    ks_idx.get("key_source", {})
                ks = r4b["key_source"]
                cands = src.get(kn, [])
                h_new, _ = first_path(rec, HASH_PATHS[:1])     # top-level commands_sha256 of the new line
                if not cands:
                    ks["no_key_source_line"] += 1
                elif len(cands) > 1:
                    ks["several_key_source_lines"] += 1
                elif cands[0] is None:
                    ks["no_stored_hash"] += 1
                else:
                    ks["compared"] += 1
                    if isinstance(h_new, str) and h_new == cands[0]:
                        ks["same"] += 1
                    else:
                        ks["differ"] += 1
                        ks["differ_keys"].append({"result_file": rel, "position": label, "key": rd7_key})
            if fsm is not None and not same_value(fsm, 0.03):
                fnd.note(where, f"flat_soil_margin_m = {fsm}")
            # unchanged lines: stored hash (7.2)
            if cl == "unchanged" and stored:
                h, _ = first_path(rec, HASH_PATHS)
                anchors = stored.get(key)
                if not anchors:
                    hash_cmp["no_anchor"] += 1
                elif len(anchors) != 1:
                    fnd.stop("S-5", where, f"{len(anchors)} stored lines for the key")
                else:
                    hash_cmp["compared"] += 1
                    if h is MISSING or h is None:
                        fnd.undec(where, "commands_sha256 missing for the stored-hash check")
                    elif h == anchors[0]:
                        hash_cmp["equal"] += 1
                    else:
                        hash_cmp["differ"].append(key)
                        fnd.stop("S-5", where, "unchanged line: commands_sha256 differs from the stored line")
        kind = file_kind
        # (the per-file IND / IND_LAS 242 check of the earlier sheets is now the per-kind bundle count, B-1)
        if entry.get("expect_lines") is not None and n_file != int(entry["expect_lines"]):
            fnd.stop("S-15", f"{bundle}:{path.name}", f"{n_file} lines, manifest expects {entry['expect_lines']}")
        want_file = None if gs else (imua_ctx["table"] if imua else R4_INPUTS).get(rel)
        if want_file is not None and n_file != want_file["count"]:
            fnd.stop("S-15", f"{bundle}:{path.name}", f"{n_file} lines / runs, supplement 4-2 says {want_file['count']}")
        if part == "main":
            b["lines"] += n_file              # the rules-5.1 bundle count (H-9: main part only, RV1-12 1,676)
        b.setdefault("parts", {})[part] = b.setdefault("parts", {}).get(part, 0) + n_file
        for k, v in classes.items():
            b["classes"][k] = b["classes"].get(k, 0) + v
        b["files"].append({"path": str(path), "result_file": rel, "sha256": sha256_file(path), "kind": kind,
                           "format": fmt, "part": part, "lines": n_file, "classes": classes,
                           "stored_hash": hash_cmp if stored else None, "stored": entry.get("stored"),
                           "family_run": family_run, "key_sources": ks_files, "kind_lines": file_kinds})
        files_out.append(str(path))
    # R4 B-1 (user decision 127 (a)) 2: a judged harness bundle missing from the manifest would skip its S-15 / S-8
    # checks silently; outside G-S every bundle of the rules-5.1 table must be present when any of them is
    gs_run = bool(getattr(args, "gs", False))
    present = set(bundles)
    input_check = None
    if imua:
        input_check = imua_harness_inputs(manifest["files"], data_root, imua_ctx, bundles, fnd_all)
    elif not gs_run and present & set(HARNESS_COUNTS):
        # supplement 4-4 (user decision 128 (c) (d)): the input files of table 4-2 and the H-9 parts
        stops, input_check = r4_input_check(manifest["files"], data_root)
        for bb, why in stops:
            fnd_all.setdefault(bb, Findings()).stop("S-15", bb, why)
            input_check.setdefault("stops", []).append({"bundle": bb, "why": why})
        if "H-9" in bundles:
            for pn, pwant in H9_PARTS.items():
                pgot = bundles["H-9"].get("parts", {}).get(pn, 0)
                if pgot != pwant:
                    fnd_all["H-9"].stop("S-15", f"H-9 part {pn}", f"{pgot} lines / runs, supplement 4-2 says {pwant}")
        for bb, b in bundles.items():
            bad = sorted(set(b.get("parts", {})) - (set(H9_PARTS) if bb == "H-9" else {"main"}))
            if bad:
                fnd_all[bb].stop("S-15", bb, f"unknown part(s) {bad} (supplement 4-2)")
        for miss in sorted(set(HARNESS_COUNTS) - present, key=bundle_key):
            fnd_all.setdefault(miss, Findings()).stop("S-15", miss, "bundle missing from the manifest (B-1)")
            bundles[miss] = {"lines": 0, "classes": {}, "families": {}, "tags": {}, "errors": 0, "missing": 0,
                             "files": [], "missing_from_manifest": True}
    for bundle, b in bundles.items():
        base_bundle = bundle[len(GS_BUNDLE_PREFIX):] if bundle.startswith(GS_BUNDLE_PREFIX) else bundle
        gs_b = bundle.startswith(GS_BUNDLE_PREFIX)
        want = None if gs_b else HARNESS_COUNTS.get(bundle)
        if want is not None and b["lines"] != want and not b.get("missing_from_manifest"):
            fnd_all[bundle].stop("S-15", bundle, f"{b['lines']} lines, rules (rev1) say {want}")
        for kname, kwant in ({} if gs_b else BUNDLE_KIND_COUNTS.get(bundle, {})).items():
            got = b.get("kind_lines", {}).get(kname, 0)
            if got != kwant and not b.get("missing_from_manifest"):
                fnd_all[bundle].stop("S-15", bundle, f"{got} {kname} lines, rules 5.1 say {kwant}")
        r4b = b.get("r4", {})
        gates = []
        # RD-9: a judged bundle whose definition has VB (③ on) lines stops with S-8 when the count is 0
        if base_bundle in RD9_BUNDLES and not gs_b and r4b.get("rd9_p3_on", 0) == 0 \
                and not b.get("missing_from_manifest"):
            fnd_all[bundle].stop("S-8", bundle, "③-on line / run count 0 (RD-9)")
        # RD-8: gate marker of the recorded-state J-P3 bundles
        rd8 = r4b.get("rd8")
        if base_bundle in RD8_BUNDLES and rd8 is not None:
            if rd8["breach_reads_bad_format"] or rd8["jp3_pass_without_breach_reads"]:
                gates.append(RD8_MARKER)
        else:
            r4b.pop("rd8", None)
        b["gates"] = gates
        if imua:
            imua_bundle_rows(bundle, b, fnd_all[bundle])
        b.update(fnd_all[bundle].as_dict())
        b["grade_scope"] = "436.8 layer only (4.1 / 4.2 / 7.2 / 9.3 / S-15); original-rule grades not recounted"
    s6_rows.sort(key=lambda r: (bundle_key(r["bundle"]), r["result_file"], _pos_key(r["position"]), r["k"]))
    codes = sorted({c for b in bundles.values() for c in b["stop_codes"]})
    report = {"bundles": bundles, "v5_options": mod_info, "stop_codes": codes, "r4_input_check": input_check,
              "stop_S6_list": {"name": "멈춤 S-6 (원판 8.2, 원판 7.2 균일 연약 지면 계열의 K1 막힘; r79 관문 S-6 아님)",
                               "columns": ["bundle", "result_file", "position", "k", "key", "setting", "family",
                                           "t_loc_s", "n_P", "n_S", "dP"],
                               "n_rows": len(s6_rows), "rows": s6_rows}}
    statuses = [b["status"] for b in bundles.values()]
    if imua:
        report["imua"] = imua_report_block(imua_ctx)
        report["stop_codes"] = sorted(set(codes) | set(report["imua"]["scope"]["stop_codes"]))
        statuses.append(report["imua"]["scope"]["status"])
    return report, combine(statuses)


def _pos_key(pos):
    """RD-7 3 sort of positions: the numbers of ``line N`` / ``results[i].runs[j]`` in order."""
    return tuple(int(x) for x in re.findall(r"\d+", pos or ""))


_BUNDLE_RE = re.compile(r"^H-(\d+)$")


def bundle_key(b):
    """R4 supplement 3-5: the bundle column ``H-n`` sorts by its number (``H-9`` < ``H-10``); any other value sorts
    after, by its text."""
    m = _BUNDLE_RE.match(b or "")
    return (0, int(m.group(1)), "") if m else (1, 0, str(b))


# ----------------------------------------------------------------- anchors (P-1 / P-2, RV1-5)
def read_jsonl(path):
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def cmd_anchors(args, repo):
    fnd = Findings()
    v5 = Path(args.v5_root) if args.v5_root else data_root_of(args, repo) / _V5
    shas = {}
    for rel in ("d1.jsonl", "las/las_T1.jsonl", "las/las_T2.jsonl", "las/k1/k1_YP.jsonl", "soil_defer/s2d_SC.jsonl"):
        p = v5 / rel
        got = sha256_file(p) if p.is_file() else None
        shas[rel] = got
        if got != APPENDIX_B[rel]:
            # rev3 R3-F4: CRLF -> LF normalisation also for the appendix-B data files (disclosed)
            lf = hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest() if p.is_file() else None
            if lf == APPENDIX_B[rel]:
                fnd.note(rel, {"raw_sha256": got, "lf_sha256": lf, "note": "CRLF 변환만 다름"})
            else:
                fnd.stop("S-1", rel, f"appendix B sha {got} != {APPENDIX_B[rel]}")
    if fnd.stops:
        return {"appendix_b": shas, **fnd.as_dict()}, "stop"

    def ok_lines(rel):
        return [r for r in read_jsonl(v5 / rel) if "error" not in r]

    def index(lines, where):
        idx = {}
        for r in lines:
            idx.setdefault(job_key(r.get("job")), []).append(r)
        return idx

    t1 = [r for r in ok_lines("las/las_T1.jsonl") if dig(r, "las.candidate", None) == "b0"]
    t2 = [r for r in ok_lines("las/las_T2.jsonl") if dig(r, "las.candidate", None) == "b0"]
    yp = [r for r in ok_lines("las/k1/k1_YP.jsonl")
          if dig(r, "k1.sub_bundle", None) == "Y-Pa" and dig(r, "las.candidate", None) == "P0"]
    i_t1, i_t2, i_yp = index(t1, "T1"), index(t2, "T2"), index(yp, "YP")
    keys_192 = set(i_t1) | set(i_t2)
    if set(i_t1) & set(i_t2):
        fnd.stop("S-7", "anchors", f"T-1 / T-2 key overlap {len(set(i_t1) & set(i_t2))}")
    d1 = [r for r in ok_lines("d1.jsonl") if job_key(r.get("job")) not in keys_192
          and dig(r, "job.d1.group", None) == "H-R-0"]
    i_d1 = index(d1, "d1")
    sc = [r for r in ok_lines("soil_defer/s2d_SC.jsonl") if job_key(r.get("job")) not in set(i_yp)]
    i_sc = index(sc, "SC")
    counts = {"T1": len(i_t1), "T2": len(i_t2), "d1_rest": len(i_d1), "YP": len(i_yp), "SC_rest": len(i_sc)}
    dup = {n: sum(1 for v in i.values() if len(v) != 1) for n, i in
           (("T1", i_t1), ("T2", i_t2), ("d1_rest", i_d1), ("YP", i_yp), ("SC_rest", i_sc))}
    want_counts = {"T1": 8, "T2": 184, "d1_rest": 216, "YP": 165, "SC_rest": 291}
    for n, w in want_counts.items():
        if counts[n] != w or dup[n]:
            fnd.stop("S-7", f"anchor {n}", f"{counts[n]} keys ({dup[n]} not unique), RV1-5 says {w}")
    if args.h1 is None:
        return {"appendix_b": shas, "anchor_counts": counts, "anchor_duplicates": dup, **fnd.as_dict()}, fnd.status()
    h1 = [r for r in read_jsonl(Path(args.h1))]
    res = {"P-1": {"predicted": 0, "equal": 0, "differ": [], "no_anchor": [], "blocked_rigid": []},
           "P-2": {"predicted": 0, "equal": 0, "differ": [], "no_anchor": []},
           "unpredicted_stop_lines": 0}
    for r in h1:
        if "error" in r:
            fnd.undec(job_key(r.get("job")), "H-1 line has error")
            continue
        k = job_key(r.get("job"))
        group = dig(r, "job.d1.group", None)
        if group is None:
            fnd.undec(k, "job.d1.group missing")
            continue
        if group == "H-R-A-stop":
            res["unpredicted_stop_lines"] += 1
            continue
        if group in RIGID_GROUPS_H1:
            pred, sources = "P-1", (i_t1, i_t2, i_d1)
            dec = dig(r, "resume_k1.slope_clearance_margin.order_gate.decisions", None)
            if isinstance(dec, list) and any(isinstance(d, dict) and d.get("would_block") is True
                                             and d.get("r4_due_without_gate") is True for d in dec):
                res["P-1"]["blocked_rigid"].append(k)
                fnd.stop("S-7", k, "P-1: K1 decisions blocked on a rigid H-1 line")
        else:
            pred, sources = "P-2", (i_yp, i_sc)
        hits = [x for s in sources for x in s.get(k, [])]
        res[pred]["predicted"] += 1
        if len(hits) != 1:
            res[pred]["no_anchor"].append(k)
            fnd.stop("S-7", k, f"{pred}: {len(hits)} anchor lines for the key (exactly 1 required)")
            continue
        if r.get("commands_sha256") == hits[0].get("commands_sha256") and r.get("commands_sha256"):
            res[pred]["equal"] += 1
        else:
            res[pred]["differ"].append(k)
            fnd.stop("S-7", k, f"{pred}: commands_sha256 differs from the anchor")
    want = {"P-1": 408, "P-2": 456}
    for p, n in want.items():
        if res[p]["predicted"] != n:
            fnd.stop("S-7", p, f"{res[p]['predicted']} predicted lines, rules say {n}")
    if res["unpredicted_stop_lines"] != 4:
        fnd.note("H-R-A-stop", f"{res['unpredicted_stop_lines']} lines (rules: 4, not predicted)")
    return {"appendix_b": shas, "anchor_counts": counts, "h1": str(args.h1),
            "h1_sha256": sha256_file(args.h1), **res, **fnd.as_dict()}, fnd.status()


# ----------------------------------------------------------------- Chrono rows
# rev18 R18-1 (다) / order 2: the Chrono judgement tools add rev16..rev18 to their seal list (both paths the
# same). Only the ``chrono`` sub-command checks them (``check_chrono_seals``); the shared ``check_seals`` of the
# harness sub-commands is the R4 harness tool's job (R18-1: rev13..rev18 there). Seal sha = first token of each
# ``.sha256``; raw sha only, LF, no BOM (as ``check_seals``).
CHRONO_SEALS = (
    (_VM + "v5_resume_4368_rules_rev16.md", "b38991943a565a020488d1046dd6e0b5c71276cf925715fa5ba844d8819d0683",
     _VM + "v5_resume_4368_rules_rev16.sha256"),
    (_VM + "v5_resume_4368_rules_rev17.md", "9400660e2f228c3bdfaf26b1eb36cf08a753e7ebc49fbcdedc4a8ab4e0b92422",
     _VM + "v5_resume_4368_rules_rev17.sha256"),
    (_VM + "v5_resume_4368_rules_rev18.md", "3693a69c3f04eb6c5b26556ec5997d081e38f8f6fa6a581aee66ba512d122a9e",
     _VM + "v5_resume_4368_rules_rev18.sha256"),
    # rev19 R19-8 order 2: rev16..rev19 (S7 38897f0)
    (_VM + "v5_resume_4368_rules_rev19.md", "7f87b8bb091d23c1bdcd2bf356b732a77bea12c4cfc4853d0ea58f7d239c92b2",
     _VM + "v5_resume_4368_rules_rev19.sha256"),
    # rev20 R20-4 2: rev16..rev20 (S8 4d8a95d)
    (_VM + "v5_resume_4368_rules_rev20.md", "615a8fbd82f4ef93f1ca76b3fb4d5c24a2e602e63a997c7c56119fcc73fb5531",
     _VM + "v5_resume_4368_rules_rev20.sha256"),
    # rev21 R21-3 2: rev16..rev21 (S9 da12622)
    (_VM + "v5_resume_4368_rules_rev21.md", "ecd709495f203eae1769ae42e67b5ae5bf2fb457146b558c12e46d636ed03f9a",
     _VM + "v5_resume_4368_rules_rev21.sha256"),
)


def check_chrono_seals(repo):
    """rev16..rev18 seal check of the ``chrono`` sub-command (S-1 when any is off)."""
    out = {"rules": {}, "ok": True}
    for rel, want, seal in CHRONO_SEALS:
        p, sp = repo / rel, repo / seal
        got = sha256_file(p) if p.is_file() else None
        seal_sha = None
        if sp.is_file():
            first = sp.read_text("utf-8").split()
            seal_sha = first[0].lower() if first else None
        raw = p.read_bytes() if p.is_file() else b""
        ok = got == want and seal_sha == want and not raw.startswith(b"\xef\xbb\xbf") and b"\r\n" not in raw
        out["rules"][rel] = {"sha256": got, "want": want, "seal_file_sha": seal_sha, "ok": ok}
        out["ok"] &= ok
    return out


def batch_rows(batch_dir):
    b = json.loads((Path(batch_dir) / "batch.json").read_text("utf-8"))
    return b, b.get("cases", [])


def engine_of(argv):
    s = " ".join(argv or [])
    if "run_S9.py" in s:
        return "SCM"
    if "run_S8C.py" in s:
        return "L2b"
    if "run_S6C.py" in s:
        return "L1-R"
    return "unknown"


def argv_value(argv, opt):
    if opt in argv:
        i = argv.index(opt)
        return argv[i + 1] if i + 1 < len(argv) else None
    for a in argv:
        if a.startswith(opt + "="):
            return a.split("=", 1)[1]
    return None


def argv_has(argv, opt):
    return any(a == opt or a.startswith(opt + "=") for a in argv)


def resolve_result(batch_dir, row, data_root):
    """result.json of a Chrono row; relocated look-ups are under the data root (rev26 B-5)."""
    for p in (dig(row, "s8c_check.result_json", None), dig(row, "s6c_check.result_json", None),
              row.get("result_json")):
        if isinstance(p, str) and p:
            q = Path(p)
            if q.is_file():
                return q
            s = p.replace("\\", "/")
            if "07_results/" in s:
                q = data_root / ("07_results/" + s.split("07_results/", 1)[1])
                if q.is_file():
                    return q
    q = Path(batch_dir) / row["case"] / "result.json"
    if q.is_file():
        return q
    # L1-R (run_S6C.py) / L2b without s8c_check: 07_results/S6|S8/*<--tag>*<batch stamp>/<--only>/result.json
    argv = [str(a) for a in row.get("argv", [])]
    tag, only = argv_value(argv, "--tag"), argv_value(argv, "--only")
    parts = Path(batch_dir).name.split("_")
    stamp = "_".join(parts[-2:]) if len(parts) >= 2 else ""
    if tag and only:
        for sub in ("S6", "S8"):
            base = data_root / "07_results" / sub
            if base.is_dir():
                for d in sorted(base.glob(f"*{tag}*{stamp}")):
                    q = d / only / "result.json"
                    if q.is_file():
                        return q
    return None


# rev7 R7-5: L2b / L1-R row folder (case log, relocation, +-2 s window)
R75_WINDOW_S = 2.0                         # R7-8: procedure value (folder stamp 1 s resolution)
_WALL_RE = re.compile(r"batch wall .*->\s*(.+?)\s*$")
_STAMP_RE = re.compile(r"_(\d{8}_\d{6})$")
_PROG_RE = re.compile(r"^(START|END)\s+(\S+)\s+(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})")


def _row_result(folder, argv):
    """result.json of a runner folder: ``<folder>/<--only>/result.json``, else ``<folder>/result.json``."""
    only = argv_value(argv, "--only")
    for q in ((folder / only / "result.json") if only else None, folder / "result.json"):
        if q is not None and q.is_file():
            return q
    return None


def _stamp_time(s):
    try:
        return _dt.datetime.strptime(s, "%Y%m%d_%H%M%S")
    except ValueError:
        return None


def _row_window(batch_dir, row):
    """R7-5: progress.log START~END of the case, else batch stamp + wall_s. (t0, t1, source) or None."""
    case = row.get("case")
    prog = Path(batch_dir) / "progress.log"
    st = en = None
    if prog.is_file():
        for ln in prog.read_text("utf-8", errors="replace").splitlines():
            m = _PROG_RE.match(ln.strip())
            if m and m.group(2) == case:
                t = _dt.datetime.fromisoformat(m.group(3))
                if m.group(1) == "START":
                    st = t
                else:
                    en = t
    if st is not None and en is not None:
        return st, en, "progress.log"
    m = _STAMP_RE.search(Path(batch_dir).name)
    t0 = _stamp_time(m.group(1)) if m else None
    w = num(row.get("wall_s"))
    if t0 is not None and w is not None:
        return t0, t0 + _dt.timedelta(seconds=w), "batch stamp + wall_s"
    return None


def resolve_runner_row(batch_dir, row, data_root, argv):
    """rev7 R7-5 for an L2b / L1-R row. Returns (result.json or None, record). Methods: ``case_log``,
    ``case_log_relocated``, ``time_window``; failure reasons are stops (the row is not judged). Relocation and the
    runner folders are under the data root (rev26 B-5)."""
    case = row.get("case")
    rec = {"method": None, "folder": None}
    log = Path(batch_dir) / f"{case}.log"
    target = None
    if log.is_file():
        for ln in log.read_text("utf-8", errors="replace").splitlines():
            m = _WALL_RE.search(ln)
            if m:
                target = m.group(1)              # the last such line wins
    if target is not None:
        rec["case_log_target"] = target
        folder = Path(target)
        q = _row_result(folder, argv) if folder.is_dir() else None
        if q is not None:
            rec.update(method="case_log", folder=str(folder))
            return q, rec
        s = target.replace("\\", "/")
        if "07_results/" in s:
            folder = data_root / "07_results" / s.split("07_results/", 1)[1]
            q = _row_result(folder, argv) if folder.is_dir() else None
            if q is not None:
                rec.update(method="case_log_relocated", folder=str(folder))
                return q, rec
        rec["why"] = "R7-5: the case-log folder has no result.json (also not under the result root)"
        return None, rec
    win = _row_window(batch_dir, row)
    if win is None:
        rec["why"] = "R7-5: no case-log line and no row time window (progress.log / batch stamp + wall_s)"
        return None, rec
    t0, t1, src = win
    rec["window"] = [t0.isoformat(), t1.isoformat(), src]
    tag, only = argv_value(argv, "--tag"), argv_value(argv, "--only")
    engine = engine_of(argv)
    if not tag or not only or engine not in ("L2b", "L1-R"):
        rec["why"] = f"R12-5: --tag {tag!r} / --only {only!r} / engine {engine} do not define the candidates"
        return None, rec
    name_re = folder_name_re(engine, tag)
    lo, hi = t0 - _dt.timedelta(seconds=R75_WINDOW_S), t1 + _dt.timedelta(seconds=R75_WINDOW_S)
    cands = []
    root = runner_root(data_root, engine)
    for d in (sorted(root.iterdir()) if root.is_dir() else []):
        m = name_re.match(d.name)
        ts = _stamp_time(m.group(1)) if m else None
        if not d.is_dir() or ts is None or not lo <= ts <= hi:
            continue
        if (d / only / "result.json").is_file():          # R12-5 2: <--only>/result.json
            cands.append(d)
    rec["candidates"] = [str(d) for d in cands]
    if len(cands) != 1:
        rec["why"] = f"R12-5: {len(cands)} runner folders in the row time window +-{R75_WINDOW_S:g} s (input error)"
        return None, rec
    rec.update(method="time_window", folder=str(cands[0]))
    return cands[0] / only / "result.json", rec


def runner_root(data_root, engine):
    """rev12 R12-5 2: ``07_results/S8`` for run_S8C.py (L2b), ``07_results/S6`` for run_S6C.py (L1-R), under the
    data root (rev26 B-5)."""
    return data_root / "07_results" / ("S8" if engine == "L2b" else "S6")


def folder_name_re(engine, tag):
    """rev12 R12-5 2 exact names: L2b ``<tag>_<YYYYmmdd_HHMMSS>``; L1-R ``<base>_<tag>_L1R_<stamp>`` (the
    check-run form ``..._<tag>_check_L1R_<stamp>`` does not match; no substring match)."""
    t = re.escape(tag)
    if engine == "L2b":
        return re.compile(rf"^{t}_(\d{{8}}_\d{{6}})$")
    return re.compile(rf"^.+_{t}_L1R_(\d{{8}}_\d{{6}})$")


def departure_index(t, crawler_n, weight_n):
    """First sample of the first run with crawler normal < 0.01 W lasting >= 0.1 s (P3a-2)."""
    import numpy as np  # noqa: PLC0415
    mask = crawler_n < DEPARTURE_FRACTION_W * weight_n
    idx = np.flatnonzero(mask)
    if idx.size == 0:
        return None
    starts = idx[np.r_[True, np.diff(idx) > 1]]     # first sample of each run of True
    ends = idx[np.r_[np.diff(idx) > 1, True]]       # last sample of each run
    for s, e in zip(starts, ends):
        if t[e] - t[s] >= DEPARTURE_HOLD_S - 1e-9:
            return int(s)
    return None


def series_force_recount(step_path, weight_n):
    """Departure and per-leg 1 ms F_cyl recount (rules 9.1 C-8, 7.4; P5r4 judgement 8.2 table)."""
    import numpy as np  # noqa: PLC0415
    z = np.load(step_path, allow_pickle=False)
    t = np.asarray(z["t_s"], float)
    F = np.asarray(z["F_cyl_N"], float)
    cr = np.asarray(z["scm_crawler_normal_N"], float)
    i0 = departure_index(t, cr, weight_n)
    out = {"file_sha256": sha256_file(step_path), "rows": int(t.size)}
    if i0 is None:
        out["t_departure_s"] = None
        return out
    td = float(t[i0])
    dt = float(np.median(np.diff(t)))
    after = t >= td - 1e-12
    trans = after & (t <= td + TRANSIENT_WINDOW_S + 1e-9)
    late = t > td + TRANSIENT_WINDOW_S + 1e-9
    legs = []
    for i in range(4):
        fa = F[after, i]
        ta = t[after]
        j = int(np.argmin(fa))
        ft = F[trans, i]
        tt = t[trans]
        jt = int(np.argmin(ft))
        below = int(np.count_nonzero(ft < F_MIN_N - EPS_THR))
        below2 = int(np.count_nonzero(ft < F_MIN_N + G_BAND_N - EPS_THR))
        below_all = int(np.count_nonzero(fa < F_MIN_N - EPS_THR))
        legs.append({"F_min_after_N": float(fa[j]), "t_min_after_s": float(ta[j]),
                     "F_min_transient_N": float(ft[jt]), "t_min_transient_s": float(tt[jt]),
                     "F_min_late_N": float(F[late, i].min()) if np.any(late) else None,
                     "t_below_F_min_s": below * dt, "t_below_F_min_plus_2kN_s": below2 * dt,
                     "t_below_F_min_after_all_s": below_all * dt})
    truncated = bool(t[-1] < td + TRANSIENT_WINDOW_S - 1e-9)    # rev2 R2-5: run ends before the window end
    out.update(t_departure_s=td, dt_s=dt, window="[t_D, t_D + 8 s] for times (R2-5); t >= t_D for F_min_after (R2-6)",
               window_truncated_at_run_end=truncated, legs=legs,
               max_t_below_F_min_s=max(lg["t_below_F_min_s"] for lg in legs),
               max_t_below_F_min_plus_2kN_s=max(lg["t_below_F_min_plus_2kN_s"] for lg in legs))
    return out


# rules 5.2 / rev4 (82nd line): the open-loop rows are C-6 and C-7; C-7 rows may carry criteria_id C-7a / C-7b
# (P3a_G1_B_VB_FB = C-7a, P3a_G1_B_V0_FB = C-7b), judged the same as C-7
OPENLOOP_CIDS = ("C-6", "C-7", "C-7a", "C-7b")
C7_ALIASES = {"C-7a": "C-7", "C-7b": "C-7"}


def openloop_v0_without_v5(row, res):
    """An open-loop row of v5 setting V0 (batch / manifest ``v5_setting``) whose result has no
    ``v5_hydraulics`` block at all (decision 2026-11-14, rules 5.3)."""
    return row.get("v5_setting") == "V0" and isinstance(res, dict) and "v5_hydraulics" not in res


def is_probe_row(row):
    """OC5PROBE rows (r4368.role probe): inputs of the 5.4 k procedure (oc5k) only, not O-C5 main rows."""
    return dig(row, "r4368.role", None) == "probe" or row.get("role") == "probe"


def expected_chrono_tag(row, res, argv):
    cid = row.get("criteria_id") or dig(row, "r4368.criteria_id", None)
    arm = dig(row, "r4368.arm", None)
    setting = row.get("v5_setting")
    if setting is None and isinstance(res, dict):
        setting = "VB" if dig(res, "args.extend_start_tracked", False) else "V0"
    off = arm == "off" or argv_has(argv, "--las-off")
    if cid in OPENLOOP_CIDS:
        return None, "openloop", off
    # rev9 R9-4: LS = v5 setting LS1..LS4 exactly (original 4.1 "VB / LS1~LS4 (③ on)"); an LS row needs a ③ tag
    ext = setting == "VB" or setting in LS_SETTINGS
    if off:
        return (TAG_C4OFF_VB if ext else TAG_C4OFF_V0), "C4OFF_" + ("VB" if ext else "V0"), True
    if ext:
        return TAG_VB, "VB", False
    return TAG_V0, "V0", False


LS_SETTINGS = ("LS1", "LS2", "LS3", "LS4")     # rev9 R9-4 (original 4.1 table, v5 criteria LS1~LS4)
_BATCH_DIR_RE = re.compile(r"^batch_(.+)_\d{8}_\d{6}$")


def bundle_of(batch_dir):
    """Folder-name part of ``batch_<full batch name>_<YYYYmmdd_HHMMSS>`` (rev10 R10-1a), else None."""
    m = _BATCH_DIR_RE.match(Path(batch_dir).name)
    return m.group(1) if m else None


ROWS_MANIFEST_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368/chrono_rows_manifest.json"
# rev10 R10-1b / R10-2: per-row source cases of the LS reading (G-S counts these)
R10_SOURCE_FAIL = ("batch_name_unknown", "manifest_rows_0", "manifest_rows_many", "batch_cases_0",
                   "batch_cases_many")


def load_rows_manifest(path):
    """rev10 R10-1b: the manifest is a judging input. Missing, not JSON, or without ``batches`` -> (None,
    reason): input error (exit 2), the Chrono bundle is not judged (S-11)."""
    p = Path(path)
    if not p.is_file():
        return None, f"rows manifest absent: {p}"
    try:
        m = json.loads(p.read_text("utf-8"))
    except (ValueError, UnicodeDecodeError) as exc:
        return None, f"rows manifest not readable as JSON: {exc!r}"[:300]
    if not isinstance(m, dict) or not isinstance(m.get("batches"), dict):
        return None, "rows manifest has no 'batches' object"
    return m, None


def full_batch_name(batch, batch_dir, manifest):
    """rev10 R10-1a: the full batch name (``V5-RESUME-K1-`` prefix included) = ``batch.json`` top-level
    ``batch`` checked against the folder-name part; no key = folder-name part; a mismatch, nothing to
    determine it with, or a name that is not a manifest ``batches`` key = unknown. Returns (name, why)."""
    folder = bundle_of(batch_dir)
    key = batch.get("batch", MISSING) if isinstance(batch, dict) else MISSING
    if key is not MISSING:
        if not isinstance(key, str) or key != folder:
            return None, f"batch.json batch {key!r} != folder-name part {folder!r}"
        name = key
    elif folder is None:
        return None, "no batch key and the folder name is not batch_<name>_<YYYYmmdd_HHMMSS>"
    else:
        name = folder
    if name not in manifest.get("batches", {}):
        return None, f"{name!r} is not a manifest batch"
    return name, None


def r94_ls_row(manifest, batch_dir, batch, row):
    """rev9 R9-4 with rev10 R10-1: LS reading of one Chrono row from manifest
    ``batches.<full batch name>.rows[].v5_setting`` and ``batch.json`` ``cases[].v5_setting`` of the same
    ``case``. Both sources need exactly one row for the case (else ``undecidable``: batch name unknown,
    manifest rows 0 / several, batch.json cases 0 / several). With one row each: equal and in LS1..LS4 =
    ``ls``; equal and another value, or the value absent / None in both rows = ``not_ls``; one value only
    or different = ``undecidable``. The row name is not read. ``source_case`` holds the R10-1b case."""
    case = row.get("case")
    out = {"manifest_v5_setting": None, "batch_v5_setting": None, "source_ok": False}
    name, why = full_batch_name(batch, batch_dir, manifest)
    out["batch_name"] = name
    if name is None:
        out.update({"class": "undecidable", "source_case": "batch_name_unknown", "why": why})
        return out
    m_rows = manifest["batches"][name].get("rows") if isinstance(manifest["batches"][name], dict) else None
    m_hits = [r for r in m_rows if isinstance(r, dict) and r.get("case") == case] if isinstance(m_rows, list) else []
    b_cases = batch.get("cases") if isinstance(batch, dict) else None
    b_hits = [r for r in b_cases if isinstance(r, dict) and r.get("case") == case] if isinstance(b_cases, list) else []
    out.update(manifest_rows=len(m_hits), batch_cases=len(b_hits))
    for n, label in ((len(m_hits), "manifest_rows"), (len(b_hits), "batch_cases")):
        if n != 1:
            sc = f"{label}_{'0' if n == 0 else 'many'}"
            out.update({"class": "undecidable", "source_case": sc, "why": f"{n} {label.replace('_', ' ')} for the case"})
            return out
    out["source_ok"] = True
    m_val, b_val = m_hits[0].get("v5_setting"), b_hits[0].get("v5_setting")
    out.update(manifest_v5_setting=m_val, batch_v5_setting=b_val)
    if m_val is None and b_val is None:
        out.update({"class": "not_ls", "source_case": "both_values_absent"})
    elif m_val is None or b_val is None:
        out.update({"class": "undecidable", "source_case": "one_value_only", "why": "one value only"})
    elif m_val != b_val:
        out.update({"class": "undecidable", "source_case": "values_differ", "why": "the two values differ"})
    else:
        out.update({"class": "ls" if m_val in LS_SETTINGS else "not_ls", "source_case": "values_equal"})
    return out


GS_KEYS_SCM = ("c2_setup.k1_order_gate", "c2_setup.k1_order_gate_effective",
               "controller_meta.slope_clearance_margin.settings.flat_soil_margin_order_gate",
               "controller_meta.slope_clearance_margin.order_gate.enabled",
               "controller_meta.slope_clearance_margin.order_gate.decisions",
               "p3b_ext.start_condition.crawler_attitude_deg", "p3b_ext.start_condition.R_c_operating",
               "args.floor_roll", "args.floor_pitch", "num_threads_chrono", "placement.omp_wait_policy",
               "hull_hook.requested", "hull_hook.mode", "hull_hook.fallback_reason", "events",
               "v5_hydraulics.controller_tag", "c2_setup.expect_controller.ok", "p3b.weight_N",
               "p3b.P3-3_leg_force.F_min_after_N", "p3b.P3-3_leg_force.F_min_transient_N")
# rev7 R7-4: t_min_after_s left the path-2 list (not in the R7-4 table, never read by path 2; keeping it as
# "always present" would stop rows that did not depart, keeping it conditional would invent a condition).
GS_KEYS_LAS_ON = ("controller_meta.liftoff_approach_slow.settings",)   # path-2 key, not in the R7-4 table
LAS_R74 = ("controller_meta.liftoff_approach_slow.start_s", "controller_meta.liftoff_approach_slow.end_s",
           "controller_meta.liftoff_approach_slow.end_reason", "controller_meta.liftoff_approach_slow.active_periods",
           "controller_meta.liftoff_approach_slow.ramp", "controller_meta.liftoff_approach_slow.ramp.periods_applied")
# rev7 R7-4 table (9 keys): key -> absent allowed when (row, res) holds; required otherwise.
GS_CONDITIONAL_R74 = {
    "p3b.P3-3_leg_force.F_min_after_N": ("p3b.departure.departed is False",
                                         lambda row, res: dig(res, "p3b.departure.departed", MISSING) is False),
    "p3b.P3-3_leg_force.F_min_transient_N": ("p3b.departure.departed is False",
                                             lambda row, res: dig(res, "p3b.departure.departed", MISSING) is False),
    "c2_setup.las_off": ("on arm (r4368.arm != 'off')", lambda row, res: dig(row, "r4368.arm", None) != "off"),
    **{k: ("off arm (r4368.arm == 'off')", lambda row, res: dig(row, "r4368.arm", None) == "off") for k in LAS_R74},
}
GS_CONDITIONAL = set(GS_CONDITIONAL_R74)   # kept name: the keys whose absence can be allowed
NONE_IS_VALUE = ("hull_hook.fallback_reason",) + tuple(GS_CONDITIONAL_R74)


# rev8 R8-3a name table (SCM level rows): <row>/step_series.npz law_locked, [N, 4] int8, legs FL FR RL RR,
# time axis = t_s of the same file (1 ms, same rows as the other keys), values 1 locked / 0 moving / -1 unarmed
LAW_LOCKED_KEY = "law_locked"
LAW_LOCKED_VALUES = (-1, 0, 1)
LAW_LOCKED_DT_S = 1e-3
LAW_LOCKED_DT_TOL_S = 1e-6     # path-2 tolerance on the 1 ms spacing (float sums of the Chrono step)


# rev9 R9-2: the same check on both R8-3a keys (engine -> file, time column of the same file)
LAW_LOCKED_FILES = {"SCM": ("step_series.npz", "t_s"), "L2b": ("pads.npz", "t")}
LEGS = ("FL", "FR", "RL", "RR")


def minus1_pattern(a):
    """rev9 R9-3 on a [N, 4] array with values in {-1, 0, 1}. Returns (patterns, problems, first_armed):
    ``none`` (no -1), ``pre_arming`` (-1 from the start, all four legs leave -1 at the same sample, no -1
    afterwards: locked, revision 6 section 6), else format errors ``whole_run`` (every sample and leg -1),
    ``after_arming`` (a -1 after a 0 or 1 on that leg), ``leg_mismatch`` (legs leave -1 at different
    samples, a leg never leaving included)."""
    import numpy as np  # noqa: PLC0415
    neg = a == -1
    if not neg.any():
        return ["none"], [], 0
    if neg.all():
        return ["whole_run"], ["R9-3: -1 over the whole run (no arming: no plant lock event for J11)"], None
    first = []
    for i in range(a.shape[1]):
        idx = np.flatnonzero(~neg[:, i])
        first.append(int(idx[0]) if idx.size else None)
    pats, prob = [], []
    after = [LEGS[i] for i in range(a.shape[1]) if first[i] is not None and neg[first[i]:, i].any()]
    if after:
        pats.append("after_arming")
        prob.append(f"R9-3: -1 after the first arming on {after}")
    if len(set(first)) > 1:
        pats.append("leg_mismatch")
        prob.append(f"R9-3: legs leave -1 at different samples {dict(zip(LEGS, first, strict=True))}")
    if not pats:
        pats.append("pre_arming")
        return pats, prob, first[0]
    return pats, prob, None


def law_locked_format(path, time_key="t_s"):
    """rev8 R8-3 / R8-3a with rev9 R9-2 / R9-3: presence and format of ``law_locked`` in ``path``
    (SCM ``step_series.npz`` with ``t_s``, L2b ``pads.npz`` with ``t``). Returns a dict with ``present``
    (key in the file), ``ok``, ``problems`` and ``failed_items`` (R9-2 items 1..6 that are not met; empty when
    the format is right) and ``minus1_patterns`` (R9-3). Values are not judged here (J11 is graded by the
    C-5 path 2); per-leg 0->1 / 1->0 counts are recorded (-1 before the first arming counts as locked)."""
    import numpy as np  # noqa: PLC0415
    p = Path(path)
    out = {"file": p.name, "time_key": time_key, "present": False, "ok": False, "problems": [],
           "failed_items": []}
    if not p.is_file():
        out["problems"].append(f"{p.name} absent")
        return out
    z = np.load(p, allow_pickle=False)
    if LAW_LOCKED_KEY not in z.files:
        out["problems"].append("law_locked key absent")
        return out
    out["present"] = True
    a = z[LAW_LOCKED_KEY]
    prob, items = out["problems"], out["failed_items"]

    def bad(item, why):
        prob.append(why)
        if item not in items:
            items.append(item)

    t = None
    if time_key not in z.files:                                     # R9-2 item 1
        bad("1_time_column", f"{time_key} absent (time axis of law_locked)")
    else:
        t = np.asarray(z[time_key], float)
        if t.ndim != 1:
            bad("1_time_column", f"{time_key} shape {tuple(t.shape)} (1-D time column required)")
            t = None
    out["shape"] = list(a.shape)
    if a.ndim != 2 or a.shape[1] != 4:                              # R9-2 item 2
        bad("2_shape", f"shape {tuple(a.shape)} ([N, 4] required)")
    elif t is not None and t.size != a.shape[0]:
        bad("2_shape", f"{time_key} rows {t.size} != law_locked rows {a.shape[0]}")
    if a.dtype != np.int8:                                          # R9-2 item 3
        bad("3_dtype", f"dtype {a.dtype} (int8 required)")
    values_ok = not (a.size and not np.isin(a, LAW_LOCKED_VALUES).all())
    if not values_ok:                                               # R9-2 item 4
        bad("4_values", f"values {sorted(set(np.unique(a).tolist()) - set(LAW_LOCKED_VALUES))} outside {{-1, 0, 1}}")
    if t is not None and t.size > 1:                                # R9-2 item 5
        dt = np.diff(t)
        off = np.abs(dt - LAW_LOCKED_DT_S) > LAW_LOCKED_DT_TOL_S
        out["max_abs_dt_error_s"] = float(np.max(np.abs(dt - LAW_LOCKED_DT_S)))
        if off.any():
            bad("5_spacing", f"{time_key} spacing not 1 ms at {int(off.sum())} steps (first {float(dt[off][0])!r} s)")
    if a.ndim == 2 and a.shape[1] == 4 and a.shape[0] > 0 and values_ok:   # R9-2 item 6 / R9-3
        pats, mprob, first = minus1_pattern(a)
        out["minus1_patterns"] = pats
        if "pre_arming" in pats:
            out["pre_arming_samples"] = first
        for why in mprob:
            bad("6_minus1", why)
    if not prob and a.shape[0] > 1:
        lk = a != 0             # revision 6 section 6: -1 (before the first arming) counts as locked
        out["transitions_per_leg"] = {leg: {"to_locked": int(np.count_nonzero(~lk[:-1, i] & lk[1:, i])),
                                            "to_unlocked": int(np.count_nonzero(lk[:-1, i] & ~lk[1:, i]))}
                                      for i, leg in enumerate(LEGS)}
    out["ok"] = not prob
    return out


def law_locked_target(argv, engine, kind):
    """(file name, time key) of the R8-3a law_locked record of a row, None when the row has none (L1-R,
    open loop, SCM rows other than ``run_S9.py level``)."""
    if kind == "openloop":
        return None
    if engine == "SCM" and "level" in argv:
        return LAW_LOCKED_FILES["SCM"]
    if engine == "L2b":
        return LAW_LOCKED_FILES["L2b"]
    return None


def r82_extend_start(res, argv, tag, is_p3, where, fnd):
    """rev8 R8-2 on a Chrono controller row. ③ is judged by the row tag only (4.1, rev3 R3-C8); the two
    request records must agree with it (argv ``--extend-start-tracked``; ``v5_hydraulics.hydraulic_options
    .extend_start_tracked``, key absent = off, only when the ``v5_hydraulics`` block exists), else S-2. On a ③
    row ``controller_meta.two_pressure.settings.extend_start_rule`` must be ``tracked_bound`` (other value =
    S-2; absent = J-P3 not judgeable, recorded: J-P3 is graded by the C-5 path 2). Non-③ rows: J-P3 not
    applicable, the key is not counted as missing."""
    if is_p3 is None or not isinstance(tag, str):
        return {"status": "tag_unreadable"}       # the tag check above already stopped (S-2)
    p3 = bool(is_p3(tag))
    rec = {"tag_extend_start": p3, "argv_extend_start_tracked": argv_has(argv, "--extend-start-tracked")}
    if rec["argv_extend_start_tracked"] != p3:
        fnd.stop("S-2", where, f"R8-2: argv --extend-start-tracked {rec['argv_extend_start_tracked']} vs tag ③ {p3}")
    v5h = res.get("v5_hydraulics")
    if isinstance(v5h, dict):
        ho = v5h.get("hydraulic_options")
        rec["v5_hydraulic_options_block"] = isinstance(ho, dict)
        rec["v5_extend_start_tracked"] = bool(ho.get("extend_start_tracked", False)) if isinstance(ho, dict) else False
        if rec["v5_extend_start_tracked"] != p3:
            fnd.stop("S-2", where, f"R8-2: v5_hydraulics.hydraulic_options.extend_start_tracked "
                                   f"{rec['v5_extend_start_tracked']} vs tag ③ {p3}")
    else:
        rec["v5_hydraulics_block"] = False     # argv only (R8-2)
    rule = dig(res, "controller_meta.two_pressure.settings.extend_start_rule", MISSING)
    rec["extend_start_rule"] = None if rule is MISSING else rule
    if not p3:
        rec["status"] = "not_applicable"
    elif rule is MISSING:
        rec["status"] = "applicable_rule_missing"
        fnd.note(where, "R8-2: ③ row without controller_meta.two_pressure.settings.extend_start_rule -> "
                        "J-P3 not judgeable (9.3; graded by the C-5 path 2)")
    elif rule != "tracked_bound":
        rec["status"] = "applicable_rule_wrong"
        fnd.stop("S-2", where, f"R8-2: extend_start_rule {rule!r} on a ③ row (tracked_bound required)")
    else:
        rec["status"] = "applicable"
    return rec


def gs_presence(row, res, keys):
    """11.2 key presence with rev7 R7-4: a table key is ``conditional_absent`` only when its absence
    condition holds, else ``result_missing`` (S-11); a key outside the table is ``present`` or ``absent``
    (S-11). A value None counts as present for the keys in NONE_IS_VALUE: R7-4 speaks of the key (an
    existing key with null, e.g. a LAS-b start_s of a row where LAS-b did not start, rev2 R2-2, is
    present); None fallback = no fallback. Other keys keep the earlier path-2 reading (None = absent)."""
    pres, bad = {}, []
    for k in keys:
        v = dig(res, k)
        here = v is not MISSING and (v is not None or k in NONE_IS_VALUE)
        if here:
            pres[k] = "present"
        elif k in GS_CONDITIONAL_R74:
            pres[k] = "conditional_absent" if GS_CONDITIONAL_R74[k][1](row, res) else "result_missing"
        else:
            pres[k] = "absent"
        if pres[k] in ("absent", "result_missing"):
            bad.append(k)
    return pres, bad


def same_commit(recorded, want):
    """Full 40-hex head against the judgement's git_at_start (full or an abbreviation of >= 7 hex)."""
    if not isinstance(recorded, str) or not isinstance(want, str) or len(want) < 7:
        return False
    return recorded.lower().startswith(want.lower())


def r114_launch_head(row, git_at_start, where, fnd):
    """rev11 R11-4 3 / 5: ``batch.json`` ``cases[].code_at_launch.git.head`` vs git_at_start."""
    rec = dig(row, "code_at_launch.git.head", None)
    out = {"git_at_start": git_at_start, "code_at_launch_head": rec}
    if git_at_start is None:
        out["status"] = "not_checked"
        fnd.undec(where, "R11-4: --git-at-start not given (commit identity not checked)")
    elif not isinstance(rec, str):
        out["status"] = "launch_head_absent"
        fnd.stop("S-12", where, "R11-4: batch.json cases[].code_at_launch.git.head absent")
    elif not same_commit(rec, git_at_start):
        out["status"] = "launch_head_differs"
        fnd.stop("S-12", where, f"R11-4: code_at_launch.git.head {rec[:12]} != git_at_start {git_at_start}")
    else:
        out["status"] = "ok"
    return out


def row_is_openloop(row):
    cid = row.get("criteria_id") or dig(row, "r4368.criteria_id", None)
    return cid in OPENLOOP_CIDS


def r114_result_head(res, out114, where, fnd, record_only=False):
    """rev11 R11-4 4: level / L2b / L1-R rows are also checked against ``result.json``
    ``code_state.git_at_start`` (head) where that record exists. rev12 R12-4: on open-loop rows the value
    and its equality with git_at_start are recorded only (``record_only``)."""
    v = dig(res, "code_state.git_at_start", MISSING)
    head = v.get("head") if isinstance(v, dict) else (v if isinstance(v, str) else None)
    out114["code_state_head"] = head if v is not MISSING else None
    if v is MISSING or out114.get("git_at_start") is None:
        out114["code_state"] = "absent" if v is MISSING else "not_checked"
        return
    if record_only:
        out114["code_state"] = "openloop_record_" + ("same" if same_commit(head, out114["git_at_start"]) else "differs")
        return
    if not same_commit(head, out114["git_at_start"]):
        out114["code_state"] = "differs"
        fnd.stop("S-12", where, f"R11-4: result.json code_state.git_at_start head {str(head)[:12]} != "
                                f"git_at_start {out114['git_at_start']}")
    else:
        out114["code_state"] = "ok"


def r114_summary(rows, git_at_start):
    s = {"git_at_start": git_at_start, "launch_head": {}, "code_state": {}}
    for r in rows:
        x = r.get("r114") or {}
        for k, d in (("status", s["launch_head"]), ("code_state", s["code_state"])):
            if k in x:
                d[x[k]] = d.get(x[k], 0) + 1
    return s


def chrono_row(batch_dir, batch, row, data_root, is_p3, gs_mode, fnd, commits, manifest=None, git_at_start=None,
               imua_ctx=None):
    """One Chrono row of the 436.8 layer. ``imua_ctx`` (imua mode, [정의 A-1] / [A-2]): the expected tag is the 436.8
    tag + ``_IMUA`` and the row's ``controller_meta.imu_sensor`` must equal the ``chrono_c2`` cell (else S-2)."""
    case = row.get("case")
    argv = [str(a) for a in row.get("argv", [])]
    engine = engine_of(argv)
    cid = row.get("criteria_id") or dig(row, "r4368.criteria_id", None)
    where = f"{Path(batch_dir).name}:{case}"
    out = {"case": case, "criteria_id": cid, "engine": engine, "rc": row.get("rc"), "pool": row.get("pool"),
           "planned_pool": row.get("planned_pool"), "role": dig(row, "r4368.role", None),
           "d1_id": row.get("d1_id") or dig(row, "r4368.d1_id", None)}
    # rev9 R9-4 / rev10 R10-1: LS reading from the manifest row and the batch.json case (used for J11 on
    # C-5 rows only; J11 is graded by the C-5 path 2, here it is recorded and an LS row must carry a ③ tag)
    out["r94_ls"] = r94_ls_row(manifest, batch_dir, batch, row)
    if gs_mode and not out["r94_ls"]["source_ok"]:
        # rev10 R10-2: G-S checks the full batch name and exactly one case row in each source
        fnd.stop("S-11", where, f"G-S R10-2: {out['r94_ls']['source_case']} ({out['r94_ls'].get('why')})")
    head = dig(row, "code_at_launch.git.head", None)
    commits.setdefault(head, []).append(case)
    # rev11 R11-4: every Chrono row (open loop included) carries code_at_launch.git.head = the judgement's
    # git_at_start; absent or different = S-12 (scope widened by R11-4 5)
    out["r114"] = r114_launch_head(row, git_at_start, where, fnd)
    # rev12 R12-2: clean / dirty / paths of a Chrono row are recorded only (no stop); the commit identity
    # is the head (R11-4). The pre-run audit checks the checkout.
    out["launch_git_record"] = {k: dig(row, f"code_at_launch.git.{k}", None) for k in ("clean", "dirty", "paths")}
    if dig(row, "code_at_launch.git.dirty", []) not in ([], None) or dig(row, "code_at_launch.git.clean", True) is False:
        fnd.note(where, f"R12-2: dirty tree at launch recorded {dig(row, 'code_at_launch.git.dirty', None)!r}")
    if row.get("rc") not in (0, None):
        fnd.undec(where, f"rc = {row.get('rc')} (run error, P-15)")
    if imua_ctx is not None and engine == "L2b":
        # r14 [정의 A-11]: s8c_check.batch_dir / <--only>, equal to the case-log runner line; no tag / window search
        rpath, rec = imua_l2b_result(batch_dir, row, data_root)
        out["imua_a11_folder"] = rec
        if rpath is None:
            out["result_json"] = None
            fnd.undec(where, f"[정의 A-11] L2b row folder: input missing (판정 불가): {rec.get('why')}")
            return out
    elif engine in ("L2b", "L1-R"):
        # rev7 R7-5: the row folder comes from the case log (relocated under the result root if needed),
        # else the unique runner folder in the row time window +-2 s; otherwise the row is not judged (stop)
        rpath, r75 = resolve_runner_row(batch_dir, row, data_root, argv)
        out["r75_folder"] = r75
        s8 = dig(row, "s8c_check.result_json", None) or dig(row, "s6c_check.result_json", None)
        if rpath is not None and isinstance(s8, str) and Path(s8).resolve() != Path(rpath).resolve():
            fnd.note(where, f"R7-5: batch.json result_json {s8} differs from the case-log folder {rpath}")
        if rpath is None:
            out["result_json"] = None
            fnd.stop("S-11", where, r75.get("why", "R7-5: row folder not found"))
            return out
    else:
        rpath = resolve_result(batch_dir, row, data_root)
    out["result_json"] = str(rpath) if rpath else None
    if rpath is None:
        fnd.undec(where, "result.json not found")
        return out
    res = json.loads(rpath.read_text("utf-8"))
    out["result_sha256"] = sha256_file(rpath)
    r114_result_head(res, out["r114"], where, fnd, record_only=row_is_openloop(row))
    want_tag, kind, off = expected_chrono_tag(row, res, argv)
    if imua_ctx is not None:
        # r14 [정의 A-1] / [A-11]: the 436.8 entry of the same case name gives the tag (+ _IMUA) and the attributes
        entry = imua_ctx["entries"].get(str(case))
        if entry is None:
            want_tag = None
            fnd.stop("S-2", where, "[정의 A-11]: no 436.8 rows-manifest entry of this case name")
        else:
            want_tag, problems = imua_row_attributes(row, entry)
            for p in problems:
                fnd.stop("S-2", where, f"[정의 A-11]: {p}")
    out["kind"] = kind
    if kind == "openloop":
        out["r94_ls"]["class"] = "not_applicable"      # no controller: no LS reading (sources still checked)
    if cid == "C-5" and out["r94_ls"]["class"] == "undecidable":
        fnd.note(where, f"R9-4 / R10-1b: LS reading not judgeable ({out['r94_ls']['source_case']}: "
                        f"{out['r94_ls'].get('why')}): an actual fallback leg n_late > 0 on this row stops "
                        "(H-7 / L-e); the judgement document writes 'LS 판별 불가' and the case")
    # ---- G-S key presence (11.2, RV1-10 f): presence only, no values
    if gs_mode:
        keys = GS_KEYS_SCM + (() if off else GS_KEYS_LAS_ON) + tuple(k for k in GS_CONDITIONAL_R74
                                                                     if k not in GS_KEYS_SCM) \
            if engine == "SCM" else (
            "controller_tag", "expect_controller.ok", "expect_controller.controller_tag",
            "controller_meta.slope_clearance_margin.settings.flat_soil_margin_order_gate",
            "controller_meta.slope_clearance_margin.order_gate.enabled",
            "controller_meta.slope_clearance_margin.order_gate.decisions",
            "controller_meta.liftoff_approach_slow.settings")
        if engine in ("L2b", "L1-R"):
            evp = Path(rpath).parent / "controller_events.json"
            out["gs_controller_events_json"] = "present" if evp.is_file() else "absent"
            if not evp.is_file():
                fnd.stop("S-11", where, "G-S: controller_events.json absent")
        if kind == "openloop":
            keys = ("v5_hydraulics.controller_options.applied", "p3a.checks", "num_threads_chrono",
                    "hull_hook.mode")
            if openloop_v0_without_v5(row, res):        # decision 2026-11-14: V0 open loop has no v5 block
                keys = keys[1:]
        elif engine == "SCM" and not isinstance(res.get("v5_hydraulics"), dict):
            # rev8 R8-2: SCM rows without a v5_hydraulics block (V0, S6SEED) are normal; their tag is the
            # --expect-controller value with c2_setup.expect_controller.ok
            keys = tuple(k for k in keys if k != "v5_hydraulics.controller_tag")
            out["gs_v5_hydraulics_block"] = False
        keys = tuple(dict.fromkeys(keys))
        pres, bad = gs_presence(row, res, keys)
        for k in bad:
            fnd.stop("S-11", where, f"G-S key {pres[k]}: {k}" + (
                f" (R7-4: absence allowed only when {GS_CONDITIONAL_R74[k][0]})" if k in GS_CONDITIONAL_R74 else ""))
        arm = dig(row, "r4368.arm", None)
        if engine == "SCM" and (arm == "off") != bool(off):
            fnd.note(where, f"r4368.arm {arm!r} vs path-2 off arm {off} (R7-4 uses r4368.arm)")
        out["gs_keys"] = pres
        out["gs_conditional_absent"] = sorted(k for k, v in pres.items() if v == "conditional_absent")
        if kind != "openloop":
            # rev9 R9-1: expect_controller.ok false or absent = S-2, and in G-S also S-11 (11.2 failure)
            ok_flag, ok_path = first_path(res, ("expect_controller.ok", "c2_setup.expect_controller.ok"))
            out["r91_expect_controller_ok"] = None if ok_flag is MISSING else ok_flag
            if ok_flag is not True:
                why = f"R9-1: expect_controller.ok = {'absent' if ok_flag is MISSING else repr(ok_flag)}"
                fnd.stop("S-2", where, why)
                fnd.stop("S-11", where, why + " (G-S failure, 11.2)")
        tgt = law_locked_target(argv, engine, kind)
        if tgt is not None:
            # rev8 R8-3 / rev9 R9-2, R9-5, R9-6: the 1 ms law_locked record is a G-S key (11.2) of every
            # SCM level and L2b row, whatever the row kind; absent or malformed = S-11
            ll = law_locked_format(Path(rpath).parent / tgt[0], tgt[1])
            ll["engine"] = engine
            out["gs_law_locked"] = ll
            if not ll["ok"]:
                fnd.stop("S-11", where, f"G-S law_locked (R9-2 / R9-5, {engine} {tgt[0]}): {'; '.join(ll['problems'])}")
        return out
    # ---- tag (4.1, RV1-10 a)
    if kind == "openloop":
        if openloop_v0_without_v5(row, res):
            # decision 2026-11-14 (rules 5.3 "V0, flow items not applicable"): a V0 open-loop run has no
            # v5_hydraulics block; no controller is the normal state (disclosed in the judgement document)
            out["openloop_v5_block"] = "absent (V0 open loop, normal)"
            fnd.note(where, "V0 open-loop row without v5_hydraulics block: no controller (5.3, decision 2026-11-14)")
        elif dig(res, "v5_hydraulics.controller_options.applied", None) is not False:
            fnd.stop("S-2", where, "open-loop row: controller_options.applied is not false")
    else:
        exp_arg = argv_value(argv, "--expect-controller")
        if exp_arg != want_tag:
            fnd.stop("S-2", where, f"--expect-controller {exp_arg!r} != {want_tag!r}")
        rec_tag, tag_path = first_path(res, ("controller_tag", "v5_hydraulics.controller_tag"))
        ok_flag, _ = first_path(res, ("expect_controller.ok", "c2_setup.expect_controller.ok"))
        name, _ = first_path(res, ("expect_controller.name", "c2_setup.expect_controller.name",
                                   "expect_controller.controller_tag"))
        # rev8 R8-2 (original 6, RV1-10 a): the tag of a Chrono row is its --expect-controller value with
        # a true expect_controller check. A recorded tag must agree; SCM rows without a v5_hydraulics
        # block (V0, S6SEED) carry none, which is not a stop.
        tag = exp_arg if isinstance(exp_arg, str) else MISSING
        out["tag"] = None if tag is MISSING else tag
        out["tag_recorded"] = None if rec_tag is MISSING else rec_tag
        out["tag_source"] = "argv --expect-controller"
        if rec_tag is MISSING:
            if engine == "SCM" and not isinstance(res.get("v5_hydraulics"), dict):
                fnd.note(where, "no recorded controller_tag (no v5_hydraulics block): tag = --expect-controller (R8-2)")
            else:
                fnd.stop("S-2", where, f"recorded tag missing (expected {want_tag!r})")
        elif rec_tag != want_tag:
            fnd.stop("S-2", where, f"recorded tag {rec_tag!r} != {want_tag!r}")
        out["r91_expect_controller_ok"] = None if ok_flag is MISSING else ok_flag
        if ok_flag is not True:
            # rev9 R9-1: the bundle stops (S-2); J-P3 alone is not set to not judgeable
            fnd.stop("S-2", where, f"R9-1: expect_controller.ok = {'absent' if ok_flag is MISSING else repr(ok_flag)}")
        if name != want_tag:
            fnd.stop("S-2", where, f"expect_controller ok={ok_flag!r} name={name!r}")
        if is_p3 is not None and tag is not MISSING and isinstance(tag, str):
            p3_want = kind in ("VB", "C4OFF_VB")
            if is_p3(tag) != p3_want:
                fnd.stop("S-2", where, f"is_extend_start_tag({tag}) = {is_p3(tag)}")
            if out["r94_ls"]["class"] == "ls" and not is_p3(tag):
                fnd.stop("S-2", where, f"R9-4: LS row (v5_setting {out['r94_ls']['batch_v5_setting']}) with a non-③ tag {tag!r}")
        out["jp3_scope"] = r82_extend_start(res, argv, tag, is_p3, where, fnd)
        if imua_ctx is not None:
            code, why = imu_sensor_check(dig(res, IMUA_CHRONO_SENSOR_PATH), imua_ctx["cells"], IMUA_CELL_CHRONO)
            out["imua_sensor_block"] = "equal" if code is None else code
            if code:
                fnd.stop(code, where, why)
    # ---- forbidden argv / env (4.2)
    for opt in CHRONO_FORBIDDEN_ARGV:
        if argv_has(argv, opt):
            allowed = off and kind != "openloop" and ((opt == "--las-off") or
                                                      (opt == "--k1-order-gate" and argv_value(argv, opt) == "on"))
            if not allowed:
                fnd.stop("S-3", where, f"forbidden argv {opt}")
    if off and not (argv_has(argv, "--las-off") and argv_value(argv, "--k1-order-gate") == "on"):
        fnd.stop("S-3", where, "C-4 off arm without '--las-off --k1-order-gate on'")
    if any("pre_" in Path(a).name and a.endswith("_preset_runner.py") for a in argv):
        fnd.stop("S-3", where, "pre_*_preset_runner.py in argv")
    start_env = row.get("start_env") if isinstance(row.get("start_env"), dict) else {}
    if SHADOW_ENV in start_env:
        fnd.stop("S-3", where, f"{SHADOW_ENV} in start_env")
    if engine == "SCM":
        for opt in SCM_FORBIDDEN_ARGV:
            if argv_has(argv, opt):
                fnd.stop("S-3", where, f"forbidden argv {opt}")
        for e in SCM_FORBIDDEN_ENV:
            if e in start_env:
                fnd.stop("S-3", where, f"{e} in start_env")
        if row.get("hull_hook_env") not in (None, {}, ""):
            fnd.stop("S-3", where, f"hull_hook_env = {row.get('hull_hook_env')!r}")
        henv = dig(res, "hull_hook.env", {})
        if isinstance(henv, dict):
            for e in SCM_FORBIDDEN_ENV:
                if henv.get(e) not in (None, ""):
                    fnd.stop("S-3", where, f"result hull_hook.env.{e} = {henv.get(e)!r}")
    # ---- record checks (4.2, RV1-10 b)
    if kind != "openloop":
        gate = dig(res, "c2_setup.k1_order_gate", None)
        eff = dig(res, "c2_setup.k1_order_gate_effective", None)
        if engine in ("L2b", "L1-R") and gate is None and eff is None:
            # L2b / L1-R results carry no c2_setup block: same meaning = no --k1-order-gate in argv
            # (request 'preset') and the order gate recorded on (effective)
            gate = "on" if argv_value(argv, "--k1-order-gate") == "on" else (
                "preset" if not argv_has(argv, "--k1-order-gate") else argv_value(argv, "--k1-order-gate"))
            eff = dig(res, "controller_meta.slope_clearance_margin.order_gate.enabled", None)
            fnd.note(where, "k1_order_gate request read from argv, effective from order_gate.enabled (L2b / L1-R, R2-3)")
            if not isinstance(res.get("controller_meta"), dict) or eff is None:
                fnd.undec(where, "controller_meta / order_gate.enabled missing (R2-3, 9.3)")
        if gate != ("on" if off else "preset"):
            fnd.stop("S-3", where, f"k1_order_gate request = {gate!r}")
        if eff is not True:
            fnd.stop("S-3", where, f"k1_order_gate_effective = {eff!r}")
        if dig(res, "controller_meta.slope_clearance_margin.settings.flat_soil_margin_order_gate", None) is not True:
            fnd.stop("S-3", where, "flat_soil_margin_order_gate not true")
        las = dig(res, "controller_meta.liftoff_approach_slow")
        las_off_rec = dig(res, "c2_setup.las_off", None)
        if off:
            if las_off_rec is not True:
                fnd.stop("S-3", where, f"C-4 off arm: c2_setup.las_off = {las_off_rec!r}")
            if isinstance(las, dict) and dig(las, "settings.enable", False) is True:
                fnd.stop("S-3", where, "C-4 off arm: liftoff_approach_slow enabled")
        else:
            if las_off_rec not in (None, False):
                fnd.stop("S-3", where, f"c2_setup.las_off = {las_off_rec!r} on an on-arm row")
            check_las_settings(las.get("settings") if isinstance(las, dict) else None, where, fnd)
        # ---- K1 classification (7.2)
        events = res.get("events") if isinstance(res.get("events"), list) else None
        sk = None
        if events is not None:
            sk = sum(1 for e in events if isinstance(e, dict) and e.get("name") == EV_SKIP_ORDER)
        else:
            ev_path = Path(rpath).parent / "controller_events.json"
            if ev_path.is_file():
                parsed = [parse_c2event(s) for s in json.loads(ev_path.read_text("utf-8"))]
                if all(p is not None for p in parsed):
                    sk = sum(1 for p in parsed if p[1] == EV_SKIP_ORDER)
        fam = family_chrono(res, engine)
        out["family"] = fam
        out["k1"] = classify_k1(las if las is not None else MISSING,
                                dig(res, "controller_meta.slope_clearance_margin.order_gate"),
                                sk, fam, where, fnd, las_absent_ok=off)
        lasd = las if isinstance(las, dict) else {}
        out["las"] = {"start_s": lasd.get("start_s"), "end_s": lasd.get("end_s"),
                      "end_reason": lasd.get("end_reason")}
        if events is not None:
            out["fault_stroke_end"] = sum(1 for e in events if isinstance(e, dict)
                                          and event_name_split(str(e.get("name")))[0] == EV_FAULT_STROKE_END)
    # ---- identity (6, S-4)
    if engine == "SCM":
        ident = {"num_threads_chrono": res.get("num_threads_chrono"),
                 "start_env_OMP": start_env.get("OMP_WAIT_POLICY"),
                 "result_omp": dig(res, "placement.omp_wait_policy", None),
                 "hull_requested_row": row.get("hull_hook_requested"),
                 "hull_effective_row": dig(row, "hull_hook_effective.mode", None),
                 "hull_fallback_row": dig(row, "hull_hook_effective.fallback_reason", None),
                 "hull_mode_result": dig(res, "hull_hook.mode", None),
                 "hull_requested_result": dig(res, "hull_hook.requested", None),
                 "hull_fallback_result": dig(res, "hull_hook.fallback_reason", None),
                 "power_throttling_off_ok": dig(res, "placement.power_throttling_off_ok", None),
                 "affinity_logical_processors": dig(res, "placement.affinity_logical_processors", None),
                 # rev7 R7-6: the applied pool mask is recorded; a false affinity_mask_ok is written in the
                 # judgement document (6 "affinity change"), it is not a stop
                 "affinity_mask_process": dig(res, "placement.affinity_mask_process", None),
                 "affinity_mask_ok": dig(res, "placement.affinity_mask_ok", None),
                 "placement_applied_row": row.get("placement_applied")}
        out["identity"] = ident
        if ident["affinity_mask_ok"] is False:
            fnd.note(where, f"placement.affinity_mask_ok false (mask {ident['affinity_mask_process']!r}, R7-6: "
                            "write in the judgement document)")
        if ident["num_threads_chrono"] != SCM_THREADS or argv_value(argv, "--threads") != str(SCM_THREADS):
            fnd.stop("S-4", where, f"threads {ident['num_threads_chrono']!r} / argv {argv_value(argv, '--threads')!r}")
        if ident["start_env_OMP"] != "PASSIVE" or ident["result_omp"] != "PASSIVE":
            fnd.stop("S-4", where, f"OMP_WAIT_POLICY start_env {ident['start_env_OMP']!r} result {ident['result_omp']!r}")
        if not (ident["hull_requested_row"] == "fast" and ident["hull_effective_row"] == "fast"
                and ident["hull_mode_result"] == "fast" and ident["hull_fallback_row"] is None
                and ident["hull_fallback_result"] is None):
            fnd.stop("S-4", where, "hull hook not fast or fallback_reason present")
    pool_ok = row.get("pool") == row.get("planned_pool") == "pcore"
    out["hash_compare_allowed"] = bool(pool_ok)
    if not pool_ok:
        fnd.note(where, f"pool {row.get('pool')!r} planned {row.get('planned_pool')!r}: no hash comparison (6)")
    # ---- start condition (2, 7.4)
    sc = dig(res, "p3b_ext.start_condition", None)
    if isinstance(sc, dict):
        rc = resolve_rc(sc.get("crawler_attitude_deg"))
        out["R_c_path2"] = rc
        out["R_c_recorded"] = sc.get("R_c_operating")
        out["crawler_attitude_deg"] = sc.get("crawler_attitude_deg")
        out["floor_deg"] = [dig(res, "args.floor_roll", None), dig(res, "args.floor_pitch", None)]
        if rc is not None and num(sc.get("R_c_operating")) is not None and not same_value(rc, sc["R_c_operating"]):
            fnd.note(where, f"R_c path2 {rc} vs recorded {sc['R_c_operating']} (K-10 tolerance exceeded)")
        out["outside_start_condition"] = None if rc is None else bool(t_gt(rc, RC_LIMIT))
        if out["outside_start_condition"]:
            out["P3-3_within"] = first_path(res, ("p3b.checks.P3-3_within", "p3b.P3-3_leg_force.within"))[0]
            if out["P3-3_within"] is MISSING:
                out["P3-3_within"] = None
    # ---- 1 ms recount (9.1 C-8; done for every SCM level row that has the series)
    step = Path(rpath).parent / "step_series.npz"
    if engine == "SCM" and kind != "openloop" and step.is_file():
        w = num(dig(res, "p3b.weight_N", None))
        if w is None:
            fnd.undec(where, "p3b.weight_N missing: departure not recomputed")
        else:
            rec = series_force_recount(step, w)
            out["series"] = rec
            if rec.get("t_departure_s") is None:
                fnd.note(where, "t_D undefined: F<F_min times are missing (R2-5)")
                if cid in ("C-8a", "C-8b") and not is_probe_row(row):
                    fnd.undec(where, "t_D undefined (R2-5)")
            stored_td = num(dig(res, "p3b.departure.t_departure_s", None))
            if rec.get("t_departure_s") is not None and stored_td is not None and not same_value(rec["t_departure_s"], stored_td):
                fnd.note(where, f"departure path2 {rec['t_departure_s']} vs recorded {stored_td}")
            fa_rec = dig(res, "p3b.P3-3_leg_force.F_min_after_N", None)
            if rec.get("legs") and isinstance(fa_rec, list) and len(fa_rec) == 4:
                diffs = [i for i in range(4) if not same_value(rec["legs"][i]["F_min_after_N"], fa_rec[i])]
                if diffs:
                    fnd.note(where, f"F_min_after path2 vs recorded differ on legs {diffs}")
    # ---- rev8 R8-3 / rev9 R9-2, R9-5, R9-6: law_locked record of the SCM level and L2b rows (J11 input;
    # J11 itself is the C-5 path 2's). C-5 rows of both engines: not judgeable + stop and ask; other rows:
    # "input missing", recorded and counted (no stop).
    tgt = law_locked_target(argv, engine, kind)
    if tgt is not None:
        ll = law_locked_format(Path(rpath).parent / tgt[0], tgt[1])
        ll["engine"] = engine
        out["law_locked"] = ll
        if not ll["ok"]:
            if cid == "C-5":
                ll["handling"] = "c5_not_judgeable_stop"
                fnd.undec(where, f"R9-5: law_locked ({engine} {tgt[0]}) {'; '.join(ll['problems'])} -> J11 not "
                                 "judgeable (9.3); the fallback-leg n_late > 0 stop (H-7 / L-e) cannot be "
                                 "checked: stop the bundle and ask")
            else:
                ll["handling"] = "input_missing_recorded"
                fnd.note(where, f"R9-6: law_locked ({engine} {tgt[0]}) {'; '.join(ll['problems'])} (row outside "
                                "C-5: J11 input missing, recorded)")
    # ---- O-C5 (7.4, S-9, S-10)
    if cid in ("C-8a", "C-8b") and is_probe_row(row):
        # rules 5.4: a probe gives R_c for the k procedure (oc5k); the O-C5 main-row block does not apply
        out["oc5"] = {"probe": True, "note": "O-C5 main-row block not applied to a probe (5.4); see oc5k"}
    elif cid in ("C-8a", "C-8b"):
        oc = {"k_from_argv": None}
        fr, fp = fnum(argv_value(argv, "--floor-roll")), fnum(argv_value(argv, "--floor-pitch"))
        if fr is not None and fp is not None:
            k = round(fr / OC5_BASE_DEG[0], K_DECIMALS)
            oc["k_from_argv"] = k
            oc["floor_consistent_with_k"] = (round(k * OC5_BASE_DEG[0], 4) == fr and round(k * OC5_BASE_DEG[1], 4) == fp)
            if not oc["floor_consistent_with_k"]:
                fnd.note(where, "floor arguments not of the form round(k * base, 4) for one k (5.4-8)")
        rc = out.get("R_c_path2")
        if rc is None:
            fnd.undec(where, "O-C5: R_c not computable")
        elif t_gt(rc, RC_LIMIT):
            fnd.stop("S-10", where, f"O-C5 main row R_c = {rc:.6f} > 1 (5.4-9)")
        else:
            legs = (out.get("series") or {}).get("legs")
            if not legs:
                fnd.undec(where, "O-C5: no 1 ms recount (no departure or no step_series.npz)")
            else:
                m = min(lg["F_min_after_N"] for lg in legs)
                leg_i = min(range(4), key=lambda i: legs[i]["F_min_after_N"])
                oc.update(m_path2_N=m, m_leg=("FL", "FR", "RL", "RR")[leg_i], margin_N=m - F_MIN_N)
                fa_rec = dig(res, "p3b.P3-3_leg_force.F_min_after_N", None)
                if isinstance(fa_rec, list) and all(num(x) is not None for x in fa_rec):
                    oc["m_result_json_N"] = min(fa_rec)
                if t_lt(m, F_MIN_N):
                    oc["tier"] = "stop"
                    fnd.stop("S-9", where, f"O-C5: m = {m:.3f} N < F_min (path-2 1 ms recount)")
                elif t_lt(m, F_MIN_N + G_BAND_N):
                    oc["tier"] = "record_with_margin"
                else:
                    oc["tier"] = "record"
                if "m_result_json_N" in oc:
                    tier_rj = ("stop" if t_lt(oc["m_result_json_N"], F_MIN_N) else
                               "record_with_margin" if t_lt(oc["m_result_json_N"], F_MIN_N + G_BAND_N) else "record")
                    oc["tier_result_json"] = tier_rj
                    # rev2 R2-6: either path below F_min -> S-9 until decided; the two-path comparison of
                    # tiers (R2-6 2..4) is done in the judgement document, not here
                    if tier_rj == "stop" and oc["tier"] != "stop":
                        fnd.stop("S-9", where, "O-C5: result.json m < F_min (R2-6 5)")
                    if tier_rj != oc["tier"]:
                        fnd.note(where, f"O-C5 tier path2 {oc['tier']} vs result.json m {tier_rj}")
        out["oc5"] = oc
    return out


def cmd_chrono(args, repo):
    is_p3, mod_info = load_is_extend_start(repo)
    fnd = Findings()
    rows = []
    commits = {}
    per_cid = {}
    gas = getattr(args, "git_at_start", None)
    if not isinstance(gas, str) or len(gas) < 7:
        # rev12 R12-3: --git-at-start is required (judgement and G-S); missing = input error, not judged
        fnd.stop("S-11", "--git-at-start", f"R12-3 input error: --git-at-start {gas!r} (required, >= 7 hex)")
        return {"rows": [], "input_error": "R12-3 --git-at-start missing",
                "batches_not_judged": [str(b) for b in args.batch], **fnd.as_dict()}, fnd.status()
    mpath = Path(args.rows_manifest) if getattr(args, "rows_manifest", None) else repo / ROWS_MANIFEST_REL
    manifest, merr = load_rows_manifest(mpath)
    if manifest is None:
        # rev10 R10-1b: input error, the Chrono bundles are not judged (S-11, exit 2)
        fnd.stop("S-11", "rows manifest", f"R10-1b input error: {merr}")
        return {"rows": [], "rows_manifest": str(mpath), "rows_manifest_error": merr,
                "batches_not_judged": [str(b) for b in args.batch], **fnd.as_dict()}, fnd.status()
    imua_ctx = None
    if tag_mode_of(args) == TAG_MODE_IMUA:
        imua_ctx = {"scope": Findings(), "table": {}, "ra": None}
        imua_ctx["cells"], imua_ctx["expected"] = load_imua_expected(imua_expected_path(args, data_root_of(args, repo)))
        if args.gs:
            imua_ctx["scope"].stop(IMUA_SCOPE_CODE, "--gs", "[정의 A-4]: G-S is not an imua bundle")
        c5, c5_problems = imua_c5_context(args.imua_c5_manifest, manifest)
        imua_ctx.update(c5)
        if imua_ctx["cells"].get(IMUA_CELL_CHRONO) is None or c5_problems:
            # r14 [정의 A-2]: chrono_c2 null = C-5 input error; [A-11]: rows list / 436.8 entries unusable
            why = c5_problems or ["[정의 A-2]: expected cell chrono_c2 is null / missing (C-5 input error)"]
            fnd.stop("S-11", "imua C-5 inputs", "; ".join(why))
            return {"rows": [], "input_error": "imua C-5 inputs", "imua": imua_report_block(imua_ctx),
                    "batches_not_judged": [str(b) for b in args.batch], **fnd.as_dict()}, fnd.status()
        manifest = imua_ctx["view"]          # the R9-4 / R10-1 LS reading reads the 436.8 entries by case name
    for bd in args.batch:
        batch, cases = batch_rows(bd)
        gs_mode = args.gs or "-GS_" in Path(bd).name
        if batch.get("mixed_hull_mode") is True or "MIXED_HULL_MODE" in json.dumps(batch.get("warnings", "")):
            fnd.stop("S-4", Path(bd).name, "MIXED_HULL_MODE")
        if imua_ctx is not None:
            imua_rows_file_check(bd, imua_ctx, fnd)
        for row in cases:
            if imua_ctx is not None and not imua_chrono_row_in_scope(row, bd, gs_mode, imua_ctx["scope"]):
                continue
            # rev26 B-5: chrono_row uses its root only for the result-file look-ups (resolve_result,
            # resolve_runner_row, runner_root), all D sites
            r = chrono_row(bd, batch, row, data_root_of(args, repo), is_p3, gs_mode, fnd, commits, manifest,
                           getattr(args, "git_at_start", None), imua_ctx)
            rows.append(r)
            if not gs_mode and not is_probe_row(row):
                cc = C7_ALIASES.get(r["criteria_id"], r["criteria_id"])    # C-7a / C-7b count as C-7 (rev4)
                per_cid[cc] = per_cid.get(cc, 0) + 1
    real_heads = [h for h in commits if h is not None]
    if len(real_heads) > 1 and not args.gs:
        fnd.stop("S-12", "batches", f"{len(real_heads)} launch commits: {sorted(real_heads)}")
    if imua_ctx is not None:
        # [정의 A-3]: C-5 35 judged rows (0 = 판정 불가, other = set-up defect); the 436.8 count table is not used
        n5 = per_cid.get("C-5", 0)
        if n5 == 0:
            fnd.undec("C-5", "[정의 A-3]: 0 judged rows (판정 불가, not a pass)")
        if n5 != IMUA_JUDGED_ROWS["C-5"]:
            fnd.stop("S-15", "C-5", f"[정의 A-3]: {n5} rows, imua says {IMUA_JUDGED_ROWS['C-5']}")
        want_cases = sorted(str(r.get("case")) for r in imua_ctx["rows"]["rows"])
        got_cases = sorted(str(r.get("case")) for r in rows if r.get("criteria_id") == "C-5")
        if got_cases != want_cases:
            fnd.stop("S-15", "C-5", "[정의 A-11]: batch C-5 cases != imua_c5_manifest.json rows "
                                    f"(missing {sorted(set(want_cases) - set(got_cases))[:10]}, "
                                    f"extra {sorted(set(got_cases) - set(want_cases))[:10]})")
    elif args.check_counts:
        for cid, (lo, hi) in CHRONO_COUNTS.items():
            n = per_cid.get(cid, 0)
            if not lo <= n <= hi:
                fnd.stop("S-15", cid, f"{n} rows, rules say {lo}..{hi}")
        if args.c2_expected is not None and per_cid.get("C-2", 0) != args.c2_expected:
            fnd.stop("S-15", "C-2", f"{per_cid.get('C-2', 0)} rows, H-2 output says {args.c2_expected}")
        if args.c2_psc is not None and args.c2_psc > 2:
            fnd.stop("S-15", "C-2", f"PS-c rows {args.c2_psc} > 2 (RV1-10 g)")
        # rev2 R2-8: the four fixed C-2 rows exactly once each, + RV1-10 g ranges
        c2 = [r for r in rows if r.get("criteria_id") == "C-2"]
        fixed = [r for r in c2 if r.get("d1_id") in C2_FIXED]
        psc = [r for r in c2 if r not in fixed and ("PSC" in str(r.get("d1_id")) or "D1PSC" in str(r.get("case")))]
        extra = [r for r in c2 if r not in fixed and r not in psc]
        ids = sorted(str(r.get("d1_id")) for r in fixed)
        if ids != sorted(C2_FIXED):
            fnd.stop("S-15", "C-2", f"fixed rows {ids}, rules say {sorted(C2_FIXED)} once each (R2-8)")
        if not (0 <= len(extra) <= 4 and len(psc) <= 2 and 4 <= len(c2) <= 10):
            fnd.stop("S-15", "C-2", f"baseline extra {len(extra)} (0..4), PS-c {len(psc)} (0..2), total {len(c2)} (4..10)")
    out_rows = [{k: v for k, v in r.items()} for r in rows]
    outside = [r["case"] for r in rows if r.get("outside_start_condition")]
    k1_table = {}
    for r in rows:
        cl = (r.get("k1") or {}).get("class")
        if cl:
            k1_table.setdefault(r.get("criteria_id"), {}).setdefault(cl, 0)
            k1_table[r.get("criteria_id")][cl] += 1
    ll_rows = [r.get("gs_law_locked") or r.get("law_locked") for r in rows]
    ll_rows = [x for x in ll_rows if isinstance(x, dict)]
    law_locked_check = {"rows": len(ll_rows),
                        "missing": sum(1 for x in ll_rows if not x["present"]),
                        "problems": sum(1 for x in ll_rows if x["present"] and not x["ok"])}
    # rev9 R9-8 G-S record items: R9-2 per item, R9-3 per -1 pattern, per engine; R9-6 outside-C-5 inputs
    r9_ll = {"rows": len(ll_rows), "by_engine": {}, "missing": 0, "failed_items": {}, "minus1_patterns": {},
             "c5_not_judgeable": 0, "outside_c5_input_missing": 0,
             "max_abs_dt_error_s": max((x["max_abs_dt_error_s"] for x in ll_rows if "max_abs_dt_error_s" in x),
                                       default=None)}
    for x in ll_rows:
        e = r9_ll["by_engine"].setdefault(x.get("engine", "?"), {"rows": 0, "ok": 0, "missing": 0, "malformed": 0})
        e["rows"] += 1
        e["ok" if x["ok"] else ("missing" if not x["present"] else "malformed")] += 1
        r9_ll["missing"] += int(not x["present"])
        for it in x.get("failed_items", []):
            r9_ll["failed_items"][it] = r9_ll["failed_items"].get(it, 0) + 1
        for pt in x.get("minus1_patterns", []):
            r9_ll["minus1_patterns"][pt] = r9_ll["minus1_patterns"].get(pt, 0) + 1
        r9_ll["c5_not_judgeable"] += int(x.get("handling") == "c5_not_judgeable_stop")
        r9_ll["outside_c5_input_missing"] += int(x.get("handling") == "input_missing_recorded")
    r91 = {"rows_checked": sum(1 for r in rows if "r91_expect_controller_ok" in r),
           "s2": sum(1 for r in rows if "r91_expect_controller_ok" in r and r["r91_expect_controller_ok"] is not True)}
    r94 = {"rows_manifest": str(mpath), "rows_manifest_sha256": sha256_file(mpath), "classes": {},
           "ls_rows": [], "undecidable_rows": [], "c5_undecidable_rows": [],
           # rev10 R10-2: per-row source cases and the batch-name / one-row-per-source check
           "source_cases": {}, "source_check": {"rows": 0, "ok": 0, "failed": 0}, "batch_names": {}}
    for r in rows:
        rl = r.get("r94_ls") or {}
        if "source_case" in rl:
            r94["source_cases"][rl["source_case"]] = r94["source_cases"].get(rl["source_case"], 0) + 1
            r94["source_check"]["rows"] += 1
            r94["source_check"]["ok" if rl.get("source_ok") else "failed"] += 1
            bn = str(rl.get("batch_name"))
            r94["batch_names"][bn] = r94["batch_names"].get(bn, 0) + 1
        cl = rl.get("class")
        if cl:
            r94["classes"][cl] = r94["classes"].get(cl, 0) + 1
            if cl == "ls":
                r94["ls_rows"].append(r["case"])
            elif cl == "undecidable":
                r94["undecidable_rows"].append(r["case"])
                if r.get("criteria_id") == "C-5":
                    r94["c5_undecidable_rows"].append(r["case"])
    jp3 = {}
    for r in rows:
        st = (r.get("jp3_scope") or {}).get("status")
        if st:
            jp3[st] = jp3.get(st, 0) + 1
    report = {"rows": out_rows, "rows_per_criteria_id": per_cid,
              "launch_commits": {str(k): v for k, v in commits.items()},
              "R8-3_law_locked_check": law_locked_check, "R8-2_jp3_scope": jp3,
              "R9-2_law_locked_check": r9_ll, "R9-1_expect_controller": r91, "R9-4_ls_rows": r94,
              "R11-4_commit_identity": r114_summary(rows, getattr(args, "git_at_start", None)),
              "R7-5_row_folders": {str((r.get("r75_folder") or {}).get("method")): [x["case"] for x in rows
                                   if (x.get("r75_folder") or {}).get("method") == (r.get("r75_folder") or {}).get("method")
                                   and "r75_folder" in x] for r in rows if "r75_folder" in r},
              "R11-5_gs_grades": "G-S 행 등급은 판정하지 않음(이 도구는 G-S 행에 등급을 내지 않는다)" if args.gs else None,
              "outside_start_condition_rows": outside, "k1_table": k1_table, "v5_options": mod_info,
              "grade_scope": "436.8 layer (4.1 / 4.2 / 6 / 7.2 / 7.4 / O-C5); original Chrono judgement blocks "
                             "(D-1 rules 11, rev12 2.2) not recounted", **fnd.as_dict()}
    if imua_ctx is None:
        return report, fnd.status()
    report["imua"] = imua_report_block(imua_ctx)
    report["stop_codes"] = sorted(set(report["stop_codes"]) | set(report["imua"]["scope"]["stop_codes"]))
    return report, combine([fnd.status(), report["imua"]["scope"]["status"]])


# ----------------------------------------------------------------- r14 [정의 A-11]: C-5 A-type rows
IMUA_C5_BATCH = "V5-IMUA-C5"                 # the A-type C-5 batch (rows list in imua_c5_manifest.json)
IMUA_C5_SOURCE_BATCH = "V5-RESUME-K1-C5"     # the 436.8 rows-manifest batch whose entries give the row attributes
IMUA_ROWS_FILE = "imua_rows.json"            # written by the A-type runner into the batch folder
IMUA_A_TYPE_ARGS = ("--imu-model", "inclinometer", "--imu-gains", "v5_A")   # 2.1: appended to the 436.8 argv
RUNNER_SCRIPTS = ("run_S8C.py", "run_S9.py", "run_S6C.py")


def argv_tail(argv):
    """Tokens after the runner script (the 436.8 rows-manifest ``argv_tail`` form; the whole argv without one)."""
    toks = [str(a) for a in argv]
    for k, t in enumerate(toks):
        if Path(t).name in RUNNER_SCRIPTS:
            return toks[k + 1:]
    return toks


def imua_c5_context(c5_path, manifest436):
    """[정의 A-11]: (context, problems). context: ``rows`` (the V5-IMUA-C5 block of imua_c5_manifest.json),
    ``entries`` (case -> the 436.8 rows-manifest entry of the same case name), ``view`` (a rows manifest with the
    A-type batch name holding those entries, read by the R9-4 / R10-1 LS reading)."""
    doc = json.loads(Path(c5_path).read_text("utf-8"))
    block = (doc.get("batches") or {}).get(IMUA_C5_BATCH) if isinstance(doc, dict) else None
    problems = []
    if not isinstance(block, dict) or not isinstance(block.get("rows"), list):
        return {"rows": None, "entries": {}, "view": {"batches": {}}}, [f"{IMUA_C5_BATCH} rows missing in {c5_path}"]
    src = ((manifest436 or {}).get("batches") or {}).get(IMUA_C5_SOURCE_BATCH, {}).get("rows") or []
    by_case = {}
    for e in src:
        by_case.setdefault(str(e.get("case")), []).append(e)
    entries = {}
    for r in block["rows"]:
        c = str(r.get("case"))
        hits = by_case.get(c, [])
        if len(hits) != 1:
            problems.append(f"{c}: {len(hits)} 436.8 {IMUA_C5_SOURCE_BATCH} rows-manifest entries (exactly one)")
        else:
            entries[c] = hits[0]
    view = {"batches": {IMUA_C5_BATCH: {"rows": [entries[c] for c in entries]}}}
    return {"rows": block, "entries": entries, "view": view}, problems


def imua_row_attributes(row, entry):
    """[정의 A-1] / [A-11] on one A-type C-5 batch case against its 436.8 entry: (expected tag, problems). The tag is
    the entry's ``--expect-controller`` + ``_IMUA``; the batch ``v5_setting`` must equal the entry's and the argv tail
    must be the entry's tail with that tag and the 2.1 A-type options appended."""
    tail436 = [str(x) for x in (entry.get("argv_tail") or [])]
    if "--expect-controller" not in tail436 or tail436.index("--expect-controller") + 1 >= len(tail436):
        return None, ["436.8 entry argv_tail has no --expect-controller value"]
    i = tail436.index("--expect-controller") + 1
    want = tail436[i] + IMUA_TAG_SUFFIX
    expected_tail = tail436[:i] + [want] + tail436[i + 1:] + list(IMUA_A_TYPE_ARGS)
    problems = []
    if row.get("v5_setting") != entry.get("v5_setting"):
        problems.append(f"batch v5_setting {row.get('v5_setting')!r} != 436.8 entry {entry.get('v5_setting')!r}")
    if argv_tail(row.get("argv", [])) != expected_tail:
        problems.append("argv tail != 436.8 tail with the A-type tag and options (2.1)")
    return want, problems


def imua_l2b_result(batch_dir, row, data_root):
    """[정의 A-11] L2b row folder: ``cases[].s8c_check.batch_dir`` / ``<--only>``, equal to the last
    ``batch wall ... -> <dir>`` line of ``<case>.log``. Returns (result.json path or None, record)."""
    case = row.get("case")
    bd = dig(row, "s8c_check.batch_dir", None)
    only = argv_value([str(a) for a in row.get("argv", [])], "--only") or case
    rec = {"rule": "r14 [정의 A-11]", "s8c_check.batch_dir": bd, "only": only, "case_log": None}
    lp = Path(batch_dir) / f"{case}.log"
    logged = None
    if lp.is_file():
        for line in lp.read_text("utf-8", errors="replace").splitlines():
            m = _WALL_RE.search(line)
            if m:
                logged = m.group(1)
    rec["case_log"] = logged
    if not isinstance(bd, str) or not bd or logged is None:
        rec["why"] = "s8c_check.batch_dir or the case-log runner line missing"
        return None, rec
    p_bd, p_log = Path(bd), Path(logged)
    p_bd = p_bd if p_bd.is_absolute() else Path(data_root) / p_bd
    p_log = p_log if p_log.is_absolute() else Path(data_root) / p_log
    if str(p_bd.resolve()).lower() != str(p_log.resolve()).lower():
        rec["why"] = "s8c_check.batch_dir differs from the case-log runner line"
        return None, rec
    res = p_bd / only / "result.json"
    if not res.is_file():
        rec["why"] = f"{only}/result.json missing"
        return None, rec
    rec["folder"] = str(res.parent)
    return res, rec


def imua_rows_file_check(batch_dir, ctx, fnd):
    """[정의 A-11]: the batch folder's ``imua_rows.json`` equals the V5-IMUA-C5 block of imua_c5_manifest.json
    (``json_value_equal``); missing or different = set-up defect (S-15)."""
    p = Path(batch_dir) / IMUA_ROWS_FILE
    if not p.is_file():
        fnd.stop("S-15", Path(batch_dir).name, f"[정의 A-11]: {IMUA_ROWS_FILE} missing")
    elif not json_value_equal(json.loads(p.read_text("utf-8")), ctx["rows"]):
        fnd.stop("S-15", Path(batch_dir).name, f"[정의 A-11]: {IMUA_ROWS_FILE} != imua_c5_manifest.json rows")


def imua_chrono_row_in_scope(row, batch_dir, gs_mode, scope):
    """[정의 A-4] for one Chrono batch case in imua mode: only C-5 main rows are judged. A G-S row, a probe row or a
    row of another criteria id is a scope stop (A-4) and is not judged."""
    cid = row.get("criteria_id") or dig(row, "r4368.criteria_id", None)
    where = f"{Path(batch_dir).name}:{row.get('case')}"
    if gs_mode or is_probe_row(row) or cid not in IMUA_CHRONO_CRITERIA:
        scope.stop(IMUA_SCOPE_CODE, where, f"[정의 A-4]: criteria {cid!r} (G-S {gs_mode}, probe {is_probe_row(row)}) "
                                           "outside the imua scope (C-5 only); row not judged")
        return False
    return True


# ----------------------------------------------------------------- O-C5 floor-scale procedure (5.4)
def cmd_oc5k(args, repo):
    """5.4 steps 3..8 with RV1-10 d (k rounded to 4 decimals at once) and e (PROBE_DURATION 7 s).

    ``--probe`` lists the counted probes in run order; a probe without R_c at 7 s may be followed by
    its doubled (14 s) rerun, which is not counted (5.4-3)."""
    fnd = Findings()
    row = args.row
    k = OC5_K1[row]
    ks, rcs, steps = [], [], []
    chosen = None
    pending_double = False
    next_k = k
    for ppath in args.probe:
        res = json.loads(Path(ppath).read_text("utf-8"))
        att = dig(res, "p3b_ext.start_condition.crawler_attitude_deg", None)
        fr, fp = num(dig(res, "args.floor_roll", None)), num(dig(res, "args.floor_pitch", None))
        dur = num(dig(res, "args.duration", None))
        want = [round(k * OC5_BASE_DEG[0], 4), round(k * OC5_BASE_DEG[1], 4)]
        rc = resolve_rc(att)
        st = {"probe_file": str(ppath), "k": k, "floor_args": [fr, fp], "floor_want": want, "duration_s": dur,
              "R_c_recorded": dig(res, "p3b_ext.start_condition.R_c_operating", None), "R_c_path2": rc,
              "doubled_rerun": pending_double}
        steps.append(st)
        n = len(ks) + 1
        if not (same_value(fr, want[0]) and same_value(fp, want[1])):
            fnd.stop("S-10", f"probe{n}", f"floor args {fr},{fp} != round(k*base, 4) {want}")
            break
        want_dur = 2 * PROBE_DURATION_S if pending_double else PROBE_DURATION_S
        if dur is None or not same_value(dur, want_dur):
            fnd.note(f"probe{n}", f"duration {dur} (expected {want_dur} s, RV1-10 e)")
        if rc is None:
            if pending_double:
                fnd.stop("S-10", f"probe{n}", "R_c missing after the doubled rerun (5.4-3)")
                break
            pending_double = True
            continue
        pending_double = False
        ks.append(k)
        rcs.append(rc)
        if t_absle(rc, OC5_TARGET, OC5_TOL):
            chosen = k
            break
        if len(ks) >= OC5_MAX_PROBES:
            fnd.stop("S-10", f"probe{n}", "third probe still outside 0.95 +- 0.02 (5.4-7)")
            break
        if len(ks) == 1:
            next_k = round(ks[0] * OC5_TARGET / rcs[0], K_DECIMALS)
        else:
            if rcs[1] == rcs[0]:
                fnd.stop("S-10", f"probe{n}", "R_c(k2) = R_c(k1): secant undefined (5.4-7)")
                break
            next_k = round(ks[0] + (OC5_TARGET - rcs[0]) * (ks[1] - ks[0]) / (rcs[1] - rcs[0]), K_DECIMALS)
        if not (0.0 < next_k <= 1.0):
            fnd.stop("S-10", f"probe{n}", f"next k {next_k} not in (0, 1] (5.4-7)")
            break
        k = next_k
    if chosen is None and not fnd.stops:
        fnd.undec("procedure", f"not finished after {len(ks)} counted probe(s); next k = {k}"
                  + (" (doubled rerun pending)" if pending_double else ""))
    out = {"row": row, "k1": OC5_K1[row], "steps": steps, "k": chosen,
           "floor_deg": None if chosen is None else [round(chosen * OC5_BASE_DEG[0], 4), round(chosen * OC5_BASE_DEG[1], 4)],
           "n_probes_counted": len(ks), "n_probe_files": len(steps), **fnd.as_dict()}
    return out, fnd.status()


# ----------------------------------------------------------------- J_P reuse (7.3)
JP_ROWS = 12                     # RD-11 2: fixed, not an argument
JP_STOP_S15 = "S-15"
JP_STOP_EVENTS = "사건 기록 판독 불가"
JP_STOP_SHADOW = "그림자 판독 불가"


def jp_result_json(bd, case, data_root):
    """RD-11 3: the row's result.json: ``s8c_check.result_json``, ``s6c_check.result_json``, ``result_json`` in this
    order, the first that is a file (a path containing ``07_results/`` that is not a file is looked up under
    ``<data root>/07_results/`` with its tail, rev26 B-5); else ``<batch>/<case>/result.json``. Returns (path or
    None, source)."""
    for src in ("s8c_check.result_json", "s6c_check.result_json", "result_json"):
        v = dig(case, src, None)
        if not isinstance(v, str) or not v:
            continue
        p = Path(v)
        if p.is_file():
            return p, src
        s = v.replace("\\", "/")
        if "07_results/" in s:
            q = Path(data_root) / "07_results" / s.split("07_results/", 1)[1]
            if q.is_file():
                return q, src + " (relocated)"
    name = case.get("case")
    if isinstance(name, str) and name:
        p = Path(bd) / name / "result.json"
        if p.is_file():
            return p, "<batch>/<case>/result.json"
    return None, None


def jp_events(ev_path):
    """RD-11 4: (names, reason). The file is a JSON list whose every element is a string that, stripped, is
    exactly ``C2Event(t_s=<number>, name=<Python string literal>)``; else (None, reason)."""
    if not ev_path.is_file():
        return None, "controller_events.json missing"
    try:
        raw = json.loads(ev_path.read_text("utf-8"))
    except (OSError, ValueError) as exc:
        return None, f"controller_events.json unreadable ({type(exc).__name__})"
    if not isinstance(raw, list):
        return None, f"controller_events.json is {type(raw).__name__}, not a list"
    names = []
    for i, e in enumerate(raw):
        if not isinstance(e, str):
            return None, f"element {i} is {type(e).__name__}, not a string"
        p = parse_c2event(e)
        if p is None:
            return None, f"element {i} is not C2Event(t_s=<number>, name=<string>)"
        names.append(p[1])
    return names, None


def cmd_jp(args, repo):
    """J_P reuse reading (original 7.3) by the R4 common definition RD-11 1~8."""
    fnd = Findings()
    sh = {}
    with open(args.shadow, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            s = json.loads(line)
            if not isinstance(s, dict):
                continue
            run = dig(s, "job.chrono_run", None)       # RD-11 6: top-level job.chrono_run, '\\' -> '/'
            if isinstance(run, str):
                sh.setdefault(run.replace("\\", "/"), []).append(s)
    rows = []
    batches = []
    for bd in args.batch:                               # RD-11 2: batch order as given (VB, then V0)
        bdata = json.loads((Path(bd) / "batch.json").read_text("utf-8"))
        cases = bdata.get("cases") if isinstance(bdata.get("cases"), list) else []
        batches.append({"batch": Path(bd).name, "batch_json_name": bdata.get("batch"), "n_cases": len(cases),
                        "batch_json_sha256": sha256_file(Path(bd) / "batch.json")})
        for case in cases:
            rows.append((bd, case))
    out = {"n_rows": len(rows), "n_rows_expected": JP_ROWS, "batches": batches,
           "shadow_sha256": sha256_file(args.shadow), "rows": []}
    markers = []
    if len(rows) != JP_ROWS:
        # RD-11 2: input problem, not a reading result: no reading, stop S-15 (not "reuse false")
        fnd.stop(JP_STOP_S15, "jp", f"{len(rows)} rows in the two batch.json cases (fixed {JP_ROWS})")
        out.update(stop_markers=[JP_STOP_S15], **fnd.as_dict())
        return out, "stop"
    for bd, case in rows:
        name = case.get("case")
        where = f"{Path(bd).name}:{name}"
        item = {"batch": Path(bd).name, "case": name, "run_id": None, "events_unreadable": False,
                "events_unreadable_reason": None, "n_events": None, "n_r4c30": None, "n_soil_mode_start": None,
                "n_shadow_lines": None, "shadow_unreadable": False, "cond1": None, "cond2": None}
        rpath, src = jp_result_json(bd, case, data_root_of(args, repo))
        item["result_json_source"] = src
        if rpath is None:
            item.update(events_unreadable=True, events_unreadable_reason="result.json not found (RD-11 3)")
        else:
            item["run_id"] = f"{rpath.parent.parent.name}/{rpath.parent.name}"
            names, why = jp_events(rpath.parent / "controller_events.json")
            if names is None:
                item.update(events_unreadable=True, events_unreadable_reason=why)
            else:
                bases = [event_name_split(nm)[0] for nm in names]
                item["n_events"] = len(names)
                item["n_r4c30"] = sum(1 for b_ in bases if b_ == EV_FLAT)        # RD-11 5: base name exact
                item["n_soil_mode_start"] = sum(1 for b_ in bases if b_ == EV_SOIL_START)
                item["cond2"] = item["n_r4c30"] == 0 and item["n_soil_mode_start"] == 0
        if item["events_unreadable"]:
            fnd.stop(JP_STOP_EVENTS, where, item["events_unreadable_reason"])
        if item["run_id"] is not None:
            s = sh.get(item["run_id"], [])
            item["n_shadow_lines"] = len(s)
            if len(s) != 1:
                item["shadow_unreadable"] = True
                item["shadow_unreadable_reason"] = f"그림자 줄 수 {len(s)}"
                fnd.stop(JP_STOP_SHADOW, where, item["shadow_unreadable_reason"])
            else:
                item["cond1"] = (s[0].get("status") == "silent" and "first_fire_t_s" in s[0]
                                 and s[0]["first_fire_t_s"] is None)
        out["rows"].append(item)
    markers = sorted({s["code"] for s in fnd.stops})
    out["stop_markers"] = markers
    if not markers:      # RD-11 7: read only when no input problem
        out["reuse"] = all(r["cond1"] for r in out["rows"]) and all(r["cond2"] for r in out["rows"])
        out["decision"] = ("reuse stored judgement (7.3)" if out["reuse"]
                           else "reuse false: stop and ask (RD-11 9, rev16:315)")
    out.update(fnd.as_dict())
    return out, "pass" if not fnd.stops else "stop"


# ----------------------------------------------------------------- open loop (C-6 / C-7)
def load_analyse(script):
    """The ``analyse`` definition of openloop_compare.py without running its module-level code."""
    src = Path(script).read_text("utf-8")
    tree = ast.parse(src)
    keep = []
    for node in tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom, ast.FunctionDef)):
            if isinstance(node, ast.FunctionDef) and node.name not in ("first_run", "plane_fit", "analyse"):
                continue
            keep.append(node)
        elif isinstance(node, ast.Assign) and all(isinstance(t, ast.Name) and t.id in ("F_MIN", "T_LIFT", "PAD_XY")
                                                    for t in node.targets):
            keep.append(node)
    mod = ast.Module(body=keep, type_ignores=[])
    ns = {}
    exec(compile(mod, str(script), "exec"), ns)  # noqa: S102 - repository script cited by the rules
    return ns["analyse"], hashlib.sha256(src.encode("utf-8")).hexdigest()


def yaml_vmax(repo):
    """YAML actuator.max_speed_m_s (rev2 R2-4)."""
    text = (repo / "02_params" / "rexome33.yaml").read_text("utf-8")
    try:
        import yaml  # noqa: PLC0415
        return float(yaml.safe_load(text)["actuator"]["max_speed_m_s"])
    except Exception:  # noqa: BLE001 - fall back to the plain text block
        m = re.search(r"(?ms)^actuator:\s*\n(.*?)(?=^\S)", text + "\nEND:\n")
        v = re.search(r"^\s+max_speed_m_s:\s*([0-9.eE+-]+)", m.group(1), re.M) if m else None
        return float(v.group(1)) if v else None


def speed_ratio_vu(run_dir, vmax, t0=8.5):
    """r_vu (R2-4): per leg median v/u of the flow_series 1 ms rows with t0 < t <= end and u >= 0.1 v_max."""
    import numpy as np  # noqa: PLC0415
    p = Path(run_dir) / "flow_series.npz"
    if not p.is_file() or vmax is None:
        return None
    z = np.load(p, allow_pickle=False)
    cols = [str(c) for c in z["columns"]]
    rows = z["rows"]
    t = rows[:, cols.index("t")]
    out = {}
    for leg in ("FL", "FR", "RL", "RR"):
        u, v = rows[:, cols.index(f"u_{leg}")], rows[:, cols.index(f"v_{leg}")]
        m = (t > t0 + EPS_THR) & (u >= 0.1 * vmax - EPS_THR)
        out[leg] = float(np.median(v[m] / u[m])) if np.any(m) else None
    return {"per_leg": out, "window_s": [t0, float(t[-1])], "v_max_m_s": vmax, "rows_file": "flow_series.npz"}


def speed_ratio_v(run_dir, vmax, t0=10.0, t1=20.0):
    """r_v (R2-4): per leg (s_motor(last) - s_motor(first)) / (t_last - t_first) / v_max over t0 <= t <= t1."""
    import numpy as np  # noqa: PLC0415
    z = np.load(Path(run_dir) / "series.npz", allow_pickle=False)
    t, sm = z["t_s"], z["s_motor_m"]
    m = (t >= t0 - EPS_THR) & (t <= t1 + EPS_THR)
    if vmax is None or np.count_nonzero(m) < 2:
        return None
    idx = np.flatnonzero(m)
    v = (sm[idx[-1]] - sm[idx[0]]) / (t[idx[-1]] - t[idx[0]]) / vmax
    return {"per_leg": dict(zip(("FL", "FR", "RL", "RR"), map(float, v))), "window_s": [float(t[idx[0]]), float(t[idx[-1]])],
            "v_max_m_s": vmax}


def cmd_openloop(args, repo):
    fnd = Findings()
    script = Path(args.script) if args.script else repo / _V5 / "paper_runs/scripts/openloop_compare.py"
    analyse, ssha = load_analyse(script)
    vmax = yaml_vmax(repo)
    runs = {}
    for spec in args.run:
        label, d = spec.split("=", 1)
        d = Path(d)
        try:
            o, _ = analyse(d)
        except Exception as exc:  # noqa: BLE001
            fnd.undec(label, f"analyse failed: {exc!r}")
            continue
        o["r_vu"] = speed_ratio_vu(d, vmax)      # P-10 compares this (R2-4); None for V0 (no flow record)
        o["r_v"] = speed_ratio_v(d, vmax)        # P-11 / P-11b compare this (R2-4)
        pre = [x for x in o.get("pre_liftoff_min_F_kN", []) if x is not None]
        o["spec_11047_flag"] = bool(pre) and any(t_lt(x * 1e3, F_MIN_N) for x in pre)
        p3a = o.get("stored_p3a_checks") or {}
        if isinstance(p3a, dict):
            bad = [k for k, v in p3a.items() if k.startswith("P3a-1") and v is False]
            if bad:
                fnd.note(label, f"P3a-1 failure {bad} (7.5: write separately)")
        if "flow" in o:
            ls = o["flow"].get("limited_s")
            o["flow_limited_rows_zero"] = (isinstance(ls, dict) and all((num(v) or 0) == 0 for v in ls.values()))
        runs[label] = o
    return {"script": str(script), "script_sha256": ssha, "runs": runs, **fnd.as_dict()}, fnd.status()


# ----------------------------------------------------------------- K-10 compare (9.2)
def flatten(obj, prefix="", out=None):
    if out is None:
        out = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            flatten(v, f"{prefix}.{k}" if prefix else str(k), out)
    elif isinstance(obj, list) and obj and all(isinstance(x, (dict, list)) for x in obj):
        for i, v in enumerate(obj):
            flatten(v, f"{prefix}[{i}]", out)
    else:
        out[prefix] = obj
    return out


def cmd_compare(args, repo):
    a = flatten(json.loads(Path(args.a).read_text("utf-8")))
    b = flatten(json.loads(Path(args.b).read_text("utf-8")))
    if args.map:
        mp = json.loads(Path(args.map).read_text("utf-8"))
        pairs = [(x, y) for x, y in mp.items()]
    else:
        pairs = [(k, k) for k in sorted(set(a) & set(b))]
    diffs = []
    for ka, kb in pairs:
        va, vb = a.get(ka, MISSING), b.get(kb, MISSING)
        if va is MISSING or vb is MISSING:
            diffs.append({"a": ka, "b": kb, "why": "missing", "va": None if va is MISSING else va,
                          "vb": None if vb is MISSING else vb})
            continue
        if isinstance(va, list) and isinstance(vb, list):
            eq = len(va) == len(vb) and all(same_value(x, y) for x, y in zip(va, vb))
        else:
            eq = same_value(va, vb)
        if not eq:
            diffs.append({"a": ka, "b": kb, "va": va, "vb": vb})
    out = {"a": str(args.a), "b": str(args.b), "a_sha256": sha256_file(args.a), "b_sha256": sha256_file(args.b),
           "n_pairs": len(pairs), "n_diff": len(diffs), "diffs": diffs[:500],
           "only_a": sorted(set(a) - set(b))[:200] if not args.map else [],
           "only_b": sorted(set(b) - set(a))[:200] if not args.map else []}
    return out, "pass" if not diffs else "fail"


# ----------------------------------------------------------------- main
EXIT = {"pass": 0, "fail": 1, "undecidable": 1, "stop": 2}


def build_parser():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", default=None, help="repository root (default: 5 levels above this file)")
    ap.add_argument("--out", default=None, help="output JSON path")
    ap.add_argument("--data-root", default=None,
                    help="rev26 B-5: root of the result inputs and of the relative paths written to the output "
                         "(default: --repo). Seals, HEAD, 03_src, tool scripts and 02_params stay on --repo")
    ap.add_argument("--tag-mode", choices=TAG_MODES, default=TAG_MODE_4368,
                    help="rev26 1.1 / r11 [정의 A-1]: 'imua' (TA only) expects the 436.8 tag followed by exactly "
                         "'_IMUA' and judges only H-1 / H-3 / H-4 (harness) and C-5 (chrono)")
    add_imua_arguments(ap, top=True)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("seal")
    head_help = "full 40-hex M4 commit; the judging checkout HEAD must equal it, else S-12 (R4 RD-1 5)"
    h = sub.add_parser("harness")
    h.add_argument("--manifest", required=True)
    h.add_argument("--gs", action="store_true",
                   help="G-S (11.2): bundles reported as GS-<bundle>, rules-5.1 line counts (S-15) skipped; "
                        "manifest kind 'auto' reads a run_v5 file mixing settings per line by job.setting")
    h.add_argument("--expect-head", required=True, help=head_help)
    add_imua_arguments(h, top=False)
    a = sub.add_parser("anchors")
    a.add_argument("--h1", default=None, help="h1_d1.jsonl (omit: anchor selection counts only)")
    a.add_argument("--v5-root", default=None)
    a.add_argument("--expect-head", required=True, help=head_help)
    add_imua_arguments(a, top=False)
    c = sub.add_parser("chrono")
    c.add_argument("--batch", action="append", required=True)
    c.add_argument("--gs", action="store_true", help="G-S key presence only")
    c.add_argument("--check-counts", action="store_true")
    c.add_argument("--c2-expected", type=int, default=None)
    c.add_argument("--c2-psc", type=int, default=None)
    c.add_argument("--rows-manifest", default=None,
                   help="chrono_rows_manifest.json for the rev9 R9-4 / rev10 R10-1 LS reading (default: "
                        "<repo>/" + ROWS_MANIFEST_REL + "; missing or unreadable = input error, S-11)")
    c.add_argument("--git-at-start", default=None,
                   help="judgement git_at_start, required (rev12 R12-3; G-S: the final Y). rev11 R11-4: every "
                        "row's code_at_launch.git.head and, on non-open-loop rows where recorded, result.json "
                        "code_state.git_at_start; absent or different = S-12")
    o = sub.add_parser("oc5k")
    o.add_argument("--row", choices=sorted(OC5_K1), required=True)
    o.add_argument("--probe", action="append", required=True, help="probe result.json, in run order")
    j = sub.add_parser("jp")
    j.add_argument("--shadow", required=True)
    j.add_argument("--batch", action="append", required=True, help="V5-JP-VB batch first, then V5-JP-V0 (RD-11 2)")
    j.add_argument("--expect-head", required=True, help=head_help)
    add_imua_arguments(j, top=False)
    ol = sub.add_parser("openloop")
    ol.add_argument("--run", action="append", required=True, help="label=run_dir")
    ol.add_argument("--script", default=None)
    cm = sub.add_parser("compare")
    cm.add_argument("--a", required=True)
    cm.add_argument("--b", required=True)
    cm.add_argument("--map", default=None)
    sub.add_parser("imua-manifest", help="r11 2.1: harness manifest of the A-type inputs of --imua-ra (imua only)")
    return ap


def add_imua_arguments(parser, top):
    """r11 P2A arguments. ``--allowed-src-changes`` ([정의 A-5]) is accepted at the top level and after the
    sub-commands that take ``--expect-head`` (``SUPPRESS`` there, so a top-level value is not overwritten); it is
    recorded only. ``--imua-ra`` / ``--imua-expected`` are top-level only."""
    default = None if top else argparse.SUPPRESS
    parser.add_argument("--allowed-src-changes", default=default,
                        help="r11 [정의 A-5]: allowed 03_src / 02_params change list; path 2 checks HEAD only, so the "
                             "file is recorded (stdout summary), never checked or refused")
    parser.add_argument("--allowed-src-changes-sha256", default=default,
                        help="r14 [정의 A-6]: sealed sha256 of the list file (given = checked, else input error)")
    if not top:
        return
    parser.add_argument("--imua-ra", default=None,
                        help="imua harness / imua-manifest: full 40-hex A-type run commit RA (2.1 folders "
                             "run_<RA7>/, v5_rerun/imua_<RA7>/)")
    parser.add_argument("--imua-expected", default=None,
                        help="imua: expected imu_sensor file (main checkout, r14 [정의 A-6]; harness / chrono need it "
                             "with --imua-expected-sha256)")
    parser.add_argument("--imua-expected-sha256", default=None, help="r14 [정의 A-6]: sealed sha256 of it")
    parser.add_argument("--imua-c5-manifest", default=None,
                        help="imua chrono: v5paper_imua/imua_c5_manifest.json (r14 [정의 A-11], main checkout)")
    parser.add_argument("--imua-c5-manifest-sha256", default=None, help="r14 [정의 A-6]: sealed sha256 of it")


def cmd_imua_manifest(args, repo):
    """r11 2.1: the ``harness`` manifest of the A-type inputs (same entries as the 436.8 H-1 / H-3 / H-4 manifest
    rows, folders of RA). Needs ``--tag-mode imua`` and ``--imua-ra``."""
    if tag_mode_of(args) != TAG_MODE_IMUA:
        f = Findings()
        f.stop(IMUA_SCOPE_CODE, "imua-manifest", "needs --tag-mode imua")
        return f.as_dict(), "stop"
    table = imua_input_table(args.imua_ra)
    files = [{"bundle": v["bundle"], "path": rel, "format": v["format"], "kind": v["kind"],
              "expect_lines": v["count"]} for rel, v in table.items()]
    return {"files": files, "imua_ra": args.imua_ra.lower(), "n_files": len(files)}, "pass"


CMDS = {"harness": cmd_harness, "anchors": cmd_anchors, "chrono": cmd_chrono, "oc5k": cmd_oc5k,
        "jp": cmd_jp, "openloop": cmd_openloop, "compare": cmd_compare, "imua-manifest": cmd_imua_manifest}


def main(argv=None):
    ap = build_parser()
    args = ap.parse_args(argv)
    repo = Path(args.repo) if args.repo else Path(__file__).resolve().parents[5]
    tool_sha = sha256_file(Path(__file__))
    summary = {"tool": TOOL_NAME, "version": TOOL_VERSION, "tool_sha256": tool_sha, "cmd": args.cmd}
    try:
        r4_cmd = args.cmd != "chrono"     # R4 RD-2: 26 sheets for every sub-command but chrono (RD-3 2)
        seals = check_seals(repo, r4=r4_cmd)
        if args.cmd == "chrono":    # rev18 R18-1: rev16..rev18 for the Chrono sub-command only
            seals["chrono_rev16_21"] = check_chrono_seals(repo)
            seals["ok"] &= seals["chrono_rev16_21"]["ok"]
        hc = head_check(repo, getattr(args, "expect_head", None)) if args.cmd in R4_CMDS else None
        if not seals["ok"]:
            report = {"seals": seals, "status": "stop", "stop_codes": ["S-1"]}
            status = "stop"
        elif hc is not None and not hc["ok"]:
            # R4 RD-1 5: not the M4 checkout -> S-12, nothing judged
            report = {"head_check": hc, "status": "stop", "stop_codes": ["S-12"],
                      "stops": [{"code": "S-12", "where": "HEAD", "why": hc["why"]}]}
            status = "stop"
        elif args.cmd == "seal":
            report, status = {"seals": {**seals, REV26_SEAL_CELL: rev26_seal_cell(seals)}}, "pass"
        elif sealed_problems := sealed_input_problems(
                args, IMUA_REQUIRED_INPUTS.get(args.cmd, ()) if tag_mode_of(args) == TAG_MODE_IMUA else ())[0]:
            # r14 [정의 A-6]: a sealed input missing or with another sha256 = input error (S-11, exit 2)
            report = {"stop_codes": ["S-11"], "sealed_inputs": sealed_input_problems(args)[1],
                      "stops": [{"code": "S-11", "where": "sealed inputs", "why": "; ".join(sealed_problems)}]}
            status = "stop"
        elif tag_mode_of(args) == TAG_MODE_IMUA and args.cmd == "anchors":
            # r14 [정의 A-12] (가): the 436.8 P-1 / P-2 bit anchors do not apply to A-type lines (their command hashes
            # differ by definition); written "해당 없음(A형)", not counted as 판정 불가
            report = {"stop_codes": [], "imua_not_applicable": {
                "rule": "v5paper_imua_rules_draft_r14.md [정의 A-12] (가)", "word": "해당 없음(A형)",
                "items": ["P-1 / P-2 bit anchors (rev1 RV1-5, rev13 R13-3)", "anchor-only checks (S-7)"]}}
            if hc is not None:
                report["head_check"] = hc
            status = "pass"
        elif tag_mode_of(args) == TAG_MODE_IMUA and args.cmd not in IMUA_SCOPE_CMDS:
            # r11 [정의 A-4]: anchors (436.8 P-1 / P-2 bit predictions), jp (J_P), oc5k / openloop (C-6..C-8) are
            # outside the imua bundles; nothing is judged
            report = {"stop_codes": [IMUA_SCOPE_CODE], "stops": [{"code": IMUA_SCOPE_CODE, "where": args.cmd,
                                                                  "why": "[정의 A-4]: sub-command outside imua"}]}
            if hc is not None:
                report["head_check"] = hc
            status = "stop"
        else:
            body, status = CMDS[args.cmd](args, repo)
            report = {"seals": {"ok": True, "rules_sha256": RULES_SHA, "rev1_sha256": REV1_SHA, "rev2_sha256": REV2_SHA, "rev3_sha256": REV3_SHA, "rev4_sha256": REV4_SHA, "rev5_sha256": REV5_SHA, "rev6_sha256": REV6_SHA, "rev7_sha256": REV7_SHA, "rev8_sha256": REV8_SHA, "rev9_sha256": REV9_SHA, "rev10_sha256": REV10_SHA, "rev11_sha256": REV11_SHA, "rev12_sha256": REV12_SHA,
                                "eol_only": seals.get("eol_only", []),
                                "eol_only_detail": {k: v for k, v in seals["appendix_a"].items() if v.get("eol_only")},
                                REV26_SEAL_CELL: rev26_seal_cell(seals)},
                      **body}
            if r4_cmd:
                report["seals"]["r4_rev13_25_sha256"] = {Path(rel).stem: want for rel, want, _ in R4_SEALS_EXTRA}
                report["seals"]["r4_common_block_sha256"] = R4_BLOCK_SHA
            if hc is not None:
                report["head_check"] = hc
            if args.cmd == "chrono":
                report["seals"]["chrono_rev16_21_sha256"] = {Path(rel).stem: want for rel, want, _ in CHRONO_SEALS}
        report.update(tool=TOOL_NAME, version=TOOL_VERSION, tool_sha256=tool_sha, cmd=args.cmd,
                      argv=sys.argv[1:] if argv is None else list(argv),
                      created=_dt.datetime.now().astimezone().isoformat(timespec="seconds"), status=status)
        text = json.dumps(report, indent=1, ensure_ascii=False, default=str)
        out_sha = None
        if args.out:
            Path(args.out).parent.mkdir(parents=True, exist_ok=True)
            Path(args.out).write_text(text + "\n", encoding="utf-8", newline="\n")
            out_sha = sha256_file(args.out)
        code = EXIT[status]
        summary.update(status=status, exit=code, out=args.out, out_sha256=out_sha,
                       stop_codes=report.get("stop_codes", []))
        if "decision" in report:
            summary["decision"] = report["decision"]
        allowed = allowed_src_record(getattr(args, "allowed_src_changes", None))
        if allowed is not None:
            summary["allowed_src_changes"] = allowed    # [정의 A-5]: recorded only (not in the --out JSON)
    except Exception as exc:  # noqa: BLE001
        traceback.print_exc()
        code = 3
        summary.update(status="tool_error", exit=3, error=repr(exc)[:300], out_sha256=None)
    print(json.dumps(summary, ensure_ascii=True))
    return code


if __name__ == "__main__":
    sys.exit(main())
