"""ROUND 6 FIT exploration, pass 2 (pass 1 = explore.py, stopped after 69 logged cells: ridge/HGB with an intercept
learned the FIT down-drift and leaned short; every cell lost 0.1-0.3R with gross -2..+1 bps). Internal walk-forward
as in explore.py (expanding by FIT month, months 1-2 training-only). Families:
  A  pooled ridge, target = forward mid return minus that date's mean (no drift), no intercept; thr books LS
  B  cross-sectional: features z-scored across the 30 stocks at each minute, target demeaned across stocks;
     balanced book every 15 min, top 3 long / bottom 3 short
  C  SPY / QQQ traded on their own order flow (ridge, own features), thr books LS
  E  brackets on the best A cell by FIT walk-forward: target +k sigma_h, stop -k sigma_h (bid/ask extremes of each
     minute; stop filled at the stop level minus LR8 stop slippage max($0.02, 4 bps); target at the limit), time exit h
Every cell is logged to out/configs_fit.jsonl. FIT only. Educational only - not financial advice."""
import json, sys, itertools, math
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.linear_model import Ridge
sys.path.insert(0, str(Path(__file__).parent))
import r6lib as L
from explore import book_balanced

HERE = Path(__file__).parent
FSETS = {"flow4": ["ofi5", "tsi5", "qimb5", "micro"],
         "flow7": ["ofi1", "ofi5", "ofi15", "tsi5", "qimb", "micro", "spy_ofi5"],
         "flow10": ["ofi1", "ofi5", "ofi15", "tsi1", "tsi5", "qimb", "micro", "sprst", "vburst", "spy_ofi5"],
         "flowret9": ["ofi1", "ofi5", "ofi15", "tsi5", "qimb", "micro", "spy_ofi5", "ret5", "ret15"]}
OWN = ["ofi1", "ofi5", "ofi15", "tsi1", "tsi5", "qimb", "micro", "ret5", "ret15"]
LOG = open(HERE / "out/configs_fit.jsonl", "a")
KEYS = ("fam", "fs", "h", "q", "book", "n", "r", "t", "gross_bps", "spread_bps", "cost_bps", "net_bps", "green_days")


def log(s):
    LOG.write(json.dumps({k: s.get(k) for k in KEYS}) + "\n"); LOG.flush()


def wf(df, feats, h, ycol, qs=(0.98, 0.995)):
    months = sorted(df.date.str[:7].unique()); preds = []; thr = {}
    for i in range(2, len(months)):
        tr = df[df.date.str[:7].isin(months[:i]) & np.isfinite(df[ycol])]
        te = df[df.date.str[:7] == months[i]]
        X = tr[feats].astype(float).fillna(0).clip(-10, 10); mu, sd = X.mean(), X.std().replace(0, 1)
        y = tr[ycol].clip(*np.nanpercentile(tr[ycol], [1, 99]))
        m = Ridge(alpha=10.0, fit_intercept=False).fit((X - mu) / sd, y - y.mean())
        p_tr = m.predict((X - mu) / sd)
        thr[months[i]] = np.quantile(np.abs(p_tr), qs)
        preds.append(pd.Series(m.predict((te[feats].astype(float).fillna(0).clip(-10, 10) - mu) / sd), index=te.index))
    return pd.concat(preds), thr


def thr_books(te, pred, thr, h, fam, fs, qs=("q98", "q995")):
    days = sorted(te.date.unique()); out = []
    for qi, q in enumerate(qs):
        t = te.date.str[:7].map({k: v[qi] for k, v in thr.items()}).to_numpy()
        T = L.select(te, pred.to_numpy() / t, 1.0, h)
        s = L.dstats(T, days); s.update(fam=fam, fs=fs, h=h, q=q, book="thr"); log(s); out.append(s)
    return out


def bracket(te, pred, thr, h, k, A_cache):
    """bracket exits on the thr-book entries (q98): from the raw 1-minute bid/ask extremes in A_cache."""
    t = te.date.str[:7].map({kk: v[0] for kk, v in thr.items()}).to_numpy()
    T0 = L.select(te, pred.to_numpy() / t, 1.0, h)
    if not len(T0):
        return None
    days, syms, A = A_cache
    di = {d: i for i, d in enumerate(days)}; si = {s: i for i, s in enumerate(syms)}
    from tick import COLS
    C = {c: i for i, c in enumerate(COLS)}
    rows = te.set_index(["date", "sym", "m"])
    net = []; gross = []; spr = []; cost = []; ws = []
    for r in T0.itertuples():
        a = A[di[r.date], si[r.sym]]; m0 = r.m + 1
        b0, a0 = a[m0, C["q1_bid"]], a[m0, C["q1_ask"]]; mid0 = (a0 + b0) / 2
        sig = rows.loc[(r.date, r.sym, r.m), "sig1"]; w = L.width(np.array([sig]), h)[0]
        dist = k * w / 2 / 1e4 * mid0            # target / stop distance in $ (w = 2 sigma_h -> k sigma_h)
        if r.side > 0:
            ent = a0; tgt = ent + dist; stp = ent - dist
        else:
            ent = b0; tgt = ent - dist; stp = ent + dist
        ex = None; kind = 0
        for mm in range(m0, min(m0 + h, 389) + 1):
            if mm == m0:
                continue
            bmax, bmin, amax, amin = a[mm, C["bid_max"]], a[mm, C["bid_min"]], a[mm, C["ask_max"]], a[mm, C["ask_min"]]
            if r.side > 0:
                if bmin <= stp:
                    ex = stp - max(0.02, 4e-4 * stp); kind = 1; break
                if bmax >= tgt:
                    ex = tgt; kind = 2; break
            else:
                if amax >= stp:
                    ex = stp + max(0.02, 4e-4 * stp); kind = 1; break
                if amin <= tgt:
                    ex = tgt; kind = 2; break
        if ex is None:
            me = min(m0 + h, 389); ex = a[me, C["q1_bid"]] if r.side > 0 else a[me, C["q1_ask"]]
        pnl = r.side * (ex - ent) / ent * 1e4
        midx = r.side * ((ex - ent) / ent * 1e4)
        c = L.nonspread(np.array([mid0]), np.array([dist / mid0 * 1e4]), np.array([r.side]))[0] - (1.0 if kind == 1 else 0.0)
        net.append(pnl - c); gross.append(r.gross); spr.append(r.spread); cost.append(c); ws.append(dist / mid0 * 1e4)
    T = T0.copy(); T["net"] = net; T["cost"] = cost; T["w"] = ws; T["R"] = T.net / T.w; T["net_lr8"] = T.net
    return T


if __name__ == "__main__":
    df = pd.read_parquet(sys.argv[1]); assert not df.date.between("2024-11-01", "2025-02-28").any()
    st = df[df.ctx == 0].copy(); ix = df[df.ctx == 1].copy()
    res = []; best = None
    # A: pooled ridge, drift removed
    for h in L.HOLDS:
        st[f"y{h}"] = st[f"g{h}"] - st.groupby("date")[f"g{h}"].transform("mean")
        for fs, feats in FSETS.items():
            pred, thr = wf(st, feats, h, f"y{h}")
            te = st.loc[pred.index]
            for s in thr_books(te, pred, thr, h, "A", fs):
                res.append(s)
                if s.get("t") is not None and (best is None or s["t"] > best[0]["t"]):
                    best = (s, fs, h, pred, thr, te)
            print("A", fs, h, [round(x.get("r", np.nan), 3) for x in res[-2:]], flush=True)
    # B: cross-sectional balanced
    for h in (15, 30, 60):
        st[f"x{h}"] = st[f"g{h}"] - st.groupby(["date", "m"])[f"g{h}"].transform("mean")
        for fs, feats in FSETS.items():
            cs = st.copy()
            for f in feats:
                if f != "spy_ofi5":
                    g = cs.groupby(["date", "m"])[f]
                    cs[f] = (cs[f] - g.transform("mean")) / g.transform("std").replace(0, 1)
            f2 = [f for f in feats if f != "spy_ofi5"]
            pred, thr = wf(cs, f2, h, f"x{h}")
            te = cs.loc[pred.index]
            T = book_balanced(te, pred.to_numpy(), h, 15, 3)
            s = L.dstats(T, sorted(te.date.unique())); s.update(fam="B", fs=fs, h=h, q="bal15x3", book="bal"); log(s); res.append(s)
            print("B", fs, h, round(s.get("r", np.nan), 3), flush=True)
    # C: SPY / QQQ on own flow
    for h in L.HOLDS:
        ix[f"y{h}"] = ix[f"g{h}"]
        pred, thr = wf(ix, OWN, h, f"y{h}", qs=(0.90, 0.98))
        te = ix.loc[pred.index]
        for s in thr_books(te, pred, thr, h, "C", "own9", qs=("q90", "q98")):
            res.append(s)
        print("C", h, [round(x.get("r", np.nan), 3) for x in res[-2:]], flush=True)
    # E: brackets on the best A cell
    sys.path.insert(0, str(HERE)); import build
    s0, fs, h, pred, thr, te = best
    A_cache = build.load(sys.argv[2], "FIT")
    for k in (1.0, 2.0):
        T = bracket(te, pred, thr, h, k, A_cache)
        s = L.dstats(T, sorted(te.date.unique())); s.update(fam="E", fs=fs, h=h, q=f"q98_br{k}", book="bracket"); log(s); res.append(s)
        print("E", fs, h, k, round(s.get("r", np.nan), 3), flush=True)
    o = pd.DataFrame(res); o.to_csv(HERE / "out/explore2_fit.csv", index=False)
    cols = ["fam", "fs", "h", "q", "n", "tpd", "gross_bps", "spread_bps", "cost_bps", "net_bps", "net_lr8_bps", "r", "t", "green_days", "green_weeks"]
    pd.set_option("display.width", 250)
    print(o[cols].sort_values("t", ascending=False).round(3).to_string(index=False))
