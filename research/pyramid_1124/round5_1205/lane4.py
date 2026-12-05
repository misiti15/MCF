"""Round 5 lane 4 (PREREG_ADD1): WASH1 washout-day gate as a long direction source. Washout session = SPY closed down on
>= K of the prior 5 sessions AND the prior-5-session average share of the universe closing down >= 60% (universe = the
window's frames daily file). Score as lane 3: long SPY 10:14 close -> 15:55 open, R = 1 x SPY ATR14, LIVE-L.
Also: the long lane-T / lane-2 setups' T2 / T3 trades split washout vs other days.
    python lane4.py OUT.json        Educational only - not financial advice."""
import json, math, pickle, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lane3 as X3  # noqa: E402

SC = Path("/tmp/claude-0/s/804116598332/scratchpad")
DAILY = [Path("/home/user/MCF/research/history2y/data/daily.parquet"), SC / "t2r5/data/daily.parquet", SC / "t3r5/data/daily.parquet"]


def washout_flags():
    out = {}
    for p in DAILY:
        if not p.exists():
            continue
        d = pd.read_parquet(p, columns=["symbol", "date", "close"])
        d["symbol"] = d.symbol.astype(str); d["date"] = d.date.astype(str)
        d = d[~((d.date >= "2024-11-01") & (d.date <= "2025-02-28"))]
        d = d.sort_values(["symbol", "date"])
        d["dn"] = d.groupby("symbol").close.diff() < 0
        d.loc[d.groupby("symbol").close.diff().isna(), "dn"] = np.nan
        br = d.dropna(subset=["dn"]).groupby("date").dn.mean()
        spy = d[d.symbol == "SPY"].set_index("date").close
        sdn = (spy.diff() < 0).astype(float)
        k5 = sdn.rolling(5).sum().shift(1)            # prior 5 sessions
        b5 = br.reindex(spy.index).rolling(5).mean().shift(1)
        for K in (4, 3):
            f = ((k5 >= K) & (b5 >= 0.60))
            for dt, v in f.items():
                out.setdefault(f"WA{K}", {})[dt] = bool(v)
    return out


if __name__ == "__main__":
    X3.SRC.append(SC / "t3r5/cache/1Min")
    fl = washout_flags()
    tabs = {s: X3.daytab(s) for s in ["SPY"]}
    S = tabs["SPY"].dropna()
    post = S.index[S.index >= "2025-03-01"][:14]
    S = S.drop(post)
    S = S[(S.index >= "2021-01-04") & ~((S.index > "2022-12-30") & (S.index < "2023-01-03"))]
    e, x, atr = S.c1014, S.o1555, S.atr
    cost = X3.L4.livel_cost(e.to_numpy(), (atr / e * 1e4).to_numpy(), np.array(["market"] * len(e)))
    R = pd.Series((x - e) / atr - cost, index=S.index)
    d = pd.Series(S.index, index=S.index)
    win = pd.Series(np.where(d <= "2022-12-30", "T3", np.where(d <= "2024-09-13", "T2", "T1")), index=S.index)
    res = {}
    for k in ("WA4", "WA3"):
        f = pd.Series(S.index.map(lambda z: fl[k].get(z, False)), index=S.index).astype(bool)
        res[k] = {}
        for w, m in (("T1", win == "T1"), ("T2", win == "T2"), ("T3", win == "T3"), ("T2+T3", win != "T1")):
            a, b = R[m & f], R[m & ~f]
            o = dict(n=int(len(a)), days=int(m.sum()), avgR=round(float(a.mean()), 4) if len(a) else None,
                     all_avgR=round(float(R[m].mean()), 4), excess=round(float(a.mean() - R[m].mean()), 4) if len(a) else None,
                     up_share=round(float((a > -0).mean()), 3) if len(a) else None)
            if len(a) > 2:
                o["welch_t"] = round(float((a.mean() - b.mean()) / math.sqrt(a.var() / len(a) + b.var() / len(b))), 2)
            res[k][w] = o
        t = res[k]["T2+T3"]
        res[k]["verdict"] = "PASS" if ((res[k]["T1"]["excess"] or -1) > 0 and (t["excess"] or -1) > 0 and t.get("welch_t", 0) >= 1.5
                                       and t["n"] >= 10) else "FAIL"
        res[k]["dates"] = sorted(z for z in S.index if fl[k].get(z, False))
    # gate on the long lane-T / lane-2 setups' T2 / T3 trades (as-is)
    gate = {}
    for nm in ("t2/t2_books.pkl", "t3/t3_books.pkl"):
        p = SC / "r5out" / nm
        if not p.exists():
            continue
        bk = pickle.load(open(p, "rb"))
        for v, b in bk.items():
            bl = b["L"]
            if not len(bl) or bl.side.iloc[0] < 0 or not v.endswith("ASIS"):
                continue
            for k in ("WA4", "WA3"):
                f = bl.date.map(lambda z: fl[k].get(z, False)).astype(bool)
                gate.setdefault(k, {})[f"{nm[:2]}|{v[:40]}"] = dict(n_wash=int(f.sum()), wash=round(float(bl.rl[f].mean()), 4) if f.any() else None,
                                                                   other=round(float(bl.rl[~f].mean()), 4))
    res["gate_on_longs"] = gate
    json.dump(res, open(sys.argv[1], "w"), indent=1)
    for k in ("WA4", "WA3"):
        print(k, res[k]["verdict"], {w: res[k][w] for w in ("T1", "T2", "T3", "T2+T3")})
    for k, g in gate.items():
        imp = sum(1 for v in g.values() if v["wash"] is not None and v["wash"] > v["other"])
        print(k, "longs improved on washout days:", imp, "of", len(g), g)
