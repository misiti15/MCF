"""Parts 1.2, 2 and 3 scoring on E1 (2-year backtest 2024-10-01..2026-10-08, locked block never read; live-era lab
replay 2026-10-09..2026-12-03). One walk for every pre-registered variant + the two matched controls.
Usage: cwd = engine root; WB_CODE=... WBT=... python diag.py POOLDIR OUTDIR. Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import engine as G
from robust_stats import rstats

SEED = 20261208
CHECK_LO = "2026-11-18"
V = {  # pre-registered (PREREG.md): diagnostics + the two copies
    "PARENT": {},
    "LOO_c1": {"use": ("c2", "c3", "c4")}, "LOO_c2": {"use": ("c1", "c3", "c4")},
    "LOO_c3": {"use": ("c1", "c2", "c4")}, "LOO_c4": {"use": ("c1", "c2", "c3")},
    "LOO_win": {"w": (950, 1500)},
    "EXIT_hold": {"geom": "hold"}, "EXIT_t1s1": {"geom": "t1s1"},
    "WB1": {"use": ("c1", "c3", "c4")},          # = drop C2 (same hit set as LOO_c2, scored as the copy)
    "WB2": {"c4": 0.781},
}
COMP = {"LOO_c1": ("c1", lambda x: x.breadth_open < 0.35), "LOO_c2": ("c2", lambda x: x.macd_hist >= np.float32(0.079)),
        "LOO_c3": ("c3", lambda x: x.or_high_dist_atr <= np.float32(-0.38)), "LOO_c4": ("c4", lambda x: x.upper_wick >= np.float32(0.71)),
        "LOO_win": ("window 13:00-15:00", lambda x: x.tod >= 1300)}


def controls(p, par):
    rng = np.random.default_rng(SEED)
    el = p[G.eligible(p)]
    by_dt = el.groupby(["date", "tod"]).indices
    rows_min, rows_name = [], []
    pm = el[(el.tod >= 1300) & (el.breadth_open < 0.35)]
    by_sd = pm.groupby(["symbol", "date"]).indices
    for mid, r in par.iterrows():
        ix = by_dt.get((r.date, r.tod), [])
        ix = [i for i in ix if el.symbol.iat[i] != r.symbol]
        if ix:
            pick = rng.choice(ix, size=min(5, len(ix)), replace=False)
            rows_min.append(el.iloc[pick].assign(mid=mid))
        ix = [i for i in by_sd.get((r.symbol, r.date), []) if pm.tod.iat[i] != r.tod]
        if ix:
            pick = rng.choice(ix, size=min(3, len(ix)), replace=False)
            rows_name.append(pm.iloc[pick].assign(mid=mid))
    cm = G.exits(pd.concat(rows_min, ignore_index=True), "holdtr").assign(var="C_MIN")
    cn = G.exits(pd.concat(rows_name, ignore_index=True), "holdtr").assign(var="C_NAME")
    return cm, cn


def split3(t, f, dt):
    """all / non-DA / DA"""
    t = t.assign(dt=t.date.map(dt).fillna("NA"))
    return {"all": f(t), "nonDA": f(t[t.dt != "DA"]), "DA": f(t[t.dt == "DA"])}


def main(pdir, outdir):
    out = Path(outdir); out.mkdir(parents=True, exist_ok=True)
    p = G.load_pool(pdir)
    el = G.eligible(p)
    T = []
    for k, ch in V.items():
        e = G.entries(p, dict(G.PARENT, **ch))
        T.append(e.assign(var=k))
    par = T[0][G.eligible(T[0]).to_numpy()].copy()
    par["mid"] = np.arange(len(par))
    T[0] = par
    cm, cn = controls(p, par.set_index("mid"))
    T += [cm, cn]
    T = pd.concat(T, ignore_index=True)
    print("to walk", T.groupby("var").size().to_dict(), flush=True)
    W = G.run(T)
    W.to_parquet(out / "walked.parquet")
    trade = G.book(W, G.TRADE)
    booked = G.book(W[W["var"].isin(["PARENT", "WB1", "WB2"])], G.BOOKED)
    trade.to_parquet(out / "trade.parquet"); booked.to_parquet(out / "booked.parquet")
    spy = G.spy_pm(sorted(W.date.unique()))
    dt = dict(zip(spy.index, G.daytype(spy.to_numpy())))
    json.dump({"spy_pm": spy.round(3).to_dict(), "daytype": dt}, open(out / "daytype.json", "w"))
    print("done", len(W), len(trade), len(booked))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
