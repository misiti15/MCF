"""KH-03 Analyst C - independent re-implementation from the reduced 1-minute bar grids (DEV + warm-up only).
Educational only - not financial advice. Bar study on 2-year history bars; not Live trades.
Own code: does not import the builder's module and does not read its outcome columns."""
import math, os
import numpy as np, pandas as pd

S = "/home/user/kh03-scratch"
DEV_END = "2026-05-21"
EX = ["COIN", "HOOD", "CRCL", "GLXY", "FIGR", "BLSH"]
MIN = ["MARA", "RIOT", "CLSK", "HUT", "CIFR", "IREN", "WULF", "CORZ", "BTDR"]
TRE = ["MSTR", "BMNR", "SBET"]
LEV = ["BITX", "MSTU", "MSTX", "CONL"]
CTL = ["FBTC", "GBTC", "BITO"]
ETH = ["BMNR", "SBET", "ETHU", "COIN", "HOOD"]
STK = EX + MIN + TRE
SETS = {"STK": STK, "MIN": MIN, "LEV": LEV, "CTL": CTL, "EX": EX, "TRE": TRE, "ETH": ETH}
ALL = sorted(set(STK + LEV + CTL + ETH + ["IBIT", "ETHA", "SPY", "QQQ"]))
IX = {s: i for i, s in enumerate(ALL)}
HS = (5, 15, 30)


def guard(path):
    b = os.path.basename(path)
    assert b.endswith("_dev.parquet"), f"refusing to open non-dev file {b}"
    return path


def dev(name):
    return pd.read_parquet(guard(f"{S}/{name}_dev.parquet"))


def day_t(x):
    x = np.asarray(x, float); n = len(x)
    if n <= 2: return 0.0
    sd = x.std(ddof=1)
    return 0.0 if not sd > 0 else float(x.mean() / (sd / math.sqrt(n)))


def stats(df, col, by="session"):
    """KH-02 / robust.py convention: day mean + day t on per-session means; per-event avg; w/o best day and
    top 2 days by session total; best session's share of the total."""
    df = df[np.isfinite(df[col])]
    if len(df) == 0: return {"n": 0, "sessions": 0}
    g = df.groupby(by)[col].agg(["sum", "count", "mean"])
    n, T = int(g["count"].sum()), len(g); tot = float(g["sum"].sum())
    srt = g.sort_values("sum", ascending=False)
    def wo(k):
        r = srt.iloc[k:]
        return float(r["sum"].sum() / r["count"].sum()) if len(r) else float("nan")
    return dict(n=n, sessions=T, day_mean=float(g["mean"].mean()), day_t=day_t(g["mean"].values),
                avg=tot / n, wo_best=wo(1), wo_top2=wo(2),
                best_share=float(srt["sum"].iloc[0] / tot) if tot > 0 else float("nan"),
                best_day=str(srt.index[0]), sd_day=float(g["mean"].std(ddof=1)) if T > 1 else float("nan"))


def fmt(r, k=2):
    if not r.get("n"): return "n 0"
    bs = "n/a" if not np.isfinite(r["best_share"]) else f"{100*r['best_share']:.0f}%"
    return (f"n {r['n']} / {r['sessions']} sess | day mean {r['day_mean']:+.{k}f} | day t {r['day_t']:+.2f} | "
            f"avg {r['avg']:+.{k}f} | w/o best {r['wo_best']:+.{k}f} | w/o top2 {r['wo_top2']:+.{k}f} | best-day share {bs}")


def md_row(label, r, k=2):
    if not r.get("n"): return f"| {label} | 0 | 0 | | | | | | |"
    bs = "n/a" if not np.isfinite(r["best_share"]) else f"{100*r['best_share']:.0f}%"
    return (f"| {label} | {r['n']} | {r['sessions']} | {r['day_mean']:+.{k}f} | {r['day_t']:+.2f} | {r['avg']:+.{k}f} | "
            f"{r['wo_best']:+.{k}f} | {r['wo_top2']:+.{k}f} | {bs} |")

MD_HEAD = ("| row | n events | sessions | day mean | day t | avg / event | w/o best day | w/o top 2 days | best-day share |\n"
           "|---|---|---|---|---|---|---|---|---|")


class Bars:
    """Good sessions up to DEV_END (warm-up + DEV). Arrays [session, symbol, 390]; NaN = no bar."""
    def __init__(self):
        ss = pd.read_csv(f"{S}/sessions.csv", dtype={"session": str})
        ss = ss[(ss.session <= DEV_END) & (ss.good)]
        assert ss.session.max() <= DEV_END and ss.session.min() >= "2025-03-01"
        self.sessions = ss.session.tolist(); self.block = dict(zip(ss.session, ss.block))
        n = len(self.sessions)
        self.O = np.full((n, len(ALL), 390), np.nan); self.H = self.O.copy(); self.L = self.O.copy()
        self.C = self.O.copy(); self.V = self.O.copy()
        for i, d in enumerate(self.sessions):
            assert d <= DEV_END
            z = np.load(f"{S}/bars/{d}.npz", allow_pickle=True)
            for j, sy in enumerate(z["syms"]):
                k = IX.get(str(sy))
                if k is None: continue
                self.O[i, k] = z["O"][j]; self.H[i, k] = z["H"][j]; self.L[i, k] = z["L"][j]
                self.C[i, k] = z["C"][j]; self.V[i, k] = z["V"][j]
        self.has = np.isfinite(self.C)
        idx = np.where(self.has, np.arange(390), -1)
        self.last = np.maximum.accumulate(idx, axis=2)           # last bar at or before m (-1 none)
        self.si = {d: i for i, d in enumerate(self.sessions)}
        self.dev_idx = [i for i, d in enumerate(self.sessions) if self.block[d] == "dev"]

    def lc(self, i, k, m):
        """last close at or before minute m (array ok)"""
        l = self.last[i, k, m]
        return np.where(l >= 0, self.C[i, k, np.maximum(l, 0)], np.nan), l

    # ---------- trailing quantities (prior 20 good sessions) ----------
    def sigma(self, sym):
        k = IX[sym]; n = len(self.sessions); sd = np.full(n, np.nan)
        for i in range(n):
            c = self.C[i, k]; r = np.log(c[20:385] / c[19:384])     # t = 09:50..15:54
            r = r[np.isfinite(r)]
            if len(r) > 1: sd[i] = r.std(ddof=1)
        out = np.full(n, np.nan)
        for i in range(20, n):
            w = sd[i - 20:i]
            if np.isfinite(w).all(): out[i] = np.median(w)
        return out, sd

    def fivemin(self, sym, shift=1):
        """5-minute log returns on the clock grid 09:50..15:55 and a flag that a real bar lies inside each 5
        minutes. shift=1: price at clock g = close of the last bar starting before g (clock reading, primary).
        shift=0: close of the last bar stamped <= g (alternative reading, sensitivity)."""
        k = IX[sym]; g = np.arange(20, 390, 5) - shift
        n = len(self.sessions); R = np.full((n, len(g) - 1), np.nan); ok = np.zeros((n, len(g) - 1), bool)
        for i in range(n):
            p, l = self.lc(i, k, g)
            R[i] = np.log(p[1:] / p[:-1]); ok[i] = l[1:] > g[:-1]
        return R, ok

    def betas(self, trig, shift=1):
        """dict sym -> (bT, bS) arrays per session (clipped), NaN when not available."""
        RT, okT = self.fivemin(trig, shift); RS, okS = self.fivemin("SPY", shift); n = len(self.sessions); out = {}
        for sym in ALL:
            if sym in (trig, "SPY", "QQQ", "IBIT", "ETHA"): continue
            RF, okF = self.fivemin(sym, shift)
            use = okT & okS & okF & np.isfinite(RT) & np.isfinite(RS) & np.isfinite(RF)
            cnt = use.sum(1); bT = np.full(n, np.nan); bS = bT.copy()
            for i in range(20, n):
                w = [j for j in range(i - 20, i) if cnt[j] >= 60]
                if len(w) < 15: continue
                m = use[w]; y = RF[w][m]; X = np.column_stack([np.ones(m.sum()), RT[w][m], RS[w][m]])
                b = np.linalg.lstsq(X, y, rcond=None)[0]
                bT[i] = min(max(b[1], 0.0), 6.0); bS[i] = min(max(b[2], -2.0), 6.0)
            out[sym] = (bT, bS)
        return out

    def pit(self):
        """sym -> bool per session: in pack today and each prior 20 sessions, prior close >= 5, median $vol >= 50M."""
        n = len(self.sessions); out = {}
        present = self.has.any(2)
        dv = np.nansum(self.C * self.V, axis=2)
        for sym in ALL:
            k = IX[sym]; ok = np.zeros(n, bool); pc = np.full(n, np.nan)
            for i in range(20, n):
                if not present[i - 20:i + 1, k].all(): continue
                pc[i] = self.C[i - 1, k, self.last[i - 1, k, 389]]
                ok[i] = pc[i] >= 5 and np.median(dv[i - 20:i, k]) >= 50e6
            out[sym] = ok
        return out

    # ---------- shocks ----------
    def shocks(self, sym, form, K, sig):
        k = IX[sym]; ev = []
        for i in self.dev_idx:
            if not np.isfinite(sig[i]): continue
            c = self.C[i, k]; nxt = 0
            lo = 20 if form == 1 else 24
            for t in range(lo, 356):
                if t < nxt: continue
                r = math.log(c[t] / c[t - form]) if (np.isfinite(c[t]) and np.isfinite(c[t - form])) else float("nan")
                if not np.isfinite(r) or r == 0: continue
                z = r / (sig[i] * math.sqrt(form))
                if abs(z) >= K:
                    ev.append((self.sessions[i], i, t, 1 if r > 0 else -1, z)); nxt = t + 31
        return pd.DataFrame(ev, columns=["session", "si", "t", "side", "z"])

    # ---------- unsigned hedged drift map for every minute ----------
    def umap(self, i, sym, hedge, bT, bS, form=1, delay=2):
        """For session i and follower sym: arrays over t = 0..389 of valid_h and UNSIGNED hedged drift (bp),
        raw follower return and hedge-fund return from the entry; decision at the close of bar t."""
        k, kT, kS = IX[sym], IX[hedge], IX["SPY"]
        t = np.arange(390); t0 = t - (form - 1)
        has = self.has[i, k]
        refl = self.last[i, k, np.clip(t0 - 1, 0, 389)]
        ref_ok = (t0 - 1 >= 0) & (refl >= t0 - 3)
        e1 = t + delay; e2 = t + delay + 1
        h1 = (e1 < 390) & has[np.clip(e1, 0, 389)]; h2 = (e2 < 390) & has[np.clip(e2, 0, 389)]
        me = np.where(h1, e1, np.where(h2, e2, -1)); ok_e = me >= 0; mec = np.clip(me, 0, 389)
        Fe = self.O[i, k, mec]
        def entry(kk):
            o = self.O[i, kk, mec]
            pl, _ = self.lc(i, kk, np.clip(mec - 1, 0, 389))
            return np.where(np.isfinite(o), o, pl)
        Te, Se = entry(kT), entry(kS)
        out = {"m_e": me}
        base = has & ref_ok & ok_e
        for h in HS:
            xm = mec + h - 1; inr = xm < 390
            x = self.last[i, k, np.clip(xm, 0, 389)]
            v = base & inr & (x >= xm - 2) & (x >= mec)
            xc = np.clip(x, 0, 389)
            Fh = self.C[i, k, xc]; Th, _ = self.lc(i, kT, xc); Sh, _ = self.lc(i, kS, xc)
            raw = np.log(Fh / Fe) * 1e4; tr = np.log(Th / Te) * 1e4; sp = np.log(Sh / Se) * 1e4
            Hh = raw - bT * tr - bS * sp
            v = v & np.isfinite(Hh)
            out[h] = (v, np.where(v, Hh, np.nan), np.where(v, raw, np.nan), np.where(v, tr, np.nan))
        return out
