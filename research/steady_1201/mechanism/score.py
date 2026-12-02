"""STEADY-1201 (B) scorer: net R under LIVE-L (pass bar), LR8 and LR8 + full quoted spread (alongside), per split;
day-clustered t, green day / week / month rates, R by SPY day type, one-big-day share, random-side control (500 draws,
same entries/exits, coin-flip side). Pass bar (PREREG): on CHECK and on T2 - t >= 2.5, green days >= 60%, green weeks
>= 70%, positive months >= 75%, positive mean in every SPY day type, best-day share < 20%, actual mean > 95th pct of
the random-side control. Usage: python score.py M1 [M2 ...]. Educational only - not financial advice."""
import json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import livel_cost, lr8_cost, dstats, assert_unlocked, load

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + "/out"
SPR = pd.read_csv(HERE + "/spreads_by_symbol.csv", index_col=0).med_bps
rng = np.random.default_rng(20261201)


def spy_daytype():
    p = OUT + "/spy_daily.csv"
    if not os.path.exists(p):
        b = load("SPY", early=True); c = b.groupby("date").close.last(); r = c.pct_change()
        pd.DataFrame({"ret": r}).to_csv(p)
    r = pd.read_csv(p, index_col=0).ret
    return pd.Series(np.where(r >= 0.0025, "up", np.where(r <= -0.0025, "down", "flat")), index=r.index.astype(str))


def add_costs(t):
    t = t.copy()
    t["c_livel"] = livel_cost(t.entry, t.width_bps, t.kind)
    t["c_lr8"] = lr8_cost(t.entry, t.width_bps, t.kind, t.side, t.exit_px)
    spr = t.symbol.map(SPR).fillna(SPR.median()).to_numpy()
    t["c_lr8s"] = t.c_lr8 + spr / t.width_bps
    for c in ("livel", "lr8", "lr8s"):
        t[f"net_{c}"] = t.gross - t[f"c_{c}"]
    return t


def control(both, sig, col, n=500):
    """random-side control: per signal trade, the same entry/exit rules with a coin-flip side."""
    key = ["cfg", "symbol", "date", "entry_min"]
    w = both.pivot_table(index=key, columns="side", values=col, aggfunc="first").reindex(sig.set_index(key).index)
    a = w.to_numpy(); ok = ~np.isnan(a).any(1); a = a[ok]
    pick = rng.integers(0, 2, size=(n, len(a)))
    means = np.where(pick == 0, a[:, 0], a[:, 1]).mean(1)
    return means


def score(name, dtype):
    t = pd.read_parquet(f"{OUT}/trades_{name}.parquet"); assert_unlocked(t.date)
    t = add_costs(t); res = {}
    for cfg, g in t.groupby("cfg"):
        sig = g[g.signal == 1]
        res[cfg] = {}
        for sp in ("EARLY", "T2", "FIT", "CHECK"):
            s = sig[sig.split == sp]
            if len(s) < 5:
                continue
            r = {"gross": round(s.gross.mean(), 4), "gross_bps": round(float((s.gross * s.width_bps).mean()), 2), "width_bps": round(float(s.width_bps.median()), 1), "cost_livel": round(s.c_livel.mean(), 4), "cost_lr8": round(s.c_lr8.mean(), 4),
                 "stop_rate": round((s.kind == "stop").mean(), 3), "trades_per_day": round(len(s) / s.date.nunique(), 2)}
            for c in ("livel", "lr8", "lr8s"):
                r[c] = dstats(s[f"net_{c}"], s.date)
            dt = s.date.map(dtype)
            r["by_spy_day"] = {k: [int((dt == k).sum()), round(s.net_livel[dt == k].mean(), 4) if (dt == k).any() else None] for k in ("up", "flat", "down")}
            r["by_spy_day_gross"] = {k: round(s.gross[dt == k].mean(), 4) if (dt == k).any() else None for k in ("up", "flat", "down")}
            cm = control(g[g.split == sp], s, "net_livel")
            r["ctrl_p95"] = round(float(np.percentile(cm, 95)), 4); r["ctrl_mean"] = round(float(cm.mean()), 4)
            r["ctrl_pct"] = round(float((cm < s.net_livel.mean()).mean() * 100), 1)
            res[cfg][sp] = r
        ok = []
        for sp in ("CHECK", "T2"):
            r = res[cfg].get(sp)
            if not r:
                ok.append(False); continue
            L = r["livel"]
            ok.append(bool(L.get("t", 0) >= 2.5 and L.get("green_day", 0) >= 0.60 and L.get("green_week", 0) >= 0.70
                           and L.get("pos_month", 0) >= 0.75 and all(v[1] is not None and v[1] > 0 for v in r["by_spy_day"].values())
                           and L.get("best_share") is not None and L["best_share"] < 0.20 and L["r"] > r["ctrl_p95"]))
        res[cfg]["PASS"] = all(ok)
    return res


if __name__ == "__main__":
    dtype = spy_daytype(); allr = {}
    p = OUT + "/results.json"
    if os.path.exists(p):
        allr = json.load(open(p))
    for name in sys.argv[1:]:
        allr[name] = score(name, dtype)
        for cfg, r in allr[name].items():
            print(f"== {cfg} PASS={r['PASS']}")
            for sp in ("EARLY", "T2", "FIT", "CHECK"):
                if sp in r:
                    x = r[sp]; L = x["livel"]
                    print(f"  {sp:5s} n={L['n']:5d} tpd={x['trades_per_day']:5.2f} gross={x['gross']:+.3f} ({x['gross_bps']:+.2f}bp/w{x['width_bps']:.0f}) costL={x['cost_livel']:.3f} costLR8={x['cost_lr8']:.3f} "
                          f"| LIVE-L r={L['r']:+.3f} t={L.get('t')} gd={L.get('green_day')} gw={L.get('green_week')} pm={L.get('pos_month')} best={L.get('best_share')} "
                          f"| LR8 r={x['lr8']['r']:+.3f} t={x['lr8'].get('t')} gd={x['lr8'].get('green_day')} | LR8+spr r={x['lr8s']['r']:+.3f} t={x['lr8s'].get('t')} "
                          f"| spy-day {x['by_spy_day']} | ctrl p95 {x['ctrl_p95']} pct {x['ctrl_pct']}")
    json.dump(allr, open(p, "w"), indent=1)
