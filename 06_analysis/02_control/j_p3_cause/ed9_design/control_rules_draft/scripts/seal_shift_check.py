"""Decompose the D1'' residual r = sum F_meas(t_k) - M_eff f_z(t_k) after a settle event.

r = A + B + C with
  A = sum F_meas(t_k) - sum F_cyl(t_k)          (pressure net force vs rod force: seal friction
                                                 and sensor error; F_cyl = rod axial force truth)
  B = sum F_cyl(t_k) - mean_{(t_k-10ms, t_k]} sum F_cyl   (instant vs 10 ms window: time share)
  C = mean sum F_cyl - M_eff f_z(t_k)            (the rest: rod/pad mass, crawler, lever, M_eff)
Each relative to the last pre-event 10 Hz period, kN. Reuses ml_inject_cm.load_episode.
Usage: seal_shift_check.py <d1_prerun scripts> <ml batch> <rexome33.yaml> <ep> [<ep> ...]
"""
import json
import sys
from pathlib import Path

import numpy as np


def main() -> int:
    scripts, batch, params = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    sys.path.insert(0, str(scripts))
    import ml_inject_cm as m  # noqa: E402

    head_area = np.array([1.3273229e-2, 1.3273229e-2, 9.50331778e-3, 9.50331778e-3])
    annulus = np.array([3.76991118e-3, 3.76991118e-3, 3.14159265e-3, 3.14159265e-3])
    arms = m.level_lever_arms(params)
    for name in sys.argv[4:]:
        case = batch / "episodes" / name
        res = json.loads((case / "result.json").read_text(encoding="utf-8"))
        t_event = float(res["event_t_s"])
        ep = m.load_episode(case, head_area, annulus, arms)
        r = ep.sum_N - ep.m_eff_kg * ep.f_z
        with np.load(case / "record" / "record.npz", allow_pickle=False) as rec:
            t = np.asarray(rec["t"], dtype=float)
            fcyl = np.asarray(rec["F_cyl"], dtype=float).sum(axis=1)
        dt_rec = float(np.median(np.diff(t)))
        jpre = int(np.where(ep.t_s < t_event - 1e-6)[0][-1])

        def parts(j):
            tk = ep.t_s[j]
            i = int(np.clip(np.searchsorted(t, tk - 1e-9), 0, t.size - 1))
            win = (t > tk - 0.010 + 1e-9) & (t <= tk + 1e-9)
            mean_cyl = fcyl[win].mean()
            a = ep.sum_N[j] - fcyl[i]
            b = fcyl[i] - mean_cyl
            c = mean_cyl - ep.m_eff_kg * ep.f_z[j]
            return a, b, c

        a0, b0, c0 = parts(jpre)
        print(f"== {name} record dt={dt_rec*1e3:.2f} ms")
        for j in range(jpre, jpre + 5):
            a, b, c = parts(j)
            print(f"   t-te={ep.t_s[j]-t_event:+.2f} r-r_pre={(r[j]-r[jpre])/1e3:+7.1f}"
                  f" A(meas-Fcyl)={(a-a0)/1e3:+7.1f} B(time share)={(b-b0)/1e3:+7.1f}"
                  f" C(rest)={(c-c0)/1e3:+7.1f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
