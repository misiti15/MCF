"""ROUND 3 evaluator: a config = (family A/B, signal function, decision-time set, hold H, stop k). Trades: first
signal per (vehicle family | stock) per session; costs LIVE-L (primary), LR8 and LR8 + quoted spread; day-clustered
stats, folds (FIT walk-forward), SPY day types, one-big-day share, annualised daily Sharpe, random-side control.
Every FIT evaluation is appended to out/configs_fit.jsonl (the config counter). Educational only - not financial advice."""
import json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c3 import livel_cost, lr8_cost, dstats, assert_unlocked, MD
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + "/out"
SPR = pd.read_csv(HERE + "/../mechanism/spreads_by_symbol.csv", index_col=0).med_bps


def add_costs(t):
    t = t.copy()
    t["c_livel"] = livel_cost(t.entry, t.width_bps, t.kind)
    t["c_lr8"] = lr8_cost(t.entry, t.width_bps, t.kind, t.side.abs() if "fam" in t else t.side, t.exit_px)
    spr = t.sym.map(SPR).fillna(SPR.median()).to_numpy()
    t["c_lr8s"] = t.c_lr8 + spr / t.width_bps
    for c in ("livel", "lr8", "lr8s"):
        t[f"net_{c}"] = t.gross - t[f"c_{c}"]
    return t


def daytype(r):
    return np.where(r >= 0.0025, "up", np.where(r <= -0.0025, "down", "flat"))


def pick(T, sig, key, times, H, k):
    """T: decision rows (one per key x date x t x side x H x k); sig: Series of desired side (+1/-1/0) per decision row
    index (key, date, t). Returns the trades: first nonzero signal per (key, date) among `times`, at hold H, stop k."""
    s = sig[(sig != 0) & sig.index.get_level_values("t").isin(times)].reset_index().sort_values([key, "date", "t"])
    s = s.drop_duplicates([key, "date"])
    s.columns = [key, "date", "t", "side"]
    x = T[(T.H == H) & (T.k == k)]
    return x.merge(s, on=[key, "date", "t", "side"])


def stats(tr, folds=None, ctrl_pool=None, key=None, rng=None):
    out = {}
    d = tr.groupby("date").net_livel.sum()
    out["livel"] = dstats(tr.net_livel, tr.date)
    out["lr8"] = dstats(tr.net_lr8, tr.date); out["lr8s"] = dstats(tr.net_lr8s, tr.date)
    out["gross"] = round(tr.gross.mean(), 4) if len(tr) else None
    out["gross_bps"] = round(float((tr.gross * tr.width_bps).mean()), 1) if len(tr) else None
    out["cost_livel"] = round(tr.c_livel.mean(), 4) if len(tr) else None
    out["tpd"] = round(len(tr) / max(tr.date.nunique(), 1), 2)
    out["sharpe_ann"] = round(float(d.mean() / d.std(ddof=1) * np.sqrt(252)), 2) if len(d) > 2 and d.std() > 0 else None
    # days with no trade count as flat (0) for the green-day rate over all sessions
    dt = pd.Series(daytype(tr.spy_ret.to_numpy()), index=tr.index)
    out["by_spy_day"] = {k: [int((dt == k).sum()), round(float(tr.net_livel[dt == k].mean()), 4) if (dt == k).any() else None] for k in ("up", "flat", "down")}
    if folds:
        out["folds"] = {f: round(float(tr.net_livel[tr.date.str[:7].isin(ms)].mean()), 4) if tr.date.str[:7].isin(ms).any() else None for f, ms in folds.items()}
    if ctrl_pool is not None and len(tr):
        # random-side control: same entries (key, date, t, H, k), coin-flip side, 500 draws
        kk = [key, "date", "t", "H", "k"]
        w = ctrl_pool.merge(tr[kk].drop_duplicates(), on=kk).pivot_table(index=kk, columns="side", values="net_livel", aggfunc="first").dropna()
        a = w.to_numpy(); p = rng.integers(0, 2, size=(500, len(a)))
        cm = np.where(p == 0, a[:, 0], a[:, 1]).mean(1)
        out["ctrl_p95"] = round(float(np.percentile(cm, 95)), 4); out["ctrl_pct"] = round(float((cm < tr.net_livel.mean()).mean() * 100), 1)
    return out


def log_fit(rec):
    with open(OUT + "/configs_fit.jsonl", "a") as f:
        f.write(json.dumps(rec) + "\n")
    n = sum(1 for _ in open(OUT + "/configs_fit.jsonl"))
    return n


def show(name, s):
    L = s["livel"]
    return (f"{name:28s} n={L['n']:4d} tpd={s['tpd']:.2f} gross={s['gross']:+.3f}({s['gross_bps']:+.1f}bp) cost={s['cost_livel']:.3f} "
            f"R={L['r']:+.3f} t={L.get('t')} gd={L.get('green_day')} gw={L.get('green_week')} pm={L.get('pos_month')} "
            f"SR={s['sharpe_ann']} best={L.get('best_share')} spy={s['by_spy_day']} folds={s.get('folds')} LR8s={s['lr8s']['r']}")
