"""436.9 edition 8 P8-11 (``jp3_remedy_spec_v8_rules.md`` 11.2): the judge commit T8 changes only
judge tools of ``04_scripts`` and ``05_tests``; ``03_src`` and every run path module of the run
commit C8 stay byte-identical.

The list ``05_tests/data/ed8_run_path_modules_56849248.json`` was made at C8 by
``make_run_path_list_ed8.py`` (``impl_report_ed8`` evidence folder; ``git archive`` of C8): the
run entries of ``run_steps_ed8``, their static import closure outside ``03_src``, the run steps
and the dot-sourced ps1, each with its git blob at C8, and the ``03_src`` tree of C8.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

CODE_ROOT = Path(__file__).resolve().parents[2]
COUPLED_DIR = CODE_ROOT / "04_scripts" / "04_hydraulic" / "coupled"
if str(COUPLED_DIR) not in sys.path:
    sys.path.insert(0, str(COUPLED_DIR))

RUN_PATH_LIST = CODE_ROOT / "05_tests" / "data" / "ed8_run_path_modules_56849248.json"
RUN_COMMIT = "56849248371b4916e2fe683265e7abffdd6fb8d7"
JUDGE_COMMIT = "7ea782323c427917709ecbb365a58044449beac2"
"""T8'''', the judge commit these checks are about. The edition 9 branch grows from it and
changes ``03_src`` (C-m, a new run commit C9), so the checks read T8'''' itself, not HEAD."""
JUDGE_MODULES = ("jp3_ed8_rules.py", "jp3_ed8_gate_judge.py", "jp3_ed8_judge.py",
                 "jp3_tjr_judge_ed8.py", "jp3_12b_judge_ed8.py", "jp3_ed7_judge.py",
                 "jp3_ed7_rules.py", "jp3_12b_judge_ed7.py", "jp3_tjr_judge_ed7.py",
                 "jp3_rev7_condition.py", "ed7_condition3_adoption.py",
                 "ed8_selection_keys.py")
"""The edition 8 judge modules of T8 (never in the run path)."""


def _git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(CODE_ROOT), *args], capture_output=True, text=True,
                          timeout=300, check=True).stdout


def test_run_path_list_is_the_run_commit_list() -> None:
    document = json.loads(RUN_PATH_LIST.read_text(encoding="utf-8"))
    assert document["run_commit"] == RUN_COMMIT
    assert "ed8_probe.py" in " ".join(document["entries"])
    assert len(document["files"]) >= document["closure_python_files_outside_03_src"] > 100


def test_run_path_modules_are_the_run_commit_bytes() -> None:
    """Every run path module of C8 is byte-identical at T8'''' (git blob) and ``03_src`` is
    C8's tree."""
    document = json.loads(RUN_PATH_LIST.read_text(encoding="utf-8"))
    assert _git("rev-parse", f"{JUDGE_COMMIT}:03_src").strip() == document["src_tree"]
    assert _git("rev-parse", f"{RUN_COMMIT}:03_src").strip() == document["src_tree"]
    listing = {}
    for line in _git("ls-tree", "-r", JUDGE_COMMIT, "--",
                     *[entry["path"] for entry in document["files"]]).splitlines():
        meta, path = line.split("\t", 1)
        listing[path] = meta.split()[2]
    for entry in document["files"]:
        assert listing.get(entry["path"]) == entry["blob"], entry["path"]


def test_run_path_closure_is_unchanged_here() -> None:
    """The static import closure of the run entries at this checkout is the list of C8 (a
    judge module never enters the run path; the closure, not the bytes, so the edition 9
    branch keeps it)."""
    import jp3_import_closure as closure_tool

    document = json.loads(RUN_PATH_LIST.read_text(encoding="utf-8"))
    closure = closure_tool.import_closure(CODE_ROOT.resolve(),
                                          [CODE_ROOT / entry for entry in document["entries"]])
    here = sorted(path for path in closure.files if not path.startswith("03_src/"))
    listed = sorted(entry["path"] for entry in document["files"] if entry["path"].endswith(".py"))
    assert here == listed
    for name in JUDGE_MODULES:
        assert not any(path.endswith(f"/{name}") for path in here), name


def test_t8_diff_against_c8_is_judge_tools_and_tests_only() -> None:
    """P8-11: the paths T8'''' changed since C8 lie in ``04_scripts`` (not a run path module)
    or ``05_tests``; nothing in ``03_src``."""
    document = json.loads(RUN_PATH_LIST.read_text(encoding="utf-8"))
    run_path = {entry["path"] for entry in document["files"]}
    changed = [path for path in _git("diff", "--name-only", RUN_COMMIT, JUDGE_COMMIT).splitlines()
               if path]
    for path in changed:
        assert path.startswith(("04_scripts/", "05_tests/")), path
        assert path not in run_path, path
