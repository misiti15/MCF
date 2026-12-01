"""EDGE_12DAY scoring (frozen rules in PREREG.md). Educational only - not financial advice.
Usage (repo root): python research/options_1201/edge_12day/study.py <daily.parquet>  -> results.json, trades.csv.gz"""
import json
import math
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "research/options_1201/edge_12day")
from fetch import ETFS, STOCKS  # noqa: E402

OUT = "research/options_1201/edge_12day/"
LOCK = ("2024-11-01", "2025-02-28")
INDEX = ["SPY", "QQQ", "IWM", "DIA"]
SPLITS = ["EARLY", "T2", "FIT", "CHECK"]


def split(d):
    if "2016-01-01" <= d <= "2022-12-31":
        return "EARLY"
    if "2023-01-01" <= d <= "2024-09-30":
        return "T2"
    if ("2024-10-01" <= d <= "2024-10-31") or ("2025-03-01" <= d <= "2025-09-30"):
        return "FIT"
    if "2025-10-01" <= d <= "2026-11-27":
        return "CHECK"
    return "none"


def rsi_wilder(c, n=2):
    d = c.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    return 100 - 100 / (1 + up / dn.replace(0, np.nan))


def features(g):
    g = g.sort_values("date").reset_index(drop=True)
    c, h, l, o, v = g.close, g.high, g.low, g.open, g.volume
    tr = pd.concat([h - l, (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
    g["atr"] = tr.rolling(14).mean()
    g["sma50"] = c.rolling(50).mean()
    g["rsi2"] = rsi_wilder(c, 2)
    g["hh10"] = h.rolling(10).max()
    g["max20"] = c.shift().rolling(20).max()
    g["vavg20"] = v.shift().rolling(20).mean()
    g["ret_cc"] = c / c.shift() - 1
    for k in (1, 2):
        for col in ("open", "high", "low", "close"):
            g[f"{col}{k}"] = g[col].shift(-k)
    return g


def outcomes(g, entry_kind):
    """Per row: entry px and 2-day outcomes. E1 entry = close t; E2 entry = open t+1. Days t+1, t+2."""
    e = g.close if entry_kind == "E1" else g.open1
    atr = g.atr
    cost_in = 0.01 + 1e-4 * e
    res = {}
    for k in (1, 2):
        x = g[f"close{k}"]
        cst = cost_in + 0.01 + 1e-4 * x
        res[f"r{k}"] = (x - e - cst) / e
        res[f"r{k}a"] = (x - e - cst) / atr
    hs = np.vstack([g.high1, g.high2]); ls = np.vstack([g.low1, g.low2])
    mfe = np.nanmax(hs, axis=0) - e.to_numpy()
    res["mfe_a"] = mfe / atr
    res["mfe_p"] = mfe / e
    stop = (e - atr).to_numpy()

    def bracket(tgt):
        out = np.zeros(len(g)); done = np.zeros(len(g), bool); day = np.full(len(g), np.nan)
        for j in range(2):
            s_hit = ls[j] <= stop
            t_hit = hs[j] >= tgt
            win = t_hit & ~s_hit & ~done
            out[win] = 1; day[win] = j + 1
            done |= s_hit | t_hit
        return out, day
    for k in (0.5, 1, 2):
        res[f"h{k}a"], d = bracket((e + k * atr).to_numpy())
        if k == 1:
            res["h1a_day"] = d
    for p in (1, 2, 3):
        res[f"h{p}p"], _ = bracket((e * (1 + p / 100)).to_numpy())
    res["entry"] = e
    res["atr_p"] = atr / g.close
    return pd.DataFrame(res, index=g.index)


METRICS = ["r1", "r2", "r1a", "r2a", "mfe_a", "mfe_p", "h0.5a", "h1a", "h2a", "h1p", "h2p", "h3p"]


def build(df):
    rows = []
    for (sym, seg), g in df.groupby(["symbol", "seg"]):
        g = features(g)
        rows.append(g)
    f = pd.concat(rows, ignore_index=True)
    spy = f[f.symbol == "SPY"].set_index("date")
    vixy = f[f.symbol == "VIXY"].set_index("date")
    f["spy_ret"] = f.date.map(spy.ret_cc)
    f["spy_up"] = f.date.map(spy.close > spy.sma50)
    f["vixy_ret"] = f.date.map(vixy.ret_cc)
    f = f[f.symbol != "VIXY"].copy()
    f["split"] = f.date.map(split)
    # month: second-to-last session of month (within the segment's trading calendar, SPY dates)
    sd = pd.Series(sorted(spy.index))
    ym = sd.str[:7]
    last = ym != ym.shift(-1)
    s2l = set(sd[last.shift(-1, fill_value=False)])
    f["c1"] = (f.close > f.sma50) & (f.rsi2 < 10)
    stretch = f.close <= f.hh10 - 2 * f.atr
    f["c2"] = stretch & ~stretch.groupby([f.symbol, f.seg]).shift(fill_value=False)
    f["c3"] = (f.spy_ret <= -0.01) & (f.vixy_ret < 0.10) & f.symbol.isin(INDEX)
    f["c4"] = (f.close > f.max20) & (f.volume >= 1.5 * f.vavg20) & (f.close > f.sma50)
    f["c5"] = f.date.isin(s2l)
    f["c6"] = f.c1 & (f.spy_up == True)  # noqa: E712
    return f


def no_overlap(sub):
    keep = []
    last = {}
    for i, sym, pos in zip(sub.index, sub.symbol + "|" + sub.seg, sub["pos"]):
        if sym in last and 0 <= pos - last[sym] <= 2:
            continue
        keep.append(i); last[sym] = pos
    return sub.loc[keep]


def wk_t(x, wk):
    x = np.asarray(x, float); n = len(x)
    if n < 3:
        return np.nan
    m = x.mean()
    g = pd.Series(x - m).groupby(np.asarray(wk)).sum()
    se = math.sqrt((g ** 2).sum()) / n
    return float(m / se) if se > 0 else np.nan


def summarize(t, base_mean):
    if len(t) == 0:
        return dict(n=0)
    wk = pd.to_datetime(t.date).dt.strftime("%G-%V")
    out = dict(n=int(len(t)), days=int(t.date.nunique()), names=int(t.symbol.nunique()))
    for m in METRICS:
        out[m] = float(t[m].mean())
    out["r2_med"] = float(t.r2.median()); out["r1_med"] = float(t.r1.median())
    out["r2_q"] = [float(q) for q in t.r2.quantile([0.1, 0.25, 0.75, 0.9])]
    out["mfe_p_med"] = float(t.mfe_p.median()); out["mfe_a_med"] = float(t.mfe_a.median())
    out["atr_p_med"] = float(t.atr_p.median())
    hd = t.h1a_day.dropna()
    out["h1a_day1_share"] = float((hd == 1).mean()) if len(hd) else np.nan
    out["win2"] = float((t.r2 > 0).mean())
    for m in ("r2", "h1a", "r2a"):
        b = t.apply(lambda r: base_mean.get((r.symbol, r.split, m), np.nan), axis=1)
        ex = t[m] - b
        out[f"base_{m}"] = float(b.mean()); out[f"ex_{m}"] = float(ex.mean())
        if m == "r2":
            out["t_ex_r2"] = wk_t(ex, wk)
            t = t.assign(ex=ex)
    ws = t.groupby(wk.values).r2.sum()
    tot = t.r2.sum()
    out["best_week"] = str(ws.idxmax()); out["best_week_share"] = float(ws.max() / tot) if tot > 0 else None
    bw = wk.values == ws.idxmax()
    out["r2_wo_best_week"] = float(t.r2[~bw].mean()) if (~bw).any() else np.nan
    pn = t.groupby("symbol").agg(n=("ex", "size"), ex=("ex", "mean"))
    pn = pn[pn.n >= 3]
    out["breadth"] = f"{int((pn.ex > 0).sum())}/{len(pn)}"
    out["breadth_frac"] = float((pn.ex > 0).mean()) if len(pn) else np.nan
    return out


def main(path):
    df = pd.read_parquet(path)
    assert not ((df.date >= LOCK[0]) & (df.date <= LOCK[1])).any()
    f = build(df)
    f["pos"] = f.groupby(["symbol", "seg"]).cumcount()
    results, trades = {}, []
    for ek in ("E1", "E2"):
        o = outcomes(f, ek)
        g = pd.concat([f[["symbol", "date", "seg", "split", "pos", "c1", "c2", "c3", "c4", "c5", "c6"]], o], axis=1)
        g = g[g.split != "none"].dropna(subset=["r2", "atr", "entry"] if "atr" in g else ["r2", "entry"])
        g = g.dropna(subset=["r2", "r2a", "mfe_a"])
        base = g.groupby(["symbol", "split"])[["r2", "h1a", "r2a"]].mean()
        base_mean = {(s, sp, m): base.loc[(s, sp), m] for (s, sp) in base.index for m in ("r2", "h1a", "r2a")}
        for c in ("c1", "c2", "c3", "c4", "c5", "c6"):
            sig = no_overlap(g[g[c]].sort_values(["symbol", "seg", "pos"]))
            cfg = f"{c.upper()}_{ek}"
            trades.append(sig.drop(columns=["c1", "c2", "c3", "c4", "c5", "c6"]).assign(cfg=cfg))
            r = {}
            names = sig.symbol.unique()
            for sp in SPLITS:
                r[sp] = summarize(sig[sig.split == sp], base_mean)
                bsub = g[(g.split == sp) & g.symbol.isin(names)]
                r[sp]["BASE"] = {m: float(bsub[m].mean()) for m in METRICS} if len(bsub) else {}
            r["CHECK+T2"] = summarize(sig[sig.split.isin(["CHECK", "T2"])], base_mean)
            yr = sig.assign(y=sig.date.str[:4]).groupby("y").r2.agg(["size", "mean"])
            r["by_year"] = {y: [int(a), float(b)] for y, (a, b) in yr.iterrows()}
            kind = sig.symbol.isin(ETFS).map({True: "ETF", False: "stock"})
            ck = sig[sig.split.isin(["CHECK", "T2"])]
            r["by_kind_CHECKT2"] = {k: [int(len(x)), float(x.r2.mean())] for k, x in ck.groupby(kind[ck.index])}
            C, T, P = r["CHECK"], r["T2"], r["CHECK+T2"]
            ok = lambda d, k: d.get("n", 0) > 0 and d.get(k) is not None and d[k] > 0  # noqa: E731
            rule = {
                "1_ret_pos_both": ok(C, "r2") and ok(T, "r2"),
                "2_excess_pos_both": ok(C, "ex_r2") and ok(T, "ex_r2"),
                "3_t_ge_1": (P.get("t_ex_r2") or 0) >= 1.0,
                "4_best_week_lt_50": all(d.get("best_week_share") is not None and d["best_week_share"] < 0.5 for d in (C, T)),
                "5_breadth_ge_50": (P.get("breadth_frac") or 0) >= 0.5,
            }
            r["rule"] = rule
            r["SURVIVES"] = all(rule.values())
            r["t_ge_2.23"] = (P.get("t_ex_r2") or 0) >= math.sqrt(2 * math.log(12))
            r["option_useful"] = all(d.get("n", 0) > 0 and d["ex_h1a"] >= 0.05 for d in (C, T))
            results[cfg] = r
    # unconditional base for reference
    json.dump(results, open(OUT + "results.json", "w"), indent=1, default=float)
    pd.concat(trades).to_csv(OUT + "trades.csv.gz", index=False, float_format="%.5f")
    return results


if __name__ == "__main__":
    res = main(sys.argv[1])
    for k, r in res.items():
        print(k, "SURV" if r["SURVIVES"] else "fail", {kk: int(v) for kk, v in r["rule"].items()},
              " ".join(f"{sp}:n{r[sp].get('n',0)} r2={r[sp].get('r2',float('nan'))*100:+.2f}% ex={r[sp].get('ex_r2',float('nan'))*100:+.2f}% h1a={r[sp].get('h1a',float('nan')):.2f}/b{r[sp].get('base_h1a',float('nan')):.2f}" for sp in SPLITS),
              f"t={r['CHECK+T2'].get('t_ex_r2'):.2f}")
