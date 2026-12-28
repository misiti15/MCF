"""KH-03 skeptic (LEAK): own re-implementation from the reduced 1-minute grids. Educational only - not financial advice.

Research only. Bar study on 2-year history bars / Live session bars (not Live trades, not the MCF backtest engine).
Written from PREREG.md sections 3-6 without importing the builder's or the analysts' code.

Conventions (PREREG section 5): minute index m = minutes after 09:30 ET, bar stamp = bar START, C[m] = close of the
bar that starts at m (known at clock m + 1:00).
"""
from __future__ import annotations

import glob
import json
import math
import os

import numpy as np
import pandas as pd

S = os.environ.get("KH03_SCRATCH", "/home/user/kh03-scratch")
HALF = ["2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"]
SHORT = ["2026-12-02", "2026-12-15"]
BLOCKS = [("warmup", "2025-03-03", "2025-03-28"), ("dev", "2025-03-31", "2026-05-21"),
          ("purge", "2026-05-22", "2026-05-29"), ("holdout", "2026-06-01", "2026-12-23")]
EX = ["COIN", "HOOD", "CRCL", "GLXY", "FIGR", "BLSH"]
MIN = ["MARA", "RIOT", "CLSK", "HUT", "CIFR", "IREN", "WULF", "CORZ", "BTDR"]
TRE = ["MSTR", "BMNR", "SBET"]
LEV = ["BITX", "MSTU", "MSTX", "CONL"]
CTL = ["FBTC", "GBTC", "BITO"]
STK = EX + MIN + TRE
ETHSET = ["BMNR", "SBET", "ETHU", "COIN", "HOOD"]
SYMS = sorted(set(STK + LEV + CTL + ETHSET + ["IBIT", "ETHA", "SPY", "QQQ"]))
IX = {s: i for i, s in enumerate(SYMS)}
NM = 390


def block_of(d: str) -> str:
    for b, lo, hi in BLOCKS:
        if lo <= d <= hi:
            return b
    return "none"


class World:
    """All good sessions as [session, symbol, minute] arrays; NaN = no bar in that minute."""

    def __init__(self, last_day: str = "2026-12-23"):
        days = []
        for f in sorted(glob.glob(f"{S}/meta/20*.json")):
            m = json.load(open(f))
            d = m["session"]
            assert d >= "2025-03-01", d                      # locked block guard
            if d > last_day or d in HALF or d in SHORT or block_of(d) == "none":
                continue
            if not (m["spy_bars"] >= 385 and m["n_late330"] >= 2000):   # the FULL test, from the pack facts
                continue
            days.append((d, m["tier"]))
        self.days = [d for d, _ in days]
        self.tier = dict(days)
        self.block = {d: block_of(d) for d in self.days}
        n = len(self.days)
        sh = (n, len(SYMS), NM)
        self.O, self.H, self.L, self.C, self.V = (np.full(sh, np.nan) for _ in range(5))
        self.inpack = np.zeros((n, len(SYMS)), bool)
        for i, d in enumerate(self.days):
            z = np.load(f"{S}/bars/{d}.npz", allow_pickle=False)
            for j, s in enumerate(z["syms"]):
                k = IX.get(str(s))
                if k is None:
                    continue
                self.inpack[i, k] = True
                for a, key in ((self.O, "O"), (self.H, "H"), (self.L, "L"), (self.C, "C"), (self.V, "V")):
                    a[i, k] = z[key][j]
        self.has = np.isfinite(self.C)
        pos = np.where(self.has, np.arange(NM), -1)
        self.lastbar = np.maximum.accumulate(pos, axis=2)    # index of the last real bar at or before m
        self.si = {d: i for i, d in enumerate(self.days)}

    # ----------------------------------------------------------------- prices
    def last_close(self, i, k, m):
        """Close of the last real bar of (session i, symbol k) starting at or before minute m; NaN if none."""
        if m < 0:
            return np.nan
        j = self.lastbar[i, k, min(m, NM - 1)]
        return self.C[i, k, j] if j >= 0 else np.nan

    def open_or_prev(self, i, k, m):
        o = self.O[i, k, m]
        return o if np.isfinite(o) else self.last_close(i, k, m - 1)

    # ----------------------------------------------------------------- trailing estimates (prior sessions only)
    def own_sd(self, sym):
        k = IX[sym]
        out = np.full(len(self.days), np.nan)
        for i in range(len(self.days)):
            c = self.C[i, k]
            r = np.log(c[20:385]) - np.log(c[19:384])        # t = 09:50 .. 15:54, consecutive real bars only
            r = r[np.isfinite(r)]
            if len(r) >= 30:
                out[i] = r.std(ddof=1)
        return out

    def sigma(self, sym):
        sd = self.own_sd(sym)
        out = np.full(len(self.days), np.nan)
        for i in range(20, len(self.days)):
            w = sd[i - 20:i]                                 # strictly earlier sessions
            if np.all(np.isfinite(w)):
                out[i] = np.median(w)
        return out

    def five_min(self, i, k):
        """5-minute log returns on the clock grid 09:50, 09:55 .. 15:55 (price at a stamp = last close before it);
        usable when at least one real bar lies inside the 5 minutes."""
        g = np.arange(20, 386, 5)
        p = np.array([self.last_close(i, k, x - 1) for x in g])
        r = np.log(p[1:]) - np.log(p[:-1])
        nb = np.array([self.has[i, k, a:b].sum() for a, b in zip(g[:-1], g[1:])])
        return r, np.isfinite(r) & (nb > 0)

    def betas(self, hedge: str, names, nwin: int = 20, need: int = 15):
        """Two-factor OLS (intercept, hedge fund, SPY) of 5-minute returns over the prior nwin sessions; needs `need`
        of them with >= 60 usable returns. Returns {name: (bT[session], bS[session])} clipped, NaN where no beta."""
        n = len(self.days)
        r5 = {}
        for s in set(names) | {hedge, "SPY"}:
            k = IX[s]
            r5[s] = [self.five_min(i, k) for i in range(n)]
        out = {}
        for s in names:
            bT, bS = np.full(n, np.nan), np.full(n, np.nan)
            for i in range(nwin, n):
                ys, xs, zs, used = [], [], [], 0
                for j in range(i - nwin, i):                 # strictly earlier sessions
                    u = r5[s][j][1] & r5[hedge][j][1] & r5["SPY"][j][1]
                    if u.sum() < 60:
                        continue
                    ys.append(r5[s][j][0][u]); xs.append(r5[hedge][j][0][u]); zs.append(r5["SPY"][j][0][u])
                    used += 1
                if used < need:
                    continue
                y, x1, x2 = np.concatenate(ys), np.concatenate(xs), np.concatenate(zs)
                A = np.column_stack([np.ones(len(y)), x1, x2])
                co = np.linalg.lstsq(A, y, rcond=None)[0]
                bT[i], bS[i] = min(max(co[1], 0.0), 6.0), min(max(co[2], -2.0), 6.0)
            out[s] = (bT, bS)
        return out

    def pit(self, names):
        """Point-in-time flag without the beta: in the pack today and on each of the prior 20 sessions, prior close
        >= $5, median dollar volume of the prior 20 sessions >= $50M. (The builder also asks for an ATR14.)"""
        n = len(self.days)
        out = {}
        for s in names:
            k = IX[s]
            dv = np.nansum(self.C[:, k] * self.V[:, k], axis=1)
            pc = np.array([self.last_close(i, k, NM - 1) for i in range(n)])
            f = np.zeros(n, bool)
            for i in range(20, n):
                f[i] = (self.inpack[i - 20:i + 1, k].all() and pc[i - 1] >= 5 and np.median(dv[i - 20:i]) >= 50e6)
            out[s] = f
        return out

    def atr14(self, sym):
        """Simple mean of the last 14 true ranges from PRIOR daily bars built from the minute grid."""
        k = IX[sym]
        n = len(self.days)
        hi, lo = np.nanmax(self.H[:, k], axis=1), np.nanmin(self.L[:, k], axis=1)
        cl = np.array([self.last_close(i, k, NM - 1) for i in range(n)])
        tr = np.full(n, np.nan)
        for i in range(1, n):
            tr[i] = max(hi[i] - lo[i], abs(hi[i] - cl[i - 1]), abs(lo[i] - cl[i - 1]))
        out = np.full(n, np.nan)
        for i in range(15, n):
            w = tr[i - 14:i]
            if np.all(np.isfinite(w)):
                out[i] = w.mean()
        return out

    # ----------------------------------------------------------------- shocks
    def shocks(self, sym, sigma, K, form=1, t_hi=355, refract=31, series=None):
        """[(session index, t, side, z, ret)] - uses closes up to bar t only. `series` overrides the close grid
        (e.g. spot BTC/USD) and must be [session, minute]."""
        k = IX.get(sym)
        t_lo = 20 if form == 1 else 24
        ev = []
        for i in range(len(self.days)):
            if not np.isfinite(sigma[i]) or sigma[i] <= 0:
                continue
            c = self.C[i, k] if series is None else series[i]
            nxt = t_lo
            for t in range(t_lo, t_hi + 1):
                if t < nxt:
                    continue
                a, b = c[t], c[t - form]
                if not (np.isfinite(a) and np.isfinite(b)):
                    continue
                r = math.log(a / b)
                z = r / (sigma[i] * math.sqrt(form))
                if abs(z) >= K and r != 0:
                    ev.append((i, t, 1 if r > 0 else -1, z, r))
                    nxt = t + refract
        return ev

    # ----------------------------------------------------------------- one follower row
    def follower(self, i, t, side, name, hedge, bT, bS, h, delay=2, form=1, entry="open"):
        """Hedged drift (bp) of one follower after a shock in bar t, or None when the registered guards fail.
        entry='open'  : open of the follower's bar at t + delay, else t + delay + 1 (registered: delay 2)
        entry='close_t': the close of the shock bar itself (NOT takeable; latency ceiling only)."""
        k, kT, kS = IX[name], IX[hedge], IX["SPY"]
        t0 = t if form == 1 else t - 4
        if not self.has[i, k, t]:
            return None                                       # stale guard: a follower bar in the shock minute
        if not self.has[i, k, t0 - 3:t0].any():
            return None                                       # reference bar in t0-3 .. t0-1
        if entry == "close_t":
            me = t + 1                                        # prices at the END of minute t = start of minute t+1
            Fe, Te, Se = self.C[i, k, t], self.last_close(i, kT, t), self.last_close(i, kS, t)
        else:
            me = None
            for m in (t + delay, t + delay + 1):
                if m < NM and self.has[i, k, m]:
                    me = m
                    break
            if me is None:
                return None
            Fe, Te, Se = self.O[i, k, me], self.open_or_prev(i, kT, me), self.open_or_prev(i, kS, me)
        kx = me + h - 1                                       # last minute of the horizon window
        if kx > NM - 1:
            return None
        j = self.lastbar[i, k, kx]
        if j < kx - 2 or j < me:
            return None                                       # exit bar within the last 3 minutes of the window
        Fh, Th, Sh = self.C[i, k, j], self.last_close(i, kT, kx), self.last_close(i, kS, kx)
        rf, rt, rs = math.log(Fh / Fe), math.log(Th / Te), math.log(Sh / Se)
        return {"H": side * (rf - bT * rt - bS * rs) * 1e4, "raw": side * rf * 1e4, "trig": side * rt * 1e4,
                "spy": side * rs * 1e4, "bTtrig": bT * side * rt * 1e4, "bSspy": bS * side * rs * 1e4, "me": me, "Fe": Fe,
                "bT": bT, "bS": bS}


# --------------------------------------------------------------------- statistics (per PREREG section 6)
def day_stats(df: pd.DataFrame, col: str, by: str = "session") -> dict:
    d = df[[by, col]].dropna()
    if not len(d):
        return {"n": 0, "sessions": 0}
    g = d.groupby(by)[col]
    dm, tot, cnt = g.mean(), g.sum(), g.count()
    T = len(dm)
    sd = dm.std(ddof=1) if T > 2 else float("nan")
    order = tot.sort_values(ascending=False).index
    total = float(tot.sum())

    def without(kk):
        keep = order[kk:]
        return float(tot[keep].sum() / cnt[keep].sum()) if len(keep) else float("nan")

    return {"n": int(len(d)), "sessions": int(T), "avg_day": float(dm.mean()), "avg_event": float(d[col].mean()),
            "wo_best": without(1), "wo_top2": without(2),
            "best_share": float(tot[order[0]] / total) if total > 0 else None,
            "day_t": float(dm.mean() / (sd / math.sqrt(T))) if sd and sd > 0 else 0.0}


def fmt(s: dict, k: int = 2) -> str:
    if not s.get("n"):
        return "n 0"
    bs = "n/a" if s["best_share"] is None else f"{100 * s['best_share']:.0f}%"
    return (f"n {s['n']} / {s['sessions']} sess | avg(day means) {s['avg_day']:+.{k}f} | per event {s['avg_event']:+.{k}f} | "
            f"w/o best day {s['wo_best']:+.{k}f} | w/o top2 {s['wo_top2']:+.{k}f} | best-day share {bs} | day t {s['day_t']:+.2f}")
