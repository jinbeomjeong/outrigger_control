"""Review-only hand calculations for one-leg-at-a-time outrigger operation.

Reads the project YAML through the project loader (no file is written outside this folder).
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\workspace\outrigger_control\03_src")
from outrigger_sim.params import load_params  # noqa: E402
from outrigger_sim.control.c2 import C2Geometry, _load_sensitivity  # noqa: E402

import control as ct  # noqa: E402

out = {}
p = load_params()
g = C2Geometry.from_params(p)
legs = ["FL", "FR", "RL", "RR"]
out["pad_xy_m"] = g.pad_xy_m.round(4).tolist()
out["twist_n"] = g.twist_vector.round(4).tolist()
out["k_nom_N_m"] = g.nominal_pad_stiffness_N_m
out["S_ii_nom_N_m"] = g.load_sensitivity_diag_N_m.round(0).tolist()
k_act = np.array([float(v) for v in p.contact.rigid_floor.L1.kn_per_pad_N_m])
S_act = _load_sensitivity(k_act, g.support_matrix)
S_nom = _load_sensitivity(np.full(4, g.nominal_pad_stiffness_N_m), g.support_matrix)
out["S_actual_kN_per_mm"] = (S_act / 1e6).round(3).tolist()
out["S_nom_kN_per_mm"] = (S_nom / 1e6).round(3).tolist()
out["head_area_m2"] = g.head_area_m2.round(6).tolist()
out["v_max_m_s"] = g.max_speed_m_s
out["F_min_N"] = g.F_min_N
out["J_rad_per_m"] = g.attitude_sensitivity_rad_m.round(5).tolist()

# single-leg speed with the whole pump flow (57.19 L/min after 0.95)
q = 60.2 * 0.95 / 60000.0
out["single_leg_speed_all_flow_mm_s"] = (q / g.head_area_m2 * 1e3).round(1).tolist()
out["sum_head_area_m2"] = float(g.head_area_m2.sum())
out["four_leg_speed_mm_s"] = q / g.head_area_m2.sum() * 1e3

# one leg moved 1 mm with the other three locked (crawler lifted, rigid floor)
eff = {}
for i, leg in enumerate(legs):
    e = np.zeros(4)
    e[i] = 1e-3
    dF = S_act @ e
    rigid = np.linalg.lstsq(g.support_matrix, e, rcond=None)[0]  # equal-weight rigid part
    eff[leg] = {
        "dF_kN_per_mm": (dF / 1e3).round(2).tolist(),
        "twist_content_n_i": float(g.twist_vector[i]),
        "rigid_attitude_deg_per_mm(roll,pitch)": np.degrees(
            g.attitude_sensitivity_rad_m[i] * 1e-3).round(5).tolist(),
    }
out["one_leg_1mm"] = eff

# Static loads (doc: front 117-122, rear 71-76 kN): use 120 / 74 kN nominal for margin
F0 = np.array([120e3, 120e3, 74e3, 74e3])
out["F0_assumed_kN"] = (F0 / 1e3).tolist()
# allowed single-leg stroke before an unloading leg reaches F_min + 5 kN (other three locked)
allow = {}
for i, leg in enumerate(legs):
    col = S_act[:, i]
    lim = []
    for sign in (+1, -1):
        dF = sign * col
        neg = dF < 0
        margin = F0 - (g.F_min_N + 5e3)
        d = np.min(margin[neg] / -dF[neg]) if neg.any() else np.inf
        lim.append(float(d * 1e3))
    allow[leg] = {"extend_mm": round(lim[0], 1), "retract_mm": round(lim[1], 1)}
out["single_leg_stroke_to_Fmin_plus_5kN_mm"] = allow

# Twist excursion of a round-robin cycle for a rigid attitude command
def cycle_excursion(u, Tc, order=(0, 1, 3, 2)):
    """Peak |dF| on each leg during one cycle in which leg i moves u_i*Tc alone."""
    s = np.zeros(4)
    peak = np.zeros(4)
    low = np.zeros(4)
    for i in order:
        s[i] += u[i] * Tc
        dF = S_act @ s
        peak = np.maximum(peak, dF)
        low = np.minimum(low, dF)
    return peak, low, S_act @ s

cases = {}
vmax = g.max_speed_m_s
A = g.support_matrix
for name, r in {"pitch": [0, 0, 1], "roll": [0, 1, 0], "heave": [1, 0, 0],
                "heave+pitch": [1, 0, 1]}.items():
    u = A @ np.array(r, float)
    u = u / np.max(np.abs(u)) * vmax
    row = {}
    for Tc in (0.4, 1.0, 2.0, 4.0):
        peak, low, end = cycle_excursion(u, Tc)
        row[f"Tc={Tc}s"] = {"peak_kN": (peak / 1e3).round(1).tolist(),
                             "low_kN": (low / 1e3).round(1).tolist(),
                             "end_kN": (end / 1e3).round(2).tolist()}
    cases[name] = {"u_mm_s": (u * 1e3).round(2).tolist(), **row}
out["round_robin_excursion"] = cases

# Attitude loop: L = (Kp + Ki/s)/s * F(s) * exp(-s tau), F = 1/(0.8 s + 1)^2
Kp, Ki = 0.2, 0.01
T, d, tau_v = 0.1, 1, 0.01
tau0 = T / 2 + d * T + tau_v
s = ct.tf("s")
Fil = 1 / (0.8 * s + 1) ** 2
C = Kp + Ki / s
rows = []
w = np.logspace(-4, 2, 200001)
for extra in (0.0, 0.2, 0.5, 1.0, 2.0, 3.0):
    tau = tau0 + extra
    # path 1: python-control with Pade(order 12)
    num, den = ct.pade(tau, 12)
    L1 = C / s * Fil * ct.tf(num, den)
    gm, pm, wpc, wgc = ct.margin(L1)
    # path 2: exact delay on a dense grid
    jw = 1j * w
    Lw = (Kp + Ki / jw) / jw / (0.8 * jw + 1) ** 2 * np.exp(-jw * tau)
    mag = np.abs(Lw)
    k = np.where(np.diff(np.sign(mag - 1)))[0]
    wgc2 = w[k[0]] if len(k) else np.nan
    pm2 = 180 + np.degrees(np.angle(Lw[k[0]])) if len(k) else np.nan
    ph = np.unwrap(np.angle(Lw))
    kp = np.where(np.diff(np.sign(ph + np.pi)))[0]
    gm2 = 1 / mag[kp[0]] if len(kp) else np.inf
    Ms = float(np.max(np.abs(1 / (1 + Lw))))
    rows.append({"tau_s": round(tau, 3), "extra_s": extra,
                 "py_ct": {"GM": float(gm), "GM_dB": float(20 * np.log10(gm)),
                           "PM_deg": float(pm), "w_gc": float(wgc), "w_pc": float(wpc)},
                 "grid": {"GM": float(gm2), "PM_deg": float(pm2), "w_gc": float(wgc2),
                          "Ms": Ms, "delay_margin_s": float(np.radians(pm2) / wgc2)}})
out["attitude_loop"] = rows

# Twist loop: Ktw 0.5 1/s on n^T P / (1.2 k_nom), plant nT S n / k ~ 1 -> integrator, LPF 0.2 s
Ktw = 0.5
ktw_plant = float(g.twist_vector @ S_act @ g.twist_vector) / (1.2 * g.nominal_pad_stiffness_N_m)
out["twist_plant_gain_rel"] = ktw_plant
trows = []
for extra in (0.0, 0.5, 1.0, 2.0):
    tau = tau0 + extra
    jw = 1j * w
    Lw = Ktw * ktw_plant / jw / (0.2 * jw + 1) * np.exp(-jw * tau)
    mag = np.abs(Lw)
    k = np.where(np.diff(np.sign(mag - 1)))[0]
    pm2 = 180 + np.degrees(np.angle(Lw[k[0]]))
    trows.append({"tau_s": round(tau, 3), "PM_deg": float(pm2), "w_gc": float(w[k[0]]),
                  "Ms": float(np.max(np.abs(1 / (1 + Lw))))})
out["twist_loop"] = trows

print(json.dumps(out, indent=1))
