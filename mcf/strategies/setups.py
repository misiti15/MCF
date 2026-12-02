"""Initial setup library. Parameters live in config/default.yaml.

Each setup cites the idea it is based on; see docs/RESEARCH.md for evidence and caveats.
These are starting points to be validated on real data — not proven edges.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .. import features as F
from .base import DayContext, Signal, Strategy, parse_ticker_split, t


class OpeningRangeBreakout(Strategy):
    """Opening Range Breakout on 'stocks in play' (Zarattini, Barbon & Aziz 2024).

    Trade only the top-N names by opening relative volume. Direction from the first
    `range_minutes` candle; stop-entry at the range extreme; stop = stop_atr_frac * daily ATR;
    exit at end of day (or target_r if set).
    """

    name = "orb"

    def eligible(self, ctx):
        return (ctx.rank_rvol is not None and ctx.rank_rvol <= self.params.get("top_n", 20)
                and ctx.atr >= self.params.get("min_atr", 0.0))

    def generate(self, ctx: DayContext):
        hi, lo, last = F.opening_range(ctx.bars, self.range_minutes)
        if last < 0 or last + 1 >= len(ctx.bars):
            return []
        rv = ctx.rvol().iloc[last]
        if not (rv >= self.min_rvol):
            return []
        o = ctx.bars["open"].iloc[0]
        c = ctx.bars["close"].iloc[last]
        if c == o:
            return []
        side = 1 if c > o else -1
        entry = hi if side == 1 else lo
        stop = entry - side * self.stop_atr_frac * ctx.atr
        tr = self.params.get("target_r")
        target = entry + side * tr * abs(entry - stop) if tr else None
        return [
            Signal(ctx.symbol, self.name, side, last, stop, target, "stop", entry,
                   entry_valid_bars=390, meta={"rvol": float(rv), "or_hi": hi, "or_lo": lo})
        ]


class VWAPReclaim(Strategy):
    """Long when a stock in play that traded below VWAP closes back above it on rising volume."""

    name = "vwap_reclaim"

    def eligible(self, ctx):
        return ctx.rank_rvol is not None and ctx.rank_rvol <= 50

    def generate(self, ctx):
        bars, vw, rv, times = ctx.bars, ctx.vwap(), ctx.rvol(), ctx.times()
        close = bars["close"].to_numpy()
        lo = bars["low"].to_numpy()
        vwv = vw.to_numpy()
        e, l = t(self.earliest), t(self.latest)
        n = self.lookback_bars
        for i in range(max(n, 1), len(bars) - 1):
            if times[i] < e:
                continue
            if times[i] > l:
                break
            below_recently = (close[i - n : i] < vwv[i - n : i]).sum() >= n * 0.6
            if below_recently and close[i - 1] < vwv[i - 1] and close[i] > vwv[i] and rv.iloc[i] >= self.min_rvol:
                stop = lo[i - n : i + 1].min()
                risk = close[i] - stop
                if risk <= 0 or risk > 0.5 * ctx.atr:
                    continue
                return [Signal(ctx.symbol, self.name, 1, i, stop, close[i] + self.target_r * risk,
                               meta={"rvol": float(rv.iloc[i])})]
        return []


class GapAndGo(Strategy):
    """Gap >= min_gap_pct with heavy volume: buy the break of the opening range high."""

    name = "gap_and_go"

    def eligible(self, ctx):
        return ctx.gap_pct >= self.min_gap_pct

    def generate(self, ctx):
        hi, lo, last = F.opening_range(ctx.bars, self.range_minutes)
        if last < 0 or last + 1 >= len(ctx.bars):
            return []
        rv = ctx.rvol().iloc[last]
        if not (rv >= self.min_rvol) or ctx.bars["close"].iloc[last] < ctx.vwap().iloc[last]:
            return []
        risk = hi - lo
        if risk <= 0:
            return []
        return [Signal(ctx.symbol, self.name, 1, last, lo, hi + self.target_r * risk, "stop", hi,
                       entry_valid_bars=60, exit_by=t(self.exit_by),
                       meta={"gap_pct": ctx.gap_pct, "rvol": float(rv)})]


class GapFade(Strategy):
    """Fade modest gaps on ordinary volume back toward the prior close (gap-fill)."""

    name = "gap_fade"

    def eligible(self, ctx):
        return self.min_gap_pct <= abs(ctx.gap_pct) <= self.max_gap_pct

    def generate(self, ctx):
        hi, lo, last = F.opening_range(ctx.bars, self.range_minutes)
        if last < 0 or last + 1 >= len(ctx.bars):
            return []
        rv = ctx.rvol().iloc[last]
        if not (rv <= self.max_rvol):
            return []
        side = -1 if ctx.gap_pct > 0 else 1
        c = ctx.bars["close"].iloc[last]
        vw = ctx.vwap().iloc[last]
        # require the open to be failing: price back on the prior-close side of VWAP
        if (side == -1 and c >= vw) or (side == 1 and c <= vw):
            return []
        stop = hi if side == -1 else lo
        target = ctx.prev_close
        if side * (target - c) <= 0 or side * (c - stop) >= 0:
            return []
        return [Signal(ctx.symbol, self.name, side, last, stop, target, exit_by=t(self.exit_by),
                       meta={"gap_pct": ctx.gap_pct, "rvol": float(rv)})]


class IntradayMomentum(Strategy):
    """Market intraday momentum (Gao, Han, Li & Zhou 2018): the first-half-hour return
    (prev close -> 10:00) predicts the direction of the last half hour for index ETFs."""

    name = "intraday_momentum"

    def eligible(self, ctx):
        return ctx.symbol in set(self.symbols)

    def generate(self, ctx):
        times = ctx.times()
        st, et = t(self.signal_time), t(self.entry_time)
        sig_idx = np.flatnonzero(times < st)
        ent_idx = np.flatnonzero(times < et)
        if len(sig_idx) == 0 or len(ent_idx) == 0:
            return []
        # The decision bar is the last bar before entry_time (15:29); the order fills at the next open (15:30).
        # Only decide once the session has reached entry_time: a later bar exists (backtest, full day) or the
        # decision bar is the minute just before entry_time (live, where it is the latest completed bar). Requiring a
        # later bar here made the signal appear only at the 15:31 poll, which the live runner drops (it acts only on
        # the latest bar), so the setup never fired live (fix 2026-10-12).
        last_min = (pd.Timestamp.combine(ctx.date, et) - pd.Timedelta(minutes=1)).time()
        if ent_idx[-1] + 1 >= len(times) and times[ent_idx[-1]] < last_min:
            return []
        r = (ctx.bars["close"].iloc[sig_idx[-1]] / ctx.prev_close - 1) * 100
        if abs(r) < self.min_abs_return_pct:
            return []
        side = 1 if r > 0 else -1
        i = ent_idx[-1]
        c = ctx.bars["close"].iloc[i]
        return [Signal(ctx.symbol, self.name, side, i, c - side * self.stop_atr_frac * ctx.atr,
                       meta={"first_30m_ret": float(r)})]


class VWAPReversion(Strategy):
    """Mean reversion to VWAP after a > band_std deviation in liquid, non-trending names."""

    name = "vwap_reversion"

    def eligible(self, ctx):
        return ctx.avg_dollar_volume >= 50e6

    def generate(self, ctx):
        bars, vw, sd, rv, times = ctx.bars, ctx.vwap(), ctx.vwap_std(), ctx.rvol(), ctx.times()
        close = bars["close"].to_numpy()
        e, l = t(self.earliest), t(self.latest)
        for i in range(1, len(bars) - 1):
            if times[i] < e:
                continue
            if times[i] > l:
                break
            s = sd.iloc[i]
            if not s or np.isnan(s) or rv.iloc[i] > self.max_rvol:
                continue
            z = (close[i] - vw.iloc[i]) / s
            zp = (close[i - 1] - vw.iloc[i - 1]) / sd.iloc[i - 1] if sd.iloc[i - 1] else 0
            # enter on the first bar that turns back inside the band
            if zp <= -self.band_std < z:
                side = 1
            elif zp >= self.band_std > z:
                side = -1
            else:
                continue
            stop = close[i] - side * self.stop_std * s
            return [Signal(ctx.symbol, self.name, side, i, stop, float(vw.iloc[i]), meta={"z": float(z)})]
        return []


class NoiseBandMomentum(Strategy):
    """Noise-area intraday momentum on index ETFs (Zarattini, Aziz & Barbon 2024, "Beat the Market").

    Band_t = max(open, prev_close) * (1 + sigma_t) / min(open, prev_close) * (1 - sigma_t), sigma_t =
    14-day average |close_t/open - 1| at the same minute. Checked on the half hour from 10:00;
    first close outside the band enters. Simplification vs paper: a single entry per day with a fixed
    stop at the farther-in of band and VWAP (paper trails it and can re-enter), exit at close.
    """

    name = "noise_band_momentum"

    def eligible(self, ctx):
        return ctx.symbol in set(self.symbols) and ctx.avg_move is not None

    def generate(self, ctx):
        bars, times = ctx.bars, ctx.times()
        o = bars["open"].iloc[0]
        up_ref, dn_ref = max(o, ctx.prev_close), min(o, ctx.prev_close)
        mos = F.minute_of_session(bars.index)
        vw = ctx.vwap().to_numpy()
        close = bars["close"].to_numpy()
        fc, lc = t(self.first_check), t(self.last_check)
        for i in range(len(bars) - 1):
            tm = times[i]
            if tm < fc or (tm.minute + 1) % 30 != 0:  # bar ending on :00 / :30
                continue
            if tm > lc:
                break
            m = min(mos[i], len(ctx.avg_move) - 1)
            sigma = ctx.avg_move[m] * self.band_mult
            if np.isnan(sigma):
                continue
            upper, lower = up_ref * (1 + sigma), dn_ref * (1 - sigma)
            # stop = the farther-in (closer to price) of band and VWAP, as in the paper's trailing stop
            if close[i] > upper:
                stop = max(upper, vw[i]) if vw[i] < close[i] else upper
                return [Signal(ctx.symbol, self.name, 1, i, stop, meta={"sigma": float(sigma)})]
            if close[i] < lower:
                stop = min(lower, vw[i]) if vw[i] > close[i] else lower
                return [Signal(ctx.symbol, self.name, -1, i, stop, meta={"sigma": float(sigma)})]
        return []


class RuleStrategy(Strategy):
    """A layered rule promoted from setup discovery (mcf/discovery.py), e.g.
    short when "RSI14 > 65" + "below 20 SMA". Enters at the close of the FIRST complete 5-minute bar
    where every layer holds (same definition the miner measured); stop 1R, target `target_r` R,
    with R = r_atr_frac x daily ATR. Configure under `strategies:` with `type: rule`."""

    name = "rule"

    def __init__(self, name: str, layers: list[str], side: str, r_atr_frac: float = 0.25,
                 target_r: float | None = 1.0, **params):
        super().__init__(layers=layers, side=side, r_atr_frac=r_atr_frac, target_r=target_r, **params)
        self.name = name
        from ..layers import LABELS

        unknown = [x for x in layers if x not in LABELS]
        if unknown:
            raise ValueError(f"{name}: unknown layers {unknown}")

    def generate(self, ctx: DayContext):
        from ..data.bars import resample
        from ..layers import layer_frame, rule_mask

        bars = ctx.bars
        d5 = resample(bars, "5min")
        last_end = bars.index[-1] + pd.Timedelta(minutes=1)
        d5 = d5[d5.index + pd.Timedelta(minutes=5) <= last_end]          # complete 5-min bars only
        if d5.empty:
            return []
        rv = ctx.rvol()
        ends = [bars.index.searchsorted(ts + pd.Timedelta(minutes=4)) for ts in d5.index]
        ends = [min(e, len(bars) - 1) for e in ends]
        f = layer_frame(d5, ctx.prior5, ctx.prev_close, rv.to_numpy()[ends])
        hits = np.flatnonzero(rule_mask(f, self.layers))
        if not len(hits):
            return []
        i = hits[0]
        side = 1 if self.side == "long" else -1
        px = float(f["close"].iloc[i])
        r = self.r_atr_frac * ctx.atr
        if r <= 0:
            return []
        tgt = None if self.target_r is None else px + side * self.target_r * r
        return [Signal(ctx.symbol, self.name, side, int(ends[i]), stop=px - side * r, target=tgt,
                       meta={"layers": " + ".join(self.layers)})]


class HeatStrategy(Strategy):
    """A re-weighted MarcoFlow heat score (mcf/research/heat.py) from the heat-score study.
    `formula` names a module file exposing score(df), LONG_AT and SHORT_AT (research/heat/candidates/*.py).
    Enters at the close of the first complete 5-minute bar where the score crosses its threshold
    (long >= LONG_AT, short <= SHORT_AT); stop 1R, target `target_r` R, R = r_atr_frac x daily ATR —
    the same outcome model the study measured. Configure under `strategies:` with `type: heat`."""

    name = "heat"

    def __init__(self, name: str, formula: str, r_atr_frac: float = 0.25, target_r: float | None = 1.0,
                 sides: str = "both", min_adv: float = 0.0, window: tuple | list | None = None,
                 gate: str | None = None, **params):
        super().__init__(formula=formula, r_atr_frac=r_atr_frac, target_r=target_r, sides=sides, min_adv=min_adv,
                         window=window, gate=gate, **params)
        self.name = name
        import importlib.util
        from pathlib import Path

        path = Path(formula)
        if not path.is_absolute():
            path = Path(__file__).resolve().parents[2] / path
        spec = importlib.util.spec_from_file_location(f"heat_{name}", path)
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)

    def eligible(self, ctx):
        """Cheap pre-filters matching the study: its population (min_adv), its time window (bar-close HHMM)
        and its gate. Live, the score is evaluated only when a 5-minute bar has just completed."""
        if ctx.avg_dollar_volume < self.min_adv:
            return False
        n = len(ctx.bars)
        if n < 5 or n % 5:
            return False
        end = ctx.bars.index[-1] + pd.Timedelta(minutes=1)
        hhmm = end.hour * 100 + end.minute
        if self.window and not (self.window[0] <= hhmm and (hhmm <= self.window[1] or n == 390)):
            return False   # full-day context (backtest) is always evaluated
        o = float(ctx.bars["open"].iloc[0])
        last = float(ctx.bars["close"].iloc[-1])
        if self.gate == "fo-" and n < 390 and not last < o:
            return False
        if self.gate == "fo+" and n < 390 and not last > o:
            return False
        if self.gate == "gap+" and not o > ctx.prev_close:
            return False
        if self.gate == "gap-" and not o < ctx.prev_close:
            return False
        return True

    def generate(self, ctx: DayContext):
        from ..data.bars import resample
        from ..research.heat import heat_frame

        bars = ctx.bars
        d5 = resample(bars, "5min")
        last_end = bars.index[-1] + pd.Timedelta(minutes=1)
        d5 = d5[d5.index + pd.Timedelta(minutes=5) <= last_end]
        if d5.empty:
            return []
        hist = d5 if ctx.prior5 is None or ctx.prior5.empty else pd.concat([ctx.prior5, d5])
        f = heat_frame(hist).iloc[-len(d5):].copy()
        f["atr_d"] = ctx.atr
        f["gap"] = (float(d5["open"].iloc[0]) / ctx.prev_close - 1) * 100
        s = np.asarray(self.mod.score(f), dtype=float)
        lo, hi = self.window or (950, 1500)      # the YAML window binds live AND backtest (no drift)
        ok = (f["tod"].to_numpy() >= max(950, lo)) & (f["tod"].to_numpy() <= min(1500, hi))
        cands = []
        if self.sides in ("both", "long") and getattr(self.mod, "LONG_AT", None) is not None:
            hit = np.flatnonzero(ok & (s >= self.mod.LONG_AT))
            if len(hit):
                cands.append((hit[0], 1))
        if self.sides in ("both", "short") and getattr(self.mod, "SHORT_AT", None) is not None:
            hit = np.flatnonzero(ok & (s <= self.mod.SHORT_AT))
            if len(hit):
                cands.append((hit[0], -1))
        out = []
        for i, side in sorted(cands):
            end = min(bars.index.searchsorted(d5.index[i] + pd.Timedelta(minutes=4)), len(bars) - 1)
            px, r = float(d5["close"].iloc[i]), self.r_atr_frac * ctx.atr
            if r <= 0:
                continue
            tgt = None if self.target_r is None else px + side * self.target_r * r
            out.append(Signal(ctx.symbol, self.name, side, int(end), stop=px - side * r, target=tgt,
                              meta={"heat_score": float(s[i])}))
        return out[:1]


_FIVE = pd.Timedelta(minutes=5)
_MIN = 60_000_000_000
_LAB_BKT: list = [None, []]   # [bars index object, its decision buckets]: the last lab_decision_buckets answer


def lab_decision_buckets(index) -> list:
    """GX1 clock gate (owner 2026-10-26, research/ops/genexposure1025.md): the 5-minute clock buckets (start times, oldest
    first) that the LATEST 1-minute bar of `index` decides. A bucket's decision bar is its first bar at or after the
    bucket's 4th minute (LabStrategy._signal's `end`; the buckets are resample(bars, '5min')'s, as in the screen and every
    backtest). So the latest bar decides
      - its own bucket when it is that bucket's 4th minute (the bucket has just completed), and
      - the previous bar's bucket when that bucket had no 4th-minute bar and the latest bar lies at or after it
        (a missing minute: the bucket completes with the next bar that arrives).
    Usually one bucket, at most two (both with the same decision bar). Empty: the latest bar completes no bucket, i.e.
    nothing new to evaluate. Only completed buckets are ever returned (no lookahead), and only the latest bar's (no
    catch-up of older buckets). Replaces the old `len(bars) % 5 == 0` test, which skipped every decision bar of a symbol
    that had missed a minute earlier in the day."""
    if _LAB_BKT[0] is index:     # one bars object per symbol and poll: every lab setup shares the answer
        return _LAB_BKT[1]
    n = len(index)
    out = []
    if n:
        v = index.as_unit("ns").asi8   # UTC ns; ET is a whole number of hours off UTC, so 5-minute buckets agree
        last = int(v[-1]) // _MIN
        if n >= 2:
            prev = int(v[-2]) // _MIN
            ps = prev - prev % 5
            if prev % 5 != 4 and last >= ps + 4:
                out.append(ps)
        if last % 5 == 4 and (not out or out[-1] != last - 4):
            out.append(last - 4)
        out = [pd.Timestamp(m * _MIN, tz="UTC").tz_convert(index.tz) if index.tz is not None
               else pd.Timestamp(m * _MIN) for m in out]
    _LAB_BKT[:] = [index, out]
    return out


def _hhmm(ts) -> int:
    return ts.hour * 100 + ts.minute


_LAB_FRAMES: dict = {}
# [bars object, its completed 5-minute bars]: the last resample LabStrategy.generate did. Reused only for the very same
# bars object (the runner scans every setup of one symbol with one ctx.bars per poll), so a new poll or revised bars
# always resample afresh. OPS-POLL 2026-10-22: the per-setup resample was ~20% of a Gen poll.
_LAB_D5: list = [None, None]


class LabStrategy(Strategy):
    """A layered setup found by the setup-lab swarm (research/setups2/candidates/*.py). The module exposes
    SIDE ('long'|'short'), GEOM ('t1s1'|'t05s1'|'t1s05': target/stop in R), and mask(df) over the lab
    feature frame (mcf/research/setup_lab.py). Enters at the close of the FIRST complete 5-minute bar
    where mask is true (09:50-15:00 bar closes), R = 0.25 x daily ATR, time exit 15:55 — the outcome
    model the swarm measured. Configure under `strategies:` with `type: lab`.

    Refire (opt-in, owner 2026-10-14, research/bdi/refire1014): with `refire: true` (per setup, or the live-level
    default `live.lab_refire`) the setup emits a signal on EVERY qualifying decision bar inside its window, not only
    the first, except that a signal blocks the next `refire_cooldown` decision bars of this setup on this symbol
    (default 1: a continuous qualifying run fires every other bar at most). The chain is rebuilt from the day's bars
    on every call (`refire_select`), so live and backtest pick the same bars; live acts only on the latest bar.
    Off (the default) keeps the first-qualifying-bar behaviour unchanged.

    Opt-in extras (owner 2026-10-17, Q8 = A; each off unless the setup sets it):
    - `context: true | [spy_fo, qqq_fo, breadth, breadth_open, qqq_vwap]`: point-in-time market context columns in this setup's
      copy of the frame (mcf/strategies/lab_context.py). Live they come from the poll (SPY/QQQ are polled for it).
    - `symbols: [...]` (or `symbols: module` = the module's SYMBOLS): allow-list; the mask is evaluated only on these
      symbols. It only restricts: unlike `symbols` of other setup types it does not pin the names into the universe
      unless `pin_symbols: true` (pinning needs a list in the YAML).
    - GEOM / `geom:` "t05s05" (target 0.5R, stop 0.5R), "hold" (stop 1R, no target, flat 15:55) and "holdtr" (stop 1R,
      no target, trail 1R behind the best price once +1R - the Signal trail_r / trail_after_r that the runner and the
      backtester already manage). A YAML `geom:` overrides the module's GEOM."""

    name = "lab"
    GEOMS = {"t1s1": (1.0, 1.0), "t05s1": (0.5, 1.0), "t1s05": (1.0, 0.5), "t05s05": (0.5, 0.5),
             "hold": (None, 1.0), "holdtr": (None, 1.0)}
    TRAIL = {"holdtr": (1.0, 1.0)}   # geom -> (trail_r, trail_after_r)

    def __init__(self, name: str, module: str, r_atr_frac: float = 0.25, min_adv: float = 0.0,
                 window: tuple | list | None = None, prefilter: str | None = None, refire: bool = False,
                 refire_cooldown: int = 1, context=None, symbols=None, geom: str | None = None, **params):
        from .lab_context import context_symbols, daily_context_symbols, market_daily_cols, parse_context

        super().__init__(module=module, r_atr_frac=r_atr_frac, min_adv=min_adv, window=window, prefilter=prefilter,
                         refire=bool(refire), refire_cooldown=int(refire_cooldown), **params)
        self.context = parse_context(context)
        self.context_symbols = context_symbols(self.context)
        self.daily_context_symbols = daily_context_symbols(self.context)   # e.g. spy_prng -> SPY's daily prior
        self.market_daily_cols = market_daily_cols(self.context)   # e.g. disp_prev (universe-wide, pre-open)
        if self.refire_cooldown < 0:
            raise ValueError(f"{name}: refire_cooldown must be >= 0")
        if self.refire:
            self.max_signals_per_day = 10**6   # every refire signal of the day reaches the caller (live: latest bar only)
        self.name = name
        import importlib.util
        import sys
        from pathlib import Path

        path = Path(module)
        if not path.is_absolute():
            path = Path(__file__).resolve().parents[2] / path
        sys.path.insert(0, str(path.parent))
        spec = importlib.util.spec_from_file_location(f"lab_{name}", path)
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)
        self.side = 1 if self.mod.SIDE == "long" else -1
        if symbols == "module":     # `symbols: module` = the module's own SYMBOLS (long ETF lists stay in one place)
            if not hasattr(self.mod, "SYMBOLS"):
                raise ValueError(f"{name}: symbols: module, but the module has no SYMBOLS")
            symbols = self.mod.SYMBOLS
        elif isinstance(symbols, str):
            symbols = [symbols]
        self.symbols = None if symbols is None else frozenset(str(x) for x in symbols)
        geom = geom or getattr(self.mod, "GEOM", "t1s1")
        if geom != "S" and geom not in self.GEOMS:
            raise ValueError(f"{name}: unknown lab geometry {geom!r}")
        self.geom = geom
        if geom in self.TRAIL:
            # set as setup params so Strategy.signals() applies them and the runner re-arms them after a restart;
            # an explicit trail_r / trail_after_r in the YAML wins
            tr, after = self.TRAIL[geom]
            if self.params.get("trail_r") is None:
                self.params["trail_r"] = self.trail_r = tr
            if self.params.get("trail_after_r") is None:
                self.params["trail_after_r"] = self.trail_after_r = after
        # GEOM "S" (structural exit, opt-in): the module's stop_price(f, i) gives the stop at a chart level, there is
        # no target, and the trade is flat at 15:55 - the "S" exits the CWT packages scored (Testing 2, 2026-10-12).
        self.structural = geom == "S"
        self.up, self.dn = (None, None) if self.structural else self.GEOMS[geom]

    def eligible(self, ctx):
        if ctx.avg_dollar_volume < self.min_adv:
            return False
        if self.symbols is not None and ctx.symbol not in self.symbols:
            return False
        n = len(ctx.bars)
        if n == 390:
            return True    # full-day context (backtest): the mask's own time layers apply
        # live: evaluate when the latest bar completes a 5-minute clock bucket (GX1 clock gate, owner 2026-10-26; was
        # len(bars) % 5 == 0). The runner evaluates each bucket once per setup and symbol (PaperRunner.lab_bucket).
        buckets = lab_decision_buckets(ctx.bars.index)
        if not buckets:
            return False
        lo, hi = self.window or (950, 1500)
        if not any(lo <= _hhmm(b + _FIVE) <= hi for b in buckets):   # bucket close HHMM inside the window
            return False
        if self.prefilter and self.prefilter.startswith(("gap_le:", "gap_ge:")):
            # gap is fixed at the open: skip the feature build for names that cannot qualify
            o = float(ctx.bars["open"].iloc[0])
            g = (o / ctx.prev_close - 1) * 100 if ctx.prev_close else float("nan")
            x = float(self.prefilter.split(":", 1)[1])
            return g <= x if self.prefilter.startswith("gap_le:") else g >= x
        if self.prefilter == "new_high_100m":
            # bear_div needs the latest 5-minute high to be the highest of 20 bars (100 minutes)
            h = ctx.bars["high"].to_numpy()
            return len(h) >= 100 and h[-5:].max() >= h[-100:].max()
        return True

    @staticmethod
    def decision_bucket(ctx):
        """The latest completed 5-minute bucket the latest bar decides (its start), or None: the key under which the
        runner evaluates this setup on this symbol once per bucket (GX1)."""
        b = lab_decision_buckets(ctx.bars.index)
        return b[-1] if b else None

    def generate(self, ctx: DayContext):
        from ..data.bars import resample
        from ..research.heat import heat_frame
        from ..research.setup_lab import extra_features

        bars = ctx.bars
        if _LAB_D5[0] is bars:   # same bars object (one poll, one symbol): every lab setup shares one resample
            d5 = _LAB_D5[1]
        else:
            d5 = resample(bars, "5min")
            last_end = bars.index[-1] + pd.Timedelta(minutes=1)
            d5 = d5[d5.index + pd.Timedelta(minutes=5) <= last_end]
            _LAB_D5[:] = [bars, d5]
        if d5.empty:
            return []
        key = (ctx.symbol, str(ctx.date) if hasattr(ctx, "date") else "", len(bars), bars.index[-1])
        f = _LAB_FRAMES.get(key)
        if f is None:   # one feature build per symbol and bar, shared by every lab setup
            hist = d5 if ctx.prior5 is None or ctx.prior5.empty else pd.concat([ctx.prior5, d5])
            f = heat_frame(hist)
            f["atr_d"] = ctx.atr
            f = f.join(extra_features(hist, f)).iloc[-len(d5):].copy()
            f["volume"] = d5["volume"].to_numpy(dtype=float)   # today's 5-min volume (VWAP-band layers)
            f["gap"] = (float(d5["open"].iloc[0]) / ctx.prev_close - 1) * 100
            # prior-day levels: the 5-minute history only carries the last PRIOR5_BARS prior bars
            f["dist_pdh_atr"] = (ctx.prev_high - f["close"]) / ctx.atr
            f["dist_pdl_atr"] = (f["close"] - ctx.prev_low) / ctx.atr
            if len(_LAB_FRAMES) > 4000:
                _LAB_FRAMES.clear()
            _LAB_FRAMES[key] = f
        if self.context:   # opt-in market context on this setup's own copy (the shared cached frame stays as is)
            from .lab_context import add_context

            f = add_context(f, getattr(ctx, "peers", None), self.context, getattr(ctx, "index_priors", None))
        tod = f["tod"].to_numpy()
        lo, hi = self.window or (950, 1500)      # the YAML window binds live AND backtest (no drift)
        m = np.asarray(self.mod.mask(f), dtype=bool) & (tod >= max(950, lo)) & (tod <= min(1500, hi))
        hit = np.flatnonzero(m)
        if not len(hit):
            return []
        if self.refire:
            out = []
            for i in refire_select(hit, self.refire_cooldown, valid=lambda i: self._signal(ctx, bars, d5, f, i) is not None):
                out.append(self._signal(ctx, bars, d5, f, i))
                out[-1].meta["refire"] = len(out) > 1      # 2nd+ signal of this setup on this symbol today
            return out
        sig = self._signal(ctx, bars, d5, f, hit[0])
        return [] if sig is None else [sig]

    def _signal(self, ctx, bars, d5, f, i) -> Signal | None:
        """The signal for decision bar i (index into today's 5-minute bars), or None when it cannot be traded."""
        end = min(bars.index.searchsorted(d5.index[i] + pd.Timedelta(minutes=4)), len(bars) - 1)
        px, r = float(d5["close"].iloc[i]), self.r_atr_frac * ctx.atr
        if r <= 0:
            return None
        s = self.side
        if self.structural:
            stop = float(self.mod.stop_price(f, i))
            if not np.isfinite(stop) or s * (px - stop) <= 0:
                return None   # the stop must sit beyond the entry (as scored: such trades were skipped)
            # optional target_price(f, i, stop) (opt-in, research/bdi/reddit1012liq): a limit target, e.g. 2.5R of the
            # structural risk or VWAP; modules without it keep target None (hold to 15:55)
            target = None
            if hasattr(self.mod, "target_price"):
                target = float(self.mod.target_price(f, i, stop))
                if not np.isfinite(target) or s * (target - px) <= 0:
                    return None
            return Signal(ctx.symbol, self.name, s, int(end), stop=stop, target=target, exit_by=t("15:55"),
                          meta={"layers": " + ".join(getattr(self.mod, "LAYERS", [])), "exit": "structural"})
        return Signal(ctx.symbol, self.name, s, int(end), stop=px - s * self.dn * r,
                      target=None if self.up is None else px + s * self.up * r,   # hold / holdtr: no target
                      exit_by=t("15:55"), meta={"layers": " + ".join(getattr(self.mod, "LAYERS", []))})


def refire_select(hits, cooldown: int = 1, valid=None) -> list[int]:
    """Refire chain (LabStrategy `refire`): the qualifying decision-bar indices `hits` (ascending, one symbol-day)
    that emit a signal. The first (valid) hit fires; a later hit fires when more than `cooldown` bars have passed since
    the previous emitted signal (cooldown 1: bars i and i+1 cannot both fire, i and i+2 can). `valid(i)` (optional)
    drops untradeable bars before the chain, so they neither fire nor start a cooldown. Shared by the live strategy
    and the research scan (research/bdi/refire1014) so both pick the same bars."""
    out: list[int] = []
    for i in hits:
        i = int(i)
        if out and i - out[-1] <= cooldown:
            continue
        if valid is not None and not valid(i):
            continue
        out.append(i)
    return out


REGISTRY: dict[str, type[Strategy]] = {
    c.name: c
    for c in (OpeningRangeBreakout, NoiseBandMomentum, IntradayMomentum, VWAPReclaim, GapAndGo, GapFade,
              VWAPReversion)
}
from .index_dip import IndexDipBounce  # noqa: E402
from .research_setups import RESEARCH_REGISTRY  # noqa: E402

REGISTRY.update(RESEARCH_REGISTRY)
REGISTRY[IndexDipBounce.name] = IndexDipBounce
from .beginner_setups import BEGINNER_REGISTRY  # noqa: E402  beginner_1120 (owner BEG-ORB / BEG-GNG 2026-11-20)

REGISTRY.update(BEGINNER_REGISTRY)
from .steady_research import SR_REGISTRY  # noqa: E402  steady_1201 research near-misses (owner 2026-12-02, SR- setups)

REGISTRY.update(SR_REGISTRY)


def _build_one(name: str, params: dict, cfg: dict, top_n: int) -> Strategy | None:
    kind = params.pop("type", None)
    if kind == "rule":
        return RuleStrategy(name=name, **params)
    if kind == "heat":
        return HeatStrategy(name=name, **params)
    if kind == "lab":
        # refire (2nd+ signals of a setup per symbol-day): live.lab_refire / live.lab_refire_cooldown are the
        # account default; a setup's own `refire` / `refire_cooldown` wins (refire: false for once-a-day designs)
        live = cfg.get("live", {}) or {}
        params.setdefault("refire", bool(live.get("lab_refire", False)))
        params.setdefault("refire_cooldown", int(live.get("lab_refire_cooldown", 1)))
        return LabStrategy(name=name, **params)
    cls_name = params.pop("class", name)   # several configs of one setup: orb20_a / orb20_b -> class orb20
    if cls_name not in REGISTRY:
        return None
    if cls_name != name:
        st = REGISTRY[cls_name](**params)
        st.name = name
        return st
    if name == "orb":
        params.setdefault("top_n", top_n)
    return REGISTRY[name](**params)


LOAD_FAILURES: list[tuple[str, str]] = []   # (setup, error) of the last build_strategies call


def build_strategies(cfg: dict) -> list[Strategy]:
    out = []
    LOAD_FAILURES.clear()
    top_n = cfg.get("universe", {}).get("stocks_in_play_top_n", 20)
    exits = cfg.get("exits", {})
    for name, params in cfg.get("strategies", {}).items():
        # live_scale_out (opt-in, 2026-10-16): the live runner scales out only setups that set it AND their own
        # scale_out_r - never through the exits.scale_out_r default (which only the backtester applies to every setup).
        if (params or {}).get("live_scale_out") and not (params or {}).get("scale_out_r"):
            raise ValueError(f"{name}: live_scale_out needs the setup's own scale_out_r")
        params = {**exits, **params}
        if not params.pop("enabled", True):
            continue
        for k in ("benched", "guest", "archived", "max_stop_cost_r", "max_setup_daily_loss_r"):   # account-side keys (rotation / limits / GY-LIFE archive marker)
            params.pop(k, None)
        # split copy (owner 2026-10-20): ticker_split {part, of} -> this copy trades only its half of the tickers
        split = parse_ticker_split(params.pop("ticker_split", None))
        try:
            st = _build_one(name, params, cfg, top_n)
        except (ImportError, FileNotFoundError, SyntaxError) as e:
            # one setup whose module cannot load must not take the whole account down (2026-10-26: Gen crashed all
            # day on a missing numba import) - skip it, say so in the job log, keep it in LOAD_FAILURES
            LOAD_FAILURES.append((name, f"{type(e).__name__}: {e}"))
            print(f"::warning::setup {name} skipped - module failed to load: {type(e).__name__}: {e}", flush=True)
            continue
        if st is None:
            continue
        st.ticker_split = split
        out.append(st)
    # One position per symbol across setups: when several setups fire on a symbol in the same poll, the first in
    # this order takes it. live.setup_order lists the narrow (fewest-trades) setups first so a subset setup is not
    # starved by its superset (swarm W4, 2026-10-10: RW6G1 kept 12 of 424 trades behind NS2). Unlisted setups keep
    # their config order after the listed ones.
    order = {n: i for i, n in enumerate(cfg.get("live", {}).get("setup_order") or [])}
    out.sort(key=lambda st: order.get(st.name, len(order)))
    return out
