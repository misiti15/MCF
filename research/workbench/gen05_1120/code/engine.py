"""GEN05-1120 glue around the WB-TOP30-1204 engine (E1). No new simulator: entries come from the feature pool
(pool.py = the parent module's own conditions on the lab frames), then evalx.walk_all (vectorised 1-minute walk,
solo_1130 walk_ext rules), bench10.add_r (LR8-basis costs + borrow) and bench10.book (ARENA U2 testing book).
Run with cwd = engine root and WBT = the WB-TOP30 work dir (evalx reads its inventory there).
Educational only - not financial advice."""
from __future__ import annotations
import glob, os, sys
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(os.environ["WB_CODE"])))  # research/workbench/wb_top30_1204/code
import evalx as E  # noqa: E402
B = E.B

LIVE_FIRST = "2026-10-09"
PARENT = dict(c1=0.35, c2=0.079, c3=-0.38, c4=0.71, use=("c1", "c2", "c3", "c4"), w=(1300, 1500), geom="holdtr", refire=False)
BOOKED = dict(cap=100, latch=-2.0, cf=0.15, symcap=3)          # ARENA U2 testing book (from session 2026-12-02)
TRADE = dict(cap=10 ** 9, latch=None, cf=0.15, symcap=10 ** 9)  # trade-level: same filters, no cap / latch


def load_pool(pdir):
    fs = sorted(glob.glob(str(Path(pdir) / "pool_*.parquet")))
    p = pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True)
    B.no_locked(p.date.unique())
    p = p.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    return p


def cond_mask(p, spec):
    m = (p.tod.to_numpy() >= spec["w"][0]) & (p.tod.to_numpy() <= spec["w"][1])
    use = spec["use"]
    with np.errstate(invalid="ignore"):
        if "c1" in use:
            m &= p.breadth_open.to_numpy(float) < spec["c1"]
        if "c2" in use:
            m &= p.macd_hist.to_numpy() >= np.float32(spec["c2"])
        if "c3" in use:
            m &= p.or_high_dist_atr.to_numpy() <= np.float32(spec["c3"])
        if "c4" in use:
            m &= p.upper_wick.to_numpy() >= np.float32(spec["c4"])
    return m


def entries(p, spec):
    """first hit per symbol-day (or refire chain) of the bars meeting spec -> entry rows with exit params."""
    x = p[cond_mask(p, spec)].reset_index(drop=True)
    idx = B.chain(x.symbol.to_numpy().astype(str), x.date.to_numpy().astype(str), x.tod.to_numpy(),
                  spec.get("refire", False), spec.get("cooldown", 6))
    return exits(x.iloc[idx].reset_index(drop=True), spec.get("geom", "holdtr"))


def exits(t, geom):
    t = t.copy()
    t["side"] = -1
    t["entry"] = t.close.astype(float)
    up, dn = {"holdtr": (np.nan, 1.0), "hold": (np.nan, 1.0), "t1s1": (1.0, 1.0)}[geom]
    R = 0.25 * t.atr_d.astype(float)
    t["stop"] = t.entry + dn * R
    t["tgt"] = t.entry - up * R
    t["risk"] = (t.entry - t.stop).abs()
    t["trail_trig"] = 1.0 if geom == "holdtr" else np.nan
    t["trail_dist"] = 1.0 if geom == "holdtr" else np.nan
    t["tstop"] = np.nan; t["tstop_r"] = 99.0; t["spy_exit"] = np.nan
    return t[(t.risk > 0) & np.isfinite(t.risk)]


def eligible(p):
    """pool rows a short could actually be taken on (price >= $5, ETB >= 90%, stop-cost filter 0.15R) - used to draw
    matched controls so that the book's filters do not thin them out."""
    e = p.close.astype(float)
    sc = (2 * (0.01 + e * 1e-4) + 0.02) / (0.25 * p.atr_d.astype(float))
    return (e >= 5) & p.symbol.map(E.ETB).fillna(0).ge(0.9).to_numpy() & (sc <= 0.15)


def run(T, workers=3):
    """T: entry rows with column 'var' -> walked, costed; returns trade-level (no book) frame with r."""
    T = T.reset_index(drop=True)
    W = E.walk_all(T, workers=workers)
    W = W.rename(columns={"px": "px"})
    return B.add_r(W)


def book(t, rules):
    out = []
    for v, g in t.groupby("var", sort=False):
        out.append(B.book(g, rules, E.ETB))
    return pd.concat(out, ignore_index=True) if out else t.iloc[:0]


def spy_pm(dates):
    """SPY 13:00 -> 15:55 return (%) per session (diagnosis only; hindsight)."""
    b = E.bars_for("SPY", min(dates), max(dates))
    hm = b.index.hour * 100 + b.index.minute
    d = np.asarray(b.index.date.astype(str))
    df = pd.DataFrame({"d": d, "hm": hm, "o": b.open.to_numpy(), "c": b.close.to_numpy()})
    a = df[df.hm == 1300].groupby("d").o.first()
    z = df[df.hm == 1554].groupby("d").c.first()
    r = ((z / a - 1) * 100).dropna()
    return r


def daytype(r):
    return np.where(r <= -0.30, "DA", np.where(r >= 0.30, "UA", "FLAT"))
