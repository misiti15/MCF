"""B8 shared code: panel, setup rules, excess, day-clustered statistics. 2-year screen. Educational only - not financial advice.
Env: B8_PANEL = folder made by build_panel.py, MCF_ROOT = trunk checkout."""
import ast, glob, os, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(os.environ["MCF_ROOT"]); sys.path.insert(0, str(ROOT))
import setups as SU
from mcf.research.generator.spec import CONTEXT, WINDOWS, INDICATOR_NAMES
EXCL = {"2026-12-02", "2026-12-15", "2026-12-03", "2026-12-16", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"}
STOP = {"t05s1": 1., "t1s1": 1., "t1s05": .5, "t05s05": .5, "hold": 1., "holdtr": 1., "t05s1c": 1.}
MAIN_END = "2026-10-05"
HAND = {"RWN3": ("short", "t1s1", 95e6, (950, 1030)), "RWR4": ("short", "t05s1", 95e6, (950, 1100)), "RWN5": ("short", "t1s1", 95e6, (1005, 1130)),
        "HV1X": ("short", "t05s1c", 95e6, (1400, 1500)), "CWT09": ("short", "hold", 20e6, (1030, 1500)), "ST3": ("short", "t1s1", 95e6, (950, 1500)), "RW5": ("short", "t1s1", 95e6, (950, 1500))}

def cmp(a, op, v):
    with np.errstate(invalid="ignore"):
        return {"<=": a <= v, "<": a < v, ">=": a >= v, ">": a > v, "==": a == v}[op]

class Rule:
    """side, geom, adv, window, conds (list) or mask column (hand-built)"""
    def __init__(s, side, geom, adv, window, conds=None, mask=None): s.side, s.geom, s.adv, s.window, s.conds, s.mask = side, geom, float(adv), tuple(window), conds, mask

def rule(key):
    if key in HAND: return Rule(*HAND[key], mask="m_" + key)
    f, = glob.glob(str(ROOT / f"research/generator/modules/{key}-*.py")); v = {}
    for n in ast.parse(open(f).read()).body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in ("SIDE", "GEOM", "WINDOW", "MIN_ADV", "CONDS"): v[n.targets[0].id] = ast.literal_eval(n.value)
    return Rule(v["SIDE"], v["GEOM"], v["MIN_ADV"], v["WINDOW"], conds=v["CONDS"])

class Panel:
    def __init__(s, path=None):
        d = Path(path or os.environ["B8_PANEL"]); s.dir = d; s.a = {p.stem[2:]: np.load(p, mmap_mode="r") for p in d.glob("a_*.npy")}
        s.sd, s.day, s.sym = (np.load(d / f"{k}.npy") for k in ("sd", "day", "sym"))
        s.days = pd.read_csv(d / "days.csv", dtype=str).date.to_numpy(object); s.syms = pd.read_csv(d / "syms.csv", dtype=str, keep_default_na=False).symbol.to_numpy(object)
        assert not any("2024-11-01" <= x <= "2025-02-28" for x in s.days), "locked block"
        s.keep = np.array([x not in EXCL and not "2025-03-03" <= x <= "2025-03-21" for x in s.days]); s.n, s.n_days = len(s.sd), len(s.days)
        s.tod = np.asarray(s.a["tod"]); s.adv = np.asarray(s.a["adv20"]); s.bar = ((s.tod // 100 * 60 + s.tod % 100 - 590) // 5).astype(np.int64)
        s.slot = s.day.astype(np.int64) * 63 + s.bar; s._c = {}
    def prev(s, k, idx):
        """value one row earlier in the same symbol-day (NaN on its first row)"""
        x = np.asarray(s.a[k][np.maximum(idx - 1, 0)], float); x[(idx == 0) | (s.sd[np.maximum(idx - 1, 0)] != s.sd[idx])] = np.nan; return x
    def val(s, k, idx):
        """indicator value; 'x/atr' = divided by the daily ATR %"""
        if k.endswith("/atr"): return s.val(k[:-4], idx) / np.asarray(s.a["atr_d_pct"][idx], float)
        x = np.asarray(s.a[k][idx], float); x[~np.isfinite(x)] = np.nan; return x
    def trades(s, rank, key):
        """main trade list: the module's own mask + floor, first bar per symbol-day, full path, kept days"""
        r = rule(key); m = "m_" + (key if key in HAND else str(rank))
        idx = np.flatnonzero(np.asarray(s.a[m]) & np.asarray(s.a["m_full"]) & s.keep[s.day] & (s.adv >= r.adv) & (s.tod >= r.window[0]) & (s.tod <= r.window[1]))
        return r, s.first(idx)
    def where(s, r, drop=None):
        """all rows meeting the rule (drop = set of condition names left out); keep-days only, ascending"""
        idx = np.flatnonzero((s.tod >= r.window[0]) & (s.tod <= r.window[1]) & (s.adv >= r.adv) & s.keep[s.day] & np.asarray(s.a["m_full"]))
        if r.mask: return idx[np.asarray(s.a[r.mask])[idx]]
        for n, op, v in sorted(r.conds, key=lambda c: c[0] not in CONTEXT):
            if n not in (drop or ()): idx = idx[cmp(np.asarray(s.a[n][idx], np.float32), op, np.float32(np.float16(v)))]
        return idx
    def hand(s, key):
        """hand-built rules rebuilt from panel columns: rows in window/floor and {condition name: bool array}; name 'K' = the ingredient"""
        r = rule(key); i = np.flatnonzero((s.tod >= r.window[0]) & (s.tod <= r.window[1]) & (s.adv >= r.adv) & s.keep[s.day] & np.asarray(s.a["m_full"])); v = lambda k: np.asarray(s.a[k][i], float)
        with np.errstate(invalid="ignore"):
            if key in ("RWN3", "RWN5"):
                w, p = v("vwap_atr"), s.prev("vwap_atr", i); c = {"K": (w > 0) & (p <= 0), "sma": v("sma50_dist_pct") > 0, "fromOpen": v("x_fromOpen") < -2, "fin": np.isfinite(w) & np.isfinite(p)}
                c.update({"spy": v("spy_fo") > 0} if key == "RWN3" else {"weak": v("x_fromOpen") < v("spy_fo"), "vol": v("volumeRatio") >= .45, "mon": np.array([pd.Timestamp(d).dayofweek == 0 for d in s.days])[s.day[i]]})
            if key == "RWR4": w, p = v("sma50_dist_pct"), s.prev("sma50_dist_pct", i); c = {"K": (w > 0) & (p <= 0), "fromOpen": v("x_fromOpen") > 3, "rsi": v("rsi") >= 60, "sl": v("sma20_slope_pct") < 0, "q": v("qqq_fo") > 0, "fin": np.isfinite(w) & np.isfinite(p)}
            if key == "ST3": w, p = v("rsi5"), s.prev("rsi5", i); c = {"K": (w > 20) & (p <= 20), "fo": v("x_fromOpen") < -3, "vw": v("vwap_atr") > 0, "gap": v("gap") > 1, "fin": np.isfinite(w) & np.isfinite(p)}
            if key == "RW5": w = v("rsi5"); c = {"K": w > 80, "heat": v("x_heat") <= -30, "bp": v("buyPressure") < -.15, "gap": v("gap") < 0, "fin": np.isfinite(w)}
            if key == "HV1X": w = v("ret3"); c = {"K": w >= .75, "o": np.asarray(s.a["o_HV1X"])[i], "fin": np.isfinite(w)}
        return i, c
    def first(s, idx):
        k = s.sd[idx]; return idx[np.r_[True, k[1:] != k[:-1]]] if len(idx) else idx
    def ctrl(s, r, pre="g"):
        """same date and minute mean over all stocks above the rule's liquidity floor, same side and exit"""
        k = (pre, r.side, r.geom, r.adv)
        if k not in s._c:
            v = np.asarray(s.a[f"{pre}_{r.side}_{r.geom}"], np.float32); ok = np.isfinite(v) & (s.adv >= r.adv) & np.asarray(s.a["m_full"]); v = np.clip(v, -3, 3) if pre == "g" else v
            n = np.bincount(s.slot[ok], minlength=s.n_days * 63)
            with np.errstate(all="ignore"): s._c[k] = np.bincount(s.slot[ok], v[ok], minlength=s.n_days * 63) / n
        return s._c[k]
    def net(s, r, idx):
        """after-cost R: production cost + the LR8 top-up used in B1 / B3"""
        x = np.asarray(s.a[f"r_{r.side}_{r.geom}"][idx], float); x[~np.isfinite(x)] = np.nan; bp = 25. * np.asarray(s.a["atr_d_pct"][idx], float)
        stop = np.ones(len(x), bool) if r.geom == "holdtr" else x <= -STOP[r.geom]
        return x - ((1.4 if r.side == "short" else .2) + 3. * stop) / bp

def tmean(x, day):
    """mean, day-clustered se and t"""
    x, day = np.asarray(x, float), np.asarray(day); ok = np.isfinite(x); x, day = x[ok], day[ok]
    if len(x) < 2: return np.nan, np.nan, np.nan, len(x), 0
    u, i = np.unique(day, return_inverse=True); m = x.mean(); G = len(u); e = np.bincount(i, x - m)
    se = np.sqrt((e ** 2).sum() * G / max(G - 1, 1)) / len(x); return m, se, m / se if se > 0 else np.nan, len(x), G

def slope(y, rank, day):
    """OLS slope of y on rank (already centred within what it should be), day-clustered CR1"""
    y, z, day = (np.asarray(v, float) for v in (y, rank, day)); ok = np.isfinite(y) & np.isfinite(z); y, z, day = y[ok], z[ok], day[ok]
    if len(y) < 10 or z.std() == 0: return np.nan, np.nan, np.nan, len(y), 0
    z = z - z.mean(); b = (z * y).sum() / (z ** 2).sum(); e = y - y.mean() - b * z; u, i = np.unique(day, return_inverse=True); G = len(u)
    se = np.sqrt((np.bincount(i, z * e) ** 2).sum() * G / max(G - 1, 1)) / (z ** 2).sum(); return b, se, b / se if se > 0 else np.nan, len(y), G

def rk(x):
    """rank scaled -0.5..0.5, ties averaged, NaN kept"""
    s = pd.Series(np.asarray(x, float)); return (s.rank() / s.notna().sum() - .5).to_numpy()

def controls(P, idx, c, skip=()):
    """T1 control matrix: ranks of daily ATR %, minute, liquidity, the same-minute market result c, and ATR rank x c"""
    base = {"atr_d_pct": rk(P.a["atr_d_pct"][idx]), "tod": rk(P.tod[idx]), "adv20": rk(P.adv[idx])}
    X = [v for k, v in base.items() if k not in skip]; c = np.nan_to_num(np.asarray(c, float)); return np.column_stack([np.ones(len(idx))] + X + [c, base["atr_d_pct"] * c])

def dose(y, z, X, day):
    """coefficient of z in y ~ z + X. Returns b, day-clustered se, t, n, days, and (unique days, null-imposed day scores, z'z) for the wild bootstrap"""
    y, z, day = np.asarray(y, float), np.asarray(z, float), np.asarray(day); ok = np.isfinite(y) & np.isfinite(z) & np.isfinite(X).all(1); y, z, X, day = y[ok], z[ok], X[ok], day[ok]
    if len(y) < 15 or np.std(z) == 0: return np.nan, np.nan, np.nan, len(y), 0, None
    zt = z - X @ np.linalg.lstsq(X, z, rcond=None)[0]; e0 = y - X @ np.linalg.lstsq(X, y, rcond=None)[0]; Q = (zt ** 2).sum()
    if Q < 1e-9: return np.nan, np.nan, np.nan, len(y), 0, None
    b = (zt * e0).sum() / Q; u, i = np.unique(day, return_inverse=True); G = len(u); sc = np.bincount(i, zt * (e0 - b * zt)); se = np.sqrt((sc ** 2).sum() * G / max(G - 1, 1)) / Q
    return b, se, b / se, len(y), G, (u, np.bincount(i, zt * e0), Q, np.bincount(i, zt * zt))

def oneday(r, day):
    """avg, avg w/o best day, best-day share, day t, trades, days"""
    r, day = np.asarray(r, float), np.asarray(day); r, day = r[np.isfinite(r)], day[np.isfinite(r)]; m, se, t, n, G = tmean(r, day); s = pd.Series(np.asarray(r, float)).groupby(np.asarray(day)).agg(["sum", "size"]); b = s["sum"].idxmax(); T = s["sum"].sum()
    return dict(n=n, days=G, avg=m, day_t=t, wo_best=(T - s["sum"][b]) / max(n - s["size"][b], 1), best_share=s["sum"][b] / T if T > 0 else np.nan)

def allbut(c, *drop):
    """AND of every condition except the named ones"""
    return np.logical_and.reduce([v for k, v in c.items() if k not in drop])
def etfs():
    import json; return set(json.loads((ROOT / "research/ultimate_1119/round5/hunt_volume/H5V_symbols.json").read_text())["W"])
