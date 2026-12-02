"""Strategy interface shared by the backtester and the live/paper runner.

A strategy sees ONE symbol-day at a time through a DayContext containing bars up to "now".
In backtests `now` is the end of the day and the strategy must only use bars <= the signal
bar when deciding (all helpers in mcf.features are causal). In live trading the same code
is run every minute on the bars so far, and only signals on the latest bar are acted on.
Keeping one code path is the main defence against backtest/live drift.
"""

from __future__ import annotations

import zlib
from dataclasses import dataclass, field
from datetime import date, time
from typing import Any, ClassVar

import numpy as np
import pandas as pd

from .. import features as F


@dataclass
class Signal:
    symbol: str
    strategy: str
    side: int                    # +1 long, -1 short
    bar_index: int               # bar on which the signal is known (at its close)
    stop: float                  # protective stop price
    target: float | None = None  # take-profit price; None = hold to exit_by / flatten
    entry_type: str = "market"   # "market" = next bar open; "stop" = stop order at entry_price
    entry_price: float | None = None
    entry_valid_bars: int = 30   # for stop entries: bars the order stays working
    exit_by: time | None = None  # time-based exit (default = session flatten time)
    scale_out_r: float | None = None  # take scale_out_frac off at this many R, then stop -> breakeven
    scale_out_frac: float = 0.5
    # trade management (time in trade; protect winners, cut losers). Updates apply from the NEXT bar.
    be_at_r: float | None = None          # move the stop to breakeven once price has gone +be_at_r R
    trail_r: float | None = None          # trail the stop trail_r R behind the best price ...
    trail_after_r: float = 1.0            # ... once price has gone +trail_after_r R
    time_stop_min: int | None = None      # after this many minutes in the trade ...
    time_stop_min_r: float = 0.0          # ... exit if the best excursion is still below this many R
    # SPY-since-entry exit (opt-in, owner SPYEXIT 2026-11-16; mcf/spy_exit.py): close a short once SPY is up >= this many %
    # since the entry (a long: SPY down), at market; with spy_exit_only_losing only while the trade is under water
    spy_exit_pct: float | None = None
    spy_exit_only_losing: bool = False
    meta: dict[str, Any] = field(default_factory=dict)


# Prior-session 5-minute bars carried into each day for indicator warm-up (live priors and the backtester alike).
# 60 (was 40) so a 5-minute SMA50 exists from the first decision bar: with 40 it was undefined until ~10:20 and
# SMA50-cross lab setups missed 11-40% of the trades their history scans counted (time-of-day study 2026-10-09).
PRIOR5_BARS = 60


@dataclass
class DayContext:
    symbol: str
    date: date
    bars: pd.DataFrame           # RTH bars for this session so far (1-minute)
    prev_close: float
    prev_high: float
    prev_low: float
    atr: float                   # daily ATR(14) as of prior close
    avg_dollar_volume: float     # 20d average as of prior close
    avg_cum_volume: np.ndarray | None = None  # avg cumulative volume by minute-of-session (prior 14d)
    avg_move: np.ndarray | None = None        # avg |close/open-1| by minute-of-session (prior 14d)
    rank_rvol: int | None = None # rank among the day's universe by opening relative volume (1 = highest)
    prior5: pd.DataFrame | None = None        # prior sessions' last 5-minute bars (layer warm-up)
    sma20: float = float("nan")               # 20-day SMA of daily closes through the prior session
    rank_rvol20: int | None = None            # rank by 20-minute (09:30-09:49) relative volume (1 = highest)
    # today's bars of every symbol in the poll / session (symbol -> 1-minute RTH bars), for setups that read one symbol
    # and trade another (IndexDipBounce: signal on SPY, trade SSO). None when the caller does not provide them.
    peers: dict | None = field(default=None, repr=False)
    # daily priors of index symbols a setup reads as pre-open context (symbol -> object with prev_high / prev_low /
    # atr, e.g. mcf.data.priors.Prior; lab `context: [spy_prng]`, owner 2026-10-30 PDL-1a). None when no setup asks.
    index_priors: dict | None = field(default=None, repr=False)
    # cross-sectional state of the poll / session shared by all its contexts (mcf.strategies.steady_research._Day: the
    # day's |gap| ranking and per-decision feature tables of the SR- setups); set by rank_contexts, None elsewhere
    universe: Any = field(default=None, repr=False)
    _cache: dict = field(default_factory=dict, repr=False)

    @property
    def gap_pct(self) -> float:
        return (self.bars["open"].iloc[0] / self.prev_close - 1) * 100

    def vwap(self) -> pd.Series:
        if "vwap" not in self._cache:
            self._cache["vwap"] = F.vwap(self.bars)
        return self._cache["vwap"]

    def vwap_std(self) -> pd.Series:
        if "vwap_std" not in self._cache:
            self._cache["vwap_std"] = F.vwap_std(self.bars, self.vwap())
        return self._cache["vwap_std"]

    def rvol(self) -> pd.Series:
        """Cumulative volume / average cumulative volume at the same minute of session."""
        if "rvol" not in self._cache:
            cum = self.bars["volume"].cumsum().to_numpy()
            mos = np.clip(F.minute_of_session(self.bars.index), 0, None)
            if self.avg_cum_volume is None or len(self.avg_cum_volume) == 0:
                r = np.full(len(cum), np.nan)
            else:
                ref = self.avg_cum_volume[np.clip(mos, 0, len(self.avg_cum_volume) - 1)]
                r = np.where(ref > 0, cum / np.where(ref > 0, ref, 1), np.nan)
            self._cache["rvol"] = pd.Series(r, index=self.bars.index)
        return self._cache["rvol"]

    def times(self) -> np.ndarray:
        if "times" not in self._cache:
            self._cache["times"] = np.array(self.bars.index.time)
        return self._cache["times"]


def ticker_part(symbol: str, of: int) -> int:
    """Deterministic, stable partition of the symbol universe (owner 2026-10-20, split copies):
    zlib.crc32(SYMBOL) % of. Same answer on every machine, every day, every Python version."""
    return zlib.crc32(str(symbol).upper().encode()) % int(of)


def parse_ticker_split(v) -> tuple[int, int] | None:
    """`ticker_split: {part: 0|1, of: 2}` -> (part, of); None / absent = all tickers."""
    if not v:
        return None
    part, of = int(v["part"]), int(v["of"])
    if of < 2 or not 0 <= part < of:
        raise ValueError(f"bad ticker_split {v!r}: need of >= 2 and 0 <= part < of")
    return part, of


class Strategy:
    name: ClassVar[str] = "base"
    max_signals_per_day: int = 1
    # (part, of) for a split copy (owner 2026-10-20): this copy trades only symbols with ticker_part == part, the other
    # copy (other testing account) the rest, so the same signal is never traded twice. None = every symbol.
    ticker_split: tuple[int, int] | None = None

    def trades_symbol(self, symbol: str) -> bool:
        """False for symbols that belong to the other half of a split copy (ticker_split)."""
        ts = self.ticker_split
        return ts is None or ticker_part(symbol, ts[1]) == ts[0]

    def __init__(self, **params):
        self.params = params
        for k, v in params.items():
            setattr(self, k, v)

    def generate(self, ctx: DayContext) -> list[Signal]:
        raise NotImplementedError

    def signals(self, ctx: DayContext) -> list[Signal]:
        """generate() plus exit settings shared by every setup (from config), capped per day.
        Both the backtester and the live runner call this, never generate() directly."""
        if not self.trades_symbol(ctx.symbol):
            return []                       # split copy: the other half of the tickers belongs to the other account
        out = [s for s in self.generate(ctx) if self.trades_symbol(s.symbol)][: self.max_signals_per_day]
        so = self.params.get("scale_out_r")
        for sig in out:
            if so and sig.scale_out_r is None:
                sig.scale_out_r = so
                sig.scale_out_frac = self.params.get("scale_out_frac", 0.5)
            for k in ("be_at_r", "trail_r", "trail_after_r", "time_stop_min", "time_stop_min_r"):
                if self.params.get(k) is not None:
                    setattr(sig, k, self.params[k])
            if self.params.get("spy_exit_pct") is not None:      # SPYEXIT (default off: setups without it unchanged)
                sig.spy_exit_pct = float(self.params["spy_exit_pct"])
                sig.spy_exit_only_losing = bool(self.params.get("spy_exit_only_losing", False))
        return out

    def eligible(self, ctx: DayContext) -> bool:
        """Cheap universe filter evaluated before generate()."""
        return True


def t(s: str | time | None) -> time | None:
    if s is None or isinstance(s, time):
        return s
    return pd.Timestamp(s).time()
