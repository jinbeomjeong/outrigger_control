"""436.9 edition 9 C-m switch (``06_analysis/02_control/j_p3_cause/ed9_design/control_cm_switch/
report.md`` 1.3 .. 1.8, user decision (가') 2026-11-28): the ``_CM`` tag grammar, the preset
argument, the batch switch installed in spawned workers, the line record, the resume refusal and
the run-after gate.

The switch patches ``C2Config.with_10hz_d1`` process-wide, so every installing case runs in a
spawned worker (never in the test process).
"""

from __future__ import annotations

import itertools
import json
import multiprocessing
import os
import sys
from dataclasses import replace
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
COUPLED_DIR = ROOT / "04_scripts" / "04_hydraulic" / "coupled"
for _path in (COUPLED_DIR, ROOT / "03_src"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from outrigger_sim.control import c2  # noqa: E402
from outrigger_sim.hydraulics import v5_options as v5  # noqa: E402

V_MAX = 20.924e-3
BASES = {"final_C4G2": None, "final_C4G2_P3": 4, "final_C4G2_P3H": 5, "final_C4G2_P3W": 6,
         "final_C4G2_P3X": 7, "ABL": None}
SUFFIXES = ("_LAS", "_K1", "_LSB", "_TCL", "_CM", "_ED8")
"""Tag order of :func:`v5.with_switch_tags`."""


# ------------------------------------------------------------------------------ tag grammar
def _tag(base: str, on: tuple[bool, ...]) -> str:
    return base + "".join(suffix for suffix, is_on in zip(SUFFIXES, on, strict=True) if is_on)


ALL_COMBINATIONS = [(base, on) for base in BASES
                    for on in itertools.product((False, True), repeat=len(SUFFIXES))]


@pytest.mark.parametrize(("base", "on"), ALL_COMBINATIONS)
def test_every_suffix_combination_reads_back(base, on) -> None:
    tag = _tag(base, on)
    has_las, has_k1, has_lsb, has_tcl, has_cm, has_ed8 = on
    assert v5.switch_base_tag(tag) == base
    assert v5.extend_start_revision_of_tag(tag) == BASES[base]
    assert v5.is_liftoff_slow_tag(tag) is has_las
    assert v5.is_order_gate_tag(tag) is has_k1
    assert v5.is_lock_start_b_tag(tag) is has_lsb
    assert v5.is_touch_creep_tag(tag) is has_tcl
    assert v5.is_d1_median_tag(tag) is has_cm
    assert v5.is_ed8_tag(tag) is has_ed8


@pytest.mark.parametrize(("base", "on"), ALL_COMBINATIONS)
def test_adding_a_suffix_keeps_the_order_and_is_idempotent(base, on) -> None:
    tag = _tag(base, on)
    adders = (v5.with_liftoff_slow_tag, v5.with_order_gate_tag, v5.with_lock_start_b_tag,
              v5.with_touch_creep_tag, v5.with_d1_median_tag, v5.with_ed8_tag)
    for index, add in enumerate(adders):
        expected = _tag(base, tuple(flag or i == index for i, flag in enumerate(on)))
        assert add(tag) == expected, (tag, add.__name__)
        assert add(add(tag)) == expected


def test_spec_table_tags() -> None:
    assert v5.with_d1_median_tag("final_C4G2_LAS_K1") == "final_C4G2_LAS_K1_CM"
    assert v5.with_d1_median_tag("final_C4G2_P3_LAS_K1") == "final_C4G2_P3_LAS_K1_CM"
    assert v5.with_d1_median_tag("final_C4G2_P3X_LAS_K1_LSB_ED8") == (
        "final_C4G2_P3X_LAS_K1_LSB_CM_ED8")
    assert v5.with_d1_median_tag("final_C4G2_LAS_K1_LSB_ED8") == "final_C4G2_LAS_K1_LSB_CM_ED8"
    assert v5.D1_MEDIAN_TAG_SUFFIX == "_CM"


# ------------------------------------------------------------------------------ preset
def test_preset_argument_is_off_by_default_and_bit_identical() -> None:
    plain = c2.C2Config().with_10hz_d1()
    off = c2.C2Config().with_10hz_d1(imu_residual_median_check=False)
    on = c2.C2Config().with_10hz_d1(imu_residual_median_check=True)
    assert plain == off and plain.two_pressure.imu_residual_median_check is False
    assert on.two_pressure.imu_residual_median_check is True
    assert replace(on.two_pressure, imu_residual_median_check=False) == plain.two_pressure
    assert v5.controller_tag(None, plain) == "final_C4G2_LAS_K1"
    assert v5.controller_tag(None, on) == "final_C4G2_LAS_K1_CM"


@pytest.mark.parametrize(("setting", "expected"), [
    ("VBN", "final_C4G2_P3X_LAS_K1_LSB_CM_ED8"), ("VBN0", "final_C4G2_LAS_K1_LSB_CM_ED8"),
    ("LSN3", "final_C4G2_P3X_LAS_K1_LSB_CM_ED8"), ("VBKN", "final_C4G2_P3X_LAS_K1_LSB_CM_ED8"),
    ("VB", "final_C4G2_P3_LAS_K1_CM")])
def test_option_settings_keep_c_m_through_every_stage(setting, expected) -> None:
    import run_v5

    _, options = run_v5.options_of(setting)
    on = c2.C2Config().with_10hz_d1(imu_residual_median_check=True)
    built = v5.apply_controller_options(on, options, V_MAX, 0.1)
    assert built.two_pressure.imu_residual_median_check is True
    assert v5.controller_tag(options, built) == expected
    off = v5.apply_controller_options(c2.C2Config().with_10hz_d1(), options, V_MAX, 0.1)
    assert v5.controller_tag(options, off) == expected.replace("_CM", "")


# ------------------------------------------------------------------------------ batches
def test_c_m_batches_and_their_jobs() -> None:
    import run_v5

    assert set(run_v5.D1_MEDIAN_BATCHES) == {"ed9_heldout_v0", "ed9_heldout_aa2",
                                             "ed9_heldout_aa3", "ed9_heldout_same_shape",
                                             "ed9_census_v0", "ed9_keys", "ed9_t8", "ed9_cases",
                                             "ed9_12a", "ed9_12b", "ed9_l1ref"}
    assert run_v5.ED9_R79_BATCHES == ("ed9_12a", "ed9_12b", "ed9_l1ref")
    for name in run_v5.ED9_R79_BATCHES:  # r79-path batches, never run_v5 jobs
        with pytest.raises(ValueError, match="r79-path batch"):
            run_v5.batch_jobs(name)
    assert not any(run_v5.is_d1_median_batch(name) for name in (
        "ed8_heldout_v0", "ed8_heldout_aa2", "ed8_heldout_aa3", "ed8_keys", "ed8_t8",
        "ed8_cases", "main"))
    census = run_v5.batch_jobs("ed9_census_v0")
    assert census and {job["setting"] for job in census} == {"V0"}
    main_v0 = [job for job in run_v5.batch_jobs("main") if job["setting"] == "V0"]
    assert [run_v5.job_key(job) for job in census] == [run_v5.job_key(job) for job in main_v0]
    assert run_v5.batch_jobs("ed9_census_v0_off") == census
    assert set(run_v5.ED9_OFF_TWIN_BATCHES) == {"ed9_heldout_same_shape_off",
                                                "ed9_census_v0_off"}
    assert not any(run_v5.is_d1_median_batch(name) for name in run_v5.ED9_OFF_TWIN_BATCHES)


RECORDS_ROOT = Path(os.environ.get("OUTRIGGER_RECORDS_ROOT", str(ROOT)))
"""The checkout with the analysis records (the main checkout when the tests run in a
worktree)."""
SEAL_DIR = (RECORDS_ROOT / "06_analysis" / "02_control" / "j_p3_cause" / "ed8_design"
            / "keys_seal_41e107e9")
MAIN_JSONL = RECORDS_ROOT / "06_analysis" / "03_hydraulic" / "coupled" / "v5" / "main.jsonl"


def test_treated_arm_batches_run_the_edition_8_jobs(monkeypatch) -> None:
    """Control ``control_r3_check/report.md`` 8 (a): ``ed9_keys`` / ``ed9_t8`` /
    ``ed9_cases`` are the jobs of ``ed8_keys`` / ``ed8_t8`` / ``ed8_cases`` (C-m on)."""
    import run_v5

    assert run_v5.ED9_ARM_BATCHES == {"ed9_keys": "ed8_keys", "ed9_t8": "ed8_t8",
                                      "ed9_cases": "ed8_cases"}
    assert all(name in run_v5.ED8_BATCHES for name in run_v5.ED9_ARM_BATCHES)
    cases = run_v5.batch_jobs("ed9_cases")
    assert cases and cases == run_v5.batch_jobs("ed8_cases")
    if not SEAL_DIR.is_dir():
        pytest.skip(f"no sealed key folder {SEAL_DIR} (OUTRIGGER_RECORDS_ROOT)")
    for name, count in (("census_keys_ed8.json", 1043), ("heldout_g_ed8.json", 339)):
        monkeypatch.setattr(run_v5, "ED8_KEYS_FILE", [SEAL_DIR / name])
        keys = run_v5.batch_jobs("ed9_keys")
        assert len(keys) == count and keys == run_v5.batch_jobs("ed8_keys"), name
    if not MAIN_JSONL.exists():
        pytest.skip(f"no stored {MAIN_JSONL} (OUTRIGGER_RECORDS_ROOT)")
    monkeypatch.setattr(run_v5, "P3_HASH_SOURCE_OVERRIDE", [MAIN_JSONL])
    t8 = run_v5.batch_jobs("ed9_t8")
    assert len(t8) == 44 and t8 == run_v5.batch_jobs("ed8_t8")


def test_treated_arm_batch_arguments(monkeypatch) -> None:
    """``ed9_keys`` needs ``--jobs-file`` like ``ed8_keys``; ``ed9_t8`` takes
    ``--p3-hash-source`` like ``ed8_t8`` (a parser error otherwise)."""
    import run_v5

    for name in ("J9_V0_SAMPLE_FILE", "ED7_KEYS_FILE", "ED8_KEYS_FILE",
                 "P3_HASH_SOURCE_OVERRIDE"):  # the parser fills these module lists
        monkeypatch.setattr(run_v5, name, [None])

    with pytest.raises(SystemExit):
        run_v5._parse_args(["ed9_keys", "--list"])
    with pytest.raises(SystemExit):
        run_v5._parse_args(["ed9_cases", "--jobs-file", "x.json", "--list"])
    if MAIN_JSONL.exists():
        args = run_v5._parse_args(["ed9_t8", "--p3-hash-source", str(MAIN_JSONL), "--list"])
        assert args.batch == "ed9_t8"
    with pytest.raises(SystemExit):
        run_v5._parse_args(["ed9_cases", "--p3-hash-source", str(MAIN_JSONL), "--list"])


# ------------------------------------------------------------------------------ spawned workers
def _worker_state(_unused: int) -> dict:
    """In a worker after the pool initializer: the preset and the gate."""
    import verdict_runs

    plain = c2.C2Config().with_10hz_d1()
    record = verdict_runs.d1_median_record(plain)
    outcome = {"on": plain.two_pressure.imu_residual_median_check,
               "tag": v5.controller_tag(None, plain), "record": record}
    try:
        c2.C2Config().with_10hz_d1(imu_residual_median_check=False)
        outcome["explicit_false"] = "accepted"
    except RuntimeError:
        outcome["explicit_false"] = "refused"
    try:
        verdict_runs.install_d1_median(not plain.two_pressure.imu_residual_median_check)
        outcome["reinstall_other"] = "accepted"
    except RuntimeError:
        outcome["reinstall_other"] = "refused"
    is_on = bool(plain.two_pressure.imu_residual_median_check)
    verdict_runs.install_d1_median(is_on)
    other = replace(plain, two_pressure=replace(plain.two_pressure,
                                                imu_residual_median_check=not is_on))
    try:  # a run whose config skipped the switch (or got it where it was not asked)
        verdict_runs.d1_median_record(other)
        outcome["gate_on_other_state"] = "accepted"
    except RuntimeError:
        outcome["gate_on_other_state"] = "refused"
    soil_off = replace(plain, soil=replace(plain.soil, enable=False))
    outcome["preset_soil_on"] = bool(plain.soil.enable)
    try:  # control_r3_check 4 gate 1: C-m on with the soil response off
        outcome["soil_off_record"] = verdict_runs.d1_median_record(soil_off)
        outcome["gate_soil_off"] = "accepted"
    except RuntimeError:
        outcome["gate_soil_off"] = "refused"
    return outcome


def _in_worker(is_on: bool) -> dict:
    import run_v5

    context = multiprocessing.get_context("spawn")
    with context.Pool(1, maxtasksperchild=1, initializer=run_v5._init_worker,
                      initargs=(is_on,)) as pool:
        return pool.apply(_worker_state, (0,))


def test_c_m_worker_presets_tags_and_gates() -> None:
    on = _in_worker(True)
    assert on["on"] is True and on["tag"] == "final_C4G2_LAS_K1_CM"
    assert on["record"] == {"d1_settings": {"imu_residual_median_check": True}}
    assert on["explicit_false"] == "refused" and on["reinstall_other"] == "refused"
    assert on["gate_on_other_state"] == "refused"
    # gate 1: every preset run has the soil response on (record unchanged); soil off refused
    assert on["preset_soil_on"] is True and on["gate_soil_off"] == "refused"


def test_off_worker_keeps_the_preset_and_no_record() -> None:
    off = _in_worker(False)
    assert off["on"] is False and off["tag"] == "final_C4G2_LAS_K1"
    assert off["record"] == {}
    assert off["explicit_false"] == "accepted" and off["reinstall_other"] == "refused"
    assert off["gate_on_other_state"] == "refused"
    # gate 1 only binds C-m on: an off run with the soil response off keeps its empty record
    assert off["gate_soil_off"] == "accepted" and off["soil_off_record"] == {}


# ------------------------------------------------------------------------------ resume refusal
def _line(tag: str, *, d1_settings: dict | None = None) -> dict:
    line = {"job": {"case": "R12", "eps": 0.0, "offset_s": 0.0125, "setting": "V0"},
            "commands_sha256": "a" * 64, "final_phase": "ready", "hydraulic_options": None,
            "controller_tag": tag}
    if d1_settings is not None:
        line["d1_settings"] = d1_settings
    return line


def test_resume_refuses_lines_of_the_other_c_m_state(tmp_path: Path) -> None:
    import run_v5

    off_file = tmp_path / "off.jsonl"
    off_file.write_text(json.dumps(_line("final_C4G2_LAS_K1")) + "\n", encoding="utf-8")
    on_file = tmp_path / "on.jsonl"
    on_file.write_text(json.dumps(_line("final_C4G2_LAS_K1_CM", d1_settings={
        "imu_residual_median_check": True})) + "\n", encoding="utf-8")
    assert len(run_v5._done_keys(off_file, False)) == 1
    assert len(run_v5._done_keys(on_file, True)) == 1
    with pytest.raises(RuntimeError, match="C-m False"):
        run_v5._done_keys(off_file, True)
    with pytest.raises(RuntimeError, match="C-m True"):
        run_v5._done_keys(on_file, False)
    record_only = _line("final_C4G2_LAS_K1", d1_settings={"imu_residual_median_check": True})
    assert run_v5.stored_d1_median_state(record_only) is True


def test_line_record_key_is_copied() -> None:
    import run_v5
    import verdict_runs

    assert verdict_runs.D1_SETTINGS_KEY in run_v5.LINE_RECORD_KEYS
    assert run_v5.LINE_RECORD_KEYS[-1] == "d1_settings"


# ------------------------------------------------------------------------------ r79 path (C9'')
S8_DIR = ROOT / "04_scripts" / "03_control" / "s8"
R79_ENVIRONMENT = {"LAS_T3_DG3_LAS": "on", "LAS_T3_DG3_P3": "on", "LAS_T3_DG3_K1": "on"}


def _r79_worker_init(environment: dict) -> None:
    """Spawned-worker initializer: the r79 environment, then the import order of a pool
    worker of ``las_t3_dg3.py`` (the screen installs nothing at import)."""
    os.environ.update(environment)
    for path in (S8_DIR, COUPLED_DIR, ROOT / "03_src"):
        if str(path) not in sys.path:
            sys.path.insert(0, str(path))


def _r79_worker_state(_unused: int) -> dict:
    """In a worker: the batch install of ``run_job``, then the preset, the tag and both
    run-after gates on the run's own config."""
    import r79_sensor_screen as screen

    outcome: dict = {}
    try:
        outcome["batch"] = screen.d1_median_batch()
        screen._install_d1_median_batch()
    except ValueError as exc:
        outcome["batch_error"] = str(exc)
        return outcome
    config = c2.C2Config().with_10hz_d1()
    ctrl = type("Ctrl", (), {"config": config})()
    outcome.update(on=config.two_pressure.imu_residual_median_check,
                   tag=v5.controller_tag(None, config),
                   record=screen.d1_median_line_record(ctrl))
    soil_off = type("Ctrl", (), {"config": replace(config, soil=replace(config.soil,
                                                                         enable=False))})()
    try:
        screen.d1_median_line_record(soil_off)
        outcome["gate_soil_off"] = "accepted"
    except RuntimeError:
        outcome["gate_soil_off"] = "refused"
    try:
        screen.d1_median_line_record(type("Ctrl", (), {"config": None})())
        outcome["gate_no_config"] = "accepted"
    except RuntimeError:
        outcome["gate_no_config"] = "refused"
    return outcome


def _in_r79_worker(environment: dict) -> dict:
    context = multiprocessing.get_context("spawn")
    with context.Pool(1, maxtasksperchild=1, initializer=_r79_worker_init,
                      initargs=(environment,)) as pool:
        return pool.apply(_r79_worker_state, (0,))


@pytest.mark.parametrize("batch", ["ed9_12a", "ed9_12b", "ed9_l1ref"])
def test_r79_batch_installs_c_m_in_the_worker_and_gates_the_run(batch) -> None:
    """Q9-1 (a): an r79 worker with ``R79_D1_BATCH`` runs the batch's C-m state (preset on,
    ``_CM`` tag from the config, ``d1_settings`` record); the run-after gate refuses soil off
    and a run without a config."""
    state = _in_r79_worker({**R79_ENVIRONMENT, "R79_D1_BATCH": batch, "R79_V5_SETTING": "VBN"})
    assert state["batch"] == batch and state["on"] is True
    assert state["tag"] == "final_C4G2_LAS_K1_CM"
    assert state["record"] == {"d1_settings": {"imu_residual_median_check": True}}
    assert state["gate_soil_off"] == "refused" and state["gate_no_config"] == "refused"


def test_r79_worker_without_the_batch_keeps_the_former_runs() -> None:
    state = _in_r79_worker(dict(R79_ENVIRONMENT))
    assert state["batch"] is None and state["on"] is False
    assert state["tag"] == "final_C4G2_LAS_K1" and state["record"] == {}
    assert state["gate_soil_off"] == "accepted" and state["gate_no_config"] == "accepted"


@pytest.mark.parametrize(("environment", "match"), [
    ({"R79_D1_BATCH": "ed9_keys", "R79_V5_SETTING": "VBN"}, "is not one of"),
    ({"R79_D1_BATCH": "ed9_12a"}, "needs R79_V5_SETTING")])
def test_r79_batch_refuses_a_bad_option(environment, match) -> None:
    state = _in_r79_worker({**R79_ENVIRONMENT, **environment})
    assert match in state["batch_error"]


def _las_start_problems(arguments: tuple) -> dict:
    """In a worker: ``las_t3_dg3`` start checks (its import patches the r79 runner module, so
    never in the test process)."""
    import las_t3_dg3

    out, batch, action = arguments
    if action == "write":
        las_t3_dg3.write_d1_switch(Path(out), batch)
    return {"problems": las_t3_dg3.d1_start_problems(Path(out), batch)}


def _in_las_worker(arguments: tuple) -> dict:
    context = multiprocessing.get_context("spawn")
    with context.Pool(1, maxtasksperchild=1, initializer=_r79_worker_init,
                      initargs=(dict(R79_ENVIRONMENT),)) as pool:
        return pool.apply(_las_start_problems, (arguments,))


def test_las_t3_dg3_sidecar_and_resume_refusal(tmp_path: Path) -> None:
    out = tmp_path / "L1_VBN.json"
    assert _in_las_worker((str(out), "ed9_l1ref", "write"))["problems"] == []
    sidecar = json.loads((tmp_path / "L1_VBN.d1_switch.json").read_text(encoding="utf-8"))
    assert sidecar == {"batch": "ed9_l1ref", "d1_median": True}
    assert _in_las_worker((str(out), None, "check"))["problems"]  # another run's sidecar
    partial = tmp_path / "L1_VBN.json.partial.jsonl"
    partial.write_text(json.dumps({"key": "k", "controller_tag": "final_C4G2_LAS_K1"}) + "\n",
                       encoding="utf-8")
    problems = _in_las_worker((str(out), "ed9_l1ref", "check"))["problems"]
    assert any("has C-m False" in problem for problem in problems)
    plain = tmp_path / "plain.json"
    plain.with_name("plain.json.partial.jsonl").write_text(
        json.dumps({"key": "k", "controller_tag": "final_C4G2_LAS_K1"}) + "\n", encoding="utf-8")
    assert _in_las_worker((str(plain), None, "check"))["problems"] == []
    assert not plain.with_name("plain.d1_switch.json").exists()


C8_RUN_COMMIT = "56849248371b4916e2fe683265e7abffdd6fb8d7"
C9_PRIME_RUN_COMMIT = "15d3a4a4f0d3244c242e98856d2228160d090b2d"
RUN_PATH_LIST = ROOT / "05_tests" / "data" / "ed8_run_path_modules_56849248.json"
C8_TO_HERE_RUN_PATH_CHANGES = frozenset({
    "03_src/outrigger_sim/control/c2.py", "03_src/outrigger_sim/control/two_pressure.py",
    "03_src/outrigger_sim/hydraulics/v5_options.py",
    "04_scripts/04_hydraulic/coupled/run_v5.py",
    "04_scripts/04_hydraulic/coupled/verdict_runs.py",
    "04_scripts/04_hydraulic/coupled/las_t3_dg3.py",
    "04_scripts/03_control/s8/r79_sensor_screen.py"})
"""The run path files the edition 9 run commit C9'' changes against C8 (C-m, the run_v5
batch switch and treated arms, the C-m-needs-soil gate, the r79-path switch)."""
C9_PRIME_TO_HERE_RUN_PATH_CHANGES = frozenset({
    "04_scripts/04_hydraulic/coupled/run_v5.py",
    "04_scripts/04_hydraulic/coupled/las_t3_dg3.py",
    "04_scripts/03_control/s8/r79_sensor_screen.py"})
"""C9' -> C9'': the r79-path batch names (run_v5) and the r79 switch, sidecar and gate."""


def _run_path_changes(base: str) -> set[str]:
    """The tracked files of this checkout (commits and working tree) that differ from
    ``base``, restricted to ``03_src`` and the C8 run path list."""
    import subprocess

    document = json.loads(RUN_PATH_LIST.read_text(encoding="utf-8"))
    run_path = {entry["path"] for entry in document["files"]}
    out = subprocess.run(["git", "-C", str(ROOT), "diff", "--name-only", base],
                         capture_output=True, text=True, timeout=300, check=True).stdout
    return {path for path in out.splitlines()
            if path and (path.startswith("03_src/") or path in run_path)}


def test_run_path_changes_since_c8_are_the_fixed_list() -> None:
    """The run path of this checkout differs from C8 in exactly these files (a judge commit
    child changes none; another run path change needs a new run commit and this list)."""
    assert _run_path_changes(C8_RUN_COMMIT) == C8_TO_HERE_RUN_PATH_CHANGES


def test_run_path_changes_since_c9_prime_are_the_r79_switch() -> None:
    assert _run_path_changes(C9_PRIME_RUN_COMMIT) == C9_PRIME_TO_HERE_RUN_PATH_CHANGES
