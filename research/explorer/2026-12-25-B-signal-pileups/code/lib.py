"""B12 shared code: pile-up events, SPY paths, matched controls, engine trades, day-clustered statistics. Definitions = PREREG.md; use these, do not rewrite them.
Env: B12_DATA = folder made by fetch.py + fires.py (+ stocks.py for stock_excess), MCF_ROOT = trunk checkout. Educational only - not financial advice."""
import os
from datetime import time
from functools import lru_cache
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats as st
from fires import CONTEXT, OPS, rules, slot
DATA = Path(os.environ["B12_DATA"]); D0 = pd.Timestamp("2020-01-01"); MAIN = ("FIT", "CHECK")
HALF = {"2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"}
BAD = {"2026-12-02", "2026-12-03", "2026-12-15", "2026-12-16"}
DELAY, LASTPILE, CLOSE, NCTRL, MAXDIST = 2, 890, 955, 5, 1.0      # entry = bar close + 2 min; piles count to 14:50; last exit 15:55
MATCH = ["l30", "spy_fo", "breadth"]
def date(day): return str((D0 + pd.Timedelta(days=int(day))).date())
def period(d): return "FIT" if d < "2023" else "CHECK" if d < "2024-10-01" else "OCT24" if d < "2024-11-01" else "RECENT"   # OCT24 is in no result

# ---------- bars and piles
def bars(rg):
    """one row per 5-minute bar close 09:50..15:00: breadth, breadth_open, spy_fo, qqq_fo, names above each floor, average stock's later move"""
    T = pd.read_parquet(DATA / f"bars_{rg}.parquet"); T["date"] = T.day.map({d: date(d) for d in T.day.unique()}); T["period"] = T.date.map(period); T["minute"] = 590 + 5 * T.bar; T["rg"] = rg
    return T[~T.date.isin(HALF | BAD)].reset_index(drop=True)
def piles(rg, nmin=20):
    """one row per (rule, day, bar) with >= nmin first fires. kind: window = first bar of the rule's window; gate = the rule's market conditions were not all met one bar earlier; fresh = neither.
    share = n / stocks above the rule's own volume floor at that bar"""
    z = np.load(DATA / f"fires_{rg}.npz"); R = rules(); k = (z["s"].astype(np.int64) * 5000 + z["day"]) * 63 + z["bar"]; u, n = np.unique(k, return_counts=True); m = n >= nmin
    e = pd.DataFrame(dict(s=u[m] // 63 // 5000, day=u[m] // 63 % 5000, bar=u[m] % 63, n=n[m])); e["date"] = e.day.map({d: date(d) for d in e.day.unique()}); e = e[~e.date.isin(HALF | BAD)].reset_index(drop=True)
    for c in ("side", "lo", "adv", "mech", "src", "id"): e[c] = [R[i][c] for i in e.s]
    e["minute"] = 590 + 5 * e.bar; e["period"] = e.date.map(period); e["rg"] = rg
    T = bars(rg).set_index(["day", "bar"]); C = T[list(CONTEXT)].to_dict("index"); F = {v: T[f"n{int(v / 1e6)}"].to_dict() for v in e.adv.unique()}
    def gate(s, d, b): k = C.get((d, b)); return k is not None and all(OPS[o](np.float32(k[c]), np.float32(v)) for c, o, v in R[s]["conds"] if c in CONTEXT)
    now = np.array([gate(*x) for x in zip(e.s, e.day, e.bar)]); assert now.all(); before = np.array([gate(s, d, b - 1) for s, d, b in zip(e.s, e.day, e.bar)])
    e["kind"] = np.where(e.bar == slot(e.lo), "window", np.where(before, "fresh", "gate")); e["share"] = e.n / [F[a][d, b] for a, d, b in zip(e.adv, e.day, e.bar)]; return e
def load(): return pd.read_parquet(DATA / "piles20.parquet"), pd.read_parquet(DATA / "bars_all.parquet")     # (E, B), written by counts.py
def events(E, nmin=50, unit="day", kind="fresh", minshare=None, periods=MAIN):
    """THE event list. First pile of `kind` with >= nmin first signals (or >= minshare of eligible stocks) closing by 14:50.
    unit="day" (every test and setup): one event per day whichever side; both sides in that bar -> larger rule count, exact tie drops the day. unit="side": first per day and side (descriptive).
    n, share = largest rule count / share of that side at that bar; rules = how many of its rules piled up there"""
    e = E[(E.kind == kind) & (E.minute <= LASTPILE) & E.period.isin(periods)]; e = e[e.n >= nmin] if minshare is None else e[e.share >= minshare]
    g = e.sort_values(["n", "s"], ascending=[False, True]).groupby(["date", "bar", "side"], as_index=False).agg(rg=("rg", "first"), day=("day", "first"), minute=("minute", "first"), period=("period", "first"), n=("n", "max"), share=("share", "max"), rules=("s", "size"), id=("id", "first"), mech=("mech", "first"))
    g = g[g.bar == g.groupby("date" if unit == "day" else ["date", "side"]).bar.transform("min")]
    if unit == "day": top = g.groupby("date").n.transform("max"); g = g[g.n == top]; g = g[~g.duplicated("date", keep=False)]
    g = g.assign(year=g.date.str[:4]).sort_values(["date", "side"]).reset_index(drop=True); g["l30"] = l30(g.date, g.minute); g["ran"] = (g.side * np.sign(g.l30)).astype(int); return g   # ran: +1 = SPY's last 30 min went the setups' way

# ---------- index paths (1-minute)
@lru_cache(None)
def spy(sym="SPY"):
    """1-minute frame of all sessions of SPY / QQQ / IWM: columns date, m (bar start, minutes after midnight 570..959), open, high, low, close; half days dropped, locked block absent"""
    d = pd.concat([pd.read_parquet(DATA / f"1Min_{r}/{sym}.parquet") for r in ("old", "new")]); d["date"] = d.ts.dt.strftime("%Y-%m-%d"); d["m"] = d.ts.dt.hour * 60 + d.ts.dt.minute
    assert not d.date.between("2024-11-01", "2025-02-28").any(); return d[d.m.between(570, 959) & ~d.date.isin(HALF)].reset_index(drop=True)
@lru_cache(None)
def grid(sym="SPY"):
    """(day -> row, O, P): O[row, m-570] = open of the minute starting at m; P[row, m-570] = last price at clock time m (close of the minute before; 09:30 = the open)"""
    d = spy(sym); o = d.pivot(index="date", columns="m", values="open").reindex(columns=range(570, 960)); c = d.pivot(index="date", columns="m", values="close").reindex(columns=range(570, 960)).ffill(axis=1)
    p = c.shift(1, axis=1); p[570] = o[570]; return {x: i for i, x in enumerate(o.index)}, o.bfill(axis=1).to_numpy(float), p.to_numpy(float)
def _rows(dates, sym): ix = grid(sym)[0]; return np.array([ix[x] for x in dates])
def l30(dates, minutes, sym="SPY"):
    """index move (bp) over the 30 minutes up to clock time `minutes`; before 10:00 measured from the 09:30 open. The one definition for states, matching and placebo"""
    i = _rows(dates, sym); m = np.asarray(minutes); P = grid(sym)[2]; return 1e4 * (P[i, m - 570] / P[i, np.maximum(m - 30, 570) - 570] - 1)
def fwd(dates, minutes, h=60, sym="SPY", delay=DELAY):
    """UNSIGNED index return in bp, before costs: open of the minute starting `delay` minutes after the pile bar closes -> open h minutes later (h = 15/30/60/120 or "close"), exit never after 15:55"""
    i = _rows(dates, sym); a = np.asarray(minutes) + delay; b = np.full_like(a, CLOSE) if h == "close" else np.minimum(a + h, CLOSE); O = grid(sym)[1]; return 1e4 * (O[i, b - 570] / O[i, a - 570] - 1)

# ---------- statistics
def _t(m, infl, dates):
    s = pd.Series(np.asarray(infl, float)).groupby(np.asarray(dates)).sum(); D = len(s); se = np.sqrt((s ** 2).sum() * D / (D - 1)); t = m / se; q = st.t.ppf(.975, D - 1)
    return dict(mean=m, se=se, t=t, p=2 * st.t.sf(abs(t), D - 1), lo=m - q * se, hi=m + q * se, days=D)
def day_mean(x, dates):
    """mean of x with a heteroskedasticity-robust t clustered by day (one row per day = the ordinary t); also w/o best day, best day and its share of the total"""
    x = np.asarray(x, float); d = np.asarray(dates); ok = np.isfinite(x); x, d = x[ok], d[ok]; r = _t(x.mean(), (x - x.mean()) / len(x), d); s = pd.Series(x).groupby(d).sum(); b = s.idxmax(); k = d != b
    return r | dict(n=len(x), sd=x.std(ddof=1), wo_best=x[k].mean(), best_day=b, best_share=s[b] / s.sum() if s.sum() > 0 else np.nan)
def holm(p):
    """{name: p} -> {name: Holm-adjusted p}"""
    k = sorted(p, key=p.get); out, a = {}, 0.
    for i, n in enumerate(k): a = max(a, min(1., (len(k) - i) * p[n])); out[n] = a
    return out

# ---------- matched controls (P2) and placebo
def pool(E, B, periods=MAIN):
    """allowed comparison bars, judged only on what was known at that bar: closes by 14:50, no fresh pile of >= 50 of either side that day up to and including the bar, and no pile of >= 50 of any kind or side
    at the bar or in the 60 minutes before. Piles LATER that day never disqualify a bar. attrs["sd"] = spread of the matching variables over ALL bars of the period"""
    b = B[B.period.isin(periods) & (B.minute <= LASTPILE)].copy(); b["l30"] = l30(b.date, b.minute); sd = b.groupby("period")[MATCH].std(); e = E[(E.n >= 50)]
    first = e[e.kind == "fresh"].groupby("date").bar.min(); hit = np.zeros((int(B.day.max()) + 1, 63 + 13), bool)
    for j in range(13): hit[e.day, e.bar + j] = True
    b = b[(b.bar < b.date.map(first).fillna(99)) & ~hit[b.day, b.bar]].reset_index(drop=True); b["year"] = b.date.str[:4]; b.attrs["sd"] = sd; return b
def controls(EV, Q, on=MATCH, k=NCTRL):
    """the k nearest pool bars from k DIFFERENT other days of the same period, clock +-10 min. Returns (one row per control: ev, date, minute, dist; per event: average distance `dist`, average remaining gap per variable in spreads)"""
    sd = Q.attrs["sd"]; V = {}; rows = []; D, gap = np.full(len(EV), np.nan), np.full((len(EV), len(MATCH)), np.nan)
    for (p, b), g in Q.groupby(["period", "bar"]): V[p, b] = (g.date.to_numpy(), g.minute.to_numpy(), g[MATCH].to_numpy(float) / sd.loc[p, MATCH].to_numpy(float))
    c = [MATCH.index(o) for o in on]
    for i, (e, x) in enumerate(zip(EV.itertuples(), EV[MATCH].to_numpy(float))):
        z = [V[e.period, b] for b in range(e.bar - 2, e.bar + 3) if (e.period, b) in V]; d, m, f = (np.concatenate(a) for a in zip(*z)); q = f - x / sd.loc[e.period, MATCH].to_numpy(float); r = np.sqrt((q[:, c] ** 2).sum(1)); r[d == e.date] = np.inf
        o = np.argsort(r, kind="stable")[:400]; o = o[np.sort(np.unique(d[o], return_index=True)[1])][:k]; o = o[np.isfinite(r[o])]; assert len(o) == k, (e.date, len(o))
        D[i] = r[o].mean(); gap[i] = -q[o].mean(0); rows += [(i, d[j], m[j], r[j]) for j in o]
    return pd.DataFrame(rows, columns=["ev", "date", "minute", "dist"]), pd.DataFrame(gap, columns=MATCH).assign(dist=D)
def with_match_vars(EV, B): return EV.merge(B[["date", "bar", "spy_fo", "breadth"]], on=["date", "bar"], how="left", validate="m:1")
def excess(EV, C, G, h=60, by=None, maxdist=MAXDIST, **kw):
    """P2: signed return minus the average signed return of its controls. Events with average distance > maxdist are left out and counted. t sums every contribution by calendar date (event +1, control -1/k), so reused control days count.
    by="side" gives P3: long piles minus short piles. Returns (result dict, per-event frame)"""
    keep = (G.dist <= maxdist).to_numpy(); x = EV.side.to_numpy() * fwd(EV.date, EV.minute, h, **kw); c = C[keep[C.ev]]; s = EV.side.to_numpy()[c.ev]; y = s * fwd(c.date, c.minute, h, **kw); k = NCTRL
    F = EV.assign(signed=x, control=pd.Series(y).groupby(c.ev.to_numpy()).mean().reindex(range(len(EV))).to_numpy(), dist=G.dist.to_numpy())[keep]; F["excess"] = F.signed - F.control
    def infl(side): a = F.side.isin(side).to_numpy(); u = np.isin(s, side); n = a.sum(); return F.excess[a].mean(), np.r_[np.where(a, F.signed - F.signed[a].mean(), 0) / n, np.where(u, -(y - y[u].mean()), 0) / n / k]
    if by == "side": (a, ia), (b, ib) = infl([1]), infl([-1]); m, f = a - b, ia - ib
    else: m, f = infl([1, -1])
    r = _t(m, f, np.r_[F.date.to_numpy(), c.date.to_numpy()]); return r | dict(n=len(F), left_out=int((~keep).sum()), sd=F.excess.std(), control_days=c.date.nunique(), max_reuse=int(c.groupby("date").size().max())), F
def placebo(EV, Q, runs=1000, seed=12):
    """runs x events array of row numbers into Q: for every trade a random pool bar of the same year, clock +-10 min and same sign of SPY's last 30 minutes, never the event's own day. Keep the trade's side, stop and exit"""
    rng = np.random.default_rng(seed); yr, b, s, d = Q.year.to_numpy(), Q.bar.to_numpy(), np.sign(Q.l30.to_numpy()), Q.date.to_numpy(); out = np.empty((runs, len(EV)), np.int64)
    for i, e in enumerate(EV.itertuples()): j = np.flatnonzero((yr == e.year) & (abs(b - e.bar) <= 2) & ((s == np.sign(e.l30)) | (e.l30 == 0)) & (d != e.date)); out[:, i] = rng.choice(j, runs)
    return out

# ---------- SPY trades through the repo's engine
@lru_cache(None)
def atr14():
    """SPY's 14-day average true range in $, known before the open (days before today only; restarts after the locked block)"""
    g = spy().groupby("date"); d = pd.DataFrame(dict(h=g.high.max(), l=g.low.min(), c=g.close.last())); new = d.index > "2025"
    return pd.concat([pd.concat([x.h - x.l, (x.h - x.c.shift()).abs(), (x.l - x.c.shift()).abs()], axis=1).max(axis=1).rolling(14).mean().shift(1) for x in (d[~new], d[new])])
def trades(dates, minutes, side, h=60, delay=DELAY, stop=.25):
    """one SPY trade per row (side = the TRADE's side, +1/-1): mcf.backtest.engine.simulate, the Backtester's own trade walk (stop first; a gap through the stop fills at the open), entry as in fwd(), stop = 0.25 x ATR = 1R, no target,
    exit after h minutes or "close" (15:55). Engine slippage zero, LR8 costs from mcf.costs.lot_costs on the raw fills (fee rates of 2026-12-23). Columns: date, side, entry, exit, reason, dist, gross_R, cost_bp, R"""
    from mcf.backtest.engine import Costs, simulate
    from mcf.config import load_config
    from mcf.costs import live_model, lot_costs
    from mcf.strategies.base import Signal
    M = live_model(load_config()); Z = Costs(0, 0, 0); A = atr14(); F = _frames(); t955 = time(15, 55); out = []
    for d, m, s in zip(dates, minutes, np.broadcast_to(side, len(dates))):
        f = F[d]; e = int(m) + delay; x = CLOSE if h == "close" else min(e + h, CLOSE); mm = f.index.hour * 60 + f.index.minute; i = int(np.searchsorted(mm, e)); o = float(f.open.iloc[i]); r = stop * A[d]; assert r > 0 and i > 0
        t = simulate(Signal("SPY", "B12", int(s), bar_index=i - 1, stop=o - s * r, exit_by=time(x // 60, x % 60)), f, t955, Z); why = "stop" if t.exit_reason == "stop" else "flatten"; assert t.exit_reason in ("stop", "time"), t.exit_reason
        c = lot_costs(int(s), t.entry, 1., [(1., t.exit, why)], None, "2026-12-23", M)["total"]; out.append((d, int(s), t.entry, t.exit, t.exit_reason, r, s * (t.exit - t.entry) / r, 1e4 * c / t.entry, (s * (t.exit - t.entry) - c) / r))
    return pd.DataFrame(out, columns="date side entry exit reason dist gross_R cost_bp R".split())
@lru_cache(None)
def _frames(): d = spy(); d = d.set_index(pd.DatetimeIndex(pd.to_datetime(d.date) + pd.to_timedelta(d.m, unit="min")).tz_localize("America/New_York")); return {k: g[["open", "high", "low", "close"]].astype(float) for k, g in d.groupby("date")}

# ---------- the piled stocks themselves (P5; needs stocks.py)
def members(EV, E, nmin=50, kind="fresh"):
    """list of arrays: symbol numbers in every pile of >= nmin of the event's side at its bar (each stock once)"""
    out = [None] * len(EV); e = E[(E.n >= nmin) & (E.kind == kind)].groupby(["date", "bar", "side"]).s.apply(list).to_dict()
    for rg in EV.rg.unique():
        z = np.load(DATA / f"fires_{rg}.npz"); s, d, b, y = (z[k] for k in ("s", "day", "bar", "sym")); o = np.argsort(d, kind="stable"); s, d, b, y = s[o], d[o], b[o], y[o]
        for i, v in zip(np.flatnonzero(EV.rg == rg), EV[EV.rg == rg].itertuples()): a, w = np.searchsorted(d, [v.day, v.day + 1]); q = (b[a:w] == v.bar) & np.isin(s[a:w], e[v.date, v.bar, v.side]); out[i] = np.unique(y[a:w][q])
    return out
def stock_excess(EV, mem, lag=1):
    """P5, signed %, one value per event: average 60-minute move of the piled stocks minus that of every stock with >= $20M a day, from the close `lag` 5-minute bars after the pile bar (lag=1 main; lag=0 starts at the signal close and contains bounce). Not beta-adjusted"""
    out = np.full(len(EV), np.nan)
    for rg in EV.rg.unique():
        C = np.load(DATA / f"close5_{rg}.npy", mmap_mode="r"); z = np.load(DATA / f"close5_{rg}_meta.npz"); ix = {d: i for i, d in enumerate(z["days"])}
        for i, v in zip(np.flatnonzero(EV.rg == rg), EV[EV.rg == rg].itertuples()):
            r = ix[v.day]; f = (C[r, v.bar + lag + 12] / C[r, v.bar + lag] - 1) * 100; out[i] = v.side * (np.nanmean(f[mem[i]]) - np.nanmean(f[z["adv"][r] >= 20e6]))
    return out
