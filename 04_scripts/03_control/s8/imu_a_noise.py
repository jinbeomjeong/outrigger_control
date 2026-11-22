"""r79 noise runs (``r79_L3L4_final.py`` + ``R79_V5_SETTING``) with the A-type IMU (P-3).

v5 paper rerun (user decision 2026-11-22, project memory ``paper-v5-imu-inclinometer``): the
noise bundles run behind an inclinometer. This wrapper runs ``r79_L3L4_final.main`` unchanged
after swapping two ``r79_sensor_screen`` attributes in every process (the parent and each
spawned worker re-run this module's top level; the setting travels as the
``imu_a_harness`` environment variables):

* ``SensorAdapter``: the r79 adapter whose ``SensorSuite`` carries the inclinometer
  (``attitude_sensor``) on the IMU stream of the run seed, so the grade's IMU noise draws and the
  leg-sensor stream are the r79 ones (``imu_attitude_study.StudySensorAdapter``);
* ``_rebuild_controller``: the r79 order (``level_config``), then
  ``imu_a_harness.ImuSetting.controller_config`` with the GE1' sigma of the grade
  (``AttitudeSensorModel.rate_noise_std_rad_s`` at the 0.1 s period).

The ideal-measurement hook of ``imu_a_harness.install`` is not installed here (the suite already
delivers attitude samples). Tags get ``_IMUA`` (``v5_options.with_switch_tags``). Without
``--imu-model inclinometer`` the wrapper refuses to run (use ``r79_L3L4_final.py`` itself).
A ``run`` writes the setting (sensor, gains) to ``<out_json>.imu_a.json``, since the r79 meta has
no IMU field (each row's ``sensors.attitude_sensor`` holds the sensor); a resume with another
setting is refused (exit 2).

Usage (repo root, the interpreter of the noise bundles; ``R79_V5_SETTING`` etc. as for
``r79_L3L4_final.py``):
  python -I -B 04_scripts/03_control/s8/imu_a_noise.py <root> --imu-model inclinometer
      --imu-gains v5_A run <out_json> --levels L1,L2,L3 --keys-file <keys> --workers N
      --affinity 0x...

Exit codes: those of ``r79_L3L4_final.py``; 2 for a usage error of the IMU options.
"""

from __future__ import annotations

import argparse
import functools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
S8_DIR = ROOT / "04_scripts" / "03_control" / "s8"
COUPLED_DIR = ROOT / "04_scripts" / "04_hydraulic" / "coupled"
for _path in (ROOT / "03_src", S8_DIR, COUPLED_DIR):
    if str(_path) not in sys.path:  # python -I does not put the script folder on sys.path
        sys.path.insert(0, str(_path))

import imu_a_harness  # noqa: E402
import r79_sensor_screen as screen  # noqa: E402

R8_PERIOD_S = 0.1
SETTING_RECORD_SUFFIX = ".imu_a.json"
_RATE_NOISE: dict[str, float] = {}
_ORIGINAL_REBUILD = screen._rebuild_controller


def _rate_noise_std(level, setting: imu_a_harness.ImuSetting) -> float:
    """GE1' sigma of the inclinometer at the IMU grade of ``level`` (cached per level)."""
    if level.name not in _RATE_NOISE:
        import imu_attitude_study as study

        from outrigger_sim.sensors.attitude_only import AttitudeSensorModel

        model = AttitudeSensorModel(study.level_imu_config(level), setting.sensor_config())
        _RATE_NOISE[level.name] = model.rate_noise_std_rad_s(R8_PERIOD_S)
    return _RATE_NOISE[level.name]


def _rebuild(setting: imu_a_harness.ImuSetting):
    def rebuild(cl, c2, ctrl, level):
        if not level.check_enabled:
            raise ValueError(f"level {level.name}: the A-type IMU needs a CHECK level")
        config = setting.controller_config(
            screen.level_config(ctrl.config, level), _rate_noise_std(level, setting)
        )
        rebuilt = c2.C2Controller.from_params(cl.PARAMS, config)
        rebuilt.reset()
        return rebuilt

    return rebuild


def install(setting: imu_a_harness.ImuSetting) -> bool:
    """Swap the two ``r79_sensor_screen`` attributes for the A-type IMU (False: full IMU, none)."""
    if not setting.is_active:
        return False
    import imu_attitude_study as study

    screen.SensorAdapter = functools.partial(
        study.StudySensorAdapter, attitude_sensor=setting.sensor_config()
    )
    screen._rebuild_controller = _rebuild(setting)
    return True


def setting_record_path(out_json: Path) -> Path:
    """The A-type setting record next to the r79 output (its meta has no IMU setting)."""
    return out_json.with_name(out_json.name + SETTING_RECORD_SUFFIX)


def write_setting_record(out_json: Path, setting: imu_a_harness.ImuSetting) -> str | None:
    """Write ``<out_json>.imu_a.json`` (sensor and gains); a resume must carry the same setting.

    Returns:
        None, or why the run is refused (a record of another setting is already there).
    """
    path = setting_record_path(out_json)
    record = {imu_a_harness.RECORD_KEY: setting.to_meta()}
    if path.exists():
        stored = json.loads(path.read_text(encoding="utf-8"))
        if stored != record:
            return f"{path.name} holds another A-type setting; use a new output path"
        return None
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    return None


# every process (the spawned workers re-run this top level as __mp_main__)
SETTING = imu_a_harness.setting_from_environment()
install(SETTING)


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        print(__doc__, file=sys.stderr)
        return 2
    root, rest = argv[0], argv[1:]
    parser = argparse.ArgumentParser(prog="imu_a_noise.py", add_help=False)
    imu_a_harness.add_arguments(parser)
    args, remaining = parser.parse_known_args(rest)
    if args.imu_model != "inclinometer":
        print(
            "imu_a_noise.py runs the A-type IMU only: give --imu-model inclinometer "
            "(r79_L3L4_final.py runs the full IMU)",
            file=sys.stderr,
        )
        return 2
    setting = imu_a_harness.setting_from_arguments(parser, args)
    if remaining[:1] == ["run"] and len(remaining) > 1:
        problem = write_setting_record(Path(remaining[1]), setting)
        if problem is not None:
            print(problem, file=sys.stderr)
            return 2
    install(setting)
    import r79_L3L4_final as final

    # r72 / r51 read sys.argv[1] as the root at import, in the workers too (spawn copies argv)
    sys.argv = [str(S8_DIR / "r79_L3L4_final.py"), root, *remaining]
    final.main()
    return 0


if __name__ == "__main__":
    sys.exit(main())
