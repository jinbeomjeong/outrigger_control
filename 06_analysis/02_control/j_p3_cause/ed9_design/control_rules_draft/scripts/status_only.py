"""Print only status fields of R3 comparison reports and the register-cited summary keys of R4.

No per-row values are printed. Usage: status_only.py <r3_runs dir>
"""
import hashlib
import json
import sys
from pathlib import Path


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    root = Path(sys.argv[1])
    cmp_dir = root / "cmp"
    for name in ["c1", "c2", "c3", "c4", "c5", "c6a", "c6b", "c6c", "c7", "c8", "c9"]:
        p = cmp_dir / f"{name}.json"
        d = json.loads(p.read_text(encoding="utf-8"))
        print(name, "status=", d.get("status"), "sha=", sha(p)[:16])
    p = cmp_dir / "scan_same_shape_off.json"
    print("scan_same_shape_off sha=", sha(p)[:16])
    r4 = root / "r4_c79b009a" / "ho_k_selection.json"
    d = json.loads(r4.read_text(encoding="utf-8"))
    print("r4 sha=", sha(r4))
    keep = {}
    for k in ["status", "reasons", "slot_count", "merged", "merged_why", "pairing",
              "spec_sha256", "design_reading", "rule"]:
        keep[k] = d.get(k)
    keep["first_aliases_n"] = len(d.get("first_aliases") or [])
    keep["identity_defects_n"] = len(d.get("identity_defects") or [])
    layers = {}
    for lay, v in (d.get("layers") or {}).items():
        layers[lay] = {k: v.get(k) for k in ["n", "n_aa", "x_aa", "cp95", "k", "mde80"]}
    keep["layers"] = layers
    keep["n_before_merge"] = d.get("n_before_merge")
    aas = {}
    for lay, v in (d.get("aa_summary") or {}).items():
        aas[lay] = {k: v.get(k) for k in ["pairs", "same_hash_slots", "none_in_layer",
                                          "candidate_not_run", "crossed_tries"]}
    keep["aa_summary"] = aas
    keep["top_keys"] = sorted(d.keys())
    print(json.dumps(keep, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
