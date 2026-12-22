"""Outsider intraday engine: vectorized signal generation on a dense (sym, day, minute) panel +
a numba trade simulator. Conventions (pre-registered, see PREREG.md):
  * a setup decides using bars with minute index < entry_min only, then enters at the OPEN of bar entry_min;
  * exits: stop (checked first, intrabar, gap-through fills at the bar open), then target, then the
    CLOSE of bar exit_min (time exit). Everything is flat by 15:59 (minute 389).
  * costs per side = 1 bp slippage + half-spread (max(0.5 cent, 0.5 bp), x2 for the high-volatility list)
    + 1 bp extra on stop fills, + 0.25 bp sell-side regulatory fee, + short borrow 2 bp per short trade
    (5 bp for leveraged/inverse ETFs, VXX/UVXY and the high-volatility list)."""
import os, numpy as np, pandas as pd, numba as nb
import panel
HIVOL = set("""MARA RIOT GME AMC LCID RIVN NIO SOFI AFRM CVNA MSTR COIN SMCI PLTR UPST HOOD DKNG ENPH ROKU LABU SOXL SOXS
TQQQ SQQQ SPXL SPXS TNA TZA UVXY VXX""".split())
LEVINV = set("TQQQ SQQQ SOXL SOXS SPXL SPXS TNA TZA LABU UVXY VXX".split())
ETFS = set("""SPY QQQ IWM DIA MDY XLK XLF XLE XLV XLY XLP XLI XLB XLU XLRE XLC SMH XBI KRE XOP XME XRT ITB IYR GDX GDXJ IBB OIH
KWEB FXI EEM EFA EWZ TLT IEF HYG LQD GLD SLV USO UNG VXX UVXY TQQQ SQQQ SOXL SOXS SPXL SPXS TNA TZA LABU ARKK""".split())

class Panel:
    def __init__(self, syms=None):
        allsyms = sorted(f[:-4] for f in os.listdir(panel.CACHE))
        self.syms = [s for s in (syms or allsyms) if s in allsyms]
        z = [panel.load(s) for s in self.syms]
        self.dates = pd.DatetimeIndex(z[0]["dates"])
        for k in ["o", "h", "l", "c", "v", "vw"]:
            setattr(self, k, np.stack([x[k] for x in z]))
        self.traded = np.stack([x["traded"] for x in z])
        self.idx = {s: i for i, s in enumerate(self.syms)}
        self.ns, self.nd, _ = self.c.shape
        self._derive()

    def _derive(self):
        o, h, l, c, v = self.o, self.h, self.l, self.c, self.v
        with np.errstate(all="ignore"):
            self.dopen = o[:, :, 0]; self.dclose = c[:, :, -1]
            self.dhigh = np.nanmax(h, 2); self.dlow = np.nanmin(l, 2); self.dvol = v.sum(2)
            self.pclose = shift(self.dclose, 1)            # prior RTH close
            # v2 fix: the first session after the locked block has no real prior session -> no prior close / gap
            lockgap = np.where((self.dates[1:] - self.dates[:-1]) > pd.Timedelta(days=20))[0] + 1
            self.pclose[:, lockgap] = np.nan
            self.gap = self.dopen / self.pclose - 1
            tr = np.fmax(self.dhigh, self.pclose) - np.fmin(self.dlow, self.pclose)
            self.atr = shift(rolling_mean(tr, 14), 1)       # prior-day ATR(14), known at the open
            self.atrp = self.atr / self.pclose
            # v2 fix: 20-day windows need 20 real (traded) sessions; no zero-filled pre-listing days
            ntr = shift(rolling_mean(self.traded.astype(float), 20), 1)
            self.advol = np.where(ntr > 0.999, shift(rolling_mean(self.dvol, 20), 1), np.nan)
            self.dret = self.dclose / self.pclose - 1
            tp = (h + l + c) / 3
            self.cumv = np.cumsum(v, 2)
            self.vwap = np.cumsum(tp * v, 2) / np.where(self.cumv > 0, self.cumv, np.nan)
            self.vwap = np.where(np.isnan(self.vwap), c, self.vwap)
            # average cumulative volume by minute over prior 20 days (for relative volume)
            cv = self.cumv
            csum = np.cumsum(np.nan_to_num(cv, nan=0.0), 1, dtype=np.float64)
            prev = np.concatenate([np.zeros_like(csum[:, :1]), csum], 1)
            # fix alignment: avgcumv[:, d] = mean(cumv[:, d-20:d])
            a = np.full(cv.shape, np.nan, np.float64)
            for d in range(20, self.nd):
                a[:, d] = (prev[:, d] - prev[:, d - 20]) / 20.0
            self.avgcumv = a.astype(np.float32)
            self.avgcumv[~(ntr > 0.999)] = np.nan
        spy = self.idx.get("SPY")
        if spy is not None:
            r = self.dclose[spy] / self.dopen[spy] - 1   # SPY open->close, for the up/flat/down split (descriptive only)
            self.spy_daytype = np.where(r > 0.0025, "up", np.where(r < -0.0025, "down", "flat"))

    def s(self, sym): return self.idx[sym]

def shift(a, k):
    out = np.full_like(a, np.nan)
    if k > 0: out[:, k:] = a[:, :-k]
    else: out[:, :k] = a[:, -k:]
    return out

def rolling_mean(a, n):
    out = np.full_like(a, np.nan, dtype=np.float64)
    x = np.nan_to_num(a.astype(np.float64)); cs = np.cumsum(x, 1)
    cs = np.concatenate([np.zeros((a.shape[0], 1)), cs], 1)
    out[:, n - 1:] = (cs[:, n:] - cs[:, :-n]) / n
    return out

def first_true(cond, start=0, end=390):
    """cond (S,D,M) bool -> (S,D) first minute index >= start (< end) where True, -1 if none."""
    sub = cond[:, :, start:end]
    has = sub.any(2); idx = sub.argmax(2) + start
    return np.where(has, idx, -1)

def make_trades(sym_i, day_i, entry_min, side, stop, target, exit_min):
    df = pd.DataFrame({"sym": np.asarray(sym_i, np.int32), "day": np.asarray(day_i, np.int32),
                       "entry_min": np.asarray(entry_min, np.int32), "side": np.asarray(side, np.int8),
                       "stop": np.asarray(stop, np.float64), "target": np.asarray(target, np.float64),
                       "exit_min": np.asarray(exit_min, np.int32)})
    df = df[(df.entry_min >= 0) & (df.entry_min <= 388) & (df.exit_min >= df.entry_min)]
    return df.reset_index(drop=True)

@nb.njit(cache=True)
def _sim(o, h, l, c, sym, day, em, side, stop, target, xm, out_px, out_min, out_kind, entry_px):
    for i in range(sym.shape[0]):
        s, d, e, sd = sym[i], day[i], em[i], side[i]
        ep = o[s, d, e]; entry_px[i] = ep
        st, tg = stop[i], target[i]
        done = False
        for t in range(e, xm[i] + 1):
            if sd == 1:
                if not np.isnan(st):
                    if o[s, d, t] <= st:
                        out_px[i] = o[s, d, t]; out_min[i] = t; out_kind[i] = 1; done = True; break
                    if l[s, d, t] <= st:
                        out_px[i] = st; out_min[i] = t; out_kind[i] = 1; done = True; break
                if not np.isnan(tg):
                    if o[s, d, t] >= tg:
                        out_px[i] = o[s, d, t]; out_min[i] = t; out_kind[i] = 2; done = True; break
                    if h[s, d, t] >= tg:
                        out_px[i] = tg; out_min[i] = t; out_kind[i] = 2; done = True; break
            else:
                if not np.isnan(st):
                    if o[s, d, t] >= st:
                        out_px[i] = o[s, d, t]; out_min[i] = t; out_kind[i] = 1; done = True; break
                    if h[s, d, t] >= st:
                        out_px[i] = st; out_min[i] = t; out_kind[i] = 1; done = True; break
                if not np.isnan(tg):
                    if o[s, d, t] <= tg:
                        out_px[i] = o[s, d, t]; out_min[i] = t; out_kind[i] = 2; done = True; break
                    if l[s, d, t] <= tg:
                        out_px[i] = tg; out_min[i] = t; out_kind[i] = 2; done = True; break
        if not done:
            out_px[i] = c[s, d, xm[i]]; out_min[i] = xm[i]; out_kind[i] = 0

def simulate(P, tr):
    tr = tr.copy()
    real = P.v[tr.sym.values, tr.day.values, tr.entry_min.values] > 0      # v2 fix: no fills on halted / missing bars
    tr = tr[real & P.traded[tr.sym.values, tr.day.values]].reset_index(drop=True)
    n = len(tr)
    px = np.zeros(n); mn = np.zeros(n, np.int32); kd = np.zeros(n, np.int8); ep = np.zeros(n)
    if n:
        _sim(P.o, P.h, P.l, P.c, tr.sym.values, tr.day.values, tr.entry_min.values, tr.side.values,
             tr.stop.values, tr.target.values, tr.exit_min.values, px, mn, kd, ep)
    tr["entry_px"] = ep; tr["exit_px"] = px; tr["exit_at"] = mn; tr["exit_kind"] = kd
    tr = tr[np.isfinite(tr.entry_px) & (tr.entry_px > 0) & np.isfinite(tr.exit_px)]
    names = np.array(P.syms)[tr.sym.values]
    hv = np.isin(names, list(HIVOL)); li = np.isin(names, list(LEVINV))
    half_spread = np.maximum(0.005 / tr.entry_px.values, 0.5e-4) * np.where(hv, 2, 1)
    cost = 2 * (1e-4 + half_spread) + 0.25e-4 + np.where(tr.exit_kind.values == 1, 1e-4, 0)
    cost += np.where(tr.side.values < 0, np.where(hv | li, 5e-4, 2e-4), 0)
    gross = tr.side.values * (tr.exit_px.values / tr.entry_px.values - 1)
    tr["gross"] = gross; tr["cost"] = cost; tr["net"] = gross - cost
    rdist = np.abs(tr.entry_px.values - tr.stop.values) / tr.entry_px.values
    tr["R"] = tr.net.values / np.maximum(rdist, 5e-4)   # R floor: stop distance >= 5 bp
    tr["date"] = P.dates[tr.day.values]
    tr["symbol"] = names
    tr["daytype"] = P.spy_daytype[tr.day.values]
    return tr.reset_index(drop=True)

def period(tr, which):
    a, b = (panel.FIT if which == "fit" else panel.CHECK)
    return tr[(tr.date >= a) & (tr.date <= b)]

def stats(tr):
    """Per-trade stats; 'avg_bp' = mean net return per trade in bp (equal weight)."""
    n = len(tr)
    if n == 0: return dict(trades=0)
    x = tr.net.values * 1e4
    byday = tr.groupby("date").net.mean() * 1e4          # mean per day -> day-clustered t
    nd = len(byday)
    t = byday.mean() / (byday.std(ddof=1) / np.sqrt(nd)) if nd > 2 and byday.std() > 0 else np.nan
    daysum = tr.groupby("date").net.sum() * 1e4
    dst = daysum.mean() / (daysum.std(ddof=1) / np.sqrt(nd)) if nd > 2 and daysum.std() > 0 else np.nan
    tot = daysum.sum(); best = daysum.max()
    R = tr.R.values; R = R[np.isfinite(R)]
    out = dict(trades=n, days=nd, avg_bp=x.mean(), med_bp=np.median(x), win=(x > 0).mean(),
               avg_R=R.mean() if len(R) else np.nan,
               avg_bp_wo_best_day=(tot - best) / (n - (tr.date == daysum.idxmax()).sum()) if n > 1 else np.nan,
               best_day_share=best / tot if tot > 0 else np.nan, day_t=t, day_sum_t=dst, cost_bp=tr.cost.mean() * 1e4,
               gross_bp=tr.gross.mean() * 1e4)
    for k in ["up", "flat", "down"]:
        s = tr[tr.daytype == k]
        out[f"{k}_n"] = len(s); out[f"{k}_bp"] = s.net.mean() * 1e4 if len(s) else np.nan
    return out
