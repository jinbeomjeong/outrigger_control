"""One Dg-3 record of T-3 (sealed ``las_targeted_rules_rev3.md`` 2.1 R-0 / T-3b): the r79 noise
runner ``04_scripts/03_control/s8/r79_L3L4_final.py`` unchanged, under the run condition of the
stored folder and of the bundle, set from two environment variables at import (so the spawned
pool workers, which re-import this file as ``__mp_main__``, get the same condition):

  LAS_T3_DG3_LAS  ``on``: the R8 preset as it is (LAS-b b0 on, T-3b). ``off``: the preset with
                  ``liftoff_approach_slow=False`` by ``05_tests/unit/pre_las_preset_runner.py``
                  (R-0; the same switch as that runner, which is imported for it).
  LAS_T3_DG3_P3   ``on``: setting ``VB`` as it is now (③ start bound on, the ``v4_on`` folder).
                  ``off``: ``VB`` without ``extend_start_tracked`` (the ``off`` folder: the stored
                  run was made at d1ec93f, when ``VB`` had no ③ option and the preset kept the
                  constant start rule; ``hydraulic_options`` of that record has no ③ key either).
  LAS_T3_DG3_K1   required (rev5 2.5): ``on`` / ``off``, the K1 order gate the bundle expects of
                  the preset (R-0 ``off``: ``pre_las_preset_runner`` turns both switches off;
                  T-3K ``on``: the preset as it is). Not a switch: the parent prints the state and
                  refuses to run when the preset's gate is another one.
Every run records ``two_pressure.extend_start_rule``, ``liftoff_approach_slow.enable`` and
``slope_clearance_margin.flat_soil_margin_order_gate`` in its
``controller_settings``, plus the whole controller config (``full_config`` and its sha256, rev4a
4 #2); the record's ``hydraulic_options`` are the options the plant used. ``las_t3.py`` compares
both with the stored record and checks the ③ rule (rev4a 4). One job = one new process
(``las_t3.py`` worker -> this file -> one r79 pool worker): off and v4_on never share a process.
The parent refuses to start when the preset's LAS-b state is not the one asked for.

Edition 9 (436.9, Q9-1 (a)): with ``R79_D1_BATCH`` (an r79-path batch of
``run_v5.ED9_R79_BATCHES``, checked here before any job) the r79 workers run with that batch's
C-m state (``r79_sensor_screen``), the parent writes ``<out stem>.d1_switch.json`` (batch and
C-m state) and refuses a resume whose partial lines are of the other C-m state. Unset = the
former runs, no sidecar.

Usage (by ``las_t3.py``; dynamics-dev, env R79_V5_SETTING / R79_T4H_DIR / R72_PATH set):
  python -I -B las_t3_dg3.py <project_root> run <out_json> --levels L2,L3 --keys <plain key>
      --workers 1 [--affinity 0x...]
"""
from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
S8_DIR = ROOT / "04_scripts" / "03_control" / "s8"
COUPLED_DIR = ROOT / "04_scripts" / "04_hydraulic" / "coupled"
PRE_LAS_RUNNER = ROOT / "05_tests" / "unit" / "pre_las_preset_runner.py"
LAS_ENV = "LAS_T3_DG3_LAS"
P3_ENV = "LAS_T3_DG3_P3"
K1_ENV = "LAS_T3_DG3_K1"
GATE_SETTING_KEY = "slope_clearance_margin.flat_soil_margin_order_gate"
SWITCH_VALUES = ("on", "off")
P3_OPTION = "extend_start_tracked"
VB_SETTING = "VB"
for _path in (S8_DIR, COUPLED_DIR):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))


def _switch(name: str) -> str:
    value = os.environ.get(name, "")
    if value not in SWITCH_VALUES:
        raise SystemExit(f"{name} must be one of {SWITCH_VALUES}, got {value!r}")
    return value


def _turn_las_off() -> None:
    """Run ``pre_las_preset_runner.py`` as a module: it patches the preset at import."""
    spec = importlib.util.spec_from_file_location("pre_las_preset_runner", PRE_LAS_RUNNER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)


def _turn_p3_off() -> None:
    import run_v5

    has_flow_limit, plant = run_v5.SETTINGS[VB_SETTING]
    run_v5.SETTINGS[VB_SETTING] = (has_flow_limit,
                                   {k: v for k, v in plant.items() if k != P3_OPTION})


def apply_run_condition() -> tuple[str, str]:
    """The LAS-b and ③ condition of this process from the environment; returns both."""
    las, p3 = _switch(LAS_ENV), _switch(P3_ENV)
    if las == "off":
        _turn_las_off()
    if p3 == "off":
        _turn_p3_off()
    return las, p3


LAS_STATE, P3_STATE = apply_run_condition()

import r79_L3L4_final as final  # noqa: E402  (after the condition: it reads the preset)

final.RECORDED_SETTINGS = (*final.RECORDED_SETTINGS, "two_pressure.extend_start_rule",
                           "liftoff_approach_slow.enable", GATE_SETTING_KEY)
FULL_CONFIG_KEY = "full_config"
FULL_CONFIG_SHA_KEY = "full_config_sha256"
_recorded_settings = final.controller_settings


def controller_settings_with_full_config(config) -> dict:
    """The r79 settings plus the whole controller config of the run (rev4a 4 #2: every
    setting is recorded; the stored records hold the r79 subset, which is what is compared)."""
    import dataclasses
    import hashlib
    import json

    text = json.dumps(dataclasses.asdict(config), default=str, sort_keys=True)
    return {**_recorded_settings(config), FULL_CONFIG_KEY: json.loads(text),
            FULL_CONFIG_SHA_KEY: hashlib.sha256(text.encode("utf-8")).hexdigest()}


final.controller_settings = controller_settings_with_full_config


def condition_problems(config, las_state: str, gate_state: str) -> list[str]:
    """Why the preset ``config`` is not the asked LAS-b / K1 gate condition."""
    is_las_on = bool(config.liftoff_approach_slow.enable)
    is_gate_on = bool(config.slope_clearance_margin.flat_soil_margin_order_gate)
    problems = []
    if is_las_on != (las_state == "on"):
        problems.append(f"the preset has LAS-b {is_las_on}, {LAS_ENV}={las_state}")
    if is_gate_on != (gate_state == "on"):
        problems.append(f"the preset has the K1 gate {is_gate_on}, {K1_ENV}={gate_state}")
    return problems


D1_SWITCH_SUFFIX = ".d1_switch.json"
"""Edition 9: ``<out stem>.d1_switch.json`` beside a run with ``R79_D1_BATCH`` (the batch and its
C-m state; the judge reads it like the run_v5 identity sidecar's ``batch`` / ``d1_median``)."""


def _run_output(argv: list[str]) -> Path | None:
    """The ``run`` sub-command's output path (``<root> run <out_json> ...``), else None."""
    if len(argv) > 3 and argv[2] == "run":
        return Path(argv[3])
    return None


def d1_switch_record(batch: str | None) -> dict | None:
    """The sidecar content of an ``R79_D1_BATCH`` run (None without the option)."""
    if batch is None:
        return None
    import run_v5

    return {"batch": batch, "d1_median": run_v5.is_d1_median_batch(batch)}


def d1_start_problems(out: Path, batch: str | None) -> list[str]:
    """Edition 9 start checks of an r79 run: a resumed partial file holds only lines of this
    run's C-m state (the job key has no C-m state; ``run_v5._done_keys`` does the same), and an
    existing sidecar is this run's."""
    import json

    record = d1_switch_record(batch)
    is_on = bool(record and record["d1_median"])
    problems = []
    partial = out.with_name(out.name + ".partial.jsonl")
    if partial.exists():
        import run_v5

        for text in partial.read_text(encoding="utf-8").splitlines():
            line = json.loads(text) if text.strip() else {}
            if line and "error" not in line and run_v5.stored_d1_median_state(line) != is_on:
                problems.append(f"{partial.name}: {line.get('key')} has C-m "
                                f"{not is_on}, this run {is_on}")
    sidecar = out.with_name(out.stem + D1_SWITCH_SUFFIX)
    if sidecar.exists() and json.loads(sidecar.read_text(encoding="utf-8")) != record:
        problems.append(f"{sidecar.name} is another run's (batch / C-m state)")
    return problems


def write_d1_switch(out: Path, batch: str | None) -> None:
    import json

    record = d1_switch_record(batch)
    sidecar = out.with_name(out.stem + D1_SWITCH_SUFFIX)
    if record is None or sidecar.exists():
        return
    out.parent.mkdir(parents=True, exist_ok=True)
    sidecar.write_text(json.dumps(record, indent=1), encoding="utf-8")


def main() -> None:
    from outrigger_sim.control import c2

    gate_state = _switch(K1_ENV)
    try:
        batch = final.screen.d1_median_batch()
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    config = c2.C2Config().with_10hz_d1()
    print(f"T-3 Dg-3 condition: LAS-b {LAS_STATE} "
          f"(preset {bool(config.liftoff_approach_slow.enable)}), K1 gate {gate_state} "
          f"(preset {bool(config.slope_clearance_margin.flat_soil_margin_order_gate)}), "
          f"③ {P3_STATE}, C-m batch {batch}", flush=True)
    problems = condition_problems(config, LAS_STATE, gate_state)
    out = _run_output(sys.argv)
    if out is not None:
        problems += d1_start_problems(out, batch)
    if problems:
        raise SystemExit("; ".join(problems))
    if out is not None:
        write_d1_switch(out, batch)
    final.main()


if __name__ == "__main__":
    main()
