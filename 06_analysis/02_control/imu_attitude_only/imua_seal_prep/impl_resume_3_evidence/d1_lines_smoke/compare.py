"""--d1-lines smoke against the impl_resume_2 reuse-smoke D-1 lines (same two A-type V0 lines,
there through a separate driver): job dicts, tags and command digests; the identity sidecar
entry. Usage: compare.py <this folder> <impl_resume_2_evidence/reuse_smoke folder>"""

import json
import sys
from pathlib import Path

here, earlier = Path(sys.argv[1]), Path(sys.argv[2])


def lines(path: Path) -> dict:
    out = {}
    for text in path.read_text(encoding="utf-8").splitlines():
        line = json.loads(text)
        out[line["job"]["d1"]["key"]] = line
    return out


new, old = lines(here / "h1_d1.jsonl"), lines(earlier / "h1_d1.jsonl")
for key in sorted(new):
    print(json.dumps({"key": key, "same_job": new[key]["job"] == old[key]["job"],
                      "same_commands": new[key]["commands_sha256"] == old[key]["commands_sha256"],
                      "commands_sha256": new[key]["commands_sha256"],
                      "tag": new[key].get("controller_tag"), "error": new[key].get("error"),
                      "record": new[key].get("imua_record_file")}))
identity = json.loads((here / "h1_d1.identity.json").read_text(encoding="utf-8"))
print(json.dumps({"identity_d1_lines": [entry.get("d1_lines") for entry in identity["start"]]}))
