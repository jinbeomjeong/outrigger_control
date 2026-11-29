"""Hash the 7.5.1 section of the ed9 rules draft (from '### 7.5.1' to the line before '### 7.6')."""
import hashlib
import sys

path = sys.argv[1]
with open(path, "rb") as fh:
    raw = fh.read()
assert b"\r" not in raw, "CRLF found"
lines = raw.decode("utf-8").split("\n")
start = next(i for i, s in enumerate(lines) if s.startswith("### 7.5.1"))
end = next(i for i, s in enumerate(lines) if i > start and s.startswith("### "))
print(f"next_heading {lines[end]}")
sec = lines[start:end]  # includes the blank line before 7.6
variants = {
    "join_lf": "\n".join(sec),
    "join_lf_trailing": "\n".join(sec) + "\n",
    "no_blank_join_lf": "\n".join(sec[:-1]) if sec and sec[-1] == "" else None,
    "no_blank_trailing": ("\n".join(sec[:-1]) + "\n") if sec and sec[-1] == "" else None,
}
print(f"file_sha256 {hashlib.sha256(raw).hexdigest()}")
print(f"section_lines {start + 1}-{end} ({len(sec)} lines)")
for name, text in variants.items():
    if text is None:
        continue
    print(f"{name} {hashlib.sha256(text.encode('utf-8')).hexdigest()}")
