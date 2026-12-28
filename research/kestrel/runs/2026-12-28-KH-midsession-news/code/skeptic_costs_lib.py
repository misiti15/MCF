"""KH-02 skeptic (costs / universe / data lens): shared helpers. Educational only - not financial advice.
Bar study helpers; no trade simulator. Independent of analyst code."""
import math
import numpy as np
import pandas as pd

S = "/home/user/kh02-scratch"


def day_t(x):
    x = np.asarray(list(x), float)
    n = len(x)
    if n <= 2:
        return 0.0
    sd = x.std(ddof=1)
    return 0.0 if not sd > 0 else float(x.mean() / (sd / math.sqrt(n)))


def stats(df, col, by="session"):
    """n, sessions, mean of day means, avg per row, avg w/o best day, w/o top 2 days, best-day share, day t."""
    d = df[[by, col]].dropna()
    g = d.groupby(by)[col].agg(["sum", "count", "mean"])
    tot, n = g["sum"].sum(), int(g["count"].sum())
    srt = g.sort_values("sum", ascending=False)
    wo1 = (tot - srt["sum"].iloc[:1].sum()) / max(n - srt["count"].iloc[:1].sum(), 1)
    wo2 = (tot - srt["sum"].iloc[:2].sum()) / max(n - srt["count"].iloc[:2].sum(), 1)
    share = srt["sum"].iloc[0] / tot if tot > 0 else float("nan")
    return dict(n=n, sessions=len(g), day_mean=float(g["mean"].mean()), avg=float(tot / n) if n else float("nan"),
                wo_best=float(wo1), wo_top2=float(wo2), best_share=float(share), day_t=day_t(g["mean"]))


def fmt(s, k=4):
    bs = "n/a" if not np.isfinite(s["best_share"]) else f"{100 * s['best_share']:.0f}%"
    return (f"n {s['n']} sess {s['sessions']} daymean {s['day_mean']:+.{k}f} avg {s['avg']:+.{k}f} "
            f"wo_best {s['wo_best']:+.{k}f} wo_top2 {s['wo_top2']:+.{k}f} best_share {bs} day_t {s['day_t']:+.2f}")


def load(split):
    ev = pd.read_parquet(f"{S}/events_{split}.parquet")
    ct = pd.read_parquet(f"{S}/controls_{split}.parquet")
    return ev, ct


def p0(ev, ct, col="adj_atr_60", variant="P", delay=0, thr=0.10):
    """Frozen P0: delay 0, not earnings, absX >= thr, >= 1 variant-P control; excess = event - mean(controls)."""
    e = ev[(ev.delay == delay) & (~ev.is_earn) & (ev.absX >= thr)].copy()
    c = ct[(ct.variant == variant) & (ct.delay == delay)]
    cm = c.groupby("event_id")[col].mean().rename("ctrl")
    e = e.join(cm, on="event_id", how="inner")
    e["ex"] = e[col] - e["ctrl"]
    return e
