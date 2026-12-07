"""Lane C panel: daily (decision at the close) panel for the 1,018 report names from Alpaca SIP daily bars (lane B's
fetch, split-adjusted; locked block 2024-11-01..2025-02-28 never requested), plus per-report earnings features.
Harness definitions (ATR14 simple mean, adv20, rvol, segments on > 7-day gaps, forward d1/d2/d3/d5 in atr_c).
Educational only - not financial advice.
python research/swarm_1207/C_earnings/build_panel.py  -> scratch C_earnings/cpanel.parquet, reports.parquet"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "harness"))
import swarmlib as S  # noqa: E402

OUT = S.SCR / "C_earnings"
OUT.mkdir(parents=True, exist_ok=True)
LOCK0, LOCK1 = "2024-11-01", "2025-02-28"
SRC = S.SCR / "B_swing/alp/daily.parquet"


def build():
    e = S.earnings()
    names = set(e.symbol)
    a = pd.read_parquet(SRC)
    a = a[a.symbol.isin(names | {"SPY", "QQQ"})]
    a = a[~((a.date >= LOCK0) & (a.date <= LOCK1))].sort_values(["symbol", "date"]).reset_index(drop=True)
    S.no_locked(a.date)
    g = a.groupby("symbol", sort=False)
    dt = pd.to_datetime(a.date)
    newseg = (g.date.shift(1).isna()) | ((dt - pd.to_datetime(g.date.shift(1))).dt.days > 7)
    a["seg"] = newseg.cumsum()
    G = a.groupby("seg", sort=False)
    a["pc"] = G.c.shift(1)
    tr = np.maximum(a.h, a.pc.fillna(a.h)) - np.minimum(a.l, a.pc.fillna(a.l))
    a["atr_c"] = tr.groupby(a.seg).transform(lambda s: s.rolling(14, min_periods=10).mean())
    a["atr"] = a.groupby("seg").atr_c.shift(1)
    a["dv"] = a.c * a.v
    a["adv20"] = a.groupby("seg").dv.transform(lambda s: s.shift(1).rolling(20, min_periods=10).mean())
    a["rvol"] = a.v / a.groupby("seg").v.transform(lambda s: s.shift(1).rolling(20, min_periods=10).mean())
    a["gap_pct"] = a.o / a.pc - 1
    a["ret_pct"] = a.c / a.pc - 1
    a["ret_atr"] = (a.c - a.pc) / a.atr
    rng = (a.h - a.l).replace(0, np.nan)
    a["clpos"] = (a.c - a.l) / rng
    a["range_atr"] = (a.h - a.l) / a.atr
    a["tod"] = 1600
    for k in (5, 20, 60):
        a[f"r{k}_pct"] = a.c / G.c.shift(k) - 1
    # 1-year return by calendar (close on or before date - 365d; across the locked gap the anchor can be stale <= 4 months)
    a["_d"] = dt
    anc = a[["symbol", "_d", "c"]].rename(columns={"_d": "_a", "c": "c_1y"}).sort_values("_a")
    q = a[["symbol", "_d"]].copy()
    q["_a"] = q._d - pd.Timedelta(days=365)
    q = q.reset_index().sort_values("_a")
    m = pd.merge_asof(q, anc, on="_a", by="symbol", direction="backward", tolerance=pd.Timedelta(days=130))
    a.loc[m["index"].to_numpy(), "r250"] = (a.c.to_numpy()[m["index"].to_numpy()] / m.c_1y.to_numpy()) - 1
    # 52-week closing high (rolling 250 rows, >= 200 rows)
    a["hi52"] = g.c.transform(lambda s: s.rolling(250, min_periods=200).max())
    # forward outcomes in atr_c, segment-safe
    G = a.groupby("seg", sort=False)
    for K in (1, 2, 3, 5):
        cK = G.c.shift(-K)
        a[f"f_d{K}_pct"] = cK / a.c - 1
        a[f"f_d{K}_atr"] = (cK - a.c) / a.atr_c
        hh = G.h.transform(lambda s: s[::-1].rolling(K, min_periods=K).max()[::-1].shift(-1))
        ll = G.l.transform(lambda s: s[::-1].rolling(K, min_periods=K).min()[::-1].shift(-1))
        hh = hh.where(cK.notna()); ll = ll.where(cK.notna())
        a[f"mfe_d{K}_atr"] = (hh - a.c) / a.atr_c
        a[f"mae_d{K}_atr"] = (ll - a.c) / a.atr_c
    spy = a[a.symbol == "SPY"][["date", "ret_pct", "r5_pct"]].rename(columns={"ret_pct": "spy_ret_pct", "r5_pct": "spy_r5_pct"})
    a = a.merge(spy, on="date", how="left")
    a["date"] = a.date.astype(str)
    a = a.drop(columns=["_d"])
    a["win"] = S.window_of(a.date)
    # FINRA short-volume ratio (published after each close)
    fs = []
    for y in range(2020, 2027):
        try:
            d = S.finra_short(y)
        except Exception as ex:  # noqa: BLE001
            print("finra", y, ex); continue
        d = d[d.symbol.isin(names)].groupby(["symbol", "date"], as_index=False)[["shortvolume", "totalvolume"]].sum()
        fs.append(d)
    fs = pd.concat(fs)
    fs["svr"] = fs.shortvolume / fs.totalvolume.replace(0, np.nan)
    a = a.merge(fs[["symbol", "date", "svr"]], on=["symbol", "date"], how="left")
    a = a.sort_values(["symbol", "date"]).reset_index(drop=True)
    return a, e


def reports(a, e):
    """one row per report: react row index, pre close, surprise, prior-beat counts, prior reactions, typical move."""
    a = a.reset_index(drop=True)
    key = pd.Series(a.index, index=pd.MultiIndex.from_arrays([a.symbol, a.date]))
    e = e[e.symbol.isin(set(a.symbol))].copy()
    # react_date may be a holiday: move to the next session the symbol traded
    sess = a[["symbol", "date"]].copy(); sess["_i"] = a.index
    sess["_d"] = pd.to_datetime(sess.date)
    e["_d"] = pd.to_datetime(e.react_date)
    e = e.sort_values("_d")
    m = pd.merge_asof(e, sess.sort_values("_d")[["symbol", "_d", "_i", "date"]].rename(columns={"date": "rdate"}),
                      on="_d", by="symbol", direction="forward", tolerance=pd.Timedelta(days=4))
    m = m.dropna(subset=["_i"]).copy()
    m["_i"] = m._i.astype(int)
    m = m[a.loc[m._i, "symbol"].to_numpy() == m.symbol.to_numpy()]
    seg = a.seg.to_numpy()
    i = m._i.to_numpy()
    ok = (i > 0) & (seg[np.maximum(i - 1, 0)] == seg[i])
    m = m[ok].copy(); i = m._i.to_numpy()
    m["pre_c"] = a.c.to_numpy()[i - 1]
    m["react_ret_pct"] = a.c.to_numpy()[i] / m.pre_c - 1
    m["react_atr"] = (a.c.to_numpy()[i] - m.pre_c) / a.atr.to_numpy()[i]
    m["react_rvol"] = a.rvol.to_numpy()[i]
    m["react_clpos"] = a.clpos.to_numpy()[i]
    m["react_spy"] = a.spy_ret_pct.to_numpy()[i]
    m["pre_svr"] = a.svr.to_numpy()[i - 1]
    m["pre_r20"] = a.r20_pct.to_numpy()[i - 1]
    m = m.sort_values(["symbol", "_d"]).reset_index(drop=True)
    m["beat"] = (m.surprise_pct > 0).astype(float).where(m.surprise_pct.notna())
    gg = m.groupby("symbol", sort=False)
    # prior 4 reports within ~15 months (locked-block reports are absent: earnings() dropped them)
    pb, pu, nprior, streak, typ = [], [], [], [], []
    for s, d in gg:
        dd = d._d.to_numpy(); bt = d.beat.to_numpy(); ru = d.react_ret_pct.to_numpy(); ra = np.abs(d.react_atr.to_numpy())
        for j in range(len(d)):
            lo = dd[j] - np.timedelta64(460, "D")
            idx = [k for k in range(max(0, j - 4), j) if dd[k] >= lo]
            b = bt[idx]; b = b[~np.isnan(b)]
            pb.append(np.nan if len(b) < 3 else float((b > 0).sum()))
            r = ru[idx]; r = r[~np.isnan(r)]
            pu.append(np.nan if len(r) < 3 else float((r > 0).sum()))
            nprior.append(len(b))
            # consecutive beats before this report (within 2 years)
            st = 0
            for k in range(j - 1, -1, -1):
                if dd[k] < dd[j] - np.timedelta64(800, "D") or not (bt[k] > 0):
                    break
                st += 1
            streak.append(st)
            idx8 = [k for k in range(max(0, j - 8), j) if dd[k] >= dd[j] - np.timedelta64(800, "D")]
            t = ra[idx8]; t = t[~np.isnan(t)]
            typ.append(np.nan if len(t) < 4 else float(np.median(t)))
    m["prior_beats4"] = pb; m["prior_up4"] = pu; m["n_prior"] = nprior; m["beat_streak_prior"] = streak; m["typ_move"] = typ
    keep = ["symbol", "react_date", "rdate", "_i", "session", "surprise_pct", "beat", "pre_c", "react_ret_pct", "react_atr",
            "react_rvol", "react_clpos", "react_spy", "pre_svr", "pre_r20", "prior_beats4", "prior_up4", "n_prior",
            "beat_streak_prior", "typ_move"]
    return m[keep]


if __name__ == "__main__":
    a, e = build()
    r = reports(a, e)
    a.to_parquet(OUT / "cpanel.parquet")
    r.to_parquet(OUT / "reports.parquet")
    print(a.shape, r.shape, a.groupby("win").size().to_dict(), r.assign(w=S.window_of(r.rdate)).groupby("w").size().to_dict())
