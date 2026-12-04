"""Round 5 lane 3 (PREREG section 4): cross-asset 09:50 state -> SPY 10:15->15:55 return. Decision at 10:15 ET:
r_X = X's return from the 09:49 1-minute bar close (09:50) to the 10:14 bar close (10:15). Trade: long SPY at the 10:14
close, exit at the 15:55 open, no stop; R = 1 x SPY 14-day ATR (prior sessions); LIVE-L market cell. Signals X1-X6 fixed
in PREREG. 1-minute caches: T1 (WB-TOP30 cache, locked block filtered at read), T2 (rebuilt tonight), HYG/LQD/IEF fetched
tonight. Half days dropped (no 15:55 bar).
    python lane3.py OUT.json        Educational only - not financial advice."""
import json, math, sys
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.dataset as pads
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "round4_1204"))
import r4lib as L4  # noqa: E402

SC = Path("/tmp/claude-0/s/804116598332/scratchpad")
SRC = [SC / "wbt/root/data/cache_hist/1Min", SC / "t2r5/cache/1Min", SC / "xa1m"]
SYMS = ["SPY", "HYG", "UVXY", "TLT", "GLD", "XLK", "XLY", "XLF", "SMH", "XLU", "XLP", "XLV", "IWM"]
TZ = "America/New_York"
L0, L1 = pd.Timestamp("2024-11-01", tz=TZ), pd.Timestamp("2025-03-01", tz=TZ)


def bars(sym):
    parts = []
    for s in SRC:
        p = s / f"{sym}.parquet"
        if not p.exists():
            continue
        ds = pads.dataset(str(p), format="parquet")
        idx = "__index_level_0__" if "__index_level_0__" in ds.schema.names else ds.schema.names[-1]
        fld = pads.field(idx)
        b = ds.to_table(filter=(fld < L0) | (fld >= L1)).to_pandas()
        if idx in b.columns:
            b = b.set_index(idx)
        b.index = pd.DatetimeIndex(b.index).tz_convert(TZ)
        parts.append(b[["open", "high", "low", "close"]].astype(float))
    b = pd.concat(parts).sort_index(); b = b[~b.index.duplicated()]
    d = b.index.strftime("%Y-%m-%d")
    L4.no_locked(np.unique(d))
    return b


def daytab(sym):
    b = bars(sym)
    hm = b.index.hour * 100 + b.index.minute
    d = pd.Series(b.index.strftime("%Y-%m-%d"), index=b.index)
    o = pd.DataFrame({"c949": b.close[hm == 949].groupby(d[hm == 949]).last(),
                      "c1014": b.close[hm == 1014].groupby(d[hm == 1014]).last()})
    if sym == "SPY":
        o["o1555"] = b.open[hm == 1555].groupby(d[hm == 1555]).last()
        rth = (hm >= 930) & (hm < 1600)
        g = b[rth].groupby(d[rth]).agg(h=("high", "max"), l=("low", "min"), c=("close", "last"))
        tr = np.maximum(g.h - g.l, np.maximum((g.h - g.c.shift()).abs(), (g.l - g.c.shift()).abs()))
        o["atr"] = tr.rolling(14).mean().shift(1)     # prior sessions only (gap over the locked block: ATR of the
        # first 14 sessions after 2025-03-01 spans it -> those sessions dropped below)
    return o


if __name__ == "__main__":
    tabs = {s: daytab(s) for s in SYMS}
    S = tabs["SPY"].dropna()
    r = pd.DataFrame(index=S.index)
    for s in SYMS:
        t = tabs[s].reindex(S.index)
        r[s] = (t.c1014 / t.c949 - 1) * 100
    r = r.dropna()
    S = S.loc[r.index]
    # drop the first 14 sessions after the locked gap (ATR would straddle it)
    post = S.index[S.index >= "2025-03-01"][:14]
    S = S.drop(post); r = r.drop(post)
    off = r[["XLK", "XLY", "XLF", "SMH"]].mean(1) - r[["XLU", "XLP", "XLV"]].mean(1)
    votes = (r.HYG > 0).astype(int) + (r.UVXY < 0) + (off > 0) + (r.TLT < 0) + ((r.IWM - r.SPY) > 0)
    sig = {"X1": (r.HYG > 0) & (r.SPY < 0), "X2": (r.UVXY < 0) & (r.SPY < 0), "X3": off >= 0.20,
           "X4": (r.TLT <= 0) & (r.GLD <= 0) & (r.SPY < 0), "X5": votes >= 4, "X6": (votes >= 4) & (r.SPY <= 0)}
    e, x, atr = S.c1014, S.o1555, S.atr
    wbps = atr / e * 1e4
    cost = L4.livel_cost(e.to_numpy(), wbps.to_numpy(), np.array(["market"] * len(e)))
    R = pd.Series((x - e) / atr - cost, index=S.index)          # LIVE-L, R = 1 ATR
    bps = (x / e - 1) * 1e4
    win = pd.Series(L4.split_of(S.index), index=S.index).replace({"CHECK": "CHECK"})
    win[(S.index >= "2026-10-09")] = "LIVE"
    rng = np.random.default_rng(20261205)
    res = {"n_days": {w: int((win == w).sum()) for w in ("FIT", "CHECK", "LIVE", "T2")},
           "baseline": {}, "signals": {}, "cost_R_median": round(float(np.median(cost)), 4)}
    for w in ("FIT", "CHECK", "LIVE", "T2"):
        m = win == w
        res["baseline"][w] = dict(n=int(m.sum()), avgR=round(float(R[m].mean()), 4), bps=round(float(bps[m].mean()), 2),
                                  up_share=round(float((bps[m] > 0).mean()), 3))
    for k, s in sig.items():
        res["signals"][k] = {}
        for w in ("FIT", "CHECK", "LIVE", "T2"):
            m = win == w
            a, b_ = R[m & s], R[m & ~s]
            o = dict(n=int(len(a)), avgR=round(float(a.mean()), 4) if len(a) else None,
                     bps=round(float(bps[m & s].mean()), 2) if len(a) else None,
                     excess_vs_all=round(float(a.mean() - R[m].mean()), 4) if len(a) else None)
            if len(a) > 2 and len(b_) > 2:
                o["welch_t_vs_rest"] = round(float((a.mean() - b_.mean()) / math.sqrt(a.var() / len(a) + b_.var() / len(b_))), 2)
                pool = R[m].to_numpy()
                draws = np.array([pool[rng.choice(len(pool), len(a), replace=False)].mean() for _ in range(1000)])
                o["random_pct"] = round(float((draws < a.mean()).mean() * 100), 1)
                o["up_share"] = round(float((bps[m & s] > 0).mean()), 3)
            res["signals"][k][w] = o
        t2 = res["signals"][k]["T2"]
        ok = (t2["n"] >= 40 and (t2["avgR"] or -1) > 0 and (t2.get("welch_t_vs_rest") or 0) >= 1.5
              and all((res["signals"][k][w]["excess_vs_all"] or -1) > 0 for w in ("FIT", "CHECK")))
        res["signals"][k]["verdict"] = "PASS" if ok else "FAIL"
    json.dump(res, open(sys.argv[1], "w"), indent=1)
    print(json.dumps(res, indent=1))
