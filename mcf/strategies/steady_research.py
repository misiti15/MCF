"""SR- setups: the three best near-misses of the steady_1201 research, paper-traded live on the owner's instruction
(Phillip 2026-12-02 ~07:50 ET: "put in the top 3 setups that came from research and clearly label them ... Put those 3
into testing arenas now").

THESE DID NOT PASS THE RESEARCH BAR. research/steady_1201 rounds 9-12 scored every frozen row once on CHECK
(2025-10-01..2026-11-27) and T2 (2023-01-03..2024-09-30): strict 0 / SOLID 0, all negative after costs on both splits.
They run in the testing arenas only to collect real fills (the round-11 cost-model question: LIVE-L b x w vs the P11
proposal). Labelled everywhere with the code prefix ``SR-`` and the display prefix "Research: ".

* ``sr_r10f`` (SR-R10F-inplay-momentum-1100) = round 10 R10F (research/steady_1201/round10/PREREG.md, book10.py,
  feat10.py, final10.py; configs10.json R10F): the day's top 10 names by |gap|; at 11:00 the combined 'rank' score
  S = mean of the centred cross-sectional ranks (2 pct - 1) of z_rs, z_ret, vwap, orb among those names; |S| >= 0.7 and
  all four inputs agree with sign(S); the 1 name with the largest |S|; market entry; hold to 15:55. (R10B = the same
  with a limit at the mid + 60 s chase; that order type cannot run on today's broker path, so the market-entry twin.)
* ``sr_r9d`` (SR-R9D-inplay-sectorstrength-1130) = round 9 R9D (round9/PREREG.md, book9.py trades_rsz, feat9.py;
  configs9.json R9D): top 20 by |gap|; at 11:30 z = rs_sec / (sigma30 sqrt(120)); keep names whose 6-vote sum agrees
  with sign(z) by >= 5; the 5 largest |z|; side = sign(z); hold to 15:55.
* ``sr_r9f`` (SR-R9F-inplay-momentum-vote) = round 9 R9F (book9.py signal 'mom6', k 6; configs9.json R9F): top 20 by
  |gap|; decisions every 15 minutes 10:30..13:30; the first decision where all 6 votes (gap, VWAP side, OR break,
  RS vs SPY, RS vs sector, EMA20 vs EMA60) agree; that side; hold to 15:55; at most one trade per name a day.

Features (research feat9 / feat10, bars that closed before the decision only; decision g = minutes after 09:30, the
decision bar is the 1-minute bar starting at g - 1, e.g. 10:59 for 11:00; the runner enters at the next bar's open):
  gap    09:30 open / prior close - 1           ret_o  close / 09:30 open - 1
  vwap   (close - session VWAP) / (close x sigma30)          orb  +1 above the 09:30-09:44 high, -1 below its low, else 0
  rs_spy ret_o - beta x SPY ret_o               rs_sec ret_o - ret_o of the best-correlated SPDR sector ETF
  ema    sign(EMA20 - EMA60 of 1-minute closes since the open)
  sigma30 std of the last 30 1-minute log returns (>= 10), floored at 1 bp / minute
  z_rs = rs_sec / (sigma30 sqrt g)   z_ret = ret_o / (sigma30 sqrt g)

Stop (MCF needs a protective stop on every lot): the research hard stop 'ST' = sigma30 x sqrt(minutes from the decision
to 15:55) from the decision close = 0.5 research R unit (research R unit w = 2 sigma30 sqrt(H)). The research frozen
rows hold to 15:55 with no stop (R10F 'TC', R9D / R9F 'close'); on FIT the ST and TC rules tied (-0.038 vs -0.039R).
So 1 MCF R here = 0.5 research R unit: MCF R per trade ~ 2 x the research R per trade.

Differences from the research spec (also in the ledger entry 2026-12-02-sr-steady1201-live-test):
  1. Universe: the account's live universe (MCF universe filters: ADV >= $5M core tier or $1M-5M only when in play,
     ATR >= 1 % of price, earnings blackout, no PTPs), further cut to the research liquid filter (prior close >= $5,
     20-day AVERAGE dollar volume >= $10M; research: MEDIAN 20-session dollar volume >= $10M on >= 15 of 20 sessions
     traded) and eligibility (>= 10 one-minute bars in 09:30-09:44 with a 09:30 bar, 09:44 close >= $5; round 10 used
     >= 150 trades in 09:30-09:45). The |gap| rank is taken over these names (research: all ~2,650 liquid names of the
     full 13,210-symbol Alpaca list incl. delisted names), so the top 10 / 20 can differ when the live universe misses
     names the research list had.
  2. Sector ETF: the best-correlated SPDR sector ETF by TODAY's 1-minute returns up to the decision (research: daily
     returns over the 60 prior sessions; SPY when no ETF has >= 20 overlapping returns, as the research fallback).
  3. beta for rs_spy = 1.0 (research: beta60 from 60 prior daily sessions; 1.0 is the research fallback when missing).
  4. Missing minutes are not forward-filled: a name must have printed in the decision minute (g - 1) to be ranked or
     traded at g (research: forward-filled 1-minute grid). Top in-play names print every minute almost always.
  5. Fills: the runner's market order at the next bar (research: real NBBO at the decision + 2 s); exit by the runner's
     15:55 flatten (research: NBBO at 15:55 + 2 s); the stop is a live stop order (research ST: checked on 5-minute
     closes).
  6. Shorts: only names the broker flags easy to borrow (runner rule) and never inverse / volatility funds (beginner
     setups' rule); research shorted every name with a 1.2 bp borrow charge.
  7. Account rules apply as to every testing setup: one position per symbol across setups (these are last in
     setup_order), the 0.15R stop-cost filter, the per-setup 2R daily stop, sizing at 0.125 % risk per lot.
  8. A poll missed at the decision minute means no trade at that decision (fixed-time setups need the decision bar to
     be the latest bar). The 'rank' score keeps the disclosed round-10 long lean (2 pct - 1 is not symmetric for K = 10).

Research results (backtests, costs in; not live results). Educational only - not financial advice.
"""

from __future__ import annotations

from datetime import time

import numpy as np
import pandas as pd

from .base import DayContext, Signal, Strategy
from .beginner_setups import never_short

SPY = "SPY"
SECTOR_ETFS = ("XLB", "XLC", "XLE", "XLF", "XLI", "XLK", "XLP", "XLRE", "XLU", "XLV", "XLY")
EXIT_MIN = 385                 # 15:55 = 385 minutes after 09:30 (research exit grid end)
EXIT_BY = time(15, 55)


def _mos(index) -> np.ndarray:
    idx = pd.DatetimeIndex(index)
    return (idx.hour * 60 + idx.minute - 570).to_numpy()


def _sgn(x: float) -> float:
    return 0.0 if not np.isfinite(x) else float(np.sign(x))


def _ret_open(bars: pd.DataFrame, mos: np.ndarray, j: int) -> float:
    """close of bar j / 09:30 open - 1 (first close when there is no 09:30 bar, as research o930's fallback)."""
    o = float(bars["open"].iloc[0]) if mos[0] == 0 else float(bars["close"].iloc[0])
    return float(bars["close"].iloc[j]) / o - 1 if o > 0 else np.nan


def _upto(bars: pd.DataFrame | None, g: int):
    """(bars, mos, j) of the bars before minute g, or None."""
    if bars is None or not len(bars):
        return None
    mos = _mos(bars.index)
    k = int(np.searchsorted(mos, g))        # bars with mos < g
    if k == 0:
        return None
    return bars, mos, k - 1


class _Day:
    """Cross-sectional state of one poll (live) or one session (backtest), shared by every context of it through
    DayContext.universe (set by mcf.backtest.engine.rank_contexts): the |gap| ranking and feature tables per decision."""

    def __init__(self, ctxs: list):
        self.ctxs = ctxs
        self.by_sym = {c.symbol: c for c in ctxs}
        self.cache: dict = {}


def _eligible_gap(c: DayContext) -> float:
    """|gap| of a research-eligible name, else NaN (difference 1 in the module docstring)."""
    b = c.bars
    if b is None or len(b) < 10 or not (c.prev_close and c.prev_close >= 5.0):
        return np.nan
    if not (np.isfinite(c.avg_dollar_volume) and c.avg_dollar_volume >= 10e6):
        return np.nan
    mos = _mos(b.index)
    if mos[0] != 0:
        return np.nan
    n15 = int((mos < 15).sum())
    if n15 < 10 or float(b["close"].iloc[n15 - 1]) < 5.0:
        return np.nan
    return abs(float(b["open"].iloc[0]) / c.prev_close - 1)


def top_gap(day: _Day, k: int) -> list[str]:
    """The day's top-k names by |gap| (known once 09:30-09:44 has traded; the clock is SPY's latest bar or any name's)."""
    key = ("top_gap", k)
    if key not in day.cache:
        rows = []
        for c in day.ctxs:
            if c.symbol == SPY or c.bars is None or not len(c.bars) or _mos(c.bars.index)[-1] < 14:
                continue
            a = _eligible_gap(c)
            if np.isfinite(a):
                rows.append((a, c.symbol))
        rows.sort(key=lambda x: (-x[0], x[1]))
        day.cache[key] = [s for _, s in rows[:k]]
    return day.cache[key]


def _sector_ret(peers: dict, lr_stock: pd.Series, g: int) -> tuple[str, float]:
    """(ETF, its return since open at g) of the SPDR sector ETF best correlated with the stock's 1-minute returns today
    up to g (difference 2); SPY when none has >= 20 overlapping returns."""
    best, best_c = SPY, -np.inf
    for e in SECTOR_ETFS:
        u = _upto(peers.get(e), g)
        if u is None:
            continue
        eb = u[0].iloc[: u[2] + 1]
        lr_e = np.log(eb["close"]).diff()
        j = pd.concat([lr_stock, lr_e], axis=1, join="inner").dropna()
        if len(j) < 20 or j.iloc[:, 0].std() == 0 or j.iloc[:, 1].std() == 0:
            continue
        cc = float(np.corrcoef(j.iloc[:, 0], j.iloc[:, 1])[0, 1])
        if np.isfinite(cc) and cc > best_c:
            best, best_c = e, cc
    u = _upto(peers.get(best), g)
    if u is None:
        return best, np.nan
    return best, _ret_open(u[0], u[1], u[2])


def features(c: DayContext, g: int) -> dict | None:
    """Research feat9 / feat10 decision row of one name at decision g (minutes after 09:30), or None."""
    u = _upto(c.bars, g)
    if u is None:
        return None
    b, mos, j = u
    if mos[j] != g - 1 or mos[0] != 0:          # difference 4: must have printed in the decision minute
        return None
    peers = c.peers or {}
    us = _upto(peers.get(SPY), g)
    if us is None:
        return None
    bb = b.iloc[: j + 1]
    c_ = bb["close"].to_numpy(float)
    lr = np.log(bb["close"]).diff()
    s30 = float(lr.iloc[1:].tail(30).std()) if lr.iloc[1:].tail(30).count() >= 10 else np.nan
    if not np.isfinite(s30):
        return None
    s30 = max(s30, 1e-4)
    h, lo, v = bb["high"].to_numpy(float), bb["low"].to_numpy(float), bb["volume"].to_numpy(float)
    cv = np.cumsum(v)
    vwap = float(np.cumsum((h + lo + c_) / 3 * v)[-1] / cv[-1]) if cv[-1] > 0 else np.nan
    first15 = mos[: j + 1] < 15
    h15, l15 = float(h[first15].max()), float(lo[first15].min())
    px = float(c_[-1])
    ret_o = _ret_open(b, mos, j)
    spy_ret = _ret_open(us[0], us[1], us[2])
    sec, sec_ret = _sector_ret(peers, lr, g)
    if not np.isfinite(sec_ret):
        sec, sec_ret = SPY, spy_ret
    cl = bb["close"]
    e20 = float(cl.ewm(span=20, adjust=False).mean().iloc[-1])
    e60 = float(cl.ewm(span=60, adjust=False).mean().iloc[-1])
    gap = float(b["open"].iloc[0]) / c.prev_close - 1
    rs_sec = ret_o - sec_ret
    rs_spy = ret_o - 1.0 * spy_ret                # difference 3: beta = 1
    f = {"sym": c.symbol, "g": g, "j": j, "px": px, "sig": s30, "gap": gap,
         "vwap": (px - vwap) / (px * s30) if np.isfinite(vwap) else np.nan,
         "orb": 1.0 if px > h15 else (-1.0 if px < l15 else 0.0),
         "ret_o": ret_o, "rs_spy": rs_spy, "rs_sec": rs_sec, "sector": sec,
         "ema": float(np.sign(e20 - e60)),
         "z_rs": rs_sec / (s30 * np.sqrt(g)), "z_ret": ret_o / (s30 * np.sqrt(g))}
    f["v6"] = _sgn(f["gap"]) + _sgn(f["vwap"]) + f["orb"] + _sgn(f["rs_spy"]) + _sgn(f["rs_sec"]) + f["ema"]
    return f


def table(day: _Day, k: int, g: int) -> pd.DataFrame:
    """Feature rows at decision g of the day's top-k |gap| names that have them (research M rows at (date, g))."""
    key = ("table", k, g)
    if key not in day.cache:
        rows = [f for s in top_gap(day, k) if (f := features(day.by_sym[s], g)) is not None
                and all(np.isfinite([f["vwap"], f["z_rs"], f["z_ret"], f["rs_spy"]]))]
        day.cache[key] = pd.DataFrame(rows)
    return day.cache[key]


class _SRBase(Strategy):
    """Shared plumbing of the SR- setups: top-k by |gap| from the shared day state, decision bar, ST stop, 15:55 exit."""

    top_k = 20
    max_signals_per_day = 1               # per symbol-day (research: each name trades at most once a day)
    context_symbols = frozenset({SPY, *SECTOR_ETFS})   # polled every poll (runner watchlist); read, never traded here

    def _k(self) -> int:
        return int(self.params.get("top_k") or self.top_k)

    def eligible(self, ctx: DayContext) -> bool:
        day = getattr(ctx, "universe", None)
        return day is not None and ctx.symbol in top_gap(day, self._k())

    def picks(self, day: _Day, g: int) -> dict[str, int]:
        raise NotImplementedError

    def decisions(self) -> list[int]:
        raise NotImplementedError

    def generate(self, ctx: DayContext) -> list[Signal]:
        day = getattr(ctx, "universe", None)
        if day is None or ctx.symbol not in top_gap(day, self._k()):
            return []
        last = _mos(ctx.bars.index)[-1]
        for g in self.decisions():
            if last < g - 1:
                break
            side = self.picks(day, g).get(ctx.symbol)
            if not side:
                continue
            T = table(day, self._k(), g)
            row = T[T.sym == ctx.symbol].iloc[0]
            if side < 0 and never_short(ctx.symbol):
                return []
            px, s30 = float(row.px), float(row.sig)
            stop = px * (1 - side * s30 * np.sqrt(EXIT_MIN - g))     # research ST = 0.5 research R unit
            return [Signal(ctx.symbol, self.name, int(side), int(row.j), float(stop), None, "market",
                           exit_by=EXIT_BY,
                           meta={"source": "steady_1201 research", "g": int(g), "sigma30": s30,
                                 "gap": float(row.gap), "v6": float(row.v6), "z_rs": float(row.z_rs),
                                 "sector": row.sector,
                                 "score": float(row["S"]) if "S" in row.index else None})]
        return []


class SRR10F(_SRBase):
    """R10F: top 10 |gap|; rank score at 11:00; theta 0.7; all four agree; 1 name; market entry; hold to 15:55."""

    name = "sr_r10f"
    top_k = 10

    def decisions(self) -> list[int]:
        return [int(self.params.get("decision_min", 90))]

    def picks(self, day: _Day, g: int) -> dict[str, int]:
        key = ("r10f", self._k(), g)
        if key in day.cache:
            return day.cache[key]
        T = table(day, self._k(), g)
        out: dict[str, int] = {}
        if len(T):
            T = T.copy()
            comps = pd.DataFrame({"z_rs": T.z_rs.clip(-3, 3) / 3, "z_ret": T.z_ret.clip(-3, 3) / 3,
                                  "vwap": T.vwap.clip(-3, 3) / 3, "orb": T.orb.astype(float)})
            if len(T) > 1:
                X = pd.DataFrame({k: 2 * T[k].rank(pct=True) - 1 for k in ("z_rs", "z_ret", "vwap", "orb")})
            else:
                X = pd.DataFrame(0.0, index=T.index, columns=["z_rs", "z_ret", "vwap", "orb"])
            T["S"] = X.mean(axis=1)
            sg = np.sign(T.S)
            agree = np.sign(comps).eq(sg, axis=0).all(axis=1) & (sg != 0)
            th = float(self.params.get("theta", 0.7))
            q = T[(T.S.abs() >= th) & (T.S != 0) & agree]
            q = q.assign(aS=q.S.abs()).sort_values("aS", ascending=False, kind="stable").head(int(self.params.get("n", 1)))
            out = {s: int(np.sign(v)) for s, v in zip(q.sym, q.S)}
            day.cache[("table", self._k(), g)] = T          # keep S for the signal's meta
        day.cache[key] = out
        return out


class SRR9D(_SRBase):
    """R9D: top 20 |gap|; at 11:30 the 5 largest |rs_sec z| with >= 5 of 6 votes agreeing; hold to 15:55."""

    name = "sr_r9d"
    top_k = 20

    def decisions(self) -> list[int]:
        return [int(self.params.get("decision_min", 120))]

    def picks(self, day: _Day, g: int) -> dict[str, int]:
        key = ("r9d", self._k(), g)
        if key not in day.cache:
            T = table(day, self._k(), g)
            out: dict[str, int] = {}
            if len(T):
                z = T.z_rs
                ok = (np.sign(T.v6) * np.sign(z) * T.v6.abs() >= float(self.params.get("votes", 5))) & (np.sign(z) != 0)
                q = T[ok].assign(az=z[ok].abs()).sort_values("az", ascending=False, kind="stable")
                q = q.head(int(self.params.get("n", 5)))
                out = {s: int(np.sign(v)) for s, v in zip(q.sym, q.z_rs)}
            day.cache[key] = out
        return day.cache[key]


class SRR9F(_SRBase):
    """R9F: top 20 |gap|; first decision 10:30..13:30 (every 15 min) with all 6 votes agreeing; hold to 15:55."""

    name = "sr_r9f"
    top_k = 20

    def decisions(self) -> list[int]:
        a, b = self.params.get("window_min", (60, 240))
        return list(range(int(a), int(b) + 1, 15))

    def picks(self, day: _Day, g: int) -> dict[str, int]:
        key = ("r9f", self._k(), g)
        if key not in day.cache:
            T = table(day, self._k(), g)
            k = float(self.params.get("votes", 6))
            day.cache[key] = {s: int(np.sign(v)) for s, v in zip(T.sym, T.v6) if abs(v) >= k} if len(T) else {}
        return day.cache[key]


SR_REGISTRY = {s.name: s for s in (SRR10F, SRR9D, SRR9F)}


def attach_day(ctxs: list) -> None:
    """Give every context of a poll / session the shared cross-sectional state (called by rank_contexts)."""
    day = _Day(ctxs)
    for c in ctxs:
        c.universe = day
