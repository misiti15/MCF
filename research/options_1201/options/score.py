"""Score the 22 pre-registered option configs (PREREG.md). Educational only - not financial advice.
Usage (repo root): python research/options_1201/options/score.py <scratch_dir>
Reads <scratch>/{events,legs,u15,ud}.parquet. Writes results.csv, bs_check.csv, trades.csv.gz, results.json here."""
import datetime as dt
import json
import math
import sys
from statistics import NormalDist

import numpy as np
import pandas as pd

sys.path.insert(0, "research/options_1201/data")
import optdata as od  # noqa: E402

OUT = "research/options_1201/options/"
NY = "America/New_York"
ETF = {"SPY", "QQQ", "IWM"}
RATIO = dict(SPY=1.25, QQQ=1.18, IWM=1.15, AAPL=1.11, MSFT=1.18, NVDA=1.02)
CONFIGS = [  # id, hz, structure, target(s), dte, exit, ivf
    (1, "H2", "call", 0.70, 7, "fixed", False), (2, "H2", "call", 0.50, 7, "fixed", False),
    (3, "H2", "call", 0.30, 7, "fixed", False), (4, "H2", "call", 0.70, 14, "fixed", False),
    (5, "H2", "call", 0.50, 14, "fixed", False), (6, "H2", "call", 0.30, 14, "fixed", False),
    (7, "H2", "spread", None, 7, "fixed", False), (8, "H2", "spread", None, 14, "fixed", False),
    (9, "H2", "call", 0.50, 14, "tpsl", False), (10, "H2", "spread", None, 14, "tpsl", False),
    (11, "H2", "call", 0.50, 14, "fixed", True),
    (12, "H5", "call", 0.70, 21, "fixed", False), (13, "H5", "call", 0.50, 21, "fixed", False),
    (14, "H5", "call", 0.30, 21, "fixed", False), (15, "H5", "call", 0.70, 40, "fixed", False),
    (16, "H5", "call", 0.50, 40, "fixed", False), (17, "H5", "call", 0.30, 40, "fixed", False),
    (18, "H5", "spread", None, 21, "fixed", False), (19, "H5", "spread", None, 40, "fixed", False),
    (20, "H5", "call", 0.50, 40, "tpsl", False), (21, "H5", "spread", None, 40, "tpsl", False),
    (22, "H5", "call", 0.50, 40, "fixed", True),
]


def label(c):
    _, hz, st, tg, dte, ex, ivf = c
    s = f"{'1-2d' if hz == 'H2' else '3-7d'} " + (f"call d{tg:.2f}" if st == "call" else "spread .65/.30") + f" {dte}DTE"
    return s + (" +50/-50" if ex == "tpsl" else "") + (" IV-filter" if ivf else "")


def T_years(ts, exp):
    return max((pd.Timestamp(f"{exp} 16:00", tz=NY) - ts).total_seconds(), 60) / (365.0 * 86400)


def price_path(leg, ugrid):
    """Value of one contract on every 15-min grid point from entry to exit (vwap if traded, else BS at last IV)."""
    traded = {pd.Timestamp(k).tz_convert(NY): v for k, v in json.loads(leg.path).items()}
    K, exp, iv = leg.K, leg.expiry, leg.iv_in
    vals, real = [], []
    for t, s in ugrid.items():
        T = T_years(t, exp)
        if t in traded:
            v = traded[t]
            iv2 = od.implied_vol(v, s, K, T)
            if iv2 == iv2 and iv2 > 0.02:
                iv = iv2
            vals.append(v); real.append(True)
        else:
            vals.append(od.bs_price(s, K, T, iv)); real.append(False)
    return np.array(vals), np.array(real)


def rv20(ud):
    out = {}
    for sym, g in ud.sort_values("date").groupby("symbol"):
        lr = np.log(g.close).diff()
        out.update({(sym, d): v for d, v in zip(g.date, lr.rolling(20).std() * math.sqrt(252))})
    return out


def trade_ret(legs_info, exit_rule):
    """legs_info: list of (sign, values, dte_in_days, dte_out_days_series)."""
    v = sum(sg * vals for sg, vals, _, _ in legs_info)
    entry = v[0]
    if entry <= 0:
        return None
    k = len(v) - 1
    if exit_rule == "tpsl":
        hit = np.where((v[1:] >= 1.5 * entry) | (v[1:] <= 0.5 * entry))[0]
        if len(hit):
            k = hit[0] + 1
    cost = 0.0
    for sg, vals, d_in, d_out in legs_info:
        cost += vals[0] * od.spread_pct(LEG_U[0], d_in) / 200 + vals[k] * od.spread_pct(LEG_U[0], d_out[k]) / 200 + 0.001
    return (v[k] - entry - cost) / entry, k


LEG_U = [None]


def main(scr):
    ev = pd.read_parquet(f"{scr}/events.parquet")
    legs = pd.read_parquet(f"{scr}/legs.parquet")
    u15 = pd.read_parquet(f"{scr}/u15.parquet")
    u15["date"] = u15.t.dt.strftime("%Y-%m-%d")
    ud = pd.read_parquet(f"{scr}/ud.parquet")
    rv = rv20(ud)
    ug = {k: g.set_index("t").vwap for k, g in u15.groupby("symbol")}
    errs = legs[legs.err != ""].err.str[:20].value_counts()
    legs = legs[legs.err == ""]
    rows = []
    for e in ev[ev.real].itertuples():
        L = legs[legs.eid == e.eid]
        if L.empty:
            continue
        LEG_U[0] = e.symbol
        s = ug[e.symbol]
        t0 = pd.Timestamp(f"{e.date} 15:45", tz=NY)
        t1 = pd.Timestamp(f"{e.exit} 15:45", tz=NY)
        grid = s[(s.index >= t0) & (s.index <= t1)]
        if grid.index[0] != t0 or grid.index[-1] != t1:
            continue
        s_in, s_out = grid.iloc[0], grid.iloc[-1]
        stock = (s_out - s_in - 0.02 - 1e-4 * (s_in + s_out)) / s_in
        rvv = rv.get((e.symbol, e.date), np.nan)
        cache = {}
        for c in CONFIGS:
            cid, hz, st, tg, dte, ex, ivf = c
            if hz != e.hz:
                continue
            Ld = L[L.dte == dte].set_index("target")
            if Ld.empty:
                continue
            def get(t):
                if (dte, t) not in cache:
                    lg = Ld.loc[t]
                    vals, real = price_path(lg, grid)
                    exp = dt.date.fromisoformat(lg.expiry)
                    dout = np.array([(exp - ts.date()).days for ts in grid.index])
                    cache[(dte, t)] = (vals, real, (exp - dt.date.fromisoformat(e.date)).days, dout, lg)
                return cache[(dte, t)]
            if st == "call":
                vals, real, din, dout, lg = get(tg)
                info = [(1, vals, din, dout)]
                fb = (not real[-1]) or lg.fb_in
                same = False
            else:
                a, b = get(0.65), get(0.30)
                same = a[4].sym == b[4].sym
                info = [(1, a[0], a[2], a[3]), (-1, b[0], b[2], b[3])]
                fb = (not a[1][-1]) or (not b[1][-1]) or a[4].fb_in or b[4].fb_in
            if same:
                continue
            r = trade_ret(info, ex)
            if r is None:
                continue
            ivr = get(0.50)[4].iv_in / rvv if rvv == rvv and rvv > 0 else np.nan
            rows.append(dict(cid=cid, eid=e.eid, kind=e.kind, symbol=e.symbol, date=e.date, split=e.split, c6=e.c6,
                             ret=r[0], exit_bar=r[1], nbar=len(grid) - 1, fallback=bool(fb), stock=stock, ivrv=ivr,
                             delta=get(tg)[4].delta_in if st == "call" else np.nan))
    tr = pd.DataFrame(rows)
    # IV filter: threshold = FIT median of IV/RV20 per name (signal + control entries), per config's horizon/DTE
    for cid in (11, 22):
        base = 5 if cid == 11 else 16
        b = tr[tr.cid == base].copy()
        thr = b[b.split == "FIT"].groupby("symbol").ivrv.median()
        b = b[b.ivrv <= b.symbol.map(thr)]
        tr = pd.concat([tr[tr.cid != cid], b.assign(cid=cid)])
    tr.to_csv(OUT + "trades.csv.gz", index=False, float_format="%.5f")
    res = summarize(tr)
    res.to_csv(OUT + "results.csv", index=False, float_format="%.4f")
    bs = bs_check(ev, ug, rv)
    bs.to_csv(OUT + "bs_check.csv", index=False, float_format="%.4f")
    json.dump(dict(fetch_errors=errs.to_dict(), n_trades=len(tr)), open(OUT + "results.json", "w"), indent=1)
    print(errs)
    pd.set_option("display.width", 250)
    print(res[res.split == "ALL"].to_string())


def wk(dates):
    return pd.to_datetime(dates).dt.strftime("%G-%V").values


def cl_se(x, w):
    x = np.asarray(x, float); n = len(x)
    if n < 3:
        return np.nan
    g = pd.Series(x - x.mean()).groupby(w).sum()
    return math.sqrt((g ** 2).sum()) / n


def stats(t):
    if len(t) == 0:
        return dict(n=0)
    w = wk(t.date)
    wsum = t.groupby(w).ret.sum()
    tot = t.ret.sum()
    return dict(n=len(t), mean=t.ret.mean(), median=t.ret.median(), win=(t.ret > 0).mean(), worst=t.ret.min(),
                best=t.ret.max(), per100=100 * t.ret.mean(), se=cl_se(t.ret, w), stock=t.stock.mean(),
                best_week_share=(wsum.max() / tot) if tot > 0 else np.nan, fallback=t.fallback.mean(),
                names_pos=int((t.groupby("symbol").ret.mean() > 0).sum()), names=t.symbol.nunique(),
                tp_or_sl=(t.exit_bar < t.nbar).mean())


def summarize(tr):
    out = []
    for c in CONFIGS:
        cid = c[0]
        t = tr[tr.cid == cid]
        for sp in ["T2", "FIT", "CHECK", "T2+FIT", "ALL", "C6only", "ETFonly"]:
            if sp == "ALL":
                g = t
            elif sp == "T2+FIT":
                g = t[t.split.isin(["T2", "FIT"])]
            elif sp == "C6only":
                g = t[(t.kind == "ctl") | t.c6]
            elif sp == "ETFonly":
                g = t[t.symbol.isin(ETF)]
            else:
                g = t[t.split == sp]
            S, C = stats(g[g.kind == "sig"]), stats(g[g.kind == "ctl"])
            row = dict(cid=cid, config=label(c), split=sp)
            row.update({f"sig_{k}": v for k, v in S.items()})
            row.update({f"ctl_{k}": v for k, v in C.items() if k in ("n", "mean", "median", "win", "worst", "stock", "se")})
            if S.get("n", 0) > 2 and C.get("n", 0) > 2:
                row["gap"] = S["mean"] - C["mean"]
                row["gap_t"] = row["gap"] / math.sqrt(S["se"] ** 2 + C["se"] ** 2)
            out.append(row)
    res = pd.DataFrame(out)
    verdict = {}
    for cid, g in res.groupby("cid"):
        a = g.set_index("split")
        al = a.loc["ALL"]
        ok = (al.sig_mean > 0 and al.gap > 0 and a.loc["CHECK"].get("gap", -1) > 0 and a.loc["T2+FIT"].get("gap", -1) > 0
              and (al.sig_best_week_share < 0.5 if al.sig_best_week_share == al.sig_best_week_share else False))
        verdict[cid] = "STRONG" if ok and al.gap_t >= 2.84 else "WORKS(weak)" if ok else "FAIL"
    res["verdict"] = res.cid.map(verdict)
    return res


def bs_check(ev, ug, rv):
    """Secondary: Black-Scholes model, sigma = RV20 x name ratio x {0.8,1,1.2}, strike set at the target delta."""
    sys.path.insert(0, "research/options_1201/options")
    from fetch_opts import expiry
    cal = sorted({d for s in ug.values() for d in s.index.strftime("%Y-%m-%d")})
    calset = set(cal)
    nd = NormalDist()
    rows = []
    for e in ev.itertuples():
        s = ug[e.symbol]
        t0 = pd.Timestamp(f"{e.date} 15:45", tz=NY); t1 = pd.Timestamp(f"{e.exit} 15:45", tz=NY)
        if t0 not in s.index or t1 not in s.index:
            continue
        S0, S1 = s[t0], s[t1]
        r20 = rv.get((e.symbol, e.date), np.nan)
        if not r20 == r20:
            continue
        for c in CONFIGS:
            cid, hz, st, tg, dte, ex, ivf = c
            if hz != e.hz or ex != "fixed" or ivf:
                continue
            exp = expiry(e.date, e.exit, dte, calset)
            T0, T1 = T_years(t0, exp), T_years(t1, exp)
            din, dout = (exp - dt.date.fromisoformat(e.date)).days, (exp - dt.date.fromisoformat(e.exit)).days
            for m in (0.8, 1.0, 1.2):
                sig = r20 * RATIO.get(e.symbol, 1.15) * m
                def K(d):
                    return S0 * math.exp(-nd.inv_cdf(d) * sig * math.sqrt(T0) + (0.04 + sig * sig / 2) * T0)
                legs = [(1, K(tg))] if st == "call" else [(1, K(0.65)), (-1, K(0.30))]
                p0 = sum(sg * od.bs_price(S0, k, T0, sig) for sg, k in legs)
                p1 = sum(sg * od.bs_price(S1, k, T1, sig) for sg, k in legs)
                cost = sum(od.bs_price(S0, k, T0, sig) * od.spread_pct(e.symbol, din) / 200 +
                           od.bs_price(S1, k, T1, sig) * od.spread_pct(e.symbol, dout) / 200 + 0.001 for _, k in legs)
                rows.append(dict(cid=cid, kind=e.kind, era="real" if e.real else "T2a", m=m, ret=(p1 - p0 - cost) / p0))
    b = pd.DataFrame(rows)
    return b.groupby(["cid", "era", "m", "kind"]).ret.agg(["size", "mean", "median"]).reset_index()


if __name__ == "__main__":
    main(sys.argv[1])
