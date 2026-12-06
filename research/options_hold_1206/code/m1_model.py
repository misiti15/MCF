"""OPTIONS_HOLD_1206 MODEL cross-check (Black-Scholes; labelled "model", never mixed with real-bar numbers).
Grid: per name, ATM IV term structure from the 12-04 snapshot (sticky by remaining tenor), ATR% = median ATR14/price of
the last 60 sessions, entry Monday 10:00 (no weekend) and a Friday variant, deterministic favourable moves, same cost
model as the real cells. Also a row-wise check: each real-exit row repriced by BS at its entry IV (constant-IV model)
vs the real exit price. Educational only - not financial advice.   usage: python -I m1_model.py <workdir> <outdir>"""
import sys, json, math
from pathlib import Path
import numpy as np, pandas as pd
from scipy.special import ndtri
sys.path.insert(0, str(Path(__file__).parent))
import common as C, idlib as Lb
W = Path(sys.argv[1]); OUT = Path(sys.argv[2])
S = pd.read_parquet(W / "snap_20261204.parquet")
atm = S[(S.absdelta - 0.5).abs() <= 0.1].groupby(["under", "dte"]).iv.median().reset_index()
D = pd.read_parquet(W / "daily.parquet").sort_values(["sym", "date"])
D["pc"] = D.groupby(["sym", "seg"]).c.shift(1)
D["trp"] = (np.maximum(D.h, D.pc) - np.minimum(D.l, D.pc)) / D.c
ATRP = D.groupby("sym").apply(lambda g: g.trp.tail(60).median()).to_dict()
sys.argv = [sys.argv[0], str(W), "x", str(OUT)]
import spreads as SPm
SP = SPm.Spreads(W / "snap_20261204.parquet")
def ivc(name, dte):
    a = atm[atm.under == name]
    if not len(a): return np.nan
    return float(np.interp(max(dte, 1), a.dte, a.iv))
FEE = 0.0005; r = 0.04   # $0.05 per contract = $0.0005 per share, rescaled to the S=100 grid by the 12-04 spot
PX = S.groupby("under").spot.first().to_dict()
MOVES = {"no move": 0.0, "+0.5 ATR": 0.5, "+1 ATR": 1.0, "+2 ATR": 2.0, "+3 ATR": 3.0, "wrong-way 1 ATR": -1.0}
rows = []
for n in C.NAMES:
    ap = ATRP.get(n, np.nan)
    if not np.isfinite(ap) or not len(atm[atm.under == n]): continue
    for T in C.DTES:
        Te = (T + 6 / 24) / 365; sig0 = ivc(n, T)
        for tgt in C.DELTAS:
            for call in (True, False):
                d1 = ndtri(tgt) if call else -ndtri(tgt)
                K = 100 * math.exp(-d1 * sig0 * math.sqrt(Te) + (r + sig0 ** 2 / 2) * Te)
                V0 = float(Lb.bs_vec(100, K, Te, sig0, call)); dr = 1 if call else -1
                if V0 < 0.005: continue
                for wd, extra in (("Mon", 0), ("Fri", 2)):
                    for H in range(5):
                        cal = H + (extra if H >= 1 else 0)
                        if cal > T: continue
                        Tx = max((T - cal + 0.1 / 24) / 365, 600 / (365 * 86400)); sigx = ivc(n, T - cal)
                        for b, X in MOVES.items():
                            S1 = 100 * (1 + dr * X * ap)
                            V1 = float(Lb.bs_vec(S1, K, Tx, sigx, call))
                            db = f"{tgt:.1f}"; mo = T >= 14   # the model buys the standard monthly where one exists in range
                            exp_ = "2026-12-18" if mo else "2026-12-11"
                            he = SP(n, T, db, exp_) * 1.5 / 200; hx = SP(n, T - cal, db, exp_) * 1.5 / 200
                            f = FEE * 100 / PX[n]
                            ret = (V1 * (1 - hx) - f) / (V0 * (1 + he) + f) - 1
                            rows.append(dict(name=n, group=C.GROUP[n], T=T, tgt=tgt, call=call, wd=wd, H=H, bucket=b,
                                             ret_pre=(V1 / V0 - 1) * 100, ret=ret * 100, prem_pct=V0, atrp=ap * 100, iv=sig0))
M = pd.DataFrame(rows)
M.to_parquet(OUT / "model_rows.parquet")
MG = M.groupby(["group", "wd", "tgt", "H", "T", "bucket"]).agg(model_med=("ret", "median"), model_pre=("ret_pre", "median"), names=("name", "nunique")).reset_index()
MG.to_csv(OUT / "cells_model.csv", index=False, float_format="%.4g")
# agreement with real cells (Mon-variant model vs real median, cells with real n >= 30)
Rc = pd.read_csv(OUT / "cells_real.csv")
J = Rc[Rc.n >= 30].merge(MG[MG.wd == "Mon"], on=["group", "tgt", "H", "T", "bucket"])
J["gap"] = J.med - J.model_med
agree = J.groupby(["group", "bucket"]).gap.agg(med_abs=lambda s: s.abs().median(), med_signed="median", cells="size").reset_index()
agree.to_csv(OUT / "model_vs_real_agreement.csv", index=False, float_format="%.3g")
# row-wise constant-IV check on real exits
Lr = pd.read_parquet(OUT / "long_rows.parquet")
Lr = Lr[(Lr.fb == 0) & Lr.xmin.notna()].copy()
Ty = [Lb.t_years(d, int(m) + 1, e) for d, m, e in zip(Lr.xday, Lr.xmin, Lr.expiry)]
Lr["bs_x"] = Lb.bs_vec(Lr.Sx.values, Lr.K.values, np.array(Ty), Lr.iv.values, Lr.call.values)
Lr["bs_ret"] = (Lr.bs_x / Lr.ep - 1).clip(-1, 20) * 100
Lr["d"] = Lr.ret_pre - Lr.bs_ret
rw = Lr.groupby(["group", "H", "T"]).d.agg(med_signed="median", med_abs=lambda s: s.abs().median(), n="size").reset_index()
rw.to_csv(OUT / "rowwise_constIV_vs_real.csv", index=False, float_format="%.3g")
json.dump(dict(model_rows=len(M), model_cells=len(MG), agree_cells=len(J),
               overall_med_abs_gap=float(J.gap.abs().median()), overall_med_signed_gap=float(J.gap.median()),
               rowwise_med_signed=float(Lr.d.median()), rowwise_med_abs=float(Lr.d.abs().median()), rowwise_n=len(Lr)),
          open(OUT / "meta_model.json", "w"), indent=1)
print(open(OUT / "meta_model.json").read())
