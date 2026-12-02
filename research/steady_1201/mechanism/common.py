"""STEADY-1201 mechanism leg: shared helpers - bar loading (lock-guarded), splits, LIVE-L / LR8 costs, stats.
Educational only - not financial advice."""
import json, os
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(HERE + "/../../..")
HIST = "/home/user/MCF/data/cache_hist/1Min"; FRESH = "/home/user/MCF/data/cache_fresh/1Min"
MDATA = os.environ.get("MDATA", "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/mdata")
LOCK = ("2024-11-01", "2025-02-28")
CELLS = json.load(open(ROOT + "/research/primshorts_1126/cells_live.json"))
PB = [5, 10, 20, 50, 100, 1e9]; PBL = ["5-10", "10-20", "20-50", "50-100", "100+"]


def split_of(d):
    d = np.asarray(d).astype(str)
    return np.select([d < "2022-10-01", d < "2023-01-01", d <= "2024-09-30", (d >= "2024-10-01") & (d <= "2024-10-31"),
                      (d >= "2025-03-01") & (d <= "2025-09-30"), (d >= "2025-10-01") & (d <= "2026-11-27")],
                     ["EARLY", "EARLY", "T2", "FIT", "FIT", "CHECK"], "OUT")


def assert_unlocked(dates):
    d = pd.Series(np.asarray(dates).astype(str))
    bad = d[(d >= LOCK[0]) & (d <= LOCK[1])]
    assert bad.empty, f"locked block touched: {bad.iloc[0]}"


def load(sym, early=False):
    """1-minute RTH bars for sym, 2022-10..2026-11-27 (+2018-2022-09 for SPY/QQQ/IWM when early), locked block dropped
    BEFORE anything else reads the frame. Columns: open high low close volume, date (str), mn (minutes since midnight)."""
    parts = []
    for p in (f"{FRESH}/{sym}.parquet", f"{HIST}/{sym}.parquet"):
        if os.path.exists(p):
            parts.append(pd.read_parquet(p))
    for p in ([f"{MDATA}/early_{y}.parquet" for y in range(2018, 2023)] if early else []) + [f"{MDATA}/etf_tail.parquet"]:
        if os.path.exists(p):
            x = pd.read_parquet(p, filters=[("symbol", "==", sym)])
            if len(x):
                x = x.set_index("ts").drop(columns="symbol")
                x.index = pd.DatetimeIndex(x.index).tz_convert("America/New_York")
                parts.append(x)
    if not parts:
        return None
    b = pd.concat(parts)
    b.index = pd.DatetimeIndex(b.index).tz_convert("America/New_York")
    b = b[~b.index.duplicated(keep="last")].sort_index()
    ds = b.index.strftime("%Y-%m-%d")
    keep = ~((ds >= LOCK[0]) & (ds <= LOCK[1]))
    b = b[keep]; ds = ds[keep]
    mn = b.index.hour * 60 + b.index.minute
    rth = (mn >= 570) & (mn < 960)
    b = b[rth].copy(); b["date"] = ds[rth]; b["mn"] = mn[rth]
    b = b[b.date <= "2026-11-27"]
    assert_unlocked(b.date.unique())
    return b


def livel_cost(price, width_bps, kind):
    """LIVE-L (primshorts_1126 cells_live.json): cost_R = a / width_bps + b per price bucket x exit kind."""
    price = np.asarray(price, float); w = np.asarray(width_bps, float); kind = np.asarray(kind).astype(str)
    pb = pd.cut(price, PB, labels=PBL, right=False).astype(str)
    ab = np.array([CELLS.get(f"{p}|{k}", CELLS[f"*|{k}"])[:2] for p, k in zip(pb, kind)], float).reshape(-1, 2)
    return ab[:, 0] / w + ab[:, 1]


def lr8_cost(price, width_bps, kind, side, exit_px=None):
    """LR8 (mcf/costs.py live_model, 2026 fee rates) in R: entry 1 bp; exit market max(1c,1bp) / stop max(2c,4bp) /
    target 0; SEC 20.60/M on the sell side, TAF 0.000195/sh sold, CAT 0.00005/sh/side."""
    p = np.asarray(price, float); w = np.asarray(width_bps, float) * p / 1e4; kind = np.asarray(kind).astype(str)
    xp = p if exit_px is None else np.asarray(exit_px, float)
    ex = np.where(kind == "stop", np.maximum(0.02, 4e-4 * xp), np.where(kind == "market", np.maximum(0.01, 1e-4 * xp), 0.0))
    sell_px = np.where(np.asarray(side) > 0, xp, p)
    fees = 20.6e-6 * sell_px + 0.000195 + 2 * 0.00005
    return (1e-4 * p + ex + fees) / w


def dstats(r, dates, weeks=None, months=None):
    """Per-trade and day-clustered statistics of net R."""
    r = np.asarray(r, float); d = pd.Series(r).groupby(np.asarray(dates)).sum()
    n = len(r); nd = len(d)
    out = dict(n=n, days=nd, r=round(r.mean(), 4) if n else None)
    if nd > 2:
        out["t"] = round(d.mean() / (d.std(ddof=1) / np.sqrt(nd)), 2)
        out["green_day"] = round((d > 0).mean(), 3)
        di = pd.to_datetime(d.index)
        w = d.groupby(di.to_period("W")).sum(); m = d.groupby(di.to_period("M")).sum()
        out["green_week"] = round((w > 0).mean(), 3); out["pos_month"] = round((m > 0).mean(), 3)
        tot = d.sum(); out["tot"] = round(tot, 2)
        out["best_share"] = round(d.max() / tot, 3) if tot > 0 else None
        out["r_wo_best"] = round((r.sum() - d.max()) / max(n - (pd.Series(np.asarray(dates)) == d.idxmax()).sum(), 1), 4)
    return out
