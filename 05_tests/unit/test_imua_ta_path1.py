"""TA path 1 (P1A): the v5 paper A-type mode of the path 1 judge tools.

Rules draft ``v5paper_imua_rules_draft_r11.md`` (revision 12 keeps 3.3.1) [정의 A-1] .. [A-5]:
``imua_judge_mode`` readers, ``resume4368_judge`` ``head-check --allowed-src-changes`` and the
``imua`` mode of ``r4-inputs`` / ``r4-lists`` / ``item-list``, the ``u3_judge_4368`` G-2 tags and
blocks, and the ``chrono_bundle_grade_4368`` C-5 row checks. Synthetic inputs only (producer
form of rules 2.2: D-1 line top level, U-3 / U-6 ``v5``, Chrono ``controller_meta``); every
``main`` call runs with the working directory outside the inputs. No harness, Chrono or judgement
run of stored results.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
COUPLED = ROOT / "04_scripts" / "04_hydraulic" / "coupled"
CHRONO = ROOT / "04_scripts" / "02_chrono"
SCRIPTS = ROOT / "06_analysis" / "02_control" / "verif_matrix" / "scripts"
for _path in (COUPLED, CHRONO, SCRIPTS, ROOT / "03_src"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import chrono_bundle_grade_4368 as grade  # noqa: E402
import imua_judge_mode as imua  # noqa: E402
import judge4368_common as common  # noqa: E402
import resume4368_judge as judge  # noqa: E402
import u3_judge_4368 as u3j  # noqa: E402
import u3_judge_k1 as k1  # noqa: E402

HARNESS_C2 = {"model": "inclinometer", "gains_preset": "v5_A", "Kp_1_s": 0.1,
              "sensor": {"delay_s": 0.02, "bessel_hz": 1.0}, "raw_imu": "harness"}
HARNESS_IND = {**HARNESS_C2, "controller": "IND (C8 constants)"}
CHRONO_C2 = {**HARNESS_C2, "raw_imu": "chrono truth"}
V0_TAG, VB_TAG = "final_C4G2_LAS_K1_IMUA", "final_C4G2_P3_LAS_K1_IMUA"
U6_TAGS = {"C2": VB_TAG, "ABL": "ABL_LAS_K1_IMUA", "IND": "IND_IMUA", "IND_LAS": "IND_LAS_IMUA"}
SRC_FILES = ["03_src/outrigger_sim/control/c2.py", "03_src/outrigger_sim/signals.py"]


def _write(path: Path, document) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix == ".jsonl":
        path.write_text("".join(json.dumps(line) + "\n" for line in document), encoding="utf-8")
    else:
        path.write_text(json.dumps(document), encoding="utf-8", newline="\n")
    return path


def _expected_file(folder: Path, chrono: dict | None = CHRONO_C2) -> Path:
    return _write(folder / "imua_expected_imu_sensor.json",
                  {"harness_c2": HARNESS_C2, "harness_ind": HARNESS_IND, "chrono_c2": chrono,
                   "rule": "test", "checkout": {"head": None}})


def _sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _allowed_file(folder: Path, text: str) -> Path:
    path = folder / "allowed_src_changes.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))
    return path


# ------------------------------------------------------------------ imua_judge_mode readers
def test_json_values_equal_keeps_booleans_apart_from_numbers() -> None:
    assert imua.json_values_equal({"a": 1, "b": [1.0, None]}, {"b": [1, None], "a": 1.0})
    assert not imua.json_values_equal({"a": True}, {"a": 1})
    assert not imua.json_values_equal({"a": 0}, {"a": False})
    assert not imua.json_values_equal({"a": None}, {"a": 0})
    assert not imua.json_values_equal({"a": 1}, {"a": 1, "b": 2})
    assert not imua.json_values_equal([1, 2], [2, 1])
    assert not imua.json_values_equal({"a": "1"}, {"a": 1})


def test_imu_sensor_problem_missing_extra_key_and_rate_noise() -> None:
    assert imua.imu_sensor_problem({"imu_sensor": dict(HARNESS_C2)}, HARNESS_C2, "harness_c2",
                                   "v5") is None
    assert "missing" in imua.imu_sensor_problem({}, HARNESS_C2, "harness_c2", "v5")
    assert "missing" in imua.imu_sensor_problem(None, HARNESS_C2, "harness_c2", "v5")
    noisy = {**HARNESS_C2, "rate_noise_std": 0.0}
    assert "differs" in imua.imu_sensor_problem({"imu_sensor": noisy}, HARNESS_C2,
                                                "harness_c2", "line")


def test_imu_sensor_cell_by_controller() -> None:
    assert imua.imu_sensor_cell("IND") == imua.imu_sensor_cell("IND_LAS") == "harness_ind"
    assert imua.imu_sensor_cell("C2") == imua.imu_sensor_cell(None) == "harness_c2"


def test_read_expected_imu_sensor_cells(tmp_path: Path) -> None:
    cells = imua.read_expected_imu_sensor(_expected_file(tmp_path, chrono=None))
    assert cells["chrono_c2"] is None and cells["harness_ind"] == HARNESS_IND
    _write(tmp_path / "bad.json", {"harness_c2": HARNESS_C2, "chrono_c2": None})
    with pytest.raises(common.InputError, match="harness_ind"):
        imua.read_expected_imu_sensor(tmp_path / "bad.json")


@pytest.mark.parametrize("text, reason", [
    ("", "empty"),
    ("03_src/b.py\n03_src/a.py\n", "sorted"),
    ("03_src/a.py\n03_src/a.py\n", "repeated"),
    ("03_src/a.py\r\n", "CR"),
    ("03_src/a.py", "final LF"),
    ("03_src/a.py\n\n", "blank"),
    ("04_scripts/a.py\n", "outside"),
    ("03_src\\a.py\n", "backslash"),
])
def test_read_allowed_src_changes_refuses_bad_forms(tmp_path: Path, text: str,
                                                     reason: str) -> None:
    with pytest.raises(common.InputError, match=reason):
        imua.read_allowed_src_changes(_allowed_file(tmp_path, text))


def test_read_allowed_src_changes_reads_the_sorted_list(tmp_path: Path) -> None:
    path = _allowed_file(tmp_path, "".join(f"{name}\n" for name in SRC_FILES))
    assert imua.read_allowed_src_changes(path) == SRC_FILES


# --------------------------------------------------------- head-check --allowed-src-changes
TA, OTHER = "a" * 40, "b" * 40


def _fake_git(changed: list[str], head: str = TA):
    def run(root, *arguments):
        if arguments[0] == "rev-parse":
            return 0, f"{head}\n".encode()
        if arguments[0] == "show":
            return 0, b"same bytes\n"
        if arguments[0] == "diff":
            assert arguments[1:3] == ("--name-only", f"{judge.R2_COMMIT}..{TA}")
            return 0, "".join(f"{name}\n" for name in changed).encode()
        raise AssertionError(arguments)
    return run


def _head_check(tmp_path: Path, monkeypatch, changed: list[str],
                allowed: Path | None) -> tuple[int, dict]:
    monkeypatch.setattr(judge, "_git", _fake_git(changed))
    monkeypatch.chdir(tmp_path.parent)  # (가): the working directory is not the input folder
    argv = ["head-check", "--expect", TA, "--r4", TA, "--files", "x.py"]
    if allowed is not None:
        argv += ["--allowed-src-changes", str(allowed)]
    out = tmp_path / "out" / "head_check.json"
    code = judge.main([*argv, "--out", str(out)])
    return code, json.loads(out.read_text(encoding="utf-8"))


def test_head_check_exact_allowed_list_passes(tmp_path: Path, monkeypatch) -> None:
    allowed = _allowed_file(tmp_path, "".join(f"{name}\n" for name in SRC_FILES))
    code, report = _head_check(tmp_path, monkeypatch, SRC_FILES, allowed)
    assert code == 0 and report["markers"] == [] and report["exit_code"] == 0
    assert report["src_params_changed"] == SRC_FILES and report["head"] == TA
    assert report["allowed_src_changes"]["equal_to_changed"] is True


@pytest.mark.parametrize("changed", [
    [*SRC_FILES, "02_params/rexome33.yaml"],  # a change outside the list
    SRC_FILES[:1],  # a listed file that did not change
])
def test_head_check_other_change_set_is_s11(tmp_path: Path, monkeypatch, changed) -> None:
    allowed = _allowed_file(tmp_path, "".join(f"{name}\n" for name in SRC_FILES))
    code, report = _head_check(tmp_path, monkeypatch, changed, allowed)
    assert code == 1 and report["markers"] == ["S-11 (RD-1 4)"]
    assert report["allowed_src_changes"]["equal_to_changed"] is False


def test_head_check_without_the_option_keeps_the_436_8_stop(tmp_path: Path, monkeypatch) -> None:
    code, report = _head_check(tmp_path, monkeypatch, SRC_FILES, None)
    assert code == 1 and report["markers"] == ["S-11 (RD-1 4)"]
    assert "allowed_src_changes" not in report


def test_head_check_bad_list_is_an_input_error(tmp_path: Path, monkeypatch, capsys) -> None:
    allowed = _allowed_file(tmp_path, "03_src/z.py\n03_src/a.py\n")
    monkeypatch.setattr(judge, "_git", _fake_git(SRC_FILES))
    code = judge.main(["head-check", "--expect", TA, "--r4", TA, "--files", "x.py",
                       "--allowed-src-changes", str(allowed), "--out", str(tmp_path / "o.json")])
    assert code == 2
    assert json.loads(capsys.readouterr().out.splitlines()[-1])["exit_code"] == 2


# ------------------------------------------------------------------- r4-inputs, imua mode
def _h1_lines() -> list[dict]:
    lines = []
    for i, setting in enumerate(["V0"] * 434 + ["VB"] * 434):
        lines.append({"controller_tag": V0_TAG if setting == "V0" else VB_TAG,
                      "job": {"setting": setting, "case": f"c{i}"}, "key": f"k{i}",
                      "imu_sensor": HARNESS_C2})
    return lines


def _u3_items(setting: str, n: int) -> dict:
    tag = V0_TAG if setting == "V0" else VB_TAG
    return {"records": [{"id": f"k{i}", "key": f"k{i}", "controller_tag": tag,
                         "v5": {"controller_tag": tag, "imu_sensor": HARNESS_C2}}
                        for i in range(n)]}


def _u6(per_kind: int, controllers=("C2", "ABL", "IND")) -> dict:
    records = []
    for controller in controllers:
        block = HARNESS_IND if controller in ("IND", "IND_LAS") else HARNESS_C2
        records += [{"case": f"{controller}{i}", "controller": controller,
                     "v5": {"controller_tag": U6_TAGS[controller], "imu_sensor": block}}
                    for i in range(per_kind)]
    return {"records": records}


def _imua_layout(root: Path) -> tuple[str, str]:
    """A-type files (2.1 names) under ``root``; returns (--imua-h1, --imua-rerun-dir)."""
    h1 = "06_analysis/02_control/verif_matrix/v5paper_imua/run_abcdef1/h1_d1.jsonl"
    rerun = "06_analysis/02_control/v5_rerun/imua_abcdef1"
    _write(root / h1, _h1_lines())
    for name in judge.U3_NAMES:
        for setting in ("V0", "VB"):
            _write(root / rerun / f"u3_{name}_{setting}.json",
                   _u3_items(setting, judge.U3_STRUCTURE[name]))
    _write(root / rerun / "u6_b5_main_VB.json", _u6(16))
    _write(root / rerun / "u6_b5_wide_VB.json", _u6(226))
    _write(root / rerun / "u6_b5_main_VB_IND_LAS.json", _u6(16, ("IND_LAS",)))
    _write(root / rerun / "u6_b5_wide_VB_IND_LAS.json", _u6(226, ("IND_LAS",)))
    return h1, rerun


def _r4_inputs(root: Path, monkeypatch, *, h1: str, rerun: str) -> tuple[int, dict]:
    monkeypatch.chdir(root.parent)
    out = root.parent / "out" / "inputs.json"
    expected = _expected_file(root.parent / "seal")
    code = judge.main(["r4-inputs", "--tag-mode", "imua", "--root", str(root),
                       "--imua-h1", h1, "--imua-rerun-dir", rerun,
                       "--imu-sensor-expected", str(expected),
                       "--imu-sensor-expected-sha256", _sha(expected), "--out", str(out)])
    return code, json.loads(out.read_text(encoding="utf-8"))


def test_r4_inputs_imua_wrong_sealed_sha_is_an_input_error(tmp_path: Path, monkeypatch) -> None:
    root = tmp_path / "repo"
    h1, rerun = _imua_layout(root)
    monkeypatch.chdir(tmp_path)
    expected = _expected_file(tmp_path / "seal")
    assert judge.main(["r4-inputs", "--tag-mode", "imua", "--root", str(root), "--imua-h1", h1,
                       "--imua-rerun-dir", rerun, "--imu-sensor-expected", str(expected),
                       "--imu-sensor-expected-sha256", "0" * 64,
                       "--out", str(tmp_path / "o.json")]) == 2


def test_r4_inputs_imua_complete_layout_passes(tmp_path: Path, monkeypatch) -> None:
    root = tmp_path / "repo"
    h1, rerun = _imua_layout(root)
    code, report = _r4_inputs(root, monkeypatch, h1=h1, rerun=rerun)
    assert code == 0, report["markers"]
    assert report["markers"] == [] and report["missing"] == [] and report["failed_checks"] == []
    assert sorted({f["bundle"] for f in report["files"]}) == ["H-1", "H-3", "H-4"]
    assert len(report["files"]) == 1 + 18 + 4
    rows = {c["check"]: c["actual"] for c in report["checks"] if "[정의 A-3]" in c["check"]}
    assert rows == {"[정의 A-3] judged rows H-1": 868, "[정의 A-3] judged rows H-3": 2228,
                    "[정의 A-3] judged rows H-4": 726, "[정의 A-3] IND_LAS record rows H-4": 242}
    assert "imu_sensor_expected" in report and "key_sources" not in report


def test_r4_inputs_imua_block_and_tag_problems_are_s2(tmp_path: Path, monkeypatch) -> None:
    root = tmp_path / "repo"
    h1, rerun = _imua_layout(root)
    lines = _h1_lines()
    lines[3]["imu_sensor"] = {**HARNESS_C2, "Kp_1_s": 0.2}  # same preset name, other gain
    lines[500]["controller_tag"] = "final_C4G2_P3_LAS_K1"  # the 436.8 tag
    _write(root / h1, lines)
    wide = _u6(226)
    ind = next(r for r in wide["records"] if r["controller"] == "IND")
    ind["v5"]["imu_sensor"] = HARNESS_C2  # an IND line with the C2 cell
    _write(root / rerun / "u6_b5_wide_VB.json", wide)
    code, report = _r4_inputs(root, monkeypatch, h1=h1, rerun=rerun)
    assert code == 1
    stops = [s for f in report["files"] for s in f.get("stops") or []]
    assert [s["stop"] for s in stops] == ["S-2", "S-2", "S-2"]
    assert any("line.imu_sensor differs" in s["reason"] for s in stops)
    assert any("harness_ind" in s["reason"] for s in stops)
    assert report["markers"] == ["S-2 (3 lines, supplement 4-3 / [정의 A-2])"]


def test_r4_inputs_imua_short_bundle_is_s15(tmp_path: Path, monkeypatch) -> None:
    root = tmp_path / "repo"
    h1, rerun = _imua_layout(root)
    _write(root / h1, _h1_lines()[:-1])
    (root / rerun / "u6_b5_main_VB_IND_LAS.json").unlink()
    code, report = _r4_inputs(root, monkeypatch, h1=h1, rerun=rerun)
    assert code == 1
    failed = {c["check"] for c in report["failed_checks"]}
    assert "[정의 A-3] judged rows H-1" in failed
    assert "[정의 A-3] IND_LAS record rows H-4" in failed
    assert report["missing"] == [f"{rerun}/u6_b5_main_VB_IND_LAS.json"]
    assert any(m.startswith("S-15 (supplement 4-4") for m in report["markers"])


def test_r4_lists_imua_reads_only_the_a_type_files(tmp_path: Path, monkeypatch) -> None:
    root = tmp_path / "repo"
    h1, rerun = _imua_layout(root)
    table = _write(tmp_path / "family_table.json", {"rows": []})
    monkeypatch.chdir(tmp_path)
    out = tmp_path / "out" / "lists.json"
    code = judge.main(["r4-lists", "--tag-mode", "imua", "--root", str(root),
                       "--family-table", str(table), "--imua-h1", h1,
                       "--imua-rerun-dir", rerun, "--out", str(out)])
    report = json.loads(out.read_text(encoding="utf-8"))
    assert sorted(report["bundles"]) == ["H-1", "H-3", "H-4"]
    files = [f["result_file"] for part in report["bundles"].values() for f in part["files"]]
    assert len(files) == 23 and all(f == h1 or f.startswith(rerun + "/") for f in files)
    assert report["missing_files"] == []
    assert code in (0, 1)  # markers (S-8 ③ count etc.) depend on the synthetic records


@pytest.mark.parametrize("argv", [
    ["h11", "--h11-dir", "x"],
    ["grid-h10"],
    ["stroke-exposure", "--bundle", "H-8"],
    ["r4-lists", "--family-table", "t.json", "--imua-h1", "a", "--imua-rerun-dir", "b",
     "--bundles", "H-9"],
    ["r4-inputs", "--imua-h1", "a", "--imua-rerun-dir", "b"],  # no --imu-sensor-expected
    ["r4-inputs", "--imu-sensor-expected", "e.json"],  # no A-type locations
])
def test_imua_scope_refusals_exit_2(tmp_path: Path, monkeypatch, argv) -> None:
    monkeypatch.chdir(tmp_path)
    assert judge.main([*argv, "--tag-mode", "imua", "--out", str(tmp_path / "o.json")]) == 2


def test_a_type_options_are_refused_in_4368_mode(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    argv = ["r4-inputs", "--imu-sensor-expected", "e.json", "--out", str(tmp_path / "o.json")]
    assert judge.main(argv) == 2


def test_item_list_imua_writes_the_three_harness_lists(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    out = tmp_path / "out" / "items.json"
    assert judge.main(["item-list", "--tag-mode", "imua", "--out-dir", str(tmp_path / "items"),
                       "--out", str(out)]) == 0
    report = json.loads(out.read_text(encoding="utf-8"))
    assert sorted(report["lists"]) == ["H-1", "H-3", "H-4"]
    four = judge.main(["item-list", "--out-dir", str(tmp_path / "all"),
                       "--out", str(tmp_path / "all.json")])
    assert four == 0
    assert len(json.loads((tmp_path / "all.json").read_text(encoding="utf-8"))["lists"]) > 3


# ---------------------------------------------------------------- u3_judge_4368 G-2 fields
def _u3_record(tag: str, block: dict | None, controller: str | None = None,
               setting: str = "VB") -> dict:
    v5 = {"v5_setting": setting, "controller_tag": tag, "definition_sha256": "d",
          "head_only_declared": True, "has_rod_reading": False,
          "extend_start": {"rule": "tracked_bound", "revision": 4} if setting == "VB" else {}}
    if block is not None:
        v5["imu_sensor"] = block
    record = {"v5": v5}
    if controller is not None:
        record["controller"] = controller
    return record


def test_u3_g2_tag_and_block_in_imua_mode() -> None:
    cells = {"harness_c2": HARNESS_C2, "harness_ind": HARNESS_IND, "chrono_c2": CHRONO_C2}
    tag = common.tag_in_mode(k1.EXPECTED_TAGS["VB"], common.TAG_MODE_IMUA)
    assert tag == VB_TAG
    good = _u3_record(VB_TAG, HARNESS_C2)
    assert u3j.g2_problems(good, "VB", tag, needs_bound=True, imu_sensor_cells=cells) == []
    assert u3j.g2_problems(_u3_record(VB_TAG, None), "VB", tag, needs_bound=True,
                              imu_sensor_cells=cells)
    old_tag = _u3_record("final_C4G2_P3_LAS_K1", HARNESS_C2)
    assert any("!=" in p for p in u3j.g2_problems(old_tag, "VB", tag, needs_bound=True,
                                                    imu_sensor_cells=cells))
    # 4368 mode reads no block: the 436.8 record (no imu_sensor) is complete as before
    plain = _u3_record("final_C4G2_P3_LAS_K1", None)
    assert u3j.g2_problems(plain, "VB", "final_C4G2_P3_LAS_K1", needs_bound=True) == []


def test_u6_expected_tags_per_mode() -> None:
    for controller, tag in (("C2", VB_TAG), ("ABL", "ABL_LAS_K1_IMUA"), ("IND", "IND_IMUA")):
        assert u3j.u6_expected_tag(controller, common.TAG_MODE_IMUA) == tag
    assert u3j.u6_expected_tag("IND") == "IND" and u3j.u6_expected_tag("X", "imua") == "?"
    cells = {"harness_c2": HARNESS_C2, "harness_ind": HARNESS_IND, "chrono_c2": CHRONO_C2}
    ind = _u3_record("IND_IMUA", HARNESS_IND, controller="IND")
    ind["v5"]["extend_start"] = {}
    assert u3j.g2_problems(ind, "VB", "IND_IMUA", needs_bound=False,
                              imu_sensor_cells=cells) == []


def test_u3_imua_cells_of_needs_the_sealed_sha(tmp_path: Path) -> None:
    expected = _expected_file(tmp_path)

    class Args:
        tag_mode = "imua"
        imu_sensor_expected = str(expected)
        imu_sensor_expected_sha256 = None
    with pytest.raises(common.InputError, match="sha256"):
        u3j.imua_cells_of(Args())
    Args.imu_sensor_expected_sha256 = "f" * 64
    with pytest.raises(common.InputError, match="sealed"):
        u3j.imua_cells_of(Args())
    Args.imu_sensor_expected_sha256 = _sha(expected)
    assert u3j.imua_cells_of(Args())["harness_c2"] == HARNESS_C2
    Args.tag_mode = "4368"
    with pytest.raises(common.InputError, match="only for --tag-mode imua"):
        u3j.imua_cells_of(Args())


# ---------------------------------------------------- [정의 A-12] (가): no 436.8 anchors
@pytest.mark.parametrize("argv", [
    ["anchor-map", "--v5-dir", "v5"],
    ["k1-class", "--harness", "h.jsonl", "--anchor-map", "a.json"],
])
def test_imua_refuses_the_436_8_anchors(tmp_path: Path, monkeypatch, argv) -> None:
    monkeypatch.chdir(tmp_path)
    assert judge.main([*argv, "--tag-mode", "imua", "--out", str(tmp_path / "o.json")]) == 2


# ------------------------------------------------ source-check ([정의 A-5] / [정의 A-10])
RUN_S8C_R2 = '''import json


def helper(x):
    return x


def main(argv):
    args = parse(argv)
    if args.action == "list":
        return
    if args.action == "judge":
        print(helper(json.dumps({})))
        return
'''
RUN_S8C_RUN_CHANGE = RUN_S8C_R2.replace('if args.action == "list":\n        return\n',
                                        'if args.action == "list":\n        print("new")\n'
                                        '        return\n')
RUN_S8C_JUDGE_CHANGE = RUN_S8C_R2.replace("return x", "return x + 1")


def _git(repo: Path, *arguments: str) -> str:
    done = subprocess.run(["git", "-C", str(repo), *arguments], capture_output=True, text=True,
                          check=True)
    return done.stdout.strip()


def _commit(repo: Path, files: dict[str, str], message: str) -> str:
    for name, text in files.items():
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))
    _git(repo, "add", "-A")
    _git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", message)
    return _git(repo, "rev-parse", "HEAD")


def _source_repo(tmp_path: Path, s8c_head: str, *, s6c_change: bool = False,
                 src_change: str = "03_src/a.py") -> tuple[Path, str, str]:
    """A synthetic repository: R2 commit, then one runner commit; (repo, R2, HEAD)."""
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q")
    _git(repo, "config", "core.autocrlf", "false")
    r2 = _commit(repo, {judge.RUN_S8C_PATH: RUN_S8C_R2, judge.RUN_S6C_PATH: "x = 1\n",
                        "03_src/a.py": "a = 1\n"}, "R2")
    files = {judge.RUN_S8C_PATH: s8c_head, src_change: "a = 2\n"}
    if s6c_change:
        files[judge.RUN_S6C_PATH] = "x = 2\n"
    head = _commit(repo, files, "C-1")
    return repo, r2, head


def _source_check(tmp_path: Path, monkeypatch, repo: Path, r2: str, head: str,
                  sealed: list[str]) -> tuple[int, dict]:
    monkeypatch.setattr(judge, "R2_COMMIT", r2)
    allowed = _allowed_file(tmp_path / "seal", "03_src/a.py\n")
    provenance = _write(tmp_path / "seal" / "t45_provenance.json", {"run_S8C_commits": sealed})
    monkeypatch.chdir(tmp_path)
    out = tmp_path / "out" / "source_check.json"
    code = judge.main(["source-check", "--root", str(repo), "--expect", head,
                       "--allowed-src-changes", str(allowed),
                       "--allowed-src-changes-sha256", _sha(allowed),
                       "--t45-provenance", str(provenance),
                       "--t45-provenance-sha256", _sha(provenance), "--out", str(out)])
    return code, json.loads(out.read_text(encoding="utf-8"))


def test_source_check_passes_when_only_the_run_branch_changed(tmp_path, monkeypatch) -> None:
    repo, r2, head = _source_repo(tmp_path, RUN_S8C_RUN_CHANGE)
    code, report = _source_check(tmp_path, monkeypatch, repo, r2, head, [head])
    assert code == 0, report["markers"]
    a10 = report["runner_code_A10"]
    assert a10["b_run_S6C"]["ok"] and a10["c_run_S8C_commits"]["ok"]
    branch = a10["d_judge_branch"]
    # r15 (d): the import statement binding "json" is a definition span too
    assert branch["same"] and branch["names_same"] == {"helper": True, "json": True}
    assert branch["names"] == {"R2": ["helper", "json"], "HEAD": ["helper", "json"]}
    assert branch["name_sets_equal"] is True
    assert branch["has_orelse"] == {"R2": False, "HEAD": False}
    assert branch["block_sha256"]["R2"] == branch["block_sha256"]["HEAD"] is not None
    assert report["allowed_src_changes"]["equal_to_changed"] is True


def test_source_check_judge_branch_or_named_definition_changed_is_s11(tmp_path,
                                                                      monkeypatch) -> None:
    repo, r2, head = _source_repo(tmp_path, RUN_S8C_JUDGE_CHANGE)
    code, report = _source_check(tmp_path, monkeypatch, repo, r2, head, [head])
    assert code == 1 and report["markers"] == ["S-11 ([정의 A-10] d)"]
    names_same = report["runner_code_A10"]["d_judge_branch"]["names_same"]
    assert names_same == {"helper": False, "json": True}


def test_source_check_other_commits_s6c_and_src_are_s11(tmp_path, monkeypatch) -> None:
    repo, r2, head = _source_repo(tmp_path, RUN_S8C_RUN_CHANGE, s6c_change=True,
                                  src_change="03_src/b.py")
    code, report = _source_check(tmp_path, monkeypatch, repo, r2, head, ["0" * 40])
    assert code == 1
    assert report["markers"] == ["S-11 ([정의 A-5] 03_src / 02_params change set)",
                                 "S-11 ([정의 A-10] b)", "S-11 ([정의 A-10] c)"]


def test_source_check_wrong_head_and_wrong_sha(tmp_path, monkeypatch) -> None:
    repo, r2, head = _source_repo(tmp_path, RUN_S8C_RUN_CHANGE)
    code, report = _source_check(tmp_path, monkeypatch, repo, r2, r2, [head])
    assert code == 1 and report["markers"] == ["S-12 (HEAD is not the expected commit)"]
    allowed = _allowed_file(tmp_path / "seal2", "03_src/a.py\n")
    provenance = _write(tmp_path / "seal2" / "t45_provenance.json", {"run_S8C_commits": [head]})
    assert judge.main(["source-check", "--root", str(repo), "--expect", head,
                       "--allowed-src-changes", str(allowed),
                       "--allowed-src-changes-sha256", "0" * 64,
                       "--t45-provenance", str(provenance),
                       "--t45-provenance-sha256", _sha(provenance),
                       "--out", str(tmp_path / "x.json")]) == 2


def test_judge_branch_segments_needs_one_judge_branch() -> None:
    assert imua.judge_branch_segments(b"def main(argv):\n    pass\n")["problem"]
    assert imua.judge_branch_segments(b"x = 1\n")["problem"] == "no top-level main function"
    crlf = RUN_S8C_R2.replace("\n", "\r\n").encode("utf-8")
    assert (imua.judge_branch_segments(crlf)["block"]
            == imua.judge_branch_segments(RUN_S8C_R2.encode("utf-8"))["block"])


# ------------------------------------------------------------- Chrono C-5 grade, imua (r14)
SOURCE_ROWS = {
    "E_G4_Fs8": {"case": "E_G4_Fs8", "v5_setting": "VB", "controller": "final_C4G2_P3_LAS_K1",
                 "argv_tail": ["--set", "s", "--only", "E_G4_Fs8", "--tag", "T",
                               "--expect-controller", "final_C4G2_P3_LAS_K1"]},
    "K0_V0v": {"case": "K0_V0v", "v5_setting": "V0v", "controller": "final_C4G2_LAS_K1",
               "argv_tail": ["--case", "K0_V0v", "--expect-controller", "final_C4G2_LAS_K1"]},
    "S6": {"case": "S6", "v5_setting": "S6SEED", "controller": "final_C4G2_P3_LAS_K1",
           "argv_tail": ["--case", "S6", "--expect-controller", "final_C4G2_P3_LAS_K1"]},
}
CELLS = {"harness_c2": HARNESS_C2, "harness_ind": HARNESS_IND, "chrono_c2": CHRONO_C2}


def _inputs() -> grade.ImuaInputs:
    return grade.ImuaInputs(CELLS, {"n": 3, "rows": []}, SOURCE_ROWS, {})


def _a_tail(case: str) -> list[str]:
    tail, _ = grade.expected_a_type_tail(SOURCE_ROWS[case]["argv_tail"])
    return tail


def _row(case: str, *, tag: str | None = None, block: dict | None = CHRONO_C2,
         setting: str | None = "same", engine: str = "L2b") -> grade.RowInput:
    want = _a_tail(case)
    tag = tag or want[want.index("--expect-controller") + 1]
    tail = list(want)
    tail[tail.index("--expect-controller") + 1] = tag
    runner = "run_S8C.py" if engine == "L2b" else "run_S9.py"
    entry = {"case": case, "criteria_id": "C-5", "argv": ["python.exe", "-I", runner, *tail]}
    if setting is not None:
        entry["v5_setting"] = SOURCE_ROWS[case]["v5_setting"] if setting == "same" else setting
    meta = {} if block is None else {"imu_sensor": block}
    result = {"controller_meta": meta, "expect_controller": {"ok": True, "name": tag},
              "c2_setup": {"expect_controller": {"ok": True, "name": tag}}}
    return grade.RowInput(case=case, criteria_id="C-5", engine=engine, role="judged",
                          row_id=None, entry=entry, batch=Path("b"), result=result)


@pytest.mark.parametrize("case, engine", [("E_G4_Fs8", "L2b"), ("K0_V0v", "SCM"),
                                          ("S6", "SCM")])
def test_chrono_imua_rows_take_the_436_8_tag_and_attributes(case: str, engine: str) -> None:
    assert grade.imua_row_problems(_row(case, engine=engine), _inputs()) == []
    _, tag = grade.expected_a_type_tail(SOURCE_ROWS[case]["argv_tail"])
    assert tag == SOURCE_ROWS[case]["controller"] + "_IMUA"


def test_chrono_imua_row_problems_r14() -> None:
    inputs = _inputs()
    bare = grade.imua_row_problems(_row("E_G4_Fs8", tag="final_C4G2_P3_LAS_K1"), inputs)
    assert any("argv" in p for p in bare) and any("[정의 A-1]" in p for p in bare)
    assert grade.imua_row_problems(_row("E_G4_Fs8", setting="V0"), inputs)
    assert grade.imua_row_problems(_row("E_G4_Fs8", setting=None), inputs)
    harness = grade.imua_row_problems(_row("E_G4_Fs8", block=HARNESS_C2), inputs)
    assert harness == ["controller_meta.imu_sensor differs from the chrono_c2 cell ([정의 A-2])"]
    assert grade.imua_row_problems(_row("E_G4_Fs8", block=None), inputs)
    bool_block = {**CHRONO_C2, "Kp_1_s": True}
    assert grade.imua_row_problems(_row("E_G4_Fs8", block=bool_block), inputs)
    unknown = _row("E_G4_Fs8")
    unknown.case = "NOT_A_436_8_CASE"
    assert grade.imua_row_problems(unknown, inputs)[0].startswith("no 436.8")
    stops = grade.imua_stops([_row("E_G4_Fs8", block=None)], inputs)
    assert stops and stops[0]["reason"].startswith("S-2: ")


def test_chrono_imua_row_without_result_gets_no_s2() -> None:
    row = _row("E_G4_Fs8")
    row.result = None
    assert grade.imua_row_problems(row, _inputs()) == []


def _l2b_batch(tmp_path: Path, logged: str | None, recorded: str | None) -> tuple[Path, dict]:
    batch = tmp_path / "batch_V5-IMUA-C5_20261201_000000"
    batch.mkdir(parents=True, exist_ok=True)
    if logged is not None:
        (batch / "E_G4_Fs8.log").write_text(f"x\nbatch wall 1 s -> {logged}\n", encoding="utf-8")
    entry = {"case": "E_G4_Fs8", "argv": ["run_S8C.py", *_a_tail("E_G4_Fs8")]}
    if recorded is not None:
        entry["s8c_check"] = {"batch_dir": recorded}
    return batch, entry


def test_l2b_row_folder_by_the_batch_record_and_the_case_log(tmp_path: Path) -> None:
    run = str(tmp_path / "S8" / "T_20261201_000100")
    batch, entry = _l2b_batch(tmp_path, run, run)
    folder, reason = grade.l2b_row_folder(batch, entry)
    assert reason is None and folder == Path(run) / "E_G4_Fs8"
    batch, entry = _l2b_batch(tmp_path / "b", run, run + "_other")
    assert grade.l2b_row_folder(batch, entry)[0] is None
    batch, entry = _l2b_batch(tmp_path / "c", None, run)
    assert grade.l2b_row_folder(batch, entry)[0] is None


def test_apply_l2b_folders_marks_a_rows_judge_dir_elsewhere_missing(tmp_path: Path) -> None:
    run = str(tmp_path / "S8" / "T_20261201_000100")
    batch, entry = _l2b_batch(tmp_path, run, run)
    good = _row("E_G4_Fs8")
    good.batch, good.entry, good.judged = batch, entry, {"dir": str(Path(run) / "E_G4_Fs8")}
    moved = _row("E_G4_Fs8")
    moved.batch, moved.entry = batch, entry
    moved.judged = {"dir": str(tmp_path / "S8" / "T_20261201_000200" / "E_G4_Fs8")}
    grade.apply_l2b_folders([good, moved])
    assert good.result is not None and good.missing == []
    assert moved.result is None and moved.missing and "[정의 A-11]" in moved.missing[0]


def test_imua_rows_file_must_equal_the_manifest(tmp_path: Path) -> None:
    rows = {"n": 1, "rows": [{"case": "E_G4_Fs8", "est_s": 10}]}
    inputs = grade.ImuaInputs(CELLS, rows, SOURCE_ROWS, {})
    same, other, absent = tmp_path / "a", tmp_path / "b", tmp_path / "c"
    _write(same / "imua_rows.json", {"rows": [{"est_s": 10.0, "case": "E_G4_Fs8"}], "n": 1})
    _write(other / "imua_rows.json", {"n": 1, "rows": [{"case": "E_G4_Fs8", "est_s": True}]})
    absent.mkdir()
    stops = grade.imua_rows_file_stops([same, other, absent], inputs)
    assert len(stops) == 2 and all(s["reason"].startswith("S-15: ") for s in stops)


def _sealed_args(tmp_path: Path, *, bundle: str = "C-5", chrono: dict | None = CHRONO_C2,
                 manifest_sha: str | None = None):
    expected = _expected_file(tmp_path / "seal", chrono=chrono)
    manifest = _write(tmp_path / "seal" / "imua_c5_manifest.json",
                      {"batches": {"V5-IMUA-C5": {"n": 0, "rows": []}}})
    source = _write(tmp_path / "seal" / "chrono_rows_manifest.json",
                    {"batches": {"V5-RESUME-K1-C5": {"rows": list(SOURCE_ROWS.values())}}})

    class Args:
        tag_mode = "imua"
        imu_sensor_expected = str(expected)
        imu_sensor_expected_sha256 = _sha(expected)
        source_manifest = str(source)
    Args.bundle = bundle
    Args.manifest = str(manifest)
    Args.manifest_sha256 = manifest_sha or _sha(manifest)
    return Args


def test_chrono_imua_inputs_refusals(tmp_path: Path) -> None:
    inputs = grade.imua_inputs(_sealed_args(tmp_path / "ok"))
    assert inputs.cells["chrono_c2"] == CHRONO_C2 and sorted(inputs.source_rows) == sorted(
        SOURCE_ROWS)
    with pytest.raises(grade.InputError, match="C-5"):
        grade.imua_inputs(_sealed_args(tmp_path / "b", bundle="C-1"))
    with pytest.raises(grade.InputError, match="chrono_c2 is null"):
        grade.imua_inputs(_sealed_args(tmp_path / "n", chrono=None))
    with pytest.raises(grade.InputError, match="sealed"):
        grade.imua_inputs(_sealed_args(tmp_path / "s", manifest_sha="0" * 64))
    plain = _sealed_args(tmp_path / "p")
    plain.tag_mode = "4368"
    with pytest.raises(grade.InputError, match="only with --tag-mode imua"):
        grade.imua_inputs(plain)


def test_chrono_grade_imua_main_refuses_another_bundle(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    expected = _expected_file(tmp_path)
    code = grade.main(["grade", "--bundle", "C-1", "--git-at-start", "b9f5707",
                       "--batch", str(tmp_path), "--tag-mode", "imua",
                       "--imu-sensor-expected", str(expected),
                       "--imu-sensor-expected-sha256", _sha(expected),
                       "--out", str(tmp_path / "o.json")])
    assert code == 2


# ------------------------------------------- rules draft r15: [정의 A-10] (d), [정의 A-11]
def test_source_check_import_statement_change_is_s11(tmp_path, monkeypatch) -> None:
    """r15 (d): an ``import`` / ``from ... import`` statement binding a name of the judge branch
    is a definition span (Q-U20)."""
    head_text = RUN_S8C_R2.replace("import json\n", "import json, os\n")
    repo, r2, head = _source_repo(tmp_path, head_text)
    code, report = _source_check(tmp_path, monkeypatch, repo, r2, head, [head])
    assert code == 1 and report["markers"] == ["S-11 ([정의 A-10] d)"]
    branch = report["runner_code_A10"]["d_judge_branch"]
    assert branch["names_same"] == {"helper": True, "json": False}
    assert branch["name_sets_equal"] is True


ORELSE_R2 = '''from pathlib import Path as P


def main(argv):
    args = parse(argv)
    if args.action == "judge":
        print(P("x"))
    else:
        print("other")
'''


def test_judge_branch_span_leaves_out_the_orelse_and_counts_from_imports() -> None:
    old = imua.judge_branch_segments(ORELSE_R2.encode("utf-8"))
    new = imua.judge_branch_segments(ORELSE_R2.replace('"other"', '"changed"').encode("utf-8"))
    assert old["has_orelse"] is True and old["block"] == new["block"]
    assert "other" not in old["block"] and list(old["names"]) == ["P"]
    assert old["names"]["P"] == "from pathlib import Path as P"


def test_judge_branch_name_set_must_be_equal(tmp_path, monkeypatch) -> None:
    head_text = RUN_S8C_R2.replace("print(helper(json.dumps({})))", "print(json.dumps({}))")
    repo, r2, head = _source_repo(tmp_path, head_text)
    code, report = _source_check(tmp_path, monkeypatch, repo, r2, head, [head])
    branch = report["runner_code_A10"]["d_judge_branch"]
    assert code == 1 and branch["name_sets_equal"] is False and branch["same"] is False
    assert branch["names"] == {"R2": ["helper", "json"], "HEAD": ["json"]}


def test_imua_rows_file_compares_the_whole_block(tmp_path: Path) -> None:
    block = {"n": 1, "rows": [{"case": "E_G4_Fs8"}], "list_sha256": "a" * 64, "est_sum_s": 10.0,
             "engines": {"L2b_NSC": 1, "SCM": 0}}
    inputs = grade.ImuaInputs(CELLS, block, SOURCE_ROWS, {})
    same, other_sha, no_key = tmp_path / "a", tmp_path / "b", tmp_path / "c"
    _write(same / "imua_rows.json", {**block, "est_sum_s": 10})
    _write(other_sha / "imua_rows.json", {**block, "list_sha256": "b" * 64})
    _write(no_key / "imua_rows.json", {k: v for k, v in block.items() if k != "engines"})
    stops = grade.imua_rows_file_stops([same, other_sha, no_key], inputs)
    assert len(stops) == 2 and all(s["reason"].startswith("S-15: ") for s in stops)
    assert str(other_sha) in stops[0]["reason"] and str(no_key) in stops[1]["reason"]


def test_imua_case_set_must_equal_the_manifest_rows() -> None:
    block = {"n": 2, "rows": [{"case": "E_G4_Fs8"}, {"case": "K0_V0v"}]}
    inputs = grade.ImuaInputs(CELLS, block, SOURCE_ROWS, {})
    assert grade.imua_case_set_stops([_row("E_G4_Fs8"), _row("K0_V0v", engine="SCM")],
                                     inputs) == []
    stops = grade.imua_case_set_stops([_row("E_G4_Fs8")], inputs)
    assert len(stops) == 1 and "missing ['K0_V0v']" in stops[0]["reason"]
