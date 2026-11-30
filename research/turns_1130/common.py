"""TURNS_1130 shared helpers: splits, classes, LIVE-L / LR8 costs, clustered statistics.
Educational only - not financial advice."""
import json
import math
import re
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "."); sys.path.insert(0, "research/primshorts_1126")
import calib_live as CL  # noqa: E402
from mcf.research.gates import tod_cost_mult  # noqa: E402

LOCK = ("2024-11-01", "2025-02-28")
CELLS = json.load(open("research/primshorts_1126/cells_live.json"))
FEAT_I = ["rsi2", "rsi5", "rsi14", "rsi5_turn", "vwap_dist", "vwap_reclaim", "vol_tod", "vol3_tod", "upvol6", "lwick",
          "engulf", "higher_low", "brk3", "macd_turn", "bb_pctb", "bb_reentry", "stoch_k", "stoch_cross", "stretch_atr",
          "speed", "tod", "rs_spy", "gap", "dist_open"]
FEAT_D = [f for f in FEAT_I if f not in ("tod", "dist_open")]
BINARY = {"vwap_reclaim", "engulf", "higher_low", "brk3", "bb_reentry", "stoch_cross"}
KINDS = {1: "stop", 2: "target", 0: "market"}


def no_locked(dates):
    d = pd.Series(list(dates)).astype(str)
    assert not ((d >= LOCK[0]) & (d <= LOCK[1])).any(), "locked block row found"


def period(d):
    if ("2024-10-01" <= d <= "2024-10-31") or ("2025-03-01" <= d <= "2025-09-30"):
        return "FIT"
    if "2025-10-01" <= d <= "2026-11-04":
        return "CHECK"
    if "2023-01-03" <= d <= "2024-09-13":
        return "T2"
    return "none"


LEV = re.compile(r"(2x|3x|-2x|-3x|ultra|leveraged|bull |bear |inverse|short |daily .*(bull|bear)|1\.5x|2\.0x)", re.I)
ETF = re.compile(r"(etf|\bfund\b|ishares|spdr|proshares|direxion|vanguard|graniteshares|tradr|defiance|"
                 r"t-rex|roundhill|global x|vaneck|wisdomtree|select sector|grayscale|(bitcoin|ether|gold|silver|oil|qqq).*trust)", re.I)


def classes():
    u = pd.read_csv("/home/user/MCF/data/universe.csv", usecols=["symbol", "name"])
    nm = u.set_index("symbol").name.fillna("").astype(str)
    cls = {}
    for s, n in nm.items():
        if ETF.search(n) and LEV.search(n):
            cls[s] = "levETF"
        elif ETF.search(n):
            cls[s] = "ETF"
        else:
            cls[s] = "stock"
    return cls


def livel(price, risk, kind_code):
    kd = pd.Series(np.asarray(kind_code)).map(KINDS).to_numpy()
    return CL.predict_R(CELLS, np.asarray(price, float), np.asarray(risk, float), kd)


def lr8_cost(price, risk, kind_code, minute, exit_px):
    em = np.asarray(minute, int); tod = (570 + em) // 60 * 100 + (570 + em) % 60
    ec = (0.01 + np.asarray(price) * 1e-4) * tod_cost_mult(tod)
    xc = 0.01 + np.asarray(exit_px) * 1e-4 + np.where(np.asarray(kind_code) == 1, 0.02, 0.0)
    xc = np.where(np.asarray(kind_code) == 2, 0.0, xc)
    return (ec + xc) / np.asarray(risk)


def rstats(r, days):
    """mean R, day-clustered t, best-day share, avg w/o best day."""
    r = np.asarray(r, float); days = np.asarray(days)
    n = len(r)
    if n < 2:
        return dict(n=n, mean=float(r.mean()) if n else np.nan, t=np.nan, best_share=np.nan, wo_best=np.nan, days=0)
    m = r.mean()
    df = pd.DataFrame({"d": days, "r": r})
    g = df.groupby("d").r.agg(["sum", "size"])
    se = math.sqrt(((g["sum"] - g["size"] * m) ** 2).sum()) / n
    tot = r.sum(); bd = g["sum"].idxmax()
    share = g["sum"].max() / tot if tot > 0 else np.nan
    wo = (tot - g.loc[bd, "sum"]) / max(1, n - g.loc[bd, "size"])
    return dict(n=n, mean=float(m), t=float(m / se) if se > 0 else np.nan, best_share=float(share) if share == share else None,
                wo_best=float(wo), days=int(len(g)))


def clustered_rank_t(x, y, days):
    """cluster-robust score t for zero covariance between rank(x) and y (days as clusters)."""
    x = np.asarray(x, float); y = np.asarray(y, float)
    r = pd.Series(x).rank(pct=True).to_numpy() - 0.5
    u = (r - r.mean()) * (y - y.mean())
    g = pd.Series(u).groupby(np.asarray(days)).sum().to_numpy()
    den = math.sqrt((g ** 2).sum())
    return float(g.sum() / den) if den > 0 else np.nan, g


def auc(y, s):
    from sklearn.metrics import roc_auc_score
    y = np.asarray(y); s = np.asarray(s, float)
    if len(np.unique(y)) < 2:
        return np.nan
    return float(roc_auc_score(y, s))
