"""Shared walk-forward library for the Indicator Explorer (any indicator). Educational only - not financial advice.
Pack(dir): feature grids (sessions, 121 bars b=6..126, 200 names) made by build.py; rows are addressed by flat index into that grid.
Everything is walk-forward by calendar month: fit on the (up to) 240 sessions before the month, predict the month."""
import json
from pathlib import Path
import numpy as np, pandas as pd

class Pack:
    def __init__(self, d):
        self.d = Path(d); self.m = json.load(open(self.d / "meta.json")); self.dates = np.array(self.m["dates"]); self.sym = self.m["symbols"]; g0 = self.m["g0"]
        self.shape = (len(self.dates), 121, len(self.sym)); R = lambda n: np.load(self.d / f"raw_{n}.npy", mmap_mode="r"); c, fl = np.asarray(R("c")), np.asarray(R("filled")); s = slice(g0, g0 + 121)
        A = lambda x, h: x[:, g0 + h:g0 + h + 121] if g0 + h + 121 <= 130 else None
        self.c0 = c[:, s]; self.ret, self.up, live = {}, {}, (fl[:, s] == 0) & np.isfinite(np.asarray(R("atr"))[:, s])
        for h in (1, 2, 3):
            cn, fn = A(c, h), A(fl, h); r = np.where((fn == 0) & live, np.log(cn / self.c0) * 1e4, np.nan); self.ret[h] = r.ravel().astype(np.float32); self.up[h] = np.where(np.isfinite(r), (cn > self.c0).astype(float), np.nan).ravel().astype(np.float32)
        cn, m1 = A(c, 1), A(np.asarray(R("m1c")), 1); ok = np.isfinite(self.ret[1].reshape(self.shape)) & np.isfinite(m1)
        self.skip = np.where(ok, np.log(cn / m1) * 1e4, np.nan).ravel().astype(np.float32)      # move of the next bar AFTER its first minute (no shared price with the bar-b close: bounce check)
        self.valid = np.flatnonzero(np.isfinite(self.ret[1])); self.y = self.up[1]              # Hunch M1 label: next close > this close, a tie = no
        i = self.valid; self.day = i // (121 * len(self.sym)); self.month = np.array([x[:7] for x in self.dates])
    def b(self, i): return (i // len(self.sym)) % 121 + self.m["g0"]
    def s(self, i): return i % len(self.sym)
    def dayof(self, i): return i // (121 * len(self.sym))
    def tod(self, i): return np.searchsorted([60, 150, 270, 330], (self.b(i) + 1) * 3, side="left")   # Hunch's 5 time buckets
    def f(self, name, i): return np.load(self.d / f"{name}.npy", mmap_mode="r").reshape(-1)[i].astype(np.float32)
    def X(self, names, i):
        o = np.empty((len(i), len(names)), np.float32)
        for j, n in enumerate(names): o[:, j] = self.f(n, i)
        return o
    def folds(self, first="2025-09", window=240):
        """(month, train rows, test rows); train = the last `window` sessions strictly before the month's first session"""
        for m in sorted(set(self.month)):
            if m < first: continue
            t = np.flatnonzero(self.month == m); a = max(0, t[0] - window); w = 121 * len(self.sym); v = self.valid
            yield m, v[np.searchsorted(v, a * w):np.searchsorted(v, t[0] * w)], v[np.searchsorted(v, t[0] * w):np.searchsorted(v, (t[-1] + 1) * w)]
TOD = ["09:51-10:30", "10:33-12:00", "12:03-14:00", "14:03-15:00", "15:03-15:51"]
sig = lambda x: 1 / (1 + np.exp(-x)); logit = lambda p: np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))

class LR:
    """L2 logistic by Newton: z-scored inputs (clip 5, NaN = mean) + 5 time dummies + a per-ticker intercept (Hunch v2 C5 design)"""
    def __init__(self, l2=100., ticker=200, it=7): self.l2, self.G, self.it = l2, ticker, it
    def D(self, X, tod): return np.hstack([np.nan_to_num(np.clip((X - self.mu) / self.sd, -5, 5)), np.eye(5, dtype=np.float32)[tod]]).astype(np.float32)
    def fit(self, X, y, tod, g):
        self.mu = np.nanmean(X, 0, dtype=np.float64).astype(np.float32); sd = np.nanstd(X, 0, dtype=np.float64); self.sd = np.where(sd > 0, sd, 1).astype(np.float32); D = self.D(X, tod); p, G = D.shape[1], self.G; w = np.zeros(p + G); w[-G:] = 0; b0 = logit(y.mean())
        o = np.argsort(g, kind="stable"); cut = np.searchsorted(g[o], np.arange(G + 1)); Do = D[o]; yo = y[o].astype(np.float64); go = g[o]
        for _ in range(self.it):
            pr = sig(b0 + Do @ w[:p] + w[p:][go]); e = pr - yo; h = pr * (1 - pr); W = Do * h[:, None].astype(np.float32); H = np.zeros((p + G, p + G)); H[:p, :p] = Do.T.astype(np.float32) @ W
            for k in range(G): H[:p, p + k] = W[cut[k]:cut[k + 1]].sum(0, dtype=np.float64)
            H[p:, :p] = H[:p, p:].T; H[np.arange(p, p + G), np.arange(p, p + G)] = np.bincount(go, h, G); gr = np.r_[Do.T @ e, np.bincount(go, e, G)] + self.l2 * w; st = np.linalg.solve(H + np.eye(p + G) * self.l2, gr); w -= st
            if np.abs(st).max() < 1e-4: break
        self.w, self.b0, self.p = w, b0, p; return self
    def prob(self, X, tod, g):
        o = np.empty(len(X))
        for a in range(0, len(X), 500000): s = slice(a, a + 500000); o[s] = sig(self.b0 + self.D(X[s], tod[s]) @ self.w[:self.p] + self.w[self.p:][g[s]])
        return o

class Bin1:
    """one indicator -> P(up): 20 training-quantile bins (or the given categories), shrunk to the training base rate with weight k"""
    def __init__(self, nb=20, k=2000, cat=False): self.nb, self.k, self.cat = nb, k, cat
    def code(self, x): return np.where(np.isfinite(x), np.searchsorted(self.e, x, side="right"), len(self.e) + 1)
    def fit(self, x, y):
        v = x[np.isfinite(x)]; self.e = (np.unique(v)[1:] if self.cat else np.unique(np.quantile(v[:: max(1, len(v) // 2000000)], np.linspace(0, 1, self.nb + 1)[1:-1]))); c = self.code(x); n = len(self.e) + 2
        self.base = float(y.mean()); self.t = (np.bincount(c, y, n) + self.k * self.base) / (np.bincount(c, minlength=n) + self.k); return self
    def prob(self, x): return self.t[self.code(x)]

def bl(p, y): p = np.clip(p, 1e-6, 1 - 1e-6); return (p - y) ** 2, -(y * np.log(p) + (1 - y) * np.log(1 - p))
def skill(loss, loss0, day):
    """100 x (1 - sum loss / sum loss0) with a day-clustered SE (ratio estimator), t, 95% CI, share of days better, and without the best day"""
    u, k = np.unique(day, return_inverse=True); d = np.bincount(k, loss0 - loss); z = np.bincount(k, loss0); s = d.sum() / z.sum(); e = d - s * z; G = len(u); se = np.sqrt((e ** 2).sum() * G / max(G - 1, 1)) / z.sum(); j = int(np.argmax(d))
    return dict(skill=100 * s, se=100 * se, t=s / se if se > 0 else np.nan, lo=100 * (s - 1.96 * se), hi=100 * (s + 1.96 * se), days=G, n=len(day), days_better=float((d > 0).mean()), wo_best_day=100 * (d.sum() - d[j]) / (z.sum() - z[j]), best_day_share=float(d[j] / d.sum()) if d.sum() > 0 else np.nan)
def ece(p, y, nb=20):
    o = np.argsort(p, kind="stable"); return float(sum(abs(p[k].mean() - y[k].mean()) * len(k) for k in np.array_split(o, nb)) / len(p))
def daytype(pk):
    """hindsight day type: SPY open-to-close terciles over the evaluated days (a report split, never an input)"""
    j = pk.sym.index("SPY"); c = np.load(pk.d / "raw_c.npy", mmap_mode="r")[:, :, j]; o = np.load(pk.d / "raw_o.npy", mmap_mode="r")[:, 0, j]; last = np.array([x[np.isfinite(x)][-1] for x in c]); r = (last / o - 1) * 100; q = np.quantile(r, [1 / 3, 2 / 3]); return np.digitize(r, q), r, q
