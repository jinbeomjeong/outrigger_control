"""Edition-9 (436.9) expected-count register from the pre-seal same-path dry run (R4).

Reads only:
  r4      ho_k_selection.json (T9' c79b009a, --design-reading, V0 A/A only; no treatment arm)
  cmp     r3_runs/cmp/c*.json (status and count fields) and scan_same_shape_off.json
  bands   d1_prerun/ml_inject_cm_bands_ev.csv and ml_inject_cm_runs_ev.csv (R2 record replay)
No r3_runs output jsonl is opened.

Sections
  A  R4 layer values, recomputed (CP95, Jeffreys predictive k, MDE80) and asserted equal
  B  pairing records (same_hash, crossed, none_in_layer, candidate_not_run), aa_breakdown
  C  null expectations: expected failures, nominal false failure, sensitivity to a true floor
  D  stage-8 k_N as a function of the stage-8 n (k is recomputed there), MDE80 by n
  E  CP95 stop gate reach and its MDE-ceiling reading
  F  closed-list J7 flips as a record (rate, what the ed8 definition would have done)
  G  P9-D1-5 rows (jump x period class, bands merged, >= passes, 0 candidates = n/a)
  H  P9-D1-6 rows (loss C0 - C-m by lift-off band and by event band, base-cluster bootstrap)
  I  identity comparisons c1..c9 and the off-twin scan
  J  E-layer k options (k_E fixed 1 / 2 / Jeffreys; E merged into N), a disclosure only

Usage: python -I -B ed9_register.py <ed9_design dir> <out dir>
"""
import csv
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy import stats

SEED = 20261114
ALPHA = 0.025
CP_STOP = 0.025
K_E = 1
E_STOP = 2
N_MIN_E = 16
N_MIN_N = 200
B_BOOT = 10_000
MARK_PP = 3.0


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def cp_upper(x, n, conf=0.95):
    if n == 0:
        return None
    if x >= n:
        return 1.0
    return float(stats.beta.ppf(conf, x + 1, n - x))


def k_pp(n, x, naa, alpha=ALPHA):
    dist = stats.betabinom(n, x + 0.5, naa - x + 0.5)
    k = 0
    while dist.sf(k) > alpha:
        k += 1
    return k


def mde80(n, k, p0=0.0):
    if n <= k:
        return None
    lo, hi = 0.0, 1.0 - p0
    for _ in range(200):
        mid = (lo + hi) / 2
        if stats.binom.sf(k, n, p0 + mid) >= 0.8:
            hi = mid
        else:
            lo = mid
    return hi


def wilson(x, n, z=1.959963984540054):
    if n == 0:
        return (None, None)
    p = x / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, c - h), min(1.0, c + h))


def section_a(r4):
    out = {}
    for layer, v in r4["layers"].items():
        cp = cp_upper(v["x_aa"], v["n_aa"])
        k = K_E if layer == "E" else k_pp(v["n"], v["x_aa"], v["n_aa"])
        m = mde80(v["n"], k)
        checks = {"cp95": abs(cp - v["cp95"]) < 1e-9, "k": k == v["k"],
                  "mde80": abs(m - v["mde80"]) < 1e-9}
        jk = k_pp(v["n"], v["x_aa"], v["n_aa"])
        out[layer] = {"r4": v, "recomputed": {"cp95": cp, "k": k, "mde80": m},
                      "checks": checks, "jeffreys_k_if_not_fixed": jk}
    return out


def section_c(r4):
    out = {}
    lay = r4["layers"]
    for layer, v in lay.items():
        n, x, naa, k = v["n"], v["x_aa"], v["n_aa"], v["k"]
        pm = (x + 0.5) / (naa + 1)
        pred = stats.betabinom(n, x + 0.5, naa - x + 0.5)
        row = {"jeffreys_floor_mean": pm, "expected_failures_jeffreys": n * pm,
               "expected_failures_plugin": n * x / naa,
               "predictive_false_failure": float(pred.sf(k)),
               "predictive_quantiles": {q: int(pred.ppf(q)) for q in (0.5, 0.9, 0.95, 0.975, 0.99)}}
        sens = []
        for p in (0.0, 0.001, 0.002, 0.005, 0.01):
            for r in (1, 2, 3):
                sens.append({"floor": p, "r": r, "ff": float(stats.binom.sf(k, n, min(1.0, r * p)))})
        row["ff_true_floor"] = sens
        out[layer] = row
    joint = []
    for p in (0.0, 0.001, 0.002, 0.005, 0.01):
        for r in (1, 2, 3):
            fn = stats.binom.sf(lay["N"]["k"], lay["N"]["n"], min(1.0, r * p))
            fe = stats.binom.sf(lay["E"]["k"], lay["E"]["n"], min(1.0, r * p))
            joint.append({"floor": p, "r": r, "ff_joint": float(1 - (1 - fn) * (1 - fe)),
                          "ff_N": float(fn), "ff_E": float(fe)})
    pn = stats.betabinom(lay["N"]["n"], 0.5, lay["N"]["n_aa"] + 0.5).sf(lay["N"]["k"])
    pe = stats.betabinom(lay["E"]["n"], 0.5, lay["E"]["n_aa"] + 0.5).sf(lay["E"]["k"])
    out["joint"] = {"predictive_joint_ff": float(1 - (1 - pn) * (1 - pe)), "true_floor": joint}
    return out


def section_d(r4):
    v = r4["layers"]["N"]
    rows, prev = [], None
    for n in range(150, 340):
        k = k_pp(n, v["x_aa"], v["n_aa"])
        if k != prev:
            rows.append({"n_from": n, "k": k})
            prev = k
    for i, r in enumerate(rows):
        r["n_to"] = rows[i + 1]["n_from"] - 1 if i + 1 < len(rows) else 339
    mde = {n: mde80(n, k_pp(n, v["x_aa"], v["n_aa"])) for n in (200, 250, 280, 300, 312, 339)}
    e = r4["layers"]["E"]
    mde_e = {n: mde80(n, K_E) for n in (16, 20, 24, 27)}
    return {"k_N_by_n": rows, "mde80_N_by_n": mde, "mde80_E_by_n": mde_e,
            "k_E_fixed": K_E, "n_E": e["n"]}


def section_e(r4):
    v = r4["layers"]["N"]
    naa = v["n_aa"]
    xmax = max(x for x in range(60) if cp_upper(x, naa) <= CP_STOP)
    rows = []
    for x in range(0, xmax + 2):
        k = k_pp(v["n"], x, naa)
        rows.append({"x": x, "cp95": cp_upper(x, naa), "stop": cp_upper(x, naa) > CP_STOP, "k": k,
                     "mde80_p0_0": mde80(v["n"], k), "mde80_floor": mde80(v["n"], k, x / naa)})
    naa_min = {x: next(n for n in range(1, 2000) if cp_upper(x, n) <= CP_STOP) for x in range(0, 5)}
    e = r4["layers"]["E"]
    return {"N_cp95": v["cp95"], "N_margin_to_stop": CP_STOP - v["cp95"], "x_max_pass": xmax,
            "table": rows, "n_aa_min_for_x": naa_min,
            "E": {"n": e["n"], "x_aa": e["x_aa"], "n_aa": e["n_aa"], "cp95": e["cp95"],
                  "stop_rule": f"x_E >= {E_STOP}", "merge_rule": f"n_E < {N_MIN_E} or n_AA,E = 0",
                  "cp_stop_reachable_n_aa": naa_min[0]}}


def section_f(r4):
    bd = r4["aa_breakdown"]["N"]
    flips = bd["item_group"].get("closed_list_warning", {"x": 0, "n": bd["n"]})
    x, n = flips["x"], flips["n"]
    k_if = k_pp(r4["layers"]["N"]["n"], x, n)
    return {"closed_list_flips_N": x, "n": n, "rate": x / n, "wilson95": wilson(x, n),
            "cp95_if_counted": cp_upper(x, n), "stop_if_counted": cp_upper(x, n) > CP_STOP,
            "k_if_counted": k_if, "mde80_if_counted": mde80(r4["layers"]["N"]["n"], k_if),
            "E_flips": sum(c["x"] for c in r4["aa_breakdown"]["E"]["item_group"].values()),
            "j7_closed_list_flips": r4["j7_closed_list_flips"]}


def section_j(r4):
    """E-layer k options (design disclosure; the rule keeps k_E = 1 unless the user decides)."""
    e, nl = r4["layers"]["E"], r4["layers"]["N"]
    n_e, x_e, naa_e = e["n"], e["x_aa"], e["n_aa"]
    pred_e = stats.betabinom(n_e, x_e + 0.5, naa_e - x_e + 0.5)
    opts = []
    for k in (1, 2, k_pp(n_e, x_e, naa_e)):
        opts.append({"k_E": k, "mde80_E": mde80(n_e, k), "predictive_ff_E": float(pred_e.sf(k)),
                     "ff_E_floor": {p: float(stats.binom.sf(k, n_e, p)) for p in (0.002, 0.005, 0.01, 0.02)}})
    n_m, naa_m, x_m = n_e + nl["n"], naa_e + nl["n_aa"], x_e + nl["x_aa"]
    k_m = k_pp(n_m, x_m, naa_m)
    # E-only harm detected in the merged layer: P(Bin(n_E, d) > k_m) >= 0.8
    lo, hi = 0.0, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if stats.binom.sf(k_m, n_e, mid) >= 0.8:
            hi = mid
        else:
            lo = mid
    merged = {"n": n_m, "n_aa": naa_m, "x_aa": x_m, "k": k_m, "mde80_all": mde80(n_m, k_m),
              "mde80_E_only_harm": hi,
              "predictive_ff": float(stats.betabinom(n_m, x_m + 0.5, naa_m - x_m + 0.5).sf(k_m))}
    return {"E_options": opts, "merged_option": merged}


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


INT_COLS = ("candidates", "d1p_flagged", "c0_flagged", "cm_flagged", "c0_minus_cm", "cm_minus_d1p")


def boot_ratio(groups, num_key, den_key, rng):
    keys = sorted(groups)
    if not keys:
        return None
    num = np.array([groups[g][num_key] for g in keys], float)
    den = np.array([groups[g][den_key] for g in keys], float)
    idx = rng.integers(0, len(keys), size=(B_BOOT, len(keys)))
    d = den[idx].sum(1)
    r = np.where(d > 0, num[idx].sum(1) / np.where(d > 0, d, 1), np.nan)
    r = r[~np.isnan(r)]
    return {"lo": float(np.percentile(r, 2.5)), "hi": float(np.percentile(r, 97.5)),
            "p_below_0": float((r < 0).mean()), "p_above_mark": float((r * 100 > MARK_PP).mean()),
            "clusters": len(keys)}


def section_gh(bands_path, runs_path):
    bands, runs = read_csv(bands_path), read_csv(runs_path)
    for row in bands + runs:
        for c in INT_COLS:
            row[c] = int(row[c])
    # self-check: run file sums equal the band file
    agg = defaultdict(lambda: dict.fromkeys(INT_COLS, 0))
    for r in runs:
        key = (r["population"], r["injected_jump_bar"], r["period_class"], r["band"], r["event_band"])
        for c in INT_COLS:
            agg[key][c] += r[c]
    band_ok = all(all(agg[(b["population"], b["injected_jump_bar"], b["period_class"], b["band"],
                               b["event_band"])][c] == b[c] for c in INT_COLS) for b in bands)
    band_ok = band_ok and len(agg) == len(bands)
    rng = np.random.default_rng(SEED)

    def base_of(run):
        return run.split("_ep")[0]

    # G: P9-D1-5 rows, episodes, jump x period class, bands merged
    g_rows = []
    for jump in ("-150", "-100", "+100", "+150", "real_steps"):
        for pc in ("transient", "quiet"):
            sel = [b for b in bands if b["population"] == "episodes" and b["injected_jump_bar"] == jump
                   and b["period_class"] == pc]
            if not sel and jump == "real_steps":
                continue
            tot = {c: sum(b[c] for b in sel) for c in INT_COLS}
            cand = tot["candidates"]
            row = {"jump": jump, "period_class": pc, **tot,
                   "cm_rate": tot["cm_flagged"] / cand if cand else None,
                   "d1p_rate": tot["d1p_flagged"] / cand if cand else None,
                   "margin_pp": 100 * tot["cm_minus_d1p"] / cand if cand else None}
            if jump == "real_steps":
                row["state"] = "record (false FAULT on real steps; lower is better)"
            elif cand == 0:
                row["state"] = "n/a"
            elif pc == "transient":
                row["state"] = "pass" if tot["cm_flagged"] >= tot["d1p_flagged"] else "fail"
            else:
                row["state"] = "pass" if tot["cm_flagged"] == cand else "fail"
            if pc == "transient" and jump != "real_steps" and cand:
                groups = defaultdict(lambda: {"m": 0, "c": 0, "l": 0})
                for r in runs:
                    if (r["population"] == "episodes" and r["injected_jump_bar"] == jump
                            and r["period_class"] == pc):
                        gg = groups[base_of(r["run"])]
                        gg["m"] += r["cm_minus_d1p"]
                        gg["c"] += r["candidates"]
                        gg["l"] += r["c0_minus_cm"]
                row["margin_base_boot"] = boot_ratio(groups, "m", "c", rng)
                row["base_clusters_with_candidates"] = sum(1 for v in groups.values() if v["c"])
            g_rows.append(row)
    # evidence and outside rows (bases)
    other = []
    for pop in ("bases_liftoff", "bases_phase"):
        for jump in ("-150", "-100", "+100", "+150"):
            for role_band in (("k0", "k1", "k2"), ("late", "tail")):
                sel = [b for b in bands if b["population"] == pop and b["injected_jump_bar"] == jump
                       and b["band"] in role_band]
                tot = {c: sum(b[c] for b in sel) for c in INT_COLS}
                other.append({"population": pop, "jump": jump, "bands": "+".join(role_band),
                              "row_role": sorted({b["row_role"] for b in sel}), **tot,
                              "cm_rate": tot["cm_flagged"] / tot["candidates"],
                              "cp95_miss_upper": cp_upper(tot["candidates"] - tot["cm_flagged"],
                                                          tot["candidates"])})
    # H: P9-D1-6 loss rows (transient episodes): by lift-off band (all tail) and by event band
    h_rows = []
    for jump in ("-150", "-100", "+100", "+150"):
        for ref, col in (("lift_off", "band"), ("event", "event_band")):
            for bnd in ("k0", "k1", "k2", "late", "tail"):
                sel = [b for b in bands if b["population"] == "episodes" and b["injected_jump_bar"] == jump
                       and b["period_class"] == "transient" and b[col] == bnd]
                cand = sum(b["candidates"] for b in sel)
                loss = sum(b["c0_minus_cm"] for b in sel)
                row = {"jump": jump, "reference": ref, "band": bnd, "candidates": cand, "loss": loss,
                       "loss_pp": 100 * loss / cand if cand else None,
                       "wilson95_pp": [100 * v for v in wilson(loss, cand)] if cand else None,
                       "state": "n/a" if cand == 0 else ("above 3 %p mark" if 100 * loss / cand > MARK_PP
                                                          else "below mark")}
                if cand and loss:
                    groups = defaultdict(lambda: {"l": 0, "c": 0})
                    for r in runs:
                        if (r["population"] == "episodes" and r["injected_jump_bar"] == jump
                                and r["period_class"] == "transient" and r[col] == bnd):
                            gg = groups[base_of(r["run"])]
                            gg["l"] += r["c0_minus_cm"]
                            gg["c"] += r["candidates"]
                    row["loss_base_boot"] = boot_ratio(groups, "l", "c", rng)
                    row["loss_bases"] = sum(1 for v in groups.values() if v["l"])
                h_rows.append(row)
    return {"self_check_runs_equal_bands": band_ok, "p9_d1_5": g_rows, "bases_rows": other,
            "p9_d1_6": h_rows}


def section_i(cmp_dir):
    out = {}
    for path in sorted(Path(cmp_dir).glob("c*.json")):
        d = json.loads(path.read_text(encoding="utf-8"))
        out[path.stem] = {"sha256": sha(path), "status": d.get("status"),
                          "counts": d.get("counts"), "expect_switch": d.get("expect_switch"),
                          "compared_fields": d.get("compared_fields")}
    scan = Path(cmp_dir) / "scan_same_shape_off.json"
    sd = json.loads(scan.read_text(encoding="utf-8"))
    out["scan_same_shape_off"] = {"sha256": sha(scan), "groups": sd["groups"],
                                  "rows_input": sd["inputs"]["rows"]}
    return out


def self_checks():
    return {"cp_3_310": round(cp_upper(3, 310), 4) == 0.0248,
            "cp_11_310": round(cp_upper(11, 310), 4) == 0.0581,
            "k_310_x0": k_pp(310, 0, 310) == 3, "k_310_x3": k_pp(310, 3, 310) == 10,
            "mde_300_k3": abs(mde80(300, 3) - 0.018) < 0.0005,
            "ff_large_p": stats.binom.sf(3, 312, 0.5) > 0.999999}


def main():
    ed9, out = Path(sys.argv[1]), Path(sys.argv[2])
    r4p = ed9 / "r3_runs" / "r4_c79b009a" / "ho_k_selection.json"
    bands = ed9 / "d1_prerun" / "ml_inject_cm_bands_ev.csv"
    runs = ed9 / "d1_prerun" / "ml_inject_cm_runs_ev.csv"
    prov = ed9 / "d1_prerun" / "ml_inject_cm_bands_ev.provenance.json"
    r4 = json.loads(r4p.read_text(encoding="utf-8"))
    res = {"inputs": {str(p): sha(p) for p in (r4p, bands, runs, prov)},
           "r4_header": {k: r4[k] for k in ("rule", "rule_set", "run_commit", "status", "merged",
                                            "merged_why", "reasons", "pairing", "slot_count",
                                            "n_before_merge", "identity_defects", "first_aliases",
                                            "judge_code", "design_reading", "status_basis",
                                            "aa_item_scope", "aa_j11_states", "aa_shape_record")},
           "A": section_a(r4), "B": {"aa_summary": r4["aa_summary"], "aa_breakdown": r4["aa_breakdown"]},
           "C": section_c(r4), "D": section_d(r4), "E": section_e(r4), "F": section_f(r4),
           "J": section_j(r4),
           "GH": section_gh(bands, runs), "I": section_i(ed9 / "r3_runs" / "cmp"),
           "self_checks": self_checks(),
           "settings": {"seed": SEED, "bootstrap_B": B_BOOT, "alpha": ALPHA, "cp_stop": CP_STOP}}
    ok = (all(res["self_checks"].values()) and res["GH"]["self_check_runs_equal_bands"]
          and all(all(v["checks"].values()) for v in res["A"].values()))
    res["status"] = "ok" if ok else "self_check_failed"
    out.mkdir(parents=True, exist_ok=True)
    (out / "ed9_register.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str),
                                           encoding="utf-8")
    print(json.dumps({"status": res["status"]}))


if __name__ == "__main__":
    main()
