"""Step check (I axis): a run step's ``.done`` and ``step_record.json`` against the
expected run commit, without importing any judging or runner code.

A run-steps runner (edition 4a onwards, ``common_ed8.ps1`` ``Complete-Step``)
writes the same record twice when a step ends cleanly: ``<runs>\\<step>.done``
and ``<folder>\\step_record.json``. A step that stopped writes neither. This tool
reads those JSON files only (edition 8: a check that imported the judge tool was
refused by the auto-mode classifier).

Checks per ``.done``:

* the file parses (UTF-8, BOM allowed) and its ``step`` is the file stem;
* ``exit_code`` is the integer 0;
* ``commit`` is a 40-hex commit starting with ``--expect-commit``;
* ``codes.identity_start`` and ``codes.identity_end``: ``head`` = ``commit``,
  ``is_clean`` is ``true``, ``src_tree`` is 40 hex and the same at both ends
  (and equal to ``--expect-src-tree`` when given);
* ``folder`` is a folder inside the ``.done``'s folder, named ``<step>_a<N>``,
  holding ``step_record.json``;
* ``step_record.json`` has the same bytes as the ``.done``;
* ``previous_attempts`` is a list (its length is reported; more than
  ``--max-previous`` is an error);
* ``started`` <= ``identity_start.time`` <= ``identity_end.time`` <= ``done``.

``--form step_ed9`` (436.9 edition 9 audit ``audit_c9c`` M-2, 2026-11-29): the ``.done`` of
``step_ed9.ps1`` / ``common_r79_ed9.ps1`` (``~/.claude/runners/outrigger-ed9-c9c``). Those
runners write no ``step_record.json``, no ``src_tree`` and no ``previous_attempts``, and take
``identity_start`` before ``started``. So under this form ``step_record_missing``,
``src_tree_invalid`` (the key absent; a present invalid value still counts) and
``previous_attempts_invalid`` (the key absent) are not findings, and the time order is
``identity_start.time`` <= ``started`` <= ``identity_end.time`` <= ``done``. Every other
category is unchanged (the default form is ``runsteps``).

Usage:
    python step_check.py DONE_OR_GLOB [...] --expect-commit SHA
        [--form runsteps|step_ed9] [--expect-src-tree SHA] [--max-previous N]
        [--require-steps a,b,c] [--out REPORT] [--format md|json]
        [--fail-on error|warning]

``--require-steps``: these step names must each have a ``.done`` among the
inputs (``step_done_missing``). A named ``.done`` that does not exist is the
error ``done_missing`` (a step that is not done is a finding, not an input
error); a glob with no match is exit 2.

Exit codes: 0 every check holds, 1 findings, 2 input error, 3 bug.
"""

from __future__ import annotations

import argparse
import glob
import hashlib
import json
import re
import sys
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

# `python -I` (safe_path) does not put the script's folder on sys.path.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _cli import InputError, ToolOutcome, configure_console, parse_arguments, run_tool
from _files import decode_bytes, is_within, require_output_outside
from _findings import (
    Finding,
    Severity,
    add_report_arguments,
    count_by_category,
    count_by_severity,
    deliver_report,
    exit_code_for,
    finding_to_dict,
    findings_markdown,
    sort_findings,
)
from _no_git import add_no_git_argument

TOOL_NAME = "step_check"
FULL_SHA = re.compile(r"^[0-9a-f]{40}$")
SHA_PREFIX = re.compile(r"^[0-9a-f]{7,40}$")
ATTEMPT_FOLDER = re.compile(r"^(?P<step>.+)_a(?P<attempt>\d+)$")
RECORD_NAME = "step_record.json"
IDENTITY_ENDS = ("identity_start", "identity_end")
TIME_FORMATS = ("%Y-%m-%d %H:%M:%S %z", "%Y-%m-%d %H:%M:%S%z")
FORM_RUNSTEPS = "runsteps"
FORM_STEP_ED9 = "step_ed9"
FORMS = (FORM_RUNSTEPS, FORM_STEP_ED9)
TIME_ORDER = {
    FORM_RUNSTEPS: ("started", "identity_start", "identity_end", "done"),
    FORM_STEP_ED9: ("identity_start", "started", "identity_end", "done"),
}
"""The stamps in the order they must hold (``identity_*`` = ``codes.identity_*.time``)."""


@dataclass(frozen=True)
class Expectations:
    """What every step must show."""

    commit: str
    src_tree: str | None
    max_previous: int | None
    form: str = FORM_RUNSTEPS

    @property
    def is_step_ed9(self) -> bool:
        return self.form == FORM_STEP_ED9


@dataclass
class StepFacts:
    """What one ``.done`` showed (identifiers and counts only)."""

    done: str
    step: str | None = None
    commit: str | None = None
    exit_code: object = None
    folder: str | None = None
    src_tree: str | None = None
    previous_attempts: int | None = None
    record_same_bytes: bool | None = None
    done_sha256: str | None = None
    findings: list[Finding] = field(default_factory=list)

    def add(
        self, category: str, message: str, severity: Severity = Severity.ERROR
    ) -> None:
        self.findings.append(
            Finding(severity, category, self.done, 0, message, self.step or "")
        )


# --- inputs ---------------------------------------------------------------------


def _done_paths(arguments: list[str]) -> list[Path]:
    paths: dict[str, Path] = {}
    for argument in arguments:
        if any(character in argument for character in "*?"):
            matches = [Path(item).resolve() for item in sorted(glob.glob(argument))]
            if not matches:
                raise InputError(f"no .done file matches {argument}")
            for path in matches:
                paths.setdefault(str(path).lower(), path)
        else:
            path = Path(argument).expanduser().resolve()
            if path.is_dir():
                raise InputError(f"a folder, not a .done file: {path}")
            paths.setdefault(str(path).lower(), path)
    return list(paths.values())


def _expectations(args: argparse.Namespace) -> Expectations:
    commit = args.expect_commit.strip().lower()
    if not SHA_PREFIX.match(commit):
        raise InputError("--expect-commit needs 7 to 40 hex characters")
    tree = args.expect_src_tree.strip().lower() if args.expect_src_tree else None
    if tree is not None and not FULL_SHA.match(tree):
        raise InputError("--expect-src-tree needs a 40-hex tree id")
    if args.max_previous is not None and args.max_previous < 0:
        raise InputError("--max-previous must be >= 0")
    return Expectations(commit, tree, args.max_previous, args.form)


def _load_json(path: Path) -> tuple[object, bytes]:
    data = path.read_bytes()
    text, _ = decode_bytes(data)
    return json.loads(text), data


# --- checks ---------------------------------------------------------------------


def _check_header(
    facts: StepFacts, record: dict, done: Path, expect: Expectations
) -> None:
    facts.step = record.get("step") if isinstance(record.get("step"), str) else None
    if facts.step != done.stem:
        facts.add(
            "step_name_mismatch", f"`step` {facts.step!r} ≠ 파일 이름 {done.stem!r}"
        )
    facts.exit_code = record.get("exit_code")
    is_zero = type(facts.exit_code) is int and facts.exit_code == 0
    if "exit_code" not in record:
        facts.add("exit_code_absent", "`exit_code` 없음")
    elif not is_zero:
        facts.add("exit_code_nonzero", f"`exit_code` {facts.exit_code!r} (0이어야 함)")
    commit = record.get("commit")
    facts.commit = commit if isinstance(commit, str) else None
    if facts.commit is None or not FULL_SHA.match(facts.commit):
        facts.add("commit_invalid", f"`commit` {commit!r}는 40자리 hex가 아님")
    elif not facts.commit.startswith(expect.commit):
        facts.add(
            "commit_mismatch", f"`commit` {facts.commit[:12]} ≠ 기대 {expect.commit}"
        )


def _check_identity(facts: StepFacts, codes: dict, expect: Expectations) -> None:
    trees: list[str] = []
    for end in IDENTITY_ENDS:
        identity = codes.get(end)
        if not isinstance(identity, dict):
            facts.add("identity_absent", f"`codes.{end}` 없음")
            continue
        head = identity.get("head")
        if not isinstance(head, str) or head != facts.commit:
            shown = head[:12] if isinstance(head, str) else head
            facts.add("identity_head_mismatch", f"`{end}.head` {shown!r} ≠ `commit`")
        if identity.get("is_clean") is not True:
            facts.add(
                "identity_not_clean", f"`{end}.is_clean` {identity.get('is_clean')!r}"
            )
        tree = identity.get("src_tree")
        if expect.is_step_ed9 and "src_tree" not in identity:
            continue  # the step_ed9 form records no src_tree
        if not isinstance(tree, str) or not FULL_SHA.match(tree):
            facts.add("src_tree_invalid", f"`{end}.src_tree` {tree!r}")
            continue
        trees.append(tree)
        if expect.src_tree is not None and tree != expect.src_tree:
            facts.add("src_tree_mismatch", f"`{end}.src_tree` {tree[:12]} ≠ 기대")
    if len(trees) == len(IDENTITY_ENDS) and trees[0] != trees[1]:
        facts.add("src_tree_changed", "시작·끝 `src_tree`가 다름")
    facts.src_tree = trees[0] if trees else None


def _check_folder(
    facts: StepFacts, record: dict, done: Path, data: bytes, expect: Expectations
) -> None:
    folder_text = record.get("folder")
    if not isinstance(folder_text, str) or not folder_text:
        facts.add("folder_absent", "`folder` 없음")
        return
    folder = Path(folder_text)
    facts.folder = folder.name
    if not is_within(folder.resolve(), done.parent) or folder.resolve() == done.parent:
        facts.add("folder_outside_runs_root", f"`folder` {folder}가 .done 폴더 밖")
    match = ATTEMPT_FOLDER.match(folder.name)
    if match is None or match.group("step") != done.stem:
        facts.add(
            "folder_name_mismatch",
            f"`folder` 이름 {folder.name!r} ≠ `{done.stem}_a<N>`",
        )
    if not folder.is_dir():
        facts.add("folder_missing", f"`folder` {folder} 없음")
        return
    step_record = folder / RECORD_NAME
    if not step_record.is_file():
        if not expect.is_step_ed9:  # the step_ed9 form writes no step_record.json
            facts.add("step_record_missing", f"{RECORD_NAME} 없음")
        return
    facts.record_same_bytes = step_record.read_bytes() == data
    if not facts.record_same_bytes:
        facts.add("record_bytes_differ", f"{RECORD_NAME} 바이트 ≠ .done 바이트")


def _check_attempts(facts: StepFacts, record: dict, expect: Expectations) -> None:
    attempts = record.get("previous_attempts")
    if expect.is_step_ed9 and "previous_attempts" not in record:
        return  # the step_ed9 form records no attempts
    if not isinstance(attempts, list):
        facts.add(
            "previous_attempts_invalid",
            f"`previous_attempts` {type(attempts).__name__}",
        )
        return
    facts.previous_attempts = len(attempts)
    if expect.max_previous is not None and len(attempts) > expect.max_previous:
        message = f"이전 시도 {len(attempts)}회 > 허용 {expect.max_previous}"
        facts.add("previous_attempts_exceeded", message)
    elif attempts:
        facts.add(
            "previous_attempts", f"이전 시도 {len(attempts)}회 기록", Severity.INFO
        )


def _parse_time(value: object) -> datetime | None:
    if not isinstance(value, str):
        return None
    for time_format in TIME_FORMATS:
        try:
            return datetime.strptime(value.strip(), time_format)
        except ValueError:
            continue
    return None


def _stamp(record: dict, codes: dict, name: str) -> tuple[str, object]:
    if name in IDENTITY_ENDS:
        identity = codes.get(name)
        return f"{name}.time", identity.get("time") if isinstance(identity, dict) else None
    return name, record.get(name)


def _check_times(
    facts: StepFacts, record: dict, codes: dict, expect: Expectations
) -> None:
    stamps = [_stamp(record, codes, name) for name in TIME_ORDER[expect.form]]
    parsed = [(name, _parse_time(value)) for name, value in stamps]
    unreadable = [name for name, value in parsed if value is None]
    if unreadable:
        facts.add(
            "time_unreadable",
            f"시각을 읽지 못함: {', '.join(unreadable)}",
            Severity.WARNING,
        )
    known = [(name, value) for name, value in parsed if value is not None]
    for (name_a, time_a), (name_b, time_b) in zip(known, known[1:], strict=False):
        if time_a > time_b:
            facts.add("time_order", f"`{name_a}` > `{name_b}`", Severity.WARNING)


def check_done(done: Path, expect: Expectations) -> StepFacts:
    """All checks of one ``.done`` file."""
    facts = StepFacts(str(done))
    if not done.is_file():
        facts.add("done_missing", ".done 없음(단계가 끝나지 않았거나 멈춤)")
        return facts
    try:
        record, data = _load_json(done)
    except (OSError, json.JSONDecodeError) as error:
        facts.add("done_unreadable", f".done을 JSON으로 읽지 못함: {error}")
        return facts
    facts.done_sha256 = hashlib.sha256(data).hexdigest()
    if not isinstance(record, dict):
        facts.add("done_unreadable", ".done이 JSON 객체가 아님")
        return facts
    codes = record.get("codes") if isinstance(record.get("codes"), dict) else {}
    _check_header(facts, record, done, expect)
    _check_identity(facts, codes, expect)
    _check_folder(facts, record, done, data, expect)
    _check_attempts(facts, record, expect)
    _check_times(facts, record, codes, expect)
    return facts


# --- run --------------------------------------------------------------------------


def _required_findings(steps: list[StepFacts], required: list[str]) -> list[Finding]:
    present = {Path(item.done).stem for item in steps if Path(item.done).is_file()}
    return [
        Finding(
            Severity.ERROR,
            "step_done_missing",
            "",
            0,
            f"단계 {name}의 .done 없음",
            name,
        )
        for name in required
        if name not in present
    ]


def _step_row(facts: StepFacts) -> dict[str, object]:
    return {
        "done": facts.done,
        "step": facts.step,
        "commit": facts.commit,
        "exit_code": facts.exit_code,
        "folder": facts.folder,
        "src_tree": facts.src_tree,
        "previous_attempts": facts.previous_attempts,
        "record_same_bytes": facts.record_same_bytes,
        "done_sha256": facts.done_sha256,
        "findings": len(facts.findings),
    }


def _markdown(
    rows: list[dict[str, object]], findings: list[Finding], commit: str
) -> list[str]:
    lines = [
        "# 단계 완료 기록 점검 (step_check)",
        "",
        f"- 기대 커밋: `{commit}`",
        "",
        "| 단계 | exit_code | commit | src_tree | 폴더 | 이전 시도 | 기록 바이트 같음 | 발견 |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for row in rows:
        commit_text = str(row["commit"] or "-")[:12]
        tree_text = str(row["src_tree"] or "-")[:12]
        lines.append(
            f"| {row['step'] or Path(str(row['done'])).name} | {row['exit_code']} | {commit_text} "
            f"| {tree_text} | {row['folder'] or '-'} | {row['previous_attempts']} "
            f"| {row['record_same_bytes']} | {row['findings']} |"
        )
    lines += ["", "## 발견 사항", "", *findings_markdown(findings)]
    return lines


def run_step_check(args: argparse.Namespace) -> ToolOutcome:
    """Check every given ``.done``."""
    expect = _expectations(args)
    paths = _done_paths(args.done)
    require_output_outside(args.out, paths)
    steps = [check_done(path, expect) for path in paths]
    required = [
        name.strip() for name in (args.require_steps or "").split(",") if name.strip()
    ]
    findings = [item for facts in steps for item in facts.findings]
    findings = sort_findings(findings + _required_findings(steps, required))
    rows = [_step_row(facts) for facts in steps]
    summary = {
        "tool": TOOL_NAME,
        "command": "check",
        "steps": len(steps),
        "steps_ok": sum(1 for facts in steps if not any(
            item.severity != Severity.INFO for item in facts.findings)),
        "expect_commit": expect.commit,
        "form": expect.form,
        **count_by_severity(findings),
        "categories": count_by_category(findings),
    }  # fmt: skip
    report = {
        "tool": TOOL_NAME,
        "expect_commit": expect.commit,
        "expect_src_tree": expect.src_tree,
        "form": expect.form,
        "required_steps": required,
        "steps": rows,
        "summary": summary,
        "findings": [finding_to_dict(item) for item in findings],
    }
    existing = [path for path in paths if path.is_file()]
    lines = deliver_report(
        args, _markdown(rows, findings, expect.commit), report, existing
    )
    return ToolOutcome(exit_code_for(findings, Severity(args.fail_on)), lines, summary)


def build_parser() -> argparse.ArgumentParser:
    """Return the command-line parser."""
    parser = argparse.ArgumentParser(
        prog="step_check.py",
        description="단계 .done·step_record.json을 기대 커밋과 대조한다(판정 도구 import 없음).",
    )
    parser.add_argument("done", nargs="+", help=".done files or globs")
    parser.add_argument("--expect-commit", required=True, help="run commit (7-40 hex)")
    parser.add_argument(
        "--form",
        choices=FORMS,
        default=FORM_RUNSTEPS,
        help="runsteps (Complete-Step) or step_ed9 (step_ed9.ps1 / common_r79_ed9.ps1)",
    )
    parser.add_argument(
        "--expect-src-tree", help="40-hex 03_src tree both ends must show"
    )
    parser.add_argument(
        "--max-previous", type=int, help="most previous attempts allowed"
    )
    parser.add_argument(
        "--require-steps", help="comma-separated step names that must be done"
    )
    add_no_git_argument(parser)
    add_report_arguments(parser)
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the CLI and return the exit code."""
    configure_console()
    args = parse_arguments(build_parser(), argv)
    return run_tool(lambda: run_step_check(args))


if __name__ == "__main__":
    sys.exit(main())
