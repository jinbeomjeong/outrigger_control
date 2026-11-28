"""Rewrite the given text files with CRLF line ends (LF -> CRLF, no mixed ends left); print the counts."""
import sys
from pathlib import Path

for name in sys.argv[1:]:
    p = Path(name)
    b = p.read_bytes()
    lf_only = b.replace(b"\r\n", b"\n")
    out = lf_only.replace(b"\n", b"\r\n")
    p.write_bytes(out)
    print(p.name, "lines", out.count(b"\r\n"), "bare_lf", out.count(b"\n") - out.count(b"\r\n"))
