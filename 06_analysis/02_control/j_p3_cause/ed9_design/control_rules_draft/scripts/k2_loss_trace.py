"""Trace the event-band k2 +100 bar C-m losses (C0 flags, C-m explains) of R2.

Reuses the rule functions of d1_prerun/scripts/ml_inject_cm.py (imported, not copied).
Prints, per lost candidate: episode settle event (leg, depth, ramp), t - t_event, leg,
real head step, injected force, threshold, residual differences against r_{j-1..j-3},
the median, and the residual of each reference relative to the last pre-event period.
Also prints the same quantities for the k2 +100 candidates that both rules flag, and for the
event-band k1 period (to compare the reference shape). Units kN, bar, s.

Usage: k2_loss_trace.py <d1_prerun scripts dir> <ml batch dir> <rexome33.yaml> <ep> [<ep> ...]
"""
import json
import sys
from pathlib import Path

import numpy as np


def main() -> int:
    scripts, batch, params = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    names = sys.argv[4:]
    sys.path.insert(0, str(scripts))
    import ml_inject_cm as m  # noqa: E402

    head_area = np.array([1.3273229e-2, 1.3273229e-2, 9.50331778e-3, 9.50331778e-3])
    annulus = np.array([3.76991118e-3, 3.76991118e-3, 3.14159265e-3, 3.14159265e-3])
    arms = m.level_lever_arms(params)
    legs = ["FL", "FR", "RL", "RR"]
    for name in names:
        case = batch / "episodes" / name
        res = json.loads((case / "result.json").read_text(encoding="utf-8"))
        ep_info = res["episode"]
        t_event = float(res["event_t_s"])
        ep = m.load_episode(case, head_area, annulus, arms)
        r = ep.sum_N - ep.m_eff_kg * ep.f_z
        pre = np.where(ep.t_s < t_event - 1e-6)[0]
        jpre = int(pre[-1])
        print(f"== {name} kind={ep_info['kind']} leg={ep_info['leg']} depth={ep_info['depth_m']}"
              f" ramp={ep_info['ramp_s']} has_gyro={ep.has_gyro} M_eff={ep.m_eff_kg:.0f}")
        # residual and sum around the event (relative to the last pre-event period)
        for j in range(jpre - 1, jpre + 6):
            dt = ep.t_s[j] - t_event
            dh = ep.head_bar[j] - ep.head_bar[j - 1]
            print(f"   period t-te={dt:+.2f} lifted={bool(ep.lifted[j])} "
                  f"r-r_pre={(r[j]-r[jpre])/1e3:+8.1f} sumF-sumF_pre={(ep.sum_N[j]-ep.sum_N[jpre])/1e3:+8.1f}"
                  f" Mfz-Mfz_pre={ep.m_eff_kg*(ep.f_z[j]-ep.f_z[jpre])/1e3:+8.1f}"
                  f" dh_bar=[{', '.join(f'{x:+6.1f}' for x in dh)}]")
        for j in range(1, ep.t_s.size):
            if not ep.judged[j]:
                continue
            dt = ep.t_s[j] - t_event
            if not (0.1 - 1e-6 <= dt < 0.3 - 1e-6):
                continue
            for leg in range(4):
                flags = m.flags_of(ep, r, j, leg, 100.0, head_area)
                if flags is None:
                    continue
                dh = ep.head_bar[j, leg] - ep.head_bar[j - 1, leg]
                step = dh + 100.0
                jf = 100.0 * 1e5 * head_area[leg]
                theta = 0.5 * abs(step) * 1e5 * head_area[leg]
                ref = m._median_reference(ep, r, j)
                refs = [r[j - k] for k in (1, 2, 3)]
                tag = "LOSS" if (flags["c0"] and not flags["cm"]) else "keep"
                print(f"  {tag} t-te={dt:+.2f} leg={legs[leg]} dh={dh:+7.1f}bar step={step:+7.1f}"
                      f" jf={jf/1e3:6.1f} theta={theta/1e3:6.1f}"
                      f" r_j+jf-r_j-1={(r[j]+jf-refs[0])/1e3:+7.1f}"
                      f" r_j+jf-r_j-2={(r[j]+jf-refs[1])/1e3:+7.1f}"
                      f" r_j+jf-r_j-3={(r[j]+jf-refs[2])/1e3:+7.1f}"
                      f" r_j+jf-med={(r[j]+jf-ref)/1e3 if ref is not None else float('nan'):+7.1f}"
                      f" dsum+jf={(ep.sum_N[j]-ep.sum_N[j-1]+jf)/1e3:+7.1f}"
                      f" flags={flags}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
