"""MECHPLATEAU: build POP-M rows (setup, k) with forward targets and predictors (i) own live, (ii) own FASTSIG,
(iii) mechanism posterior (with shadow), (iii-L) live-only, (iii-T) token model. Educational only - not financial
advice. Research only."""
import glob
import json
import math
import sys
import time

import numpy as np
import pandas as pd

import mech as M

FV = M.FV
WF = FV / "r3/walkfwd"
KS = [0, 1, 3, 5]


def fastsig_lots():
    p = M.HERE / "data/wf_fastsig_lots.parquet"
    if p.exists():
        return pd.read_parquet(p)
    sys.path.insert(0, str(M.HERE))
    import fs_post as FP
    P = FP.lots_from_runs(WF / "runs")
    P["r"] = P.r - FP.CONST                  # P1
    st = pd.DataFrame([json.load(open(f)) for f in glob.glob(str(WF / "runs/*/20*/*.stats.json"))])
    st = st[st.enabled.fillna(False).astype(bool)]
    P = P.merge(st[["setup", "account", "day", "kind"]].rename(columns={"day": "date"}), on=["setup", "account", "date"], how="left")
    P = P[["setup", "symbol", "side", "date", "r", "account", "kind"]]
    P.to_parquet(p)
    st[["setup", "account", "day", "kind"]].to_parquet(M.HERE / "data/wf_fastsig_cover.parquet")
    return P


def main():
    t0 = time.time()
    L, Sh, side = M.load()
    first = L.groupby("setup").date.min()
    popM = sorted(first[(first >= "2026-10-27") & (first <= "2026-12-17")].index)
    days_all = sorted(set(L.date))
    FS = fastsig_lots()
    FSc = pd.read_parquet(M.HERE / "data/wf_fastsig_cover.parquet")
    rows = []
    for s in popM:
        ls = L[L.setup == s]
        sd = sorted(ls.date.unique())
        for k in KS:
            if k == 0:
                D = max(d for d in days_all if d < sd[0])
            elif len(sd) >= k:
                D = sd[k - 1]
            else:
                continue
            later = ls[ls.date > D]
            jg = M.rec(later)
            full = M.rec(ls)
            judged = jg["G"] >= 3 and jg["n"] >= 5
            fr_exit = (full["G"] >= 15 and full["n"] >= 30 and full["avg"] <= 0 and (full["wo"] <= 0 if np.isfinite(full["wo"]) else True)
                       and (full["t_day"] <= -1.5 if np.isfinite(full["t_day"]) else False))
            own = ls[ls.date <= D]
            oy, ose, _ = M.summ(own.assign(w=1.0)) if len(own) else (np.nan, np.nan, 0)
            if len(own):
                _dd = own.groupby("date").r.agg(["count", "sum"]); _n = _dd["count"].sum(); _mu = _dd["sum"].sum() / _n
                ose0 = max(math.sqrt(((_dd["sum"] - _dd["count"] * _mu) ** 2).sum()) / _n if len(_dd) > 1 else 0.1, 0.05)
            else:
                ose0 = np.nan
            fs = FS[(FS.setup == s) & (FS.date <= D)]
            fc = FSc[(FSc.setup == s) & (FSc.day <= D)]
            fy, fse, _ = M.summ(fs.assign(w=1.0)) if len(fs) >= 3 else (np.nan, np.nan, 0)
            rows.append(dict(setup=s, k=k, D=D, gen=s.startswith("GEN"), fam=M.VL.fam(s), side=side[s],
                             mech=M.mech_key(s, side[s]), parent=M.root(s), first_live=sd[0],
                             judged=judged, j_n=jg["n"], j_G=jg["G"], j_avg=jg["avg"], j_wo=jg["wo"],
                             j_best_share=jg["best_share"], j_tday=jg["t_day"], j_shrunk=jg["shrunk"], j_tot=jg["tot"],
                             j_slots=jg["slots"], T1=(jg["wo"] > 0) if judged and np.isfinite(jg["wo"]) else (False if judged else None),
                             T2=bool(jg["shrunk"] > 0) if judged else None, T3_keep=not fr_exit,
                             own_n=len(own), own_y=oy, own_se=ose, own_se0=ose0,
                             fs_n=len(fs), fs_sessions=int(fc.day.nunique()), fs_y=fy, fs_se=fse))
    R = pd.DataFrame(rows)
    # mechanism posteriors per unique D
    out = {"iii": [], "iiiL": [], "iiiT": []}
    for D, g in R.groupby("D"):
        for var, src in (("iii", pd.concat([L, Sh[Sh.date <= D]])), ("iiiL", L)):
            x = src[src.date <= D]
            S = []
            for s, gg in x.groupby("setup"):
                y, v_se, W = M.summ(gg)
                if not np.isfinite(y):
                    continue
                sd_ = side.get(s, "long")
                S.append(dict(setup=s, y=y, v=v_se ** 2, side=sd_, fam=M.VL.fam(s), mech=M.mech_key(s, sd_),
                              parent=M.root(s), tok=M.tokens(s, sd_)))
            S = pd.DataFrame(S)
            H = M.Hier(S)
            for r in g.itertuples():
                pth = (r.side, r.fam, r.mech, r.parent)
                m, Vth, Vp = H.predict(pth, exclude=r.setup)
                # own record (k >= 1) combined; the hierarchy excluded s itself
                if r.k >= 1 and np.isfinite(r.own_y):
                    m2, V2 = M.comb([(m, Vp), (r.own_y, r.own_se ** 2)])
                else:
                    m2, V2 = m, Vp
                out[var].append(dict(idx=r.Index, m=m2, s=math.sqrt(V2), m_prior=m, s_prior=math.sqrt(Vp),
                                     tau2=json.dumps({str(k_): round(v_, 5) for k_, v_ in H.tau2.items()})))
                if var == "iii":
                    SS = S[S.setup != r.setup]
                    mt, Vt = M.token_model(SS, M.tokens(r.setup, r.side))
                    if r.k >= 1 and np.isfinite(r.own_y):
                        mt, Vt = M.comb([(mt, Vt), (r.own_y, r.own_se ** 2)])
                    out["iiiT"].append(dict(idx=r.Index, m=mt, s=math.sqrt(Vt)))
        print(D, len(g), round(time.time() - t0), flush=True)
    for var, lst in out.items():
        o = pd.DataFrame(lst).set_index("idx").sort_index()
        R[f"{var}_m"] = o.m; R[f"{var}_s"] = o.s
        if "m_prior" in o:
            R[f"{var}_prior_m"] = o.m_prior; R[f"{var}_prior_s"] = o.s_prior; R[f"{var}_tau2"] = o.tau2
    # (i) own live, (ii) own FASTSIG
    R["i_m"] = R.own_y; R["i_s"] = R.own_se
    R["i0_m"] = R.own_y; R["i0_s"] = R.own_se0
    tr = np.where(R.gen, M.TAU_REP[True], M.TAU_REP[False])
    R["ii_m"] = R.fs_y; R["ii_s"] = np.sqrt(R.fs_se ** 2 + tr ** 2)
    R.to_parquet(M.HERE / "rowsM.parquet")
    print(R.groupby("k").agg(rows=("setup", "size"), judged=("judged", "sum"), T1=("T1", lambda x: np.nanmean([v for v in x if v is not None]))))
    print("done", round(time.time() - t0))


if __name__ == "__main__":
    main()
