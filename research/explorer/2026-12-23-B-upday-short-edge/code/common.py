"""Shared loader for the B1 study (generator panel dumped as memory-mapped .npy). Educational only - not financial advice."""
import os
from pathlib import Path
import numpy as np, pandas as pd

PANEL = Path(os.environ["B1_PANEL"])
STOP = {"t05s1": 1.0, "t1s1": 1.0, "t1s05": .5, "t05s05": .5, "hold": 1.0, "holdtr": 1.0}


class Panel:
    """a[col] is a read-only mmap; rows are ordered so each symbol-day (sd) is contiguous and time-sorted."""
    def __init__(self):
        self.a = {p.stem[2:]: np.load(p, mmap_mode="r") for p in PANEL.glob("a_*.npy")}
        for k in ("sd", "sym_codes", "day", "split"):
            setattr(self, k, np.load(PANEL / f"{k}.npy", mmap_mode="r"))
        self.days = pd.read_csv(PANEL / "days.csv", dtype=str)["date"].to_numpy(object)
        self.sym_names = pd.read_csv(PANEL / "syms.csv", dtype=str, keep_default_na=False)["symbol"].to_numpy(object)
        assert not any("2024-11-01" <= d <= "2025-02-28" for d in self.days), "locked block"
        d = pd.read_csv(PANEL / "spy_daytypes.csv", dtype={"date": str})
        m = dict(zip(d.date, d.daytype))
        self.daytype = np.array([m.get(x, "na") for x in self.days], object)     # per day index
        self.n, self.n_days = len(self.sd), len(self.days)
        self._c = {}

    def r(self, geom, idx, lr8=True):
        """Short R after costs at rows idx (lr8=False: the generator's own basis)."""
        r = np.asarray(self.a[f"r_short_{geom}"][idx], np.float64)
        if not lr8:
            return r
        bp = 0.25 * np.asarray(self.a["atr_d_pct"][idx], np.float64) * 100          # 1R in bp of price
        return r - (1.4 + 3.0 * (r <= -STOP[geom])) / bp

    def control(self, geom, idx, lr8=True, min_adv=95e6):
        """Mean R of ALL shorts in the universe at the same date and minute."""
        k = (geom, lr8, min_adv)
        if k not in self._c:
            rows = np.flatnonzero(np.asarray(self.a["adv20"]) >= min_adv)
            v = self.r(geom, rows, lr8); ok = np.isfinite(v); rows, v = rows[ok], v[ok]
            s = self.day[rows].astype(np.int64) * 2400 + self.a["tod"][rows]
            u, inv = np.unique(s, return_inverse=True)
            self._c[k] = (u, np.bincount(inv, v) / np.bincount(inv))
        u, mu = self._c[k]
        s = self.day[idx].astype(np.int64) * 2400 + self.a["tod"][idx]
        j = np.clip(np.searchsorted(u, s), 0, len(u) - 1)
        return np.where(u[j] == s, mu[j], np.nan)

    def first(self, idx):
        """First qualifying row per symbol-day (idx ascending)."""
        if not len(idx):
            return idx
        s = self.sd[idx]
        return idx[np.r_[True, s[1:] != s[:-1]]]


def stats(r, day):
    """n, avg, day-clustered t, avg w/o best day / top 2 days, best-day share (None if total <= 0)."""
    r, day = np.asarray(r, float), np.asarray(day)
    if not len(r):
        return {"n": 0}
    u, inv = np.unique(day, return_inverse=True)
    S, N, mu = np.bincount(inv, r), np.bincount(inv), r.mean()
    se = np.sqrt(((S - N * mu) ** 2).sum()) / len(r)
    o = np.argsort(-S)
    wo = lambda k: float((S.sum() - S[o[:k]].sum()) / (N.sum() - N[o[:k]].sum())) if len(S) > k else None
    return {"n": len(r), "days": len(u), "avg": float(mu), "t": float(mu / se) if se > 0 else None, "wo_best": wo(1), "wo_top2": wo(2),
            "best_share": float(S[o[0]] / S.sum()) if S.sum() > 0 else None}
