"""ROUND 10 data pipeline for one split (each step skips work already saved, so a stopped run resumes):
  daily  daily bars (split-adjusted) for the whole symbol list over the split's segments (round-9 DSEG, lookback in)
  dfeat  point-in-time daily features (round-9 dfeat9 logic) + beta60 to the best-correlated SPDR sector ('bsec')
  open   15-minute bars 04:00-09:45 for every liquid name of every session (premarket volume, 09:30-09:45 volume and
         trade count, 09:30 open, 09:45 price)
  pool   in-play scores at 09:45 (round-9 definitions: agap, gapz, rv15, pm, rx, comp = mean rank) and the day's pool:
         top 20 by each score in POOL_SCORES (FIT: comp and agap; CHECK / T2: the frozen configs' scores and K)
  bars   full-session 1-minute bars for the pool + SPY / QQQ / IWM / 11 SPDR sectors
  python data10.py SPLIT [steps...] [--pool score:K,score:K]. Educational only - not financial advice."""
import sys, time
import numpy as np, pandas as pd
import r10lib as L

sp = sys.argv[1]
args = [a for a in sys.argv[2:] if not a.startswith("--")]
steps = args or ["daily", "dfeat", "open", "pool", "bars"]
POOLSPEC = [("comp", 20), ("agap", 20)]
for a in sys.argv[2:]:
    if a.startswith("--pool="):
        POOLSPEC = [(x.split(":")[0], int(x.split(":")[1])) for x in a[7:].split(",")]
D = L.DATA

if "daily" in steps and not (D / f"daily_{sp}.parquet").exists():
    t = time.time(); syms = L.symbols()
    df = pd.concat([L.L9.daily(syms, a, b) for a, b in L.DSEG[sp]], ignore_index=True)
    df.to_parquet(D / f"daily_{sp}.parquet")
    print(sp, "daily", len(syms), "symbols", df.sym.nunique(), "with bars", len(df), L.STATS, f"{time.time()-t:.0f}s", flush=True)

if "dfeat" in steps and not (D / f"dfeat_{sp}.parquet").exists():
    X = pd.read_parquet(D / f"daily_{sp}.parquet")
    cal = sorted(X[X.sym == "SPY"].date.unique())
    sess = set(L.sessions(sp))
    P = {k: X.pivot(index="date", columns="sym", values=k).reindex(cal) for k in ("o", "h", "l", "c", "v")}
    c, o, h, l, v = P["c"], P["o"], P["h"], P["l"], P["v"]
    pc = c.shift(1)
    adv = (c * v).shift(1).rolling(20, min_periods=15).median()
    cnt = v.shift(1).notna().rolling(20, min_periods=1).sum()
    tr = np.maximum(np.maximum(h - l, (h - c.shift(1)).abs()), (l - c.shift(1)).abs())
    atr = tr.shift(1).rolling(20, min_periods=10).mean()
    rng1 = (h - l).shift(1) / atr
    gap = o / pc - 1
    lr = np.log(c / c.shift(1))
    rows = []
    for d in [d for d in cal if d in sess]:
        i = cal.index(d)
        ok = (pc.iloc[i] >= 5) & (adv.iloc[i] >= 10e6) & (cnt.iloc[i] >= 15) & o.iloc[i].notna()
        names = [s for s in ok[ok].index if s not in L.ETFS]
        W = lr.iloc[max(0, i - 60):i].loc[:, names + L.ETFS]
        Z = (W - W.mean()) / W.std()
        corr = (Z[names].fillna(0).T @ Z[L.SECTORS].fillna(0)) / max(1, len(W) - 1)
        sec = corr.idxmax(axis=1)
        spy = W["SPY"]
        Wn = W[names]; Wc = Wn - Wn.mean()
        beta = (Wc.mul(spy - spy.mean(), axis=0)).sum() / ((spy - spy.mean()) ** 2).sum()
        S = W[L.SECTORS]; Sc = S - S.mean()
        cov_s = {s: (Wc.mul(Sc[s], axis=0)).sum() / (Sc[s] ** 2).sum() for s in L.SECTORS}
        bsec = np.array([cov_s[sec[n]][n] for n in names]) if names else np.array([])
        rows.append(pd.DataFrame({"date": d, "sym": names, "pc": pc.iloc[i][names].values, "o": o.iloc[i][names].values,
                                  "gap": gap.iloc[i][names].values, "adv": adv.iloc[i][names].values,
                                  "atr_pct": (atr.iloc[i][names] / pc.iloc[i][names]).values,
                                  "rng1": rng1.iloc[i][names].values, "beta": beta[names].values,
                                  "sector": sec.values, "bsec": bsec,
                                  "adv_sh": (adv.iloc[i][names] / pc.iloc[i][names]).values}))
    F = pd.concat(rows, ignore_index=True)
    F.to_parquet(D / f"dfeat_{sp}.parquet")
    print(sp, "dfeat", F.date.nunique(), "days", len(F), "rows", F.groupby("date").size().median(), flush=True)

if "open" in steps and not (D / f"open_{sp}.parquet").exists():
    F = pd.read_parquet(D / f"dfeat_{sp}.parquet")
    part = D / f"openparts_{sp}"; part.mkdir(exist_ok=True)
    t0 = time.time()
    for k, (d, g) in enumerate(F.groupby("date")):
        f = part / f"{d}.parquet"
        if f.exists():
            continue
        L.open15(d, list(g.sym)).assign(date=d).to_parquet(f)
        if k % 20 == 0:
            print(sp, "open", d, L.STATS, f"{time.time()-t0:.0f}s", flush=True)
    O = pd.concat([pd.read_parquet(f) for f in sorted(part.glob("*.parquet"))], ignore_index=True)
    assert O.date.nunique() == F.date.nunique()
    O.to_parquet(D / f"open_{sp}.parquet")
    print(sp, "open", len(O), L.STATS, f"{time.time()-t0:.0f}s", flush=True)

if "pool" in steps:
    F = pd.read_parquet(D / f"dfeat_{sp}.parquet").merge(pd.read_parquet(D / f"open_{sp}.parquet"), on=["date", "sym"])
    F = F[(F.n15 >= 150) & (F.c15 >= 5) & F.o930.notna() & (F.adv_sh > 0)].copy()
    F["gap"] = F.o930 / F.pc - 1
    F["agap"] = F.gap.abs(); F["gapz"] = F.agap / F.atr_pct
    F["rv15"] = F.v15 / F.adv_sh; F["pm"] = F.pmv / F.adv_sh; F["rx"] = F.rng1
    SC = ["agap", "gapz", "rv15", "pm", "rx"]
    for k in SC:
        F["k_" + k] = F.groupby("date")[k].rank(pct=True)
    F["comp"] = F[["k_" + k for k in SC]].mean(axis=1); F["k_comp"] = F.groupby("date").comp.rank(pct=True)
    F.to_parquet(D / f"inplay_{sp}.parquet")
    pool = []
    for d, g in F.groupby("date"):
        sel = set()
        for k, K in POOLSPEC:
            sel |= set(g.nlargest(K, "k_" + k).sym)
        pool += [(d, s) for s in sorted(sel)]
    P = pd.DataFrame(pool, columns=["date", "sym"])
    P.to_parquet(D / f"pool_{sp}.parquet")
    print(sp, "pool", POOLSPEC, len(F), "eligible", P.groupby("date").size().describe().round(1).to_dict(), flush=True)

if "bars" in steps and not (D / f"bars_{sp}.parquet").exists():
    P = pd.read_parquet(D / f"pool_{sp}.parquet")
    part = D / f"barparts_{sp}"; part.mkdir(exist_ok=True)
    t0 = time.time()
    for k, (d, g) in enumerate(P.groupby("date")):
        f = part / f"{d}.parquet"
        if f.exists():
            continue
        B = L.L9.minute_bars(d, sorted(set(g.sym) | set(L.ETFS)))
        out = []
        for s, b in B.items():
            b = b[(b.m >= 0) & (b.m < 390)]
            out.append(pd.DataFrame({"date": d, "sym": s, "m": b.m.astype(np.int16).values,
                                     **{x: b[x].astype(np.float32).values for x in "ohlcv"}}))
        pd.concat(out, ignore_index=True).to_parquet(f)
        if k % 25 == 0:
            print(sp, "bars", d, L.STATS, f"{time.time()-t0:.0f}s", flush=True)
    X = pd.concat([pd.read_parquet(f) for f in sorted(part.glob("*.parquet"))], ignore_index=True)
    X.to_parquet(D / f"bars_{sp}.parquet")
    print(sp, "bars", len(X), L.STATS, f"{time.time()-t0:.0f}s", flush=True)
