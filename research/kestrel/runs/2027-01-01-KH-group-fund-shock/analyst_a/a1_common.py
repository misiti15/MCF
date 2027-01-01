"""KH-15 analyst A: shared helpers. Educational only - not financial advice.
Bar study (2-year history bars, DEV-score 2025-09-09..2026-05-21). Opens *_dev files only."""
import math
import numpy as np
import pandas as pd

SCR = "/home/user/kh15-scratch"
GROUPS = ["SEMI", "BIO", "GOLD", "ENER", "BANK", "HOME", "SOFT"]  # CHINA dropped by the group floor (BUILD.md)


def day_t(x):  # identical to mcf/analytics/robust.py day_t
    x = np.asarray(x, float); n = len(x)
    if n <= 2:
        return 0.0
    sd = x.std(ddof=1)
    return 0.0 if not sd > 0 else float(x.mean() / (sd / math.sqrt(n)))


def nw_t(x, L=5):  # carry t: Newey-West (Bartlett), 5 session lags, sessions in date order
    x = np.asarray(x, float); n = len(x)
    if n <= 2:
        return 0.0
    e = x - x.mean(); v = (e @ e) / n
    for l in range(1, L + 1):
        v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / math.sqrt(v / n)) if v > 0 else 0.0


def stats(v, label, n_events=None, n_units=None):
    v = v.dropna().astype(float).sort_index()
    s = v.sort_values(ascending=False)
    tot = v.sum()
    return dict(cell=label, events=n_events, units=n_units, sessions=int(len(v)), avg=float(v.mean()),
                wo_best=float(s.iloc[1:].mean()), wo_top2=float(s.iloc[2:].mean()), best_day=str(s.index[0]),
                best_share=float(s.iloc[0] / tot) if tot > 0 else float("nan"), day_t=day_t(v.values),
                carry_t=nw_t(v.values), pos_days=float((v > 0).mean()), median=float(v.median()), sd=float(v.std(ddof=1)))


def load_events():
    """One row per event with its tag-minute and control-minute hit rates (percent)."""
    sh = pd.read_parquet(f"{SCR}/shocks15_dev.parquet")
    cm = pd.read_parquet(f"{SCR}/ctrlmin15_dev.parquet")
    assert sh.session.max() <= "2026-05-21" and sh.session.min() >= "2025-09-09"
    cm = cm[cm.n_members > 0].copy()
    cm["hr"] = 100.0 * cm.n_hits / cm.n_members
    cm["base"] = 100.0 * cm.n_y1_ctl / cm.n_ranked_ctl
    cm["before"] = cm.t_ctl < cm.t
    g = cm.groupby("event_id")
    ev = sh[sh.is_event].set_index("event_id").copy()
    ev["hr_t"] = 100.0 * ev.n_hits_t / ev.n_tagged
    ev["hr_ctl"] = g.hr.mean()
    ev["base_ctl"] = g.base.mean()
    ev["n_ctl"] = g.size()
    ev["ctl_members"] = g.n_members.sum(); ev["ctl_hits"] = g.n_hits.sum()
    ev["hr_ctl_before"] = cm[cm.before].groupby("event_id").hr.mean()
    ev["hr_ctl_after"] = cm[~cm.before].groupby("event_id").hr.mean()
    ev["d"] = ev.hr_t - ev.hr_ctl
    return ev.reset_index(), cm
