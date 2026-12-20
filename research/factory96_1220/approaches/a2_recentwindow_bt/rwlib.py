"""a2_recentwindow_bt helpers: recent-window 2-year-backtest features (point-in-time, dates < live_start).
Educational only - not financial advice."""
import numpy as np, pandas as pd
from pathlib import Path

HERE = Path(__file__).resolve().parent
SH = HERE.parent / "shared"
WINDOWS = (20, 40, 60, 80, 120, 160, 250, 0)  # 0 = every backtest session before live start


def wo_best(day_sum, day_n):
    if len(day_sum) < 2:
        return np.nan
    k = int(np.argmax(day_sum))
    n = day_n.sum() - day_n[k]
    return (day_sum.sum() - day_sum[k]) / n if n > 0 else np.nan


def day_t(x):
    x = np.asarray(x, float)
    if len(x) < 3 or x.std(ddof=1) == 0:
        return np.nan
    return x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))


def rw_features(bt, feats):
    """bt: setup,date,r,cost trade rows (2-year backtest rerun 12-18). feats: setup, live_start."""
    cal = np.array(sorted(bt.date.unique()))
    locked = (cal >= "2024-11-01") & (cal <= "2025-02-28")
    assert not locked.any()
    g = bt.groupby(["setup", "date"]).agg(s=("r", "sum"), n=("r", "size"), c=("cost", "sum")).reset_index()
    by = {k: v for k, v in g.groupby("setup")}
    rows = []
    for st, ls in feats[["setup", "live_start"]].itertuples(index=False):
        if st not in by:
            continue
        d = by[st]
        before = cal[cal < ls]
        row = {"setup": st, "rw_gap_days": int((cal >= ls).sum() == 0)}
        for N in WINDOWS:
            lo = before[-N] if (N and len(before) >= N) else before[0]
            q = d[(d.date >= lo) & (d.date < ls)]
            ns = N if N else len(before)
            n = q.n.sum()
            p = f"rw{N}_"
            row[p + "n"] = n
            row[p + "perday"] = n / max(ns, 1)
            row[p + "days"] = len(q)
            row[p + "avg"] = q.s.sum() / n if n else np.nan
            row[p + "cost"] = q.c.sum() / n if n else np.nan
            row[p + "wob"] = wo_best(q.s.to_numpy(), q.n.to_numpy()) if n else np.nan
            row[p + "dayt"] = day_t((q.s / q.n).to_numpy()) if n else np.nan
            row[p + "tot"] = q.s.sum()
        rows.append(row)
    return pd.DataFrame(rows)


def live_window_labels(lots, W):
    """First-W-active-day record (TRAIN only; used for extra tuning panels W15/W20)."""
    out = []
    for st, h in lots.groupby("strategy"):
        dd = h.groupby("date").r.agg(["sum", "size"]).sort_index()
        if len(dd) < W:
            continue
        dd = dd.iloc[:W]
        n = dd["size"].sum()
        wb = wo_best(dd["sum"].to_numpy(), dd["size"].to_numpy())
        dt = day_t((dd["sum"] / dd["size"]).to_numpy())
        avg = dd["sum"].sum() / n
        out.append({"setup": st, f"w{W}_avg": avg, f"w{W}_wo_best": wb, f"w{W}_day_t": dt,
                    f"w{W}_good": int(wb > 0),
                    f"w{W}_verdict": "GOOD" if (wb > 0 and dt > 0.5) else ("BAD" if (avg <= 0 and wb <= 0) else "MIXED")})
    return pd.DataFrame(out)
