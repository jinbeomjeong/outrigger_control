"""Hand calculations for the one-leg-at-a-time (sequential) outrigger review.

All values from 02_params/rexome33.yaml (copied by hand below), SI internally.
Pressures are GAUGE. Oil ISO VG 46, 50 C, rho 860 kg/m3, nu 32 mm2/s (project assumption).
"""
import json
import math

import numpy as np

LEGS = ["FL", "FR", "RL", "RR"]
XY = {"FL": (2.2938, 1.3238), "FR": (2.2938, -1.3238),
      "RL": (-2.556, 1.1679), "RR": (-2.556, -1.2429)}
A_P = {"FL": 0.013273229, "FR": 0.013273229, "RL": 0.00950331778, "RR": 0.00950331778}
A_ANN = {"FL": 0.00376991118, "FR": 0.00376991118, "RL": 0.00314159265, "RR": 0.00314159265}
K_N = {"FL": 25905744.2, "FR": 25905744.2, "RL": 19504614.9, "RR": 19504614.9}  # L1 kn per pad
K_LOCK = {"FL": 33929017.0, "FR": 33929017.0, "RL": 26402111.0, "RR": 26402111.0}  # with rod spring
F0 = {"FL": 118099.1, "FR": 116106.0, "RL": 72096.68, "RR": 70281.81}
MASS = 38400.8366
G = 9.80665
COM_XY = (0.460190503, -0.00136232581)
COM_Z = {"top": 2.18347069, "middle": 1.48302254, "bottom": 0.782572771}
Z_GROUND = -1.0509
LIFT = 0.05  # m crawler clearance above ground at levelling (ASSUMPTION)
F_MIN = 9415.0
V_MAX = 0.0209243016
Q_PUMP = 60.2e-3 / 60.0
ETA_V = 0.95
P_RELIEF = 210e5
P_LOCK = 350e5
P_WARN = 345e5
RHO, NU = 860.0, 32e-6
HOSE_ID, HOSE_L = 0.0095, 4.0  # 3/8" ID ~9.5 mm ASSUMPTION, 4 m (project H-3 assumption)

out = {}

# --- 1. single-leg speeds -------------------------------------------------
q_del = Q_PUMP * ETA_V
rows = []
for q_sec_lpm in (None, 30.0, 45.0, q_del * 60000.0):
    for leg in ("FL", "RL"):
        if q_sec_lpm is None:
            q_ext = A_P[leg] * V_MAX  # current model: spool capacity tied to v_max
            q_ret = A_ANN[leg] * V_MAX
            tag = "model K_i (A v_max)"
        else:
            q_ext = min(q_sec_lpm / 60000.0, q_del)
            q_ret = q_ext
            tag = f"section {q_sec_lpm:.1f} L/min"
        v_ext = q_ext / A_P[leg]
        v_ret = q_ret / A_ANN[leg]
        phi = A_P[leg] / A_ANN[leg]
        rows.append({"case": tag, "leg": leg,
                     "q_in_ext_lpm": q_ext * 60000, "v_ext_mm_s": v_ext * 1e3,
                     "q_ret_out_ext_lpm": q_ext / phi * 60000,
                     "q_in_ret_lpm": q_ret * 60000, "v_ret_mm_s": v_ret * 1e3,
                     "q_head_out_ret_lpm": q_ret * phi * 60000,
                     "v_ext_over_vmax": v_ext / V_MAX})
out["single_leg_speed"] = rows

# --- 2. hose velocity and loss (Darcy, Blasius/laminar) ---------------------
def hose(q):
    a = math.pi * HOSE_ID ** 2 / 4
    v = q / a
    re = v * HOSE_ID / NU
    f = 64 / re if re < 2300 else 0.316 * re ** -0.25
    dp = f * HOSE_L / HOSE_ID * RHO * v ** 2 / 2
    return {"q_lpm": q * 60000, "v_m_s": v, "Re": re, "dp_bar": dp / 1e5}

out["hose"] = [hose(q / 60000) for q in (11.93, 16.66, 30.0, 57.19, 70.0, 201.0)]

# --- 3. twist mode -----------------------------------------------------------
Gm = np.array([[1.0, XY[l][1], -XY[l][0]] for l in LEGS])  # rows: legs
u, s, vt = np.linalg.svd(Gm.T)
n = vt[-1]
n = n / n[0]
out["twist_n"] = dict(zip(LEGS, n.round(4).tolist()))


def dF_per_m(kmap, j):
    kinv = sum(n[i] ** 2 / kmap[LEGS[i]] for i in range(4))
    return np.array([n[i] * n[j] / kinv for i in range(4)])


tw = {}
for kname, kmap in (("kn", K_N), ("k_lock", K_LOCK)):
    for j, leg in enumerate(LEGS):
        d = dF_per_m(kmap, j)  # N per m of extension of leg j, others locked
        f0 = np.array([F0[l] for l in LEGS])
        # first unloading leg to reach F_min and 0
        dmin, d0 = math.inf, math.inf
        first = None
        for i in range(4):
            if d[i] < 0:
                di = (f0[i] - F_MIN) / -d[i]
                if di < dmin:
                    dmin, first = di, LEGS[i]
                d0 = min(d0, f0[i] / -d[i])
        tw[f"{kname}:{leg}"] = {"dF_kN_per_mm": dict(zip(LEGS, (d * 1e-6).round(3).tolist())),
                                "first_to_Fmin": first, "delta_to_Fmin_mm": dmin * 1e3,
                                "delta_to_zero_mm": d0 * 1e3}
out["twist_one_leg"] = tw

# per 10 Hz sample at a few speeds (FL moving, kn)
d_fl = dF_per_m(K_N, 0)
out["twist_per_sample_FL_kn"] = {f"{v*1e3:.1f}mm/s": (np.abs(d_fl).max() * v * 0.1 / 1e3)
                                 for v in (V_MAX, 0.25 * V_MAX, 0.0718, 0.0377)}

# --- 4. 3-leg statics (rigid, determinate) -----------------------------------
W = MASS * G


def three_leg(out_leg, cx, cy):
    idx = [i for i, l in enumerate(LEGS) if l != out_leg]
    M = np.array([[1.0, 1.0, 1.0],
                  [XY[LEGS[i]][1] for i in idx],
                  [XY[LEGS[i]][0] for i in idx]])
    rhs = np.array([W, W * cy, W * cx])
    f = np.linalg.solve(M, rhs)
    return dict(zip([LEGS[i] for i in idx], f))


def four_leg_equal(cx, cy):
    # equal springs, rigid floor: min-norm solution of statics
    M = np.array([[1.0] * 4, [XY[l][1] for l in LEGS], [XY[l][0] for l in LEGS]])
    rhs = np.array([W, W * cy, W * cx])
    f = M.T @ np.linalg.solve(M @ M.T, rhs)
    return dict(zip(LEGS, f))


out["check_four_leg_equal_flat"] = {k: v / 1e3 for k, v in four_leg_equal(*COM_XY).items()}

res3 = []
worst = {"head_bar": -1}
for level, zc in COM_Z.items():
    h = zc - Z_GROUND + LIFT + 0.40  # pad bottom to CoM, ~0.40 m extension ASSUMPTION
    for roll_deg in (0.0, 4.4, -4.4, 5.5, -5.5):
        for pitch_deg in (0.0, 3.2, -3.2, 3.5, -3.5):
            # CoM horizontal shift relative to legs in the body frame (sign both ways)
            cx = COM_XY[0] + h * math.tan(math.radians(pitch_deg))
            cy = COM_XY[1] + h * math.tan(math.radians(roll_deg))
            for ol in LEGS:
                f = three_leg(ol, cx, cy)
                if min(f.values()) < 0:
                    continue  # not a possible support state (another leg would lift)
                for l, fv in f.items():
                    p = fv / A_P[l]
                    rec = {"level": level, "roll": roll_deg, "pitch": pitch_deg, "out": ol,
                           "leg": l, "F_kN": fv / 1e3, "head_bar": p / 1e5}
                    if p / 1e5 > worst["head_bar"]:
                        worst = rec
                    res3.append(rec)
out["three_leg_worst"] = worst
# flat, top auger, per missing leg
out["three_leg_flat"] = {ol: {l: (v / 1e3, v / A_P[l] / 1e5) for l, v in
                              three_leg(ol, *COM_XY).items()} for ol in LEGS}
# max per leg over all states
mx = {}
for r in res3:
    if r["head_bar"] > mx.get(r["leg"], {"head_bar": -1})["head_bar"]:
        mx[r["leg"]] = r
out["three_leg_max_per_leg"] = mx

# --- 5. stop transient scaling (rod_side 18.1 table, linear in speed) --------
base = {"ideal": (13.4, 10.1), "tau0.1": (4.0, 3.0)}
sc = {}
for tag, (ff, fr) in base.items():
    for vf, vr in ((0.0718, 0.1003), (0.0377, 0.0526)):
        sc[f"{tag} front {vf*1e3:.1f} / rear {vr*1e3:.1f} mm/s"] = {
            "front_kN": ff * vf / V_MAX, "rear_kN": fr * vr / V_MAX,
            "front_bar": ff * vf / V_MAX * 0.75, "rear_bar": fr * vr / V_MAX * 1.05}
out["stop_transient_scaled"] = sc
# Joukowsky hose (rod_side 18.1: 25.8 bar at 3.9 m/s front)
out["joukowsky_hose_bar_per_m_s"] = 25.8 / 3.9

# --- 6. line precompression time at start -----------------------------------
v_hose = 285e-6
beta_hose = 0.5e9
dv = v_hose * 89e5 / beta_hose
out["line_A_precompress_cm3"] = dv * 1e6
out["line_A_fill_ms"] = {f"{q:.2f}L/min": dv / (q / 60000) * 1e3 for q in (16.66, 30.0, 57.19)}

# --- 7. bypass heat with one leg at model section flow ------------------------
for leg, ph in (("FL", 89.5e5), ("RL", 76.5e5)):
    q_leg = A_P[leg] * V_MAX
    q_byp = q_del - q_leg
    p_p = ph + 20e5 + 10e5  # load + LS standby (ASSUMPTION 20 bar) ~ (compensator inside)
    out[f"bypass_{leg}"] = {"q_leg_lpm": q_leg * 60000, "q_byp_lpm": q_byp * 60000,
                            "p_P_bar": p_p / 1e5, "loss_kW": p_p * q_byp / 1e3,
                            "useful_kW": ph * q_leg / 1e3}

# --- 8. stroke time for a 0.40 m lift ----------------------------------------
e = 0.40
out["lift_time_s"] = {
    "simultaneous_vmax": e / V_MAX,
    "sequential_model_vmax_each": 4 * e / V_MAX,
    "sequential_full_pump": sum(e / (q_del / A_P[l]) for l in LEGS),
}

print(json.dumps(out, indent=1, default=float))
