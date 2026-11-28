"""Fill the placeholders of a path 2 runner draft (P2A r14, rules draft r14 3.2 / 3.4 / 3.5) after TA is assembled.

Usage (python-dev):
  python.exe -I -B fill_runner.py <draft.ps1> <out.ps1> --repo <main checkout> --ta <TA full hash>
      [--ra <RA full hash>] [--c5-batch <batch folder name> ...] [--sha NAME=<sealed sha256> ...]

* ``<TA_FULL>`` / ``<TA7>`` / ``<RA_FULL>`` are replaced by the given hashes.
* Every ``"$BaseGit/<file>" = '<TA_BLOB>'`` line gets the sha256 of the raw bytes of ``git cat-file blob TA:<file>``
  (3.2 change 4: ``$AllowListPath2`` = TA blob values).
* ``@('<C5_BATCH>')`` becomes the given batch folder names (A-type Chrono runner).
* ``--sha NAME=<hex>`` fills ``<NAME>`` (``ALLOWED_SHA``, ``EXPECTED_SHA``, ``C5_MANIFEST_SHA``, ``T45_PROV_SHA``)
  with the sealed sha256 of the seal record ([정의 A-6]: the runner gives the sealed value; the tools compare it with
  the file they read).
The draft is not changed; ``<out>`` must not exist (exit 2). Exit 1 when a placeholder is left, 0 otherwise.
"""

import argparse
import hashlib
import re
import subprocess
import sys
from pathlib import Path

BASE_GIT = "06_analysis/02_control/verif_matrix/v5_resume_4368"
BLOB_LINE = re.compile(r'^(\s*"\$BaseGit/(?P<rel>[^"]+)"\s*=\s*)\'<TA_BLOB>\'', re.M)
SHA_NAMES = ("ALLOWED_SHA", "EXPECTED_SHA", "C5_MANIFEST_SHA", "T45_PROV_SHA")
PLACEHOLDER = re.compile(r"<(TA_FULL|TA7|RA_FULL|TA_BLOB|C5_BATCH|" + "|".join(SHA_NAMES) + r")>")
HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")


def blob_sha(repo: Path, commit: str, rel: str) -> str:
    raw = subprocess.run(["git", "-C", str(repo), "cat-file", "blob", f"{commit}:{rel}"], capture_output=True,
                         check=True, stdin=subprocess.DEVNULL).stdout
    return hashlib.sha256(raw).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("draft", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--repo", type=Path, required=True)
    ap.add_argument("--ta", required=True)
    ap.add_argument("--ra", default=None)
    ap.add_argument("--c5-batch", action="append", default=[])
    ap.add_argument("--sha", action="append", default=[], help="NAME=<64-hex sealed sha256>")
    a = ap.parse_args()
    if a.out.exists():
        print(f"output exists: {a.out}")
        return 2
    if not HEX40.match(a.ta) or (a.ra is not None and not HEX40.match(a.ra)):
        print("--ta / --ra must be full 40-hex commits")
        return 2
    shas = {}
    for item in a.sha:
        name, _, value = item.partition("=")
        if name not in SHA_NAMES or not HEX64.match(value):
            print(f"--sha {item!r}: NAME in {SHA_NAMES} and a 64-hex value")
            return 2
        shas[name] = value
    raw = a.draft.read_bytes()
    crlf = b"\r\n" in raw
    text = raw.decode("utf-8").replace("\r\n", "\n")
    text = BLOB_LINE.sub(lambda m: m.group(1) + f"'{blob_sha(a.repo, a.ta, BASE_GIT + '/' + m.group('rel'))}'", text)
    text = text.replace("<TA_FULL>", a.ta).replace("<TA7>", a.ta[:7])
    if a.ra:
        text = text.replace("<RA_FULL>", a.ra)
    if a.c5_batch:
        text = text.replace("@('<C5_BATCH>')", "@(" + ", ".join(f"'{b}'" for b in a.c5_batch) + ")")
    for name, value in shas.items():
        text = text.replace(f"<{name}>", value)
    left = sorted(set(PLACEHOLDER.findall(text)))
    a.out.write_bytes((text.replace("\n", "\r\n") if crlf else text).encode("utf-8"))
    print({"out": str(a.out), "sha256": hashlib.sha256(a.out.read_bytes()).hexdigest(), "left": left})
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main())
