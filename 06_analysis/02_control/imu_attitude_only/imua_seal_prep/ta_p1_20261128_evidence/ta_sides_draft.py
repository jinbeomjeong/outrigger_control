"""Draft generator of the ``path`` / ``side`` columns of ``ta_allowed_changes.tsv`` and of
``allowed_src_changes.txt`` (rules draft r12 3.1, RD-1 4 substitute conditions 1-2).

Written by the TA path 1 author as an aid for the main session; the rules make the main session
build both files after the TA assembly. The script reads git names and blob ids only (it never
opens a file's content, so it does not look into the path 2 folders), and writes two new files
(it refuses to overwrite). ``category`` and ``evidence`` need ``ta_closure.json`` and are left
empty for the main session.

Side rule (3.1 table): ``P1`` / ``P2`` = changed by P1A / P2A (TA blob = that commit's blob);
``I`` = TA blob = H_I blob and T26' blob differs; ``M`` = both T26' and H_I changed the file
against their merge base. A path that fits none is written with side ``?`` (a finding).

Usage (python-dev, any cwd):
  python -I -B ta_sides_draft.py --repo <TA worktree> --t26 <T26'> --ta <TA> --hi <H_I>
      --r2 <R2> --p1a <P1A> [--p2a <P2A>] --out-tsv <new tsv> --out-src <new txt>
Exit codes: 0 written, 1 a path with side ``?``, 2 input error (git failure, existing output).
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


def git_lines(repo: str, *arguments: str) -> list[str]:
    done = subprocess.run(["git", "-C", repo, *arguments], capture_output=True, check=False)
    if done.returncode != 0:
        raise RuntimeError(f"git {' '.join(arguments)}: {done.stderr.decode(errors='replace')}")
    return [line for line in done.stdout.decode("utf-8").split("\n") if line]


def blob_ids(repo: str, rev: str, paths: list[str]) -> dict[str, str | None]:
    """``rev:path`` -> blob id (None when absent), one ``cat-file --batch-check`` call."""
    query = "".join(f"{rev}:{path}\n" for path in paths).encode("utf-8")
    done = subprocess.run(["git", "-C", repo, "cat-file", "--batch-check"], input=query,
                          capture_output=True, check=True)
    out = {}
    for path, line in zip(paths, done.stdout.decode("utf-8").split("\n"), strict=False):
        fields = line.split()  # "<id> blob <size>", or "<rev:path> missing"
        out[path] = fields[0] if len(fields) == 3 and fields[1] == "blob" else None
    return out


def side_of(path: str, blobs: dict[str, dict], p1: set[str], p2: set[str],
            both: set[str]) -> str:
    if path in p1:
        return "P1"
    if path in p2:
        return "P2"
    if path in both:
        return "M"
    if blobs["ta"][path] == blobs["hi"][path] and blobs["ta"][path] != blobs["t26"][path]:
        return "I"
    return "?"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for name in ("repo", "t26", "ta", "hi", "r2", "p1a", "out-tsv", "out-src"):
        parser.add_argument(f"--{name}", required=True)
    parser.add_argument("--p2a", default=None)
    args = parser.parse_args()
    outputs = [Path(args.out_tsv), Path(args.out_src)]
    if any(path.exists() for path in outputs):
        print(json.dumps({"status": "input_error", "reason": "output exists"}))
        return 2
    try:
        paths = sorted(git_lines(args.repo, "diff", "--name-only", f"{args.t26}..{args.ta}"))
        p1 = set(git_lines(args.repo, "diff", "--name-only", f"{args.p1a}~1..{args.p1a}"))
        p2 = (set(git_lines(args.repo, "diff", "--name-only", f"{args.p2a}~1..{args.p2a}"))
              if args.p2a else set())
        base = git_lines(args.repo, "merge-base", args.t26, args.hi)[0]
        both = (set(git_lines(args.repo, "diff", "--name-only", f"{base}..{args.t26}"))
                & set(git_lines(args.repo, "diff", "--name-only", f"{base}..{args.hi}")))
        src = sorted(git_lines(args.repo, "diff", "--name-only", f"{args.r2}..{args.ta}",
                               "--", "03_src", "02_params"))
        blobs = {key: blob_ids(args.repo, rev, paths)
                 for key, rev in (("ta", args.ta), ("hi", args.hi), ("t26", args.t26))}
    except (RuntimeError, subprocess.CalledProcessError, IndexError) as exc:
        print(json.dumps({"status": "input_error", "reason": str(exc)}))
        return 2
    rows = [(path, side_of(path, blobs, p1, p2, both)) for path in paths]
    header = f"# rows {len(rows)} (draft: category / evidence by the main session)\n"
    body = "".join(f"{path}\t{side}\t\t\n" for path, side in rows)
    outputs[0].write_bytes((header + "path\tside\tcategory\tevidence\n" + body).encode("utf-8"))
    outputs[1].write_bytes("".join(f"{path}\n" for path in src).encode("utf-8"))
    unknown = [path for path, side in rows if side == "?"]
    print(json.dumps({"status": "ok" if not unknown else "unknown_side", "rows": len(rows),
                      "src_rows": len(src), "unknown": len(unknown)}))
    return 1 if unknown else 0


if __name__ == "__main__":
    sys.exit(main())
