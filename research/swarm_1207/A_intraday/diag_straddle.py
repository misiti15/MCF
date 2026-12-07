"""Lane A post-hoc diagnostic (labelled): approximate same-day 0.50-delta straddle payoff for the strongest SIZE
triggers, from the options_hold_1206 chooser cube curve (call leg at +move, put leg at -move, average of the two
legs' after-cost % of premium; wrong-way points clipped at -1 ATR). Approximate, educational only - not financial advice."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "harness")); sys.path.insert(0, str(HERE))
import numpy as np
import swarmlib as S
import families as FM
trig = {t[0]: t for _, _, T in FM.fam() for t in T}
lay = {k: lf for k, _, lf in FM.LAYERS}
KEYS = [("F03_1_9", "rvol", 1), ("F03_1_9", None, 0), ("F02_1100_-9_-1", None, 0), ("F20_1100_ext_dn", None, 0), ("F20_1100_ext_up", None, 0),
        ("F12_1030_rv3_up", None, 0), ("F12_1030_rv3_dn", None, 0), ("F05_1030_ext_dn", None, 0), ("F20_1100_wide_bot", None, 0),
        ("F20_1300_ext_up", "rvol", -1), ("F05_1200_ext_up", "rvol", 1)]
out = []
for w in ("T3", "T2", "X"):
    cache = {}
    for k in KEYS:
        tid, desc, tod, fn, u = trig[k[0]]
        if tod not in cache:
            cache[tod] = FM.add_cols(S.load_snap(w, tods=[tod]))
        P = cache[tod]; U = P[S.default_universe(P)]
        m = fn(U)
        if k[1]:
            m &= lay[k[1]](U, k[2])
        res = {"key": list(k), "desc": desc, "tod": tod, "win": w}
        for exp in (2, 7):
            xs, ys = zip(*S.option_ret_curve("A", 0.5, 0, exp))
            def strad(f):
                f = f[~np.isnan(f)]
                return float(((np.interp(np.clip(f, xs[0], xs[-1]), xs, ys) + np.interp(np.clip(-f, xs[0], xs[-1]), xs, ys)) / 2).mean())
            res[f"straddle_{exp}dte_ev_pct"] = round(strad(U[m].f_rod_atr.to_numpy(float)), 1)
            res[f"straddle_{exp}dte_base_pct"] = round(strad(U.f_rod_atr.to_numpy(float)), 1)
        res["n"] = int(m.sum()); res["mean_abs_rod_atr"] = round(float(U[m].f_rod_atr.abs().mean()), 3); res["base_abs_rod_atr"] = round(float(U.f_rod_atr.abs().mean()), 3)
        out.append(res); print(res, flush=True)
    del cache
json.dump(out, open(HERE / "diag_straddle.json", "w"), indent=0)
