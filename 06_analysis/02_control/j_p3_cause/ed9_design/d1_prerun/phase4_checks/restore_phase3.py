"""Rebuild the phase 3 versions of two scripts by undoing this phase's edits; write them to
scripts/history only when the sha256 is the phase 3 one."""
import hashlib
import sys
from pathlib import Path

SCRIPTS = Path(sys.argv[1])
SCAN_CASE = ("b4c8adac1c3e2385d12ceb25a25346117ce4e80ccf6714acaa0211bcb0763423", [
    ("        problems = scan_problems(group)\n"
     "        # the D1_step count is a measured value: in the file only, never on the console\n"
     '        print(json.dumps({"status": "not_usable" if problems else "ok",\n'
     '                          "lines": group["lines"], "error_lines": group["error_lines"],\n'
     '                          "problems": problems, "out": str(args.out)}))\n'
     "        return EXIT_NOT_USABLE if problems else EXIT_OK",
     "        # the D1_step count is a measured value: in the file only, never on the console\n"
     '        print(json.dumps({"status": "ok", "lines": group["lines"], "out": str(args.out)}))\n'
     "        return EXIT_OK"),
    ("EXIT_OK, EXIT_NOT_USABLE, EXIT_INPUT, EXIT_ERROR = 0, 1, 2, 3\n\n\n"
     "def scan_problems(group: dict) -> list[str]:\n"
     '    """Audit ``audit_r3_prerun/report_2.md`` R2-5 (spec v9 draft Y9-3): a scan of 0 lines or\n'
     '    with an error line is no allowed set (an empty set would read as "nothing may change")."""\n'
     "    problems = []\n"
     '    if group["lines"] == 0:\n'
     '        problems.append("0 lines scanned")\n'
     '    if group["error_lines"] > 0:\n'
     "        problems.append(f\"{group['error_lines']} error lines\")\n"
     "    return problems\n\n\n"
     "def scan(",
     "EXIT_OK, EXIT_INPUT, EXIT_ERROR = 0, 2, 3\n\n\ndef scan("),
    ("Exit codes: 0 written and usable; 1 written but not usable as an allowed set (0 lines or an\n"
     "error line, :func:`scan_problems`; Y9-3); 2 input error (a missing file, an existing\n"
     "``--out``); 3 tool error. The stdout's last line is JSON with ``status``, the line and error\n"
     "line counts, the problems and ``out`` (the D1_step count stays in the file).",
     "Exit codes: 0 written; 2 input error (a missing file, an existing ``--out``); 3 tool error.\n"
     "The stdout's last line is JSON with ``status``, the line count and ``out`` (the D1_step count\n"
     "stays in the file)."),
])
CASES = {
    "scan_d1_step_rows.py": SCAN_CASE,
    "compare_identity.py": ("25cf5d7efb82886ffb6c6f38032bfae14f036ec62e7b7b8ca390e53fe0397714", [
        ("identical (P9-D1-1, switch off). ``--expect-switch off|on|same`` also compares the C-m state\n"
         "of every line (:func:`switch_problems`: off = the stored ``controller_tag`` and no\n"
         "``d1_settings``; on = the stored tag with ``_CM`` before a trailing ``_ED8`` and\n"
         "``d1_settings`` on; same = the stored tag and the stored ``d1_settings``, the P9-S5 replay);\n"
         "a mismatch makes the status ``differs``.",
         "identical (P9-D1-1, switch off). ``--expect-switch off|on`` also compares the C-m state of\n"
         "every line (:func:`switch_problems`: off = the stored ``controller_tag`` and no\n"
         "``d1_settings``; on = the stored tag with ``_CM`` before a trailing ``_ED8`` and\n"
         "``d1_settings`` on); a mismatch makes the status ``differs``."),
        ('SWITCH_STATES = ("off", "on", "same")\n'
         '"""``--expect-switch``: off / on against a stored C-m-off line; ``same`` = the new line has the\n'
         'stored line\'s tag and ``d1_settings`` (the stage 5 hash replay P9-S5, spec v9 draft 12.1, Y9-1)."""',
         'SWITCH_STATES = ("off", "on")'),
        ('    if state == "same":  # a replay of the same switch (P9-S5): the stored line\'s own record\n'
         '        expected_settings = stored.get("d1_settings")\n'
         '    elif state == "on":',
         '    if state == "on":'),
        ('                        help="C-m state of the new lines: same = the stored tag and "\n'
         '                             "d1_settings; off = the stored tag, on = the stored "',
         '                        help="C-m state of the new lines: off = the stored tag, on = the stored "'),
    ]),
}


def main() -> None:
    for name, (expected, edits) in CASES.items():
        text = (SCRIPTS / name).read_bytes().decode("utf-8")
        for new, old in edits:
            new_text = new.replace("\n", "\r\n") if "\r\n" in text else new
            old_text = old.replace("\n", "\r\n") if "\r\n" in text else old
            if new_text not in text:
                print(name, "edit not found:", new.splitlines()[0][:60])
                break
            text = text.replace(new_text, old_text, 1)
        else:
            data = text.encode("utf-8")
            digest = hashlib.sha256(data).hexdigest()
            print(name, digest == expected, digest[:8])
            if digest == expected:
                target = SCRIPTS / "history" / f"{name[:-3]}_{expected[:8]}.py"
                target.write_bytes(data)


if __name__ == "__main__":
    main()
