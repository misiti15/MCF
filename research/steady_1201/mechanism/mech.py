"""STEADY-1201 (B) mechanism candidates M1-M5 on 1-minute bars (definitions frozen in PREREG.md). Every trade is
simulated for BOTH sides so the random-side control reuses identical entries/exits. Writes out/trades_<M>.parquet.
Fill rules: signal on the close of the bar ending at minute T -> entry at the open of bar T; stop = entry -/+ 3 x ATR5
(14-period ATR of 5-minute bars known at entry), filled at the stop or at the bar open if gapped through; time exit at
the 15:55 bar open (or the open of the bar at entry+H); M5 target is a limit filled at the strike when touched.
Days whose last bar is before 15:55 (half days) are skipped. Educational only - not financial advice."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load, split_of, assert_unlocked

OUT = os.path.dirname(os.path.abspath(__file__)) + "/out"; os.makedirs(OUT, exist_ok=True)
KSTOP = 3.0
# NYSE 13:00 early closes 2018-2026 (nyse.com hours-calendars; 2024-26 as mcf/execution/market_calendar.py)
HALF = {"2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24",
        "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03",
        "2025-11-28", "2025-12-24", "2026-11-27"}


class Sym:
    def __init__(self, sym, early=False):
        b = load(sym, early)
        f5 = b[["high", "low", "close"]].resample("5min").agg({"high": "max", "low": "min", "close": "last"}).dropna()
        pc = f5.close.shift(1)
        tr = np.maximum(f5.high - f5.low, np.maximum((f5.high - pc).abs(), (f5.low - pc).abs()))
        atr = tr.rolling(14).mean().shift(1)           # ATR of 5-min bars completed BEFORE the 5-min bucket starts
        b["atr5"] = atr.reindex(b.index, method="ffill").to_numpy()
        self.sym = sym; self.b = b
        self.days = {}
        for d, g in b.groupby("date", sort=True):
            if g.mn.iloc[-1] < 955 or len(g) < 300 or d in HALF:
                continue                                       # half day (13:00 close; later SIP bars are extended hours)
            self.days[d] = g
        self.dlist = sorted(self.days)
        cl = pd.Series({d: self.days[d].close.iloc[-1] for d in self.dlist})   # 15:59 close
        self.prev_close = cl.shift(1)
        ret = cl.pct_change()
        self.sig20 = ret.rolling(20).std().shift(1)                            # known before the session
        rng1 = pd.Series({d: (lambda g: (g.high.max() - g.low.min()) / g.open.iloc[0])(self.days[d][self.days[d].mn < 630]) for d in self.dlist})
        self.r1h_med20 = rng1.rolling(20).median().shift(1)
        self.rng1h = rng1
        self.ret = ret

    def px_at(self, d, m):
        """close of the bar ending at minute m (bar starting m-1)."""
        g = self.days[d]; x = g[g.mn <= m - 1]
        return float(x.close.iloc[-1]) if len(x) else np.nan


def walk(g, i0, side, stop, i_end, target=None, exit_cross=None):
    """Walk 1-min bars from entry index i0 (filled at O[i0]). Returns (exit_px, kind, exit_index)."""
    O, H, L, C = g.open.to_numpy(), g.high.to_numpy(), g.low.to_numpy(), g.close.to_numpy()
    for j in range(i0, len(O)):
        if j >= i_end:
            return O[j], "market", j
        if (L[j] <= stop) if side > 0 else (H[j] >= stop):
            gap = (O[j] < stop) if side > 0 else (O[j] > stop)
            return (O[j] if (gap and j > i0) else stop), "stop", j
        if target is not None and ((H[j] >= target) if side > 0 else (L[j] <= target)):
            gap = (O[j] > target) if side > 0 else (O[j] < target)
            return (O[j] if (gap and j > i0) else target), "target", j
        if exit_cross is not None and exit_cross(j, side):
            return C[j], "market", j
    return C[-1], "market", len(O) - 1


def trade_both(S, d, entry_min, sig_side, i_end_min=955, target=None, exit_cross=None, extra=None):
    g = S.days[d]; mn = g.mn.to_numpy()
    i0 = int(np.searchsorted(mn, entry_min))
    if i0 >= len(g) or mn[i0] != entry_min:
        return []
    e = float(g.open.iloc[i0]); a = float(g.atr5.iloc[i0])
    if not np.isfinite(a) or a <= 0:
        return []
    i_end = int(np.searchsorted(mn, i_end_min))
    out = []
    for side in (1, -1):
        stop = e - side * KSTOP * a
        tg = None if target is None else (target if side == sig_side else None)
        px, kind, j = walk(g, i0, side, stop, i_end, tg, exit_cross)
        out.append(dict(symbol=S.sym, date=d, entry_min=entry_min, side=side, signal=int(side == sig_side), entry=e,
                        exit_px=float(px), kind=kind, risk=KSTOP * a, width_bps=KSTOP * a / e * 1e4,
                        gross=side * (float(px) - e) / (KSTOP * a), hold=int(mn[min(j, len(mn) - 1)] - entry_min), **(extra or {})))
    return out


def m1(Ss):
    rows = []
    for S in Ss:
        for d in S.dlist:
            pc, sg = S.prev_close.get(d), S.sig20.get(d)
            if not (pc == pc and sg == sg):
                continue
            for T in (900, 930):
                p = S.px_at(d, T); r = p / pc - 1
                if not r == r or r == 0:
                    continue
                for th in (0.0, 1.0):
                    if abs(r) >= th * sg:
                        rows += [dict(x, cfg=f"M1_T{T}_th{th}") for x in trade_both(S, d, T, int(np.sign(r)), extra=dict(sig_r=r))]
    return rows


def m2(Ss):
    rows = []
    for S in Ss:
        for d in S.dlist:
            pc = S.prev_close.get(d)
            if not pc == pc:
                continue
            r1 = S.px_at(d, 600) / pc - 1; r12 = S.px_at(d, 930) / S.px_at(d, 900) - 1
            if not (r1 == r1 and r12 == r12) or r1 == 0:
                continue
            tb = trade_both(S, d, 930, int(np.sign(r1)), extra=dict(sig_r=r1))
            rows += [dict(x, cfg="M2a_r1") for x in tb]
            if np.sign(r1) == np.sign(r12):
                rows += [dict(x, cfg="M2b_r1r12") for x in tb]
    return rows


def m3(Ss, spy):
    rows = []
    for S in Ss:
        for d in S.dlist:
            if d not in spy.days:
                continue
            pcs, sgs, med = spy.prev_close.get(d), spy.sig20.get(d), spy.r1h_med20.get(d)
            if not (pcs == pcs and sgs == sgs and med == med) or spy.rng1h[d] >= med:
                continue
            g = S.days[d]; gs = spy.days[d]
            tp = (g.high + g.low + g.close) / 3
            vwap = ((tp * g.volume).cumsum() / g.volume.cumsum()).to_numpy()
            C, mn, A = g.close.to_numpy(), g.mn.to_numpy(), g.atr5.to_numpy()
            spy_c = gs.set_index("mn").close.reindex(mn).ffill().to_numpy()
            for Z in (1.5, 2.5):
                armed, busy_until = True, -1
                for i in range(len(mn) - 1):
                    m = mn[i] + 1                                      # decision at the close of bar i
                    if m < 630 or m > 900 or i < busy_until or not np.isfinite(A[i]) or A[i] <= 0:
                        continue
                    if abs(spy_c[i] / pcs - 1) >= 0.5 * sgs:            # SPY context: calm at decision time
                        continue
                    z = (C[i] - vwap[i]) / A[i]
                    if not armed:
                        armed = abs(z) < Z / 2
                        continue
                    if abs(z) >= Z:
                        side = -int(np.sign(z))
                        vw = vwap
                        xc = lambda j, s, vw=vw, C=C: (C[j] - vw[j]) * s >= 0        # close back through VWAP
                        tb = trade_both(S, d, int(mn[i + 1]), side, i_end_min=min(int(mn[i + 1]) + 30, 955), exit_cross=xc, extra=dict(sig_r=z))
                        rows += [dict(x, cfg=f"M3_Z{Z}") for x in tb]
                        if tb:
                            busy_until = i + 1 + max(t["hold"] for t in tb)
                        armed = False
    return rows


def m5(Ss, early_ok=True):
    rows = []
    for S in Ss:
        for d in S.dlist:
            p = S.px_at(d, 870)
            if not p == p:
                continue
            K = round(p / 5) * 5; dd = (K - p) / p
            if not (0.0005 <= abs(dd) <= 0.0035):
                continue
            dt = pd.Timestamp(d); opex = dt.weekday() == 4 and 15 <= dt.day <= 21
            tb = trade_both(S, d, 870, int(np.sign(dd)), target=K, extra=dict(sig_r=dd))
            rows += [dict(x, cfg="M5_all") for x in tb]
            if opex:
                rows += [dict(x, cfg="M5_opex") for x in tb]
    return rows


def m4(names):
    rows = []
    for k, sym in enumerate(names):
        try:
            S = Sym(sym)
        except Exception as e:
            print("skip", sym, type(e).__name__, flush=True); continue
        for d in S.dlist:
            sg = S.sig20.get(d); g = S.days[d]
            if not sg == sg or sg <= 0 or g.mn.iloc[0] != 570:
                continue
            p = S.px_at(d, 590); o = float(g.open.iloc[0]); r = p / o - 1
            if not r == r or r == 0:
                continue
            z = abs(r) / sg
            if z < 0.5:
                continue
            for H, tag in ((955, "close"), (650, "60m")):
                tb = trade_both(S, d, 590, int(np.sign(r)), i_end_min=H, extra=dict(sig_r=r))
                for D in (0.5, 1.0):
                    if z >= D:
                        rows += [dict(x, cfg=f"M4_D{D}_{tag}") for x in tb]
        if k % 20 == 0:
            print("M4", k, sym, len(rows), flush=True)
    return rows


if __name__ == "__main__":
    which = sys.argv[1:] or ["M1", "M2", "M3", "M5"]
    S = {s: Sym(s, early=True) for s in ("SPY", "QQQ", "IWM")}
    print({s: (x.dlist[0], x.dlist[-1], len(x.dlist)) for s, x in S.items()}, flush=True)
    jobs = dict(M1=lambda: m1(S.values()), M2=lambda: m2([S["SPY"], S["QQQ"]]), M3=lambda: m3(S.values(), S["SPY"]),
                M5=lambda: m5([S["SPY"], S["QQQ"]]),
                M4=lambda: m4([x.strip() for x in open(os.path.dirname(os.path.abspath(__file__)) + "/lcz_names.txt") if x.strip()]))
    for w in which:
        t = pd.DataFrame(jobs[w]()); t["split"] = split_of(t.date); assert_unlocked(t.date)
        t.to_parquet(f"{OUT}/trades_{w}.parquet", index=False); print(w, len(t), t.groupby("cfg").size().to_dict(), flush=True)
