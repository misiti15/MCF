"""Score the 10 pre-registered long configs of PREREG.md on daily SIP bars. Educational only - not financial advice.
Usage: python score.py <daily.parquet> <out_dir>"""
from __future__ import annotations
import json
import warnings
import sys
from math import erf, log, sqrt
from pathlib import Path

import numpy as np
import pandas as pd

LOCK = ("2024-11-01", "2025-02-28")
GAP_START = "2025-03-01"
COST = 0.001                       # 5 bp per side
KMAX = 7
ETFS = set("SPY QQQ IWM DIA XLK XLF XLE XLV XLY XLP XLI XLU XLB XLRE XLC SMH".split())
IDX4 = {"SPY", "QQQ", "IWM", "DIA"}
CONFIGS = ["C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9", "C10"]
NAMES = {"C1": "RSI2-200", "C2": "3DOWN-50", "C3": "STRETCH2", "C4": "IDX-DIP", "C5": "BRK20V", "C6": "TOM",
         "C7": "GAPGO", "C8": "RSI2-REG", "C9": "DIPDAY-STRONG", "C10": "RSI2-CONF"}
warnings.filterwarnings("ignore", category=RuntimeWarning)
BAR_T = max(1.5, sqrt(2 * log(len(CONFIGS))))


def split_of(d: str) -> str | None:
    if LOCK[0] <= d <= LOCK[1]:
        raise SystemExit("locked block present")
    if d < "2023-01-01":
        return "EARLY"
    if d <= "2024-09-30":
        return "T2"
    if d <= "2024-10-31" or ("2025-03-01" <= d <= "2025-09-30"):
        return "FIT"
    if "2025-10-01" <= d <= "2026-11-27":
        return "CHECK"
    return None


def ncdf(x):
    return 0.5 * (1 + np.vectorize(erf)(x / sqrt(2)))


def bs_call(S, K, T, sig):
    T = np.maximum(T, 1e-9)
    d1 = (np.log(S / K) + 0.5 * sig ** 2 * T) / (sig * np.sqrt(T))
    return S * ncdf(d1) - K * ncdf(d1 - sig * np.sqrt(T))


def rsi_wilder(c: pd.Series, n: int) -> pd.Series:
    d = c.diff().fillna(0.0)
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn.replace(0, np.nan))


def per_symbol(g: pd.DataFrame) -> pd.DataFrame:
    g = g.sort_values("date").reset_index(drop=True)
    o, h, l, c, v = (g[x].astype(float) for x in ("open", "high", "low", "close", "volume"))
    post = g.date >= GAP_START
    gapi = post.idxmax() if post.any() and (~post).any() else None
    seg = post.astype(int)
    prevc = c.shift(1)
    if gapi is not None:
        prevc.iloc[gapi] = np.nan
    g["ret1"] = c / prevc - 1
    tr = pd.concat([h - l, (h - prevc).abs(), (l - prevc).abs()], axis=1).max(axis=1)
    g["atr"] = tr.rolling(14).mean()
    g["sma50"] = c.rolling(50).mean()
    g["sma200"] = c.rolling(200).mean()
    g["rsi2"] = rsi_wilder(c, 2)
    g["hh10"] = h.rolling(10).max()
    g["vavg20"] = v.shift(1).rolling(20).mean()
    g["max20prior"] = c.shift(1).rolling(20).max()
    g["gap"] = o / prevc - 1
    lr = np.log(c / prevc)
    g["rv20"] = lr.rolling(20, min_periods=15).std() * sqrt(252)
    g["down3"] = (c < c.shift(1)) & (c.shift(1) < c.shift(2)) & (c.shift(2) < c.shift(3)) & prevc.notna() & \
        prevc.shift(1).notna() & prevc.shift(2).notna()
    n = len(g)
    idx = np.arange(n)
    since_gap = np.where(post, idx - (gapi if gapi is not None else 0), 10 ** 6)
    elig = (idx >= 200) & (since_gap >= 20) & g.atr.notna().values
    # forward window i+1..i+7 must exist and be in the same segment
    fwd_ok = np.zeros(n, bool)
    sv = seg.values
    fwd_ok[: n - KMAX] = sv[KMAX:] == sv[: n - KMAX]
    g["elig"] = elig & fwd_ok
    E = o.shift(-1)
    g["entry"] = E
    atr = g.atr
    for k in (1, 2, 3, 5, 7):
        g[f"r{k}"] = c.shift(-k) / E - 1 - 2 * COST
        g[f"rc{k}"] = c.shift(-k) / c - 1 - 2 * COST
        g[f"a{k}"] = (c.shift(-k) - E) / atr - 2 * COST * E / atr
    H = np.column_stack([h.shift(-j).values for j in range(1, KMAX + 1)])
    L = np.column_stack([l.shift(-j).values for j in range(1, KMAX + 1)])
    Ev, Av = E.values, atr.values
    stop = Ev - Av
    for K in (5, 7):
        for lab, tgt in (("0.5A", Ev + 0.5 * Av), ("1A", Ev + Av), ("2A", Ev + 2 * Av),
                         ("1p", Ev * 1.01), ("2p", Ev * 1.02), ("3p", Ev * 1.03)):
            hit = np.zeros(n, bool)
            done = np.zeros(n, bool)
            for j in range(K):
                lo = L[:, j] <= stop
                hi = H[:, j] >= tgt
                hit |= (~done) & hi & ~lo
                done |= lo | hi
            g[f"h{K}_{lab}"] = hit
    mfe = np.nanmax(H, axis=1) / Ev - 1
    g["mfe7"] = mfe
    g["mfe_day"] = np.nanargmax(np.where(np.isnan(H), -np.inf, H), axis=1) + 1
    first1a = np.full(n, 99)
    for j in range(KMAX - 1, -1, -1):
        first1a = np.where(H[:, j] >= Ev + Av, j + 1, first1a)
    g["t1a"] = first1a
    g["mae7"] = np.nanmin(L, axis=1) / Ev - 1
    # option model (information only)
    sig = (1.15 * g.rv20).values
    sp = 0.04 if g.symbol.iloc[0] in ETFS else 0.08
    with np.errstate(all="ignore"):  # noqa
        V0 = bs_call(Ev, Ev, 10 / 252, sig)
        for k in (3, 5, 7):
            Vk = bs_call(c.shift(-k).values, Ev, (10 - k) / 252, sig)
            g[f"opt{k}"] = (Vk * (1 - sp / 2) - V0 * (1 + sp / 2)) / (V0 * (1 + sp / 2))
    g["split"] = g.date.map(split_of)
    return g


def dedupe(sig: np.ndarray, gap: int = 5) -> np.ndarray:
    out = np.zeros(len(sig), bool)
    last = -10 ** 9
    for i in np.flatnonzero(sig):
        if i - last > gap:
            out[i] = True
            last = i
    return out


def build(df: pd.DataFrame) -> pd.DataFrame:
    parts = [per_symbol(g) for _, g in df.groupby("symbol")]
    a = pd.concat(parts, ignore_index=True)
    spy = a[a.symbol == "SPY"].set_index("date")
    vixy = a[a.symbol == "VIXY"].set_index("date")
    a["spy_r1"] = a.date.map(spy.ret1)
    a["spy_up"] = a.date.map(spy.close > spy.sma200)
    a["vixy_r1"] = a.date.map(vixy.ret1)
    sd = spy.index.to_series().sort_values()
    ym = sd.str[:7]
    third_last = set(sd.groupby(ym.values).apply(lambda s: s.iloc[-3] if len(s) >= 3 else None).dropna())
    a = a[a.symbol != "VIXY"].copy()
    stock = ~a.symbol.isin(ETFS)
    raw = {
        "C1": (a.close > a.sma200) & (a.rsi2 < 10),
        "C2": (a.close > a.sma50) & a.down3,
        "C3": a.close <= a.hh10 - 2 * a.atr,
        "C4": a.symbol.isin(IDX4) & (a.ret1 <= -0.01) & (a.vixy_r1 < 0.10),
        "C5": (a.close > a.max20prior) & (a.volume >= 1.5 * a.vavg20) & (a.close > a.sma50),
        "C6": a.date.isin(third_last),
        "C7": stock & (a.gap >= np.maximum(0.02, a.atr / a.close.shift(0) * 1.0)) & (a.close >= a.open)
        & (a.volume >= 3 * a.vavg20),
        "C8": (a.close > a.sma200) & (a.rsi2 < 10) & (a.spy_up == True),  # noqa: E712
        "C9": (a.spy_r1 <= -0.01) & (a.vixy_r1 < 0.10) & (a.close > a.sma50),
        "C10": (a.close > a.sma50) & (a.rsi2.shift(1) < 10) & (a.close - a.close.shift(1) >= 0.5 * a.atr),
    }
    # C7 gap uses the same-row ATR (prior-14 TR incl. today: conservative size check); C10 shift is within symbol:
    a["_sym_prev"] = a.symbol.shift(1)
    raw["C10"] = raw["C10"] & (a._sym_prev == a.symbol)
    prev_c3 = raw["C3"].shift(1).fillna(False) & (a._sym_prev == a.symbol)
    raw["C3"] = raw["C3"] & ~prev_c3            # first day of the episode
    for k, s in raw.items():
        s = s.fillna(False).values.astype(bool)
        ev = np.zeros(len(a), bool)
        for sym, ix in a.groupby("symbol").indices.items():
            ev[ix] = dedupe(s[ix])
        a[k] = ev & a.elig.values
    a = a[a.elig & a.split.notna()].copy()
    base = a.groupby(["symbol", "split"]).r5.mean().rename("base5")
    a = a.join(base, on=["symbol", "split"])
    for k in (3, 7):
        a = a.join(a.groupby(["symbol", "split"])[f"r{k}"].mean().rename(f"base{k}"), on=["symbol", "split"])
    for k in (3, 5, 7):
        a[f"x{k}"] = a[f"r{k}"] - a[f"base{k}"]
    a["week"] = pd.to_datetime(a.date).dt.strftime("%G-W%V")
    return a


def ctstat(x: pd.Series, cl: pd.Series) -> dict:
    x = x.astype(float)
    n = len(x)
    if n < 3:
        return {"n": n, "mean": float(x.mean()) if n else None, "t": None}
    m = x.mean()
    s = (x - m).groupby(cl.values).sum()
    se = sqrt((s ** 2).sum()) / n
    return {"n": n, "mean": float(m), "t": float(m / se) if se > 0 else None, "weeks": int(cl.nunique())}


def summarise(e: pd.DataFrame, b: pd.DataFrame) -> dict:
    out = {"n": len(e), "names": int(e.symbol.nunique())}
    if len(e) == 0:
        return out
    for k in (1, 2, 3, 5, 7):
        out[f"ret{k}_mean_pct"] = 100 * e[f"r{k}"].mean()
        out[f"retclose{k}_mean_pct"] = 100 * e[f"rc{k}"].mean()
    for k in (3, 5, 7):
        out[f"ret{k}_med_pct"] = 100 * e[f"r{k}"].median()
        out[f"ret{k}_pos"] = float((e[f"r{k}"] > 0).mean())
        out[f"atr{k}_mean"] = float(e[f"a{k}"].mean())
        st = ctstat(e[f"x{k}"], e.week)
        out[f"x{k}_mean_pct"] = 100 * st["mean"]
        out[f"x{k}_t"] = st["t"]
        out[f"opt{k}_mean"] = float(e[f"opt{k}"].replace([np.inf, -np.inf], np.nan).mean())
        out[f"opt{k}_med"] = float(e[f"opt{k}"].replace([np.inf, -np.inf], np.nan).median())
        out[f"opt{k}_pos"] = float((e[f"opt{k}"] > 0).mean())
    out["weeks"] = int(e.week.nunique())
    for K in (5, 7):
        for lab in ("0.5A", "1A", "2A", "1p", "2p", "3p"):
            out[f"h{K}_{lab}"] = float(e[f"h{K}_{lab}"].mean())
            out[f"base_h{K}_{lab}"] = float(b[f"h{K}_{lab}"].mean())
    out["base_ret5_mean_pct"] = 100 * b.r5.mean()
    out["mfe7_med_pct"] = 100 * e.mfe7.median()
    out["mfe7_mean_pct"] = 100 * e.mfe7.mean()
    out["mae7_med_pct"] = 100 * e.mae7.median()
    out["base_mfe7_med_pct"] = 100 * b.mfe7.median()
    out["mfe_day_med"] = float(e.mfe_day.median())
    for d in (1, 2, 3):
        out[f"t1a_by{d}"] = float((e.t1a <= d).mean())
        out[f"base_t1a_by{d}"] = float((b.t1a <= d).mean())
    out["atr_pct_med"] = float((e.atr / e.close).median() * 100)
    wk = e.groupby("week").x5.sum()
    tot = wk.sum()
    out["best_week"] = wk.idxmax()
    out["best_week_share"] = float(wk.max() / tot) if tot > 0 else None
    rest = e[e.week != wk.idxmax()]
    out["x5_wo_best_week_pct"] = 100 * float(rest.x5.mean()) if len(rest) else None
    ps = e.groupby("symbol").x5.agg(["mean", "size"])
    ps = ps[ps["size"] >= 5]
    out["breadth_names"] = int(len(ps))
    out["breadth_pos"] = float((ps["mean"] > 0).mean()) if len(ps) else None
    return out


def main(src: str, outdir: str) -> None:
    df = pd.read_parquet(src)
    a = build(df)
    assert not ((a.date >= LOCK[0]) & (a.date <= LOCK[1])).any()
    res = {"bar_t": BAR_T, "n_configs": len(CONFIGS), "configs": {}}
    for cfg in CONFIGS:
        r = {"name": NAMES[cfg]}
        names = a[a[cfg]].symbol.unique()
        for sp in ("EARLY", "T2", "FIT", "CHECK"):
            e = a[a[cfg] & (a.split == sp)]
            b = a[(a.split == sp) & a.symbol.isin(names)]
            r[sp] = summarise(e, b)
        pooled = a[a[cfg] & a.split.isin(["CHECK", "T2"])]
        r["POOLED"] = summarise(pooled, a[a.split.isin(["CHECK", "T2"]) & a.symbol.isin(names)])
        ev = a[a[cfg]]
        r["by_year_x5_pct"] = {y: [round(100 * g.x5.mean(), 3), len(g)] for y, g in ev.groupby(ev.date.str[:4])}
        r["etf_vs_stock"] = {lab: summarise(ev[(ev.symbol.isin(ETFS) == (lab == "ETF")) & ev.split.isin(["CHECK", "T2"])],
                                            a[a.split.isin(["CHECK", "T2"])])
                             for lab in ("ETF", "STOCK")}
        c, t = r["CHECK"], r["T2"]
        surv = (c.get("x5_mean_pct", -1) or -1) > 0 and (t.get("x5_mean_pct", -1) or -1) > 0 and \
            c.get("ret5_mean_pct", -1) > 0 and t.get("ret5_mean_pct", -1) > 0
        p = r["POOLED"]
        strong = surv and (p.get("x5_t") or 0) >= BAR_T and (p.get("best_week_share") or 1) < 0.5 and \
            (p.get("x5_wo_best_week_pct") or -1) > 0 and (p.get("breadth_pos") or 0) > 0.5
        r["SURVIVES"], r["STRONG"] = bool(surv), bool(strong)
        res["configs"][cfg] = r
    # base rates for the whole universe by split (random-entry control)
    res["base_idx"] = {sym: {sp: summarise(a[(a.symbol == sym) & (a.split == sp)].assign(x5=0.0),
                                           a[(a.symbol == sym) & (a.split == sp)]) for sp in ("EARLY", "T2", "CHECK")}
                       for sym in ("SPY", "QQQ", "IWM")}
    res["base_all"] = {sp: summarise(a[a.split == sp].assign(x5=0.0), a[a.split == sp]) for sp in ("EARLY", "T2", "FIT", "CHECK")}
    Path(outdir).mkdir(parents=True, exist_ok=True)
    Path(outdir, "results.json").write_text(json.dumps(res, indent=1, default=float))
    keep = ["symbol", "date", "split"] + CONFIGS + ["r3", "r5", "r7", "x5", "a5", "mfe7", "t1a", "opt5"]
    a[a[CONFIGS].any(axis=1)][keep].to_csv(Path(outdir, "events.csv.gz"), index=False, float_format="%.5f")
    print("bar_t", round(BAR_T, 3))
    for cfg, r in res["configs"].items():
        line = [cfg, r["name"]]
        for sp in ("EARLY", "T2", "FIT", "CHECK", "POOLED"):
            s = r[sp]
            line.append(f"{sp}: n{s.get('n')} r5 {s.get('ret5_mean_pct', float('nan')):+.2f}% x5 "
                        f"{s.get('x5_mean_pct', float('nan')):+.2f}% t {s.get('x5_t') or float('nan'):.2f}")
        print(" | ".join(line), "| SURV", r["SURVIVES"], "STRONG", r["STRONG"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
