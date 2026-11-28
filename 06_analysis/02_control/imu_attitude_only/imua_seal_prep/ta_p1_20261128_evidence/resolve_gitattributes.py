"""Resolve the TA0 .gitattributes conflict by the rule of rules draft r11 3.1 step 2.

Result = T26' lines in their order, then the lines that exist only in H_I, in
H_I order.  A line present in both is kept once.  Nothing else is added.

Usage: python resolve_gitattributes.py <worktree> <T26' rev> <H_I rev> <record.json>
"""

import hashlib
import json
import subprocess
import sys
from pathlib import Path


def read_blob_lines(worktree: Path, rev: str) -> list[bytes]:
    blob = subprocess.run(
        ["git", "-C", str(worktree), "show", f"{rev}:.gitattributes"],
        check=True,
        capture_output=True,
    ).stdout
    return [line.rstrip(b"\r") for line in blob.split(b"\n") if line != b""]


def main() -> int:
    worktree, t26_rev, hi_rev, record_path = sys.argv[1:]
    worktree_path = Path(worktree)
    t26_lines = read_blob_lines(worktree_path, t26_rev)
    hi_lines = read_blob_lines(worktree_path, hi_rev)
    t26_set = set(t26_lines)
    hi_only = []
    for line in hi_lines:
        if line not in t26_set and line not in hi_only:
            hi_only.append(line)
    merged = b"\n".join(t26_lines + hi_only) + b"\n"
    (worktree_path / ".gitattributes").write_bytes(merged)
    record = {
        "rule": "r11 3.1 step 2: T26' lines in order + H_I-only lines in H_I order",
        "t26_rev": t26_rev,
        "hi_rev": hi_rev,
        "t26_line_count": len(t26_lines),
        "hi_line_count": len(hi_lines),
        "hi_only_lines_appended": [line.decode("utf-8") for line in hi_only],
        "merged_line_count": len(t26_lines) + len(hi_only),
        "merged_sha256_lf": hashlib.sha256(merged).hexdigest(),
    }
    Path(record_path).write_text(
        json.dumps(record, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({"status": "ok", "appended": len(hi_only)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
