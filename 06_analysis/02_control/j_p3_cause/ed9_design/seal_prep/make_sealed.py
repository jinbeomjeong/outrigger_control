"""Create the sealed ed9 rules document from draft 2 by filling the three S9R slots.

The draft is read only. The output must not exist. Every slot occurrence is counted.
"""
import hashlib
import sys
from pathlib import Path

DRAFT = Path(sys.argv[1])
OUT = Path(sys.argv[2])
DRAFT_SHA = "521c05148f67cb8784a143c99491b5bd9b9809fe0b179746f7a8d8561ccf53ac"
FILLS = {
    "<S9R_T9PP_COMMIT>": "b59f5b90002568907e0c563fa96eb8918a83c821",
    "<S9R_COMPARE_SELECTION_SHA256>":
        "3bf7225dc10ca5860998191bf97967348daa4598c82278445c326204ea1805ab",
    "<S9R_RUNNER_R2_SHA256>":
        "b74b3ce447167adcd58b0aaadfa6997a0ff274258e0ea513c686ef4078767dbe",
}

raw = DRAFT.read_bytes()
got = hashlib.sha256(raw).hexdigest()
if got != DRAFT_SHA:
    sys.exit(f"draft sha {got} != {DRAFT_SHA}")
if OUT.exists():
    sys.exit(f"{OUT} exists")
text = raw.decode("utf-8")
for slot, value in FILLS.items():
    print(f"{slot} occurrences {text.count(slot)}")
    text = text.replace(slot, value)
OUT.write_bytes(text.encode("utf-8"))
print(f"written {OUT} sha256 {hashlib.sha256(text.encode('utf-8')).hexdigest()}")
