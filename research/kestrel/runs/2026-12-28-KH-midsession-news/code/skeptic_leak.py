#!/usr/bin/env python3
"""KH-02 SKEPTIC, lens LOOK-AHEAD and TIMESTAMPS.  Educational only - not financial advice.

Research only.  Reads the scratch tables of the KH-02 build (news_all.parquet, bars/<day>.npz, daily/<day>.parquet,
events_* / controls_* parquet); writes ONLY to <scratch>/skeptic_leak/.  No orders, no config, no Alpaca request.
Bar study: DEV = "2-year history bars" (2026-05-14..09-30), HOLDOUT = "Live session bars" (2026-10-06..12-23);
not Live trades.  Costed numbers are the builder's columns (engine "KH-02 bar-return event study with costs");
this file adds no trade simulator.

Stages
  p0        recompute the frozen P0 numbers from the builder tables (DEV and, exactly as frozen, HOLDOUT)
  rebuild   DEV only: own event finder + own X / carry / control matching from the reduced bars (independent of
            build_events.py), compared with the builder; control variants; pre-stamp share for controls
  path      DEV only: event-time activity profile (turnover, |1-minute return|) of ALL first-headline events
            against same-minute no-news names; overnight gap; pre- and post-stamp absolute move
  ids       news only: Alpaca id sequence (backfill block), wire sequence numbers (staleness lower bound)
"""
from __future__ import annotations

import datetime as dt
import json
import math
import os
import sys

import numpy as np
import pandas as pd

S = "/home/user/kh02-scratch"
OUT = os.path.join(S, "skeptic_leak")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
ET = "America/New_York"
NMIN = 390


def day_t(x):
    x = np.asarray(list(x), float)
    n = len(x)
    if n <= 2:
        return 0.0
    sd = x.std(ddof=1)
    return 0.0 if not sd > 0 else float(x.mean() / (sd / math.sqrt(n)))


def robust(df: pd.DataFrame, col: str) -> dict:
    """n, sessions, mean of day means, day t, avg per row, w/o best day, w/o top 2 days, best-day share."""
    g = df.groupby("session")[col]
    dm, ds, dn = g.mean(), g.sum(), g.size()
    order = ds.sort_values(ascending=False).index
    tot = ds.sum()

    def wo(k):
        keep = order[k:]
        return float(ds[keep].sum() / dn[keep].sum()) if len(keep) else float("nan")
    return {"n": int(len(df)), "sessions": int(len(dm)), "day_mean": float(dm.mean()), "day_t": day_t(dm),
            "avg": float(df[col].mean()), "wo_best": wo(1), "wo_top2": wo(2),
            "best_share": float(ds[order[0]] / tot) if tot > 0 else None, "pos_days": float((dm > 0).mean())}


def fmt(r: dict, unit="") -> str:
    bs = "n/a" if r["best_share"] is None else f"{r['best_share']:.0%}"
    return (f"n {r['n']}, sessions {r['sessions']}, day-mean {r['day_mean']:+.4f}{unit}, day t {r['day_t']:+.2f}, "
            f"avg {r['avg']:+.4f}, w/o best {r['wo_best']:+.4f}, w/o top2 {r['wo_top2']:+.4f}, best-day share {bs}")


# ---------------------------------------------------------------------------------------------------------
def stage_p0():
    res = {}
    for split in ("dev", "holdout"):
        e = pd.read_parquet(os.path.join(S, f"events_{split}.parquet"))
        c = pd.read_parquet(os.path.join(S, f"controls_{split}.parquet"),
                            columns=["event_id", "variant", "delay", "adj_atr_60", "t1_R_60", "session"])
        out = {}
        for delay, name in ((0, "P0"), (5, "D16")):
            ev = e[(e.delay == delay) & ~e.is_earn & (e.absX >= 0.10)]
            cm = c[(c.variant == "P") & (c.delay == delay)].groupby("event_id").agg(
                c60=("adj_atr_60", "mean"), cT1=("t1_R_60", "mean"), nc=("adj_atr_60", "size"))
            ev = ev.merge(cm, left_on="event_id", right_index=True, how="inner")
            ev["e60"] = ev.adj_atr_60 - ev.c60
            ev["raw_net_bp"] = ev.raw_60 * 1e4 - ev.cost_strict_bp
            ev["raw_bp"] = ev.raw_60 * 1e4
            ev["T1diff"] = ev.t1_R_60 - ev.cT1
            out[name] = {"excess": robust(ev, "e60"), "event_carry": robust(ev, "adj_atr_60"),
                         "ctrl_carry": robust(ev, "c60"), "raw_bp": robust(ev, "raw_bp"),
                         "raw_net_strict_bp": robust(ev, "raw_net_bp"), "T1_net": robust(ev, "t1_R_60"),
                         "T1_gross": robust(ev, "t1_gross_R_60"), "T1_ctrl_net": robust(ev, "cT1"),
                         "T1_diff": robust(ev, "T1diff"), "symbols": int(ev.symbol.nunique()),
                         "cost_strict_bp_mean": float(ev.cost_strict_bp.mean()),
                         "cost_strict_R_mean": float(ev.cost_strict_R.mean()),
                         "mean_ctrl": float(ev.nc.mean())}
            print(f"[{split}] {name} excess: {fmt(out[name]['excess'], ' ATR')}")
            print(f"[{split}] {name} event carry {out[name]['event_carry']['day_mean']:+.4f} ctrl "
                  f"{out[name]['ctrl_carry']['day_mean']:+.4f}; raw bp {fmt(out[name]['raw_bp'])}")
            print(f"[{split}] {name} raw - LR8-strict bp: {fmt(out[name]['raw_net_strict_bp'])}")
            print(f"[{split}] {name} T1 net R: {fmt(out[name]['T1_net'])}")
            print(f"[{split}] {name} T1 gross R: {fmt(out[name]['T1_gross'])}; ctrl net "
                  f"{out[name]['T1_ctrl_net']['day_mean']:+.4f} (t {out[name]['T1_ctrl_net']['day_t']:+.2f}); "
                  f"diff {out[name]['T1_diff']['day_mean']:+.4f} (t {out[name]['T1_diff']['day_t']:+.2f})")
        res[split] = out
    json.dump(res, open(os.path.join(OUT, "p0_recompute.json"), "w"), indent=1)


# ---------------------------------------------------------------------------------------------------------
class NewsIdx:
    def __init__(self):
        sys.path.insert(0, os.path.join(ROOT, "research", "earnings_cal_1222"))
        from build_calendar import name_ok, name_tokens
        lab = {ln.strip() for ln in open(os.path.join(ROOT, "research", "lab_symbols.txt")) if ln.strip()}
        c = pd.read_csv(os.path.join(ROOT, "research", "explorer", "2026-12-26-B-tradable-shorts", "results",
                                     "classes.csv"))
        c["symbol"] = c.symbol.astype(str)
        self.U = c[c.symbol.isin(lab) & (c.kind == "STOCK")].copy()
        toks = {s: name_tokens(n) for s, n in zip(self.U.symbol, self.U.name)}
        n = pd.read_parquet(os.path.join(S, "news_all.parquet"))
        n = n[n.symbol.isin(set(self.U.symbol))].copy()
        n["ns"] = n.created_at.astype("datetime64[ns, UTC]").astype("int64")
        n["clean"] = [(k == 1) and name_ok(h or "", s, toks[s]) for k, h, s in zip(n.n_symbols, n.headline, n.symbol)]
        n = n.sort_values(["symbol", "ns", "id"]).reset_index(drop=True)
        self.n = n
        self.by = {s: g for s, g in n.groupby("symbol", sort=False)}
        self.ns = {s: g.ns.to_numpy() for s, g in self.by.items()}
        e = pd.read_csv(os.path.join(ROOT, "research", "earnings_cal_1222", "earnings_calendar.csv"))
        self.earn = set(zip(e.symbol.astype(str), e.reaction_date.astype(str)))

    def cnt(self, s, lo, hi):          # lo <= t <= hi
        a = self.ns.get(s)
        return 0 if a is None else int(np.searchsorted(a, hi, "right") - np.searchsorted(a, lo, "left"))


def ns_et(day: str, hh: int, mm: int = 0) -> int:
    return int(pd.Timestamp(f"{day} {hh:02d}:{mm:02d}:00", tz=ET).tz_convert("UTC").value)


class Bars:
    def __init__(self, day: str, N: NewsIdx):
        z = np.load(os.path.join(S, "bars", f"{day}.npz"), allow_pickle=False)
        syms = z["syms"].astype(str)
        d = pd.read_parquet(os.path.join(S, "daily", f"{day}.parquet")).set_index("symbol")
        assert pd.Timestamp(d.last_daily_date.max()) < pd.Timestamp(day)      # prior daily bars only
        i_spy = int(np.flatnonzero(syms == "SPY")[0])
        keep = np.array([s in d.index for s in syms])
        self.syms = syms[keep]
        self.O, self.H, self.L, self.C = (z[k][keep].astype(float) for k in "OHLC")
        self.V = np.nan_to_num(z["V"][keep].astype(float))
        self.spyO, self.spyC = z["O"][i_spy].astype(float), z["C"][i_spy].astype(float)
        self.pres = ~np.isnan(self.C)
        # forward-filled closes (own way: pandas ffill)
        self.Cff = pd.DataFrame(self.C).ffill(axis=1).to_numpy()
        self.spyCff = pd.Series(self.spyC).ffill().to_numpy()
        self.spy_open0 = self.spyO[np.flatnonzero(~np.isnan(self.spyO))[0]]
        dd = d.loc[self.syms]
        self.pc, self.atr, self.dv, self.beta = (dd[k].to_numpy(float) for k in ("prev_close", "atr14", "dv_med20",
                                                                                 "beta"))
        self.nd = dd.n_daily.to_numpy()
        self.atr_pct = self.atr / self.pc
        inlist = np.isin(self.syms, N.U.symbol.to_numpy())
        self.u_static = inlist & (self.pc >= 5) & (self.dv >= 25e6) & (self.atr_pct >= 0.01) & (self.nd >= 21)
        q = np.quantile(self.dv[self.u_static], [1 / 3, 2 / 3])
        self.dv_t = (self.dv > q[0]).astype(int) + (self.dv > q[1]).astype(int)
        q = np.quantile(self.atr_pct[self.u_static], [1 / 3, 2 / 3])
        self.atr_t = (self.atr_pct > q[0]).astype(int) + (self.atr_pct > q[1]).astype(int)
        first = np.where(self.pres.any(axis=1), self.pres.argmax(axis=1), NMIN)
        self.m_first = first
        self.first_open = self.O[np.arange(len(self.syms)), np.minimum(first, NMIN - 1)]
        self.cumbars = self.pres.cumsum(axis=1)

    def window(self, m_s: int, m_d: int) -> pd.DataFrame:
        n = len(self.syms)
        r = np.arange(n)
        sub = self.pres[:, m_d:m_d + 5]
        has = sub.any(axis=1)
        m_ent = m_d + sub.argmax(axis=1)
        p_dec = np.where(has, self.O[r, m_ent], np.nan)
        p_s = self.Cff[:, m_s - 1]
        k0 = m_s - 36
        p_0 = self.Cff[:, k0] if k0 >= 0 else np.full(n, np.nan)
        is_open = np.isnan(p_0) & (self.m_first <= m_s - 1)
        p_0 = np.where(is_open, self.first_open, p_0)
        spy_0 = np.where(is_open | (k0 < 0), self.spy_open0, self.spyCff[max(k0, 0)])
        spy_s = self.spyCff[m_s - 1]
        so = self.spyO[m_ent]
        spy_dec = np.where(np.isnan(so), self.spyCff[m_ent - 1], so)
        pa = p_dec / self.atr
        with np.errstate(all="ignore"):
            X = (np.log(p_dec / p_0) - self.beta * np.log(spy_dec / spy_0)) * pa
            D = (np.log(p_s / p_0) - self.beta * np.log(spy_s / spy_0)) * pa
            k60 = min(m_d + 59, 384)
            p60 = self.Cff[:, k60]
            side = np.sign(X)
            adj60 = side * (np.log(p60 / p_dec) - self.beta * np.log(self.spyCff[k60] / spy_dec)) * pa
            lnpc = np.log(p_dec / self.pc)
            # diagnostics using the whole day (never a feature): open -> stamp and decision -> close, |adj| ATR
            pre_abs = np.abs((np.log(p_s / self.first_open) - self.beta * np.log(spy_s / self.spy_open0)) * pa)
            post_abs = np.abs((np.log(self.Cff[:, 384] / p_dec)
                               - self.beta * np.log(self.spyCff[384] / spy_dec)) * pa)
            gap_abs = np.abs(np.log(self.first_open / self.pc)) / self.atr_pct
        in_u = self.u_static & (self.cumbars[:, m_d - 1] >= 30) & (np.abs(lnpc) <= np.log(3.0))
        return pd.DataFrame({"symbol": self.syms, "m_ent": m_ent, "p_dec": p_dec, "X": X, "D": D, "side": side,
                             "absX": np.abs(X), "adj60": adj60, "in_u": in_u & has & np.isfinite(X) & np.isfinite(D),
                             "dv_t": self.dv_t, "atr_t": self.atr_t, "dv": self.dv, "pre_abs": pre_abs,
                             "post_abs": post_abs, "gap_abs": gap_abs})


def own_events(N: NewsIdx, day: str, prev: str) -> pd.DataFrame:
    lo, hi = ns_et(prev, 16), ns_et(day, 16)
    w_lo, w_hi, o930 = ns_et(day, 9, 50), ns_et(day, 15), ns_et(day, 9, 30)
    ten = 600 * 10 ** 9
    rows = []
    x = N.n[(N.n.ns >= lo) & (N.n.ns <= hi)]
    for s, g in x.groupby("symbol", sort=True):
        cl = g[g.clean]
        if cl.empty:
            continue
        c = int(cl.ns.iloc[0])
        if not (w_lo <= c <= w_hi):
            continue
        if (g.ns <= c - ten).any():
            continue
        sec = (c - o930) / 1e9
        m_s = int(sec // 60)
        m_d = int(math.ceil((sec + 60) / 60))
        first_only_h = cl.headline.iloc[0]
        late = cl[(cl.ns > c + 60 * 10 ** 9) & (cl.ns <= c + ten)]          # merged items stamped AFTER the decision
        rows.append({"session": day, "symbol": s, "c_ns": c, "m_s": m_s, "m_d": m_d, "first_headline": first_only_h,
                     "n_merge_after_dec": int(len(late)), "late_headlines": " || ".join(late.headline),
                     "news_id": int(cl.id.iloc[0]), "is_earn": (s, day) in N.earn})
    return pd.DataFrame(rows)


def stage_rebuild():
    N = NewsIdx()
    ses = pd.read_csv(os.path.join(S, "sessions.csv"))
    ses = ses[(ses.split == "dev") & ses.scored]
    EV, CT, POOL = [], [], []
    for r in ses.itertuples():
        day, prev = r.session, r.prev_session
        B = Bars(day, N)
        ev = own_events(N, day, prev)
        if ev.empty:
            continue
        lo, hi = ns_et(prev, 16), ns_et(day, 16)
        cov_lo = ns_et(str(dt.date.fromisoformat(day) - dt.timedelta(days=30)), 0)
        n_day = np.array([N.cnt(s, lo, hi) for s in B.syms])
        cov = np.array([N.cnt(s, cov_lo, lo - 1) > 0 for s in B.syms])
        earn = np.array([(s, day) in N.earn for s in B.syms])
        # extra cleanliness facts for controls (not used for matching): items in the previous 3 calendar days
        lo3 = lo - 3 * 86400 * 10 ** 9
        n_prev3 = np.array([N.cnt(s, lo3, lo - 1) for s in B.syms])
        for (m_s, m_d), ge in ev.groupby(["m_s", "m_d"]):
            W = B.window(int(m_s), int(m_d))
            md_ns = ns_et(day, 9, 30) + int(m_d) * 60 * 10 ** 9
            n_to_md = np.array([N.cnt(s, lo, md_ns) for s in B.syms])
            base = W.in_u.to_numpy() & ~earn & cov
            W["elig"] = base & (n_day == 0)
            W["elig_s4"] = base & (n_to_md == 0)
            W["n_prev3"] = n_prev3
            W["n_day"] = n_day
            wi = {s: i for i, s in enumerate(W.symbol)}
            pool = W[W.elig].assign(session=day, m_s=m_s, m_d=m_d)
            POOL.append(pool[["session", "m_s", "m_d", "symbol", "X", "D", "absX", "adj60", "pre_abs", "post_abs",
                              "gap_abs", "n_prev3"]])
            for e in ge.itertuples():
                i = wi.get(e.symbol)
                if i is None or not W.in_u.iat[i] or W.side.iat[i] == 0:
                    continue
                w = W.iloc[i]
                row = {**e._asdict(), **{k: w[k] for k in ("X", "D", "absX", "side", "adj60", "p_dec", "m_ent",
                                                           "pre_abs", "post_abs", "gap_abs")}}
                ratio = W.absX.to_numpy() / w.absX
                m0 = ((W.symbol.to_numpy() != e.symbol) & (W.side.to_numpy() == w.side) & (ratio >= 0.8)
                      & (ratio <= 1.25) & (W.dv_t.to_numpy() == w.dv_t) & (W.atr_t.to_numpy() == w.atr_t))
                for var, el in (("P", W.elig.to_numpy()), ("S4", W.elig_s4.to_numpy()),
                                ("P_noprev3", W.elig.to_numpy() & (n_prev3 == 0))):
                    idx = np.flatnonzero(m0 & el)
                    if len(idx):
                        dist = np.abs(W.absX.to_numpy()[idx] - w.absX)
                        o = np.lexsort((W.symbol.to_numpy()[idx], dist))[:5]
                        c = W.iloc[idx[o]]
                        row[f"c60_{var}"], row[f"nc_{var}"] = float(c.adj60.mean()), len(c)
                        if var == "P":
                            row["ctrl_syms"] = ",".join(c.symbol)
                            row["ctrl_DX"] = float((c.D / c.X).median())
                            row["ctrl_prev3_share"] = float((c.n_prev3 > 0).mean())
                            row["ctrl_dv"] = float(c.dv.mean())
                    else:
                        row[f"c60_{var}"], row[f"nc_{var}"] = np.nan, 0
                EV.append(row)
        print(day, len(ev), flush=True)
    ev = pd.DataFrame(EV)
    ev.to_parquet(os.path.join(OUT, "own_events_dev.parquet"), index=False)
    pd.concat(POOL, ignore_index=True).to_parquet(os.path.join(OUT, "own_pool_dev.parquet"), index=False)
    print("own events", len(ev))


# ---------------------------------------------------------------------------------------------------------
BINS = [(-270, -210), (-210, -150), (-150, -90), (-90, -60), (-60, -30), (-30, -15), (-15, -5), (-5, 0), (0, 2),
        (2, 5), (5, 15), (15, 30), (30, 60), (60, 90)]


def stage_path():
    """Event-time activity of ALL first-headline events (no condition on the move) vs same-minute no-news names."""
    N = NewsIdx()
    ses = pd.read_csv(os.path.join(S, "sessions.csv"))
    ses = ses[(ses.split == "dev") & ses.scored]
    rows = []
    for r in ses.itertuples():
        day, prev = r.session, r.prev_session
        B = Bars(day, N)
        ev = own_events(N, day, prev)
        if ev.empty:
            continue
        lo, hi = ns_et(prev, 16), ns_et(day, 16)
        cov_lo = ns_et(str(dt.date.fromisoformat(day) - dt.timedelta(days=30)), 0)
        n_day = np.array([N.cnt(s, lo, hi) for s in B.syms])
        cov = np.array([N.cnt(s, cov_lo, lo - 1) > 0 for s in B.syms])
        earn = np.array([(s, day) in N.earn for s in B.syms])
        nonews = B.u_static & ~earn & cov & (n_day == 0)
        # per-minute turnover (dollar volume / dv_med20) and |1-minute return| / atr_pct
        px = np.where(np.isnan(B.C), 0.0, B.C)
        turn = B.V * px / B.dv[:, None]
        prevc = np.concatenate([B.O[:, :1], B.Cff[:, :-1]], axis=1)
        with np.errstate(all="ignore"):
            ar = np.abs(np.log(B.C / prevc)) / B.atr_pct[:, None]
        ar = np.nan_to_num(ar)
        base_turn = turn[nonews].mean(axis=0)
        base_ar = ar[nonews].mean(axis=0)
        # time-of-day-neutral: each symbol's minute value over the no-news mean of that minute
        idx = {s: i for i, s in enumerate(B.syms)}
        for e in ev.itertuples():
            i = idx.get(e.symbol)
            if i is None or not B.u_static[i] or e.is_earn:
                continue
            rec = {"session": day, "symbol": e.symbol, "m_s": e.m_s, "news_id": e.news_id}
            for a, b in BINS:
                lo_m, hi_m = e.m_s + a, e.m_s + b
                if lo_m < 0 or hi_m > 385:
                    continue
                rec[f"t_{a}_{b}"] = turn[i, lo_m:hi_m].sum()
                rec[f"bt_{a}_{b}"] = base_turn[lo_m:hi_m].sum()
                rec[f"r_{a}_{b}"] = ar[i, lo_m:hi_m].sum()
                rec[f"br_{a}_{b}"] = base_ar[lo_m:hi_m].sum()
            # whole pre-stamp session and first 20 minutes
            rec["t_open20"], rec["bt_open20"] = turn[i, :20].sum(), base_turn[:20].sum()
            rec["t_pre"], rec["bt_pre"] = turn[i, :e.m_s].sum(), base_turn[:e.m_s].sum()
            rec["t_post"], rec["bt_post"] = turn[i, e.m_s:385].sum(), base_turn[e.m_s:385].sum()
            rec["gap"] = abs(math.log(B.first_open[i] / B.pc[i])) / B.atr_pct[i] if B.first_open[i] > 0 else np.nan
            with np.errstate(all="ignore"):
                g = np.abs(np.log(B.first_open[nonews] / B.pc[nonews])) / B.atr_pct[nonews]
            rec["bgap"] = float(np.nanmean(g))
            rows.append(rec)
        print(day, flush=True)
    pd.DataFrame(rows).to_parquet(os.path.join(OUT, "path_dev.parquet"), index=False)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    {"p0": stage_p0, "rebuild": stage_rebuild, "path": stage_path}[sys.argv[1]]()
