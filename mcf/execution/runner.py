"""Paper-trading loop: same strategy code as the backtester, run every minute on live SIP bars.

Flow each minute during RTH:
  1. fetch only the NEW 1-minute bars for the universe (incremental; ~5,000 symbols)
  2. build DayContexts from pre-market priors (mcf.data.priors) + today's bars
  3. run strategies; act only on signals whose bar is the latest completed bar
     (stop-entry signals are converted to a market order when the trigger trades)
  4. fill-realism checks (live spread vs stop distance, participation), risk-check, size,
     submit, journal. EVERY signal is journaled: taken, skipped (with reason), or shadow.
At flatten time: close MCF's own positions only. Then reconcile fills into the journal and
"what-if" simulate every signal that was not taken, so skipped/shadow setups are measured too.

The runner can stop and restart mid-day (two CI jobs per session): fired setups, trade counts
and open MCF positions are rebuilt from the journal and the broker on start.
"""

from __future__ import annotations

import json
import os
import re
import time as _time
from dataclasses import replace as _replace
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from ..backtest.engine import Costs, in_play_filter, is_extended, rank_contexts, simulate, universe_ok
from ..costs import cost_r
from ..data.bars import TZ, normalize, rth
from .. import burst_tight as _bt
from .. import spy_exit as _spy_exit
from ..journal import Journal
from ..strategies.base import DayContext, Strategy, t
from .alpaca_broker import AlpacaBroker, stop_px
from .outage import outage_cfg, protect_open_lots
from . import safety as _safety
from .risk import SETUP_LOT_CAP, SETUP_STOP_OPEN, RiskManager

NY = TZ
SPLIT_TAPE_SYMBOLS = ("QQQ", "IWM")
COID_PREFIX = os.environ.get("MCF_COID_PREFIX", "mcf-")   # Testing account: "mct-" (never touches the other book)
# Entry client order ids: <prefix><setup>-<symbol>-<YYYYMMDD> (one entry per setup/symbol/day, live.same_setup_reentry
# false) or <prefix><setup>-<symbol>-<YYYYMMDD>-<HHMM> (HHMM = the signal's decision bar, so every lot of a setup on a
# symbol has its own id). A lot's own exit is <entry id>-x; a flatten close is <prefix>flatten-<symbol>-<YYYYMMDDHHMMSS>.
_UNSET = object()   # _crosscheck: "no quote timestamp given" (read the one _quote recorded)
_COID_RE = re.compile(r"^(?P<setup>.+)-(?P<symbol>[^-]+)-(?P<day>\d{8})(?:-(?P<hhmm>\d{4}))?$")


def parse_coid(coid: str | None, prefix: str | None = None):
    """(setup, symbol, YYYYMMDD, HHMM or None) of an MCF entry id; None for a lot's own orders (exit -x, scale-out -s,
    protection -p / -p<N>, unprotected close -u), flatten closes, other ids."""
    prefix = COID_PREFIX if prefix is None else prefix
    coid = coid or ""
    if not coid.startswith(prefix) or re.search(r"-(x|s|u|p\d*)$", coid):
        return None
    m = _COID_RE.match(coid[len(prefix):])
    if m is None or m["setup"].startswith("flatten"):
        return None
    return m["setup"], m["symbol"], m["day"], m["hhmm"]


def _num(x) -> float | None:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if v == v else None


def _info(raw) -> dict:
    try:
        d = json.loads(raw or "{}")
        return d if isinstance(d, dict) else {}
    except (TypeError, ValueError):
        return {}


class PaperRunner:
    def __init__(self, cfg: dict, strategies: list[Strategy], priors: dict, dry_run: bool = False,
                 status_path: str | None = None, on_status=None, broker=None, data_client=None):
        self.cfg = cfg
        self.live = cfg.get("live", {})
        self.strategies = strategies
        self.priors = priors
        # Split-tape short gate (owner 2026-10-14, live.split_tape_short_gate; Testing 1 only): QQQ and IWM bars are
        # fetched every poll even when they are not in today's universe (they are never traded unless in priors).
        sg = self.live.get("split_tape_short_gate") or {}
        self.split_gate = bool(sg.get("enabled", False))
        self.split_spread = float(sg.get("spread_pct", 0.50))
        self.split_stale_min = int(sg.get("max_stale_min", 3))
        # Lab context (opt-in `context:` with spy_fo / qqq_fo, 2026-10-17): the index bars are polled like the split-tape
        # symbols - fetched every poll for the context columns, traded only when they are in priors.
        ctx_syms = set().union(*(getattr(s, "context_symbols", None) or set() for s in strategies))
        # SPY-since-entry exit (opt-in spy_exit_pct, owner SPYEXIT 2026-11-16): SPY is polled whenever a setup uses it
        self.spy_exit = _spy_exit.enabled(strategies)
        if self.spy_exit:
            ctx_syms = ctx_syms | {_spy_exit.SPY}
        # AV50 burst tight stop (opt-in burst_tight_stop, owner ETF-STOP50 2026-11-24; mcf/burst_tight.py): SPY 1-minute
        # bars from 09:30 for the SPY-below-VWAP gate
        self.burst_tight = _bt.enabled(strategies)
        if self.burst_tight:
            ctx_syms = ctx_syms | {_bt.SPY}
        self._bt_n: dict = {}                             # (setup, decision time) -> signals of this poll (B)
        self._bt_sigs: dict = {}                          # (symbol, setup) -> (last bar ts, signals) from the B pre-count
        self._spy_warned: set = set()                     # lots whose missing / stale SPY was logged (once each)
        self.watchlist = sorted(set(priors) | (set(SPLIT_TAPE_SYMBOLS) if self.split_gate else set()) | ctx_syms)
        self._split_cache: tuple | None = None
        self.dry_run = dry_run
        self.broker = broker or AlpacaBroker(paper=True)
        self._etb_logged: set = set()                    # U9-ETB: (symbol, setup, day) ETB skips already journaled
        self.dc = data_client
        # Daily index context (opt-in lab `context: [spy_prng]`, owner 2026-10-30 PDL-1a): the daily priors of the index
        # symbols those setups read, loaded once per session (from priors when the symbol is in the universe, else
        # fetched). They only feed DayContext.index_priors: they never join the watchlist or the tradable contexts.
        # None until loaded; empty set = no setup asks (nothing changes for any other setup).
        self.index_syms: set[str] = set().union(*(getattr(s, "daily_context_symbols", None) or set() for s in strategies))
        # Daily MARKET context (opt-in lab `context: [disp_prev]`, owner 2026-11-19 ETFDISP): computed once per session
        # from the universe priors (self.priors) and carried in index_priors under lab_context.MARKET_KEY.
        self.market_cols: tuple = tuple(dict.fromkeys(c for s in strategies for c in (getattr(s, "market_daily_cols", None) or ())))
        self.index_priors: dict | None = None
        self.index_priors_client = None   # replay: a store-backed history client (mcf.replay.store.StoreHistClient)
        self._index_tries = 0
        self.journal = Journal(cfg["data"]["journal_path"])
        self.run_id = self.journal.get_or_create_run("paper", "MCF Update (live paper)")
        self.risk = RiskManager(cfg, self.broker.equity())
        # LR1 (owner 2026-11-11): the flatten time is min(session.flatten_by, calendar close - flatten_lead_min). On a
        # half day (13:00 close) that is 12:55; self.flatten is re-derived from the broker clock / calendar each session.
        self.flatten_cfg = t(cfg["session"]["flatten_by"])
        self.flatten = self.flatten_cfg
        self.flatten_lead_min = float(cfg["session"].get("flatten_lead_min", 5))
        self.session_close = None                        # datetime.time of today's exchange close, once known
        self.session_done = False                        # True once the closing flatten ran (EOD review may follow)
        self._sleep = lambda s: _time.sleep(s)          # injectable (tests); looks _time.sleep up at call time
        # LR3: cost-in R for the loss stops (account.loss_stops_cost_r_accounts) and open marks in the account halt
        acct_name = cfg.get("account_name", "primary")
        self.cost_r_stops = acct_name in set((cfg.get("account") or {}).get("loss_stops_cost_r_accounts") or [])
        self.risk.include_open = self.cost_r_stops
        # Friday 11-27 switches (config `risk:`, mcf/execution/safety.py): all OFF by default; none ever flattens
        if self.risk.scaled.n <= 0:                      # HS-SCALE N = setups trading live here (config n_setups wins)
            self.risk.scaled.n = len({getattr(s, "name", None) for s in strategies} - {None})
        self.shock = _safety.ShockV(_safety.risk_cfg(cfg).get("shock_v"), acct_name)          # SHOCK-V
        self.shock.enabled, why = _safety.gate_cost_basis(cfg, "SHOCK-V", self.shock.enabled)   # adds realized + open R
        if why:
            self.risk.safety_refused["shock_v"] = why
        self.netbeta = _safety.NetBetaShadow(_safety.risk_cfg(cfg).get("netbeta_shadow"), acct_name)   # B8 shadow
        # LR4 kill switch / LR5 position check / LR7 alerts (see _kill_check, _check_positions, _notify)
        self.kill: dict | None = None
        # HK-FLAT-1113b: a job started 15:50 ET or later (until close + 5 min) only closes: no new entries, the closing
        # flatten (adopted lots included) still runs
        self.flatten_only = False
        self.kill_git_dir: str | None = None             # set by `mcf live` to the state checkout (origin = this repo)
        self._kill_done: set[str] = set()
        pc = self.live.get("position_check") or {}
        self.pos_check = bool(pc.get("enabled", True))
        self.pos_persist = max(1, int(pc.get("persist_polls", 5)))
        self._pos_seen: dict[str, dict] = {}
        self.mismatch_block: set[str] = set()
        self._held_pos: dict = {}
        self._alerted: set[str] = set()
        self.no_entry_before = t(self.live.get("no_entry_before", "09:30"))
        # BRAKE-BURST (owner 2026-11-20, research/whatworks_1120/brake/REPORT.md): runaway-entry brake in every account.
        # At most live.burst_max_entries new entries per setup in any rolling live.burst_window_min minutes; further
        # signals of that setup are skipped "burst brake" until the oldest entry leaves the window. 0 / null = off.
        self.burst_max = int(self.live.get("burst_max_entries") or 0)
        self.burst_window = pd.Timedelta(minutes=float(self.live.get("burst_window_min") or 10))
        self._burst: dict[str, list] = {}                # setup -> entry times today (submitted / dry-run)
        self.fired: set[tuple[str, str]] = set()
        self.seen: set[tuple[str, str]] = set()      # signals already journaled today
        # GX1 clock gate (owner 2026-10-26): symbol -> (start of its latest decided 5-minute bucket, the lab setups that
        # evaluated it), so each completed bucket is evaluated once per setup and symbol (a symbol without a new bar keeps
        # its latest bucket for several polls). After a restart the journal dedupe (seen / moments) keeps a fired bucket
        # from firing again.
        self.lab_bucket: dict[str, tuple[pd.Timestamp, set]] = {}
        self.open_strategy: dict[str, str] = {}
        # symbol -> time an entry was submitted. A market entry is not a broker position until it fills, so without
        # this a second setup firing on the same symbol in the same poll passed "already in symbol" (2026-10-08:
        # EDV x4, GDXJ x3, KMI x3, SHW x2, ARKK x2 stacked).
        self.pending: dict[str, float] = {}
        # trade-management state (time stop / breakeven / trail): keyed by symbol when max_lots_per_symbol is 1, by lot
        # (symbol, lot id) when lots stack, so a stop move or time-stop exit only ever touches that lot's own orders.
        self.managed: dict = {}
        # Live scale-out (opt-in per setup: `live_scale_out: true` plus the setup's own scale_out_r; 2026-10-16). Keyed by
        # (symbol, lot id): {side, stop, target, r, frac, t0, entry, risk, strategy, tries}. Mirrors simulate(): bank
        # scale_out_frac at +scale_out_r R from the entry fill, the rest's stop to breakeven. Setups without the flag
        # never scale out live, whatever exits.scale_out_r says (that default only applies to backtests).
        self.scaling: dict[tuple[str, str], dict] = {}
        # Per-lot stacking (owner 2026-10-13, live.max_lots_per_symbol; 1 = one position per symbol, the old behaviour).
        # symbol -> lot id (the entry's client order id) -> {strategy, side, qty, order_id, coid}: every open or pending
        # lot (one bracket). Keyed by client id, not setup: one setup can hold several lots on a symbol (re-entry).
        self.max_lots = self.risk.max_lots
        self.lots: dict[str, dict[str, dict]] = {}
        # Same-setup re-entry (owner 2026-10-14, live.same_setup_reentry): a setup may enter a symbol again the same day
        # on a NEW signal - a later decision bar than its previous entry there - never twice for the same bar.
        # false: a setup/symbol pair is handled once per day (self.seen), the pre-2026-10-14 behaviour.
        self.same_setup_reentry = self.risk.same_setup_reentry
        self.moments: set[tuple[str, str, str]] = set()   # (symbol, setup, HHMM decision bar) signals handled today
        self.last_entry: dict[tuple[str, str], str] = {}  # (symbol, setup) -> HHMM of its latest entry today
        self.entered: set[str] = set()                    # entry client ids submitted today
        self._fill_px: dict[str, float] = {}   # broker order id -> parent fill price (restart: per-lot entry price)
        # Testing-account flags (owner 2026-10-13, research/bdi/longs1013 Q3 Mf / Ma); both off in config/default.yaml.
        # retry_after_release: a market entry skipped "already in symbol" may take the setup's next FRESH signal on
        # that symbol (latest bar, later than the blocked one) once the holder's position has closed; once per
        # setup/symbol/day. longs_first_on_ties: setups firing on one symbol in the same poll are tried longs first,
        # then in setup_order.
        # Re-entry supersedes retry_after_release (every later fresh signal is evaluated anyway), so it is off with it.
        self.retry_after_release = bool(self.live.get("retry_after_release", False)) and not self.same_setup_reentry
        self.longs_first_on_ties = bool(self.live.get("longs_first_on_ties", False))
        self.blocked: dict[tuple[str, str], dict] = {}   # (symbol, setup) -> {"bar": blocked bar_index, "done": bool}
        self.bars: dict[str, pd.DataFrame] = {}
        self.last_fetch: pd.Timestamp | None = None
        self.health = {"polls": 0, "last_poll_s": None, "symbols_last_bar": 0, "last_bar": None,
                       "data_stale": None, "data_outages": [], "outage_actions": []}
        # Stale-data guard (2026-10-15: SIP bars missing for all 389 symbols 12:57-14:10 ET, symbols_last_bar 0 for
        # ~70 polls, no alert). When fewer than data_stale_fresh_frac of the symbols have a bar in the last
        # data_stale_min minutes during the session, no new entries are evaluated (signals would be computed on old
        # bars); open lots keep their broker-side brackets and trade management unchanged. One alert per outage.
        # Outage escalation (owner 2026-10-16, live.outage; docs/OPERATIONS.md "Outage plan"): entries pause at
        # enter_pause_min of stale data (= data_stale_min when that is not set), after protect_min of CONTINUOUS
        # staleness the stops of open lots in profit move to breakeven, after flatten_min (or flatten_min with the broker
        # unreachable) every MCF position is flattened. Each step once per outage, logged in health.outage_actions.
        self.outage = outage_cfg(self.live)
        self.stale_min = int(self.live.get("data_stale_min", self.outage["enter_pause_min"]))
        self.stale_fresh_frac = float(self.live.get("data_stale_fresh_frac", 0.05))
        self._esc: dict | None = None                 # current stale-data outage: {"since", "done": set of steps}
        self._down: dict | None = None                # broker unreachable: {"since", "flattened"}
        # Pre-entry cross-check (owner 2026-10-16): the signal's reference price must agree with the live quote mid
        # within quote_crosscheck_max_dev_pct, the quote must be at most quote_crosscheck_max_age_s old and the bar the
        # signal was computed on at most quote_crosscheck_max_bar_age_min old. 0 / null disables a check. The defaults
        # (2.0% / 300 s / 10 min) are above everything seen in normal operation (journal 10-06..10-16: max |ref - mid|
        # 1.73% over 3,380 submitted entries; decision bar <= 3.6 min old; SIP quote age p99.9 68 s for adv >= $95M).
        self.xc_dev = float(self.live.get("quote_crosscheck_max_dev_pct", 2.0) or 0)
        self.xc_age = float(self.live.get("quote_crosscheck_max_age_s", 300) or 0)
        self.xc_bar = float(self.live.get("quote_crosscheck_max_bar_age_min", 10) or 0)
        self._quote_ts: dict[str, pd.Timestamp] = {}
        self._now: pd.Timestamp | None = None
        self.status_path = status_path
        self.on_status = on_status
        self.today = None
        # Poll input log (owner 2026-10-21, live.log_poll_inputs, default on): what each poll actually received - per
        # symbol the latest bar time and bar count (only the exceptions are listed), poll wall time, data-stale flag -
        # so a replay can be checked against (and later driven by) the real inputs. Set by `mcf live` (state
        # polls/<date>/<HHMMSS>.jsonl.gz chunks, each written once and pushed with the status). Never raises.
        self.poll_log_dir: str | None = None
        self.poll_log_flush_min = float(self.live.get("poll_log_flush_min", 10))
        self._poll_buf: list[str] = []
        self._poll_buf_since: float | None = None
        self._poll_log_ms = 0.0
        # Intraday tracker (owner 2026-11-05): every poll record also carries a marked-to-market snapshot ("mtm", see
        # mtm_snapshot) built only from state the runner already holds. coid -> (entry ref price, initial stop) of the
        # lots entered by this process; lots restored after a restart are read once from today's journal signals.
        # Logging only: nothing here is read by any trading decision.
        self._mtm_lot: dict[str, tuple] = {}
        self._mtm_restored = False
        # Shadow mode (owner 2026-11-16, mcf/execution/shadow.py): setups evaluated on the same polls, bars, quotes, gates
        # and timing as live, recording shadow lots (journal run kind "shadow") - never an order, never a slot, never a
        # latch or halt of this account. Runs AFTER the real decisions of each poll; any shadow error is printed and
        # never reaches trading. _poll_quotes: quotes the live path fetched this poll (shadow reuses them; read only).
        self._poll_quotes: dict[str, tuple] = {}
        # Recorded live quotes (owner 2026-11-17 "Yes if it enhances our replay efficiency"): for EVERY signal _log
        # journals (taken, skipped with its reason, shadow-before-open), one record of the quote that decision used
        # (bid, ask, sizes, quote time, decision time, spread bps; null when the decision came before any quote fetch).
        # Built only from the quote _quote already fetched: no extra API call. Buffered and flushed with the poll log as
        # <quote_log_dir>/<date>/<HHMMSS>.jsonl.gz (state branch quotes/, mcf.replay.livecal replays from it).
        # Logging only: nothing here is read by any trading decision; any error is printed and swallowed.
        self.quote_log_dir: str | None = None
        self._quote_buf: list[str] = []
        self._quote_buf_since: float | None = None
        self._poll_quote_x: dict[str, tuple] = {}      # symbol -> (bid_size, ask_size) of this poll's quote
        self._step_bars: dict | None = None
        self._step_entries = False
        self.ctxs: dict = {}
        self.shadow = None
        try:
            from .shadow import make_shadow

            self.shadow = make_shadow(self)
        except Exception as e:   # never fatal: the live runner trades exactly as before without it
            print(f"shadow mode off: {type(e).__name__}: {e}")

    # ---------------------------------------------------------------- state
    def restore(self, today):
        """Rebuild per-day state after a restart (second CI job, crash)."""
        self.today = today
        self._burst = {}                              # BRAKE-BURST window rebuilt from today's journaled entries below
        sig = self.journal.signals(self.run_id, str(today))
        for r in sig.itertuples():
            key = (r.symbol, r.strategy)
            self.seen.add(key)
            info = _info(getattr(r, "info", None))
            bt = None
            if self.same_setup_reentry:
                bt = info.get("bar_time")
                if not bt:
                    try:
                        bt = f"{pd.Timestamp(r.ts).tz_convert(NY):%H%M}"   # rows from before re-entry: decision time
                    except (TypeError, ValueError):
                        bt = "2359"                                      # unknown: no re-entry today (safe side)
                self.moments.add((*key, bt))
            if r.status in ("submitted", "dry_run"):
                self._burst_note(r.strategy, getattr(r, "ts", None))
                self.fired.add(key)
                self.open_strategy[r.symbol] = r.strategy
                coid = info.get("coid") or f"{COID_PREFIX}{r.strategy}-{r.symbol}-{pd.Timestamp(str(today)):%Y%m%d}"
                self.lots.setdefault(r.symbol, {})[coid] = {
                    "strategy": r.strategy, "side": int(r.side), "qty": int(r.qty or 0), "order_id": r.broker_order_id,
                    "coid": coid}
                self.entered.add(coid)
                if bt:
                    self.last_entry[key] = max(self.last_entry.get(key, ""), bt)
        self.risk.state.trades_today = int((sig.status == "submitted").sum()) if len(sig) else 0
        if self.retry_after_release:
            self._restore_blocked(sig)
        if not self.dry_run:
            self._restore_from_broker(today)
            self._restore_lots()
            self._restore_management()
            self._restore_scaling()
            self._adopt_orphans(today)
        done = self.journal.trades(run_id=self.run_id)
        if len(done):
            td = done.loc[done.date == str(today)].copy()
            # LR3: the loss stops count R after costs in account.loss_stops_cost_r_accounts (Primary), raw R elsewhere
            td["_rc"] = cost_r(td) if len(td) else []
            td["_rs"] = td["_rc"] if self.cost_r_stops else td["r_multiple"]
            self.risk.state.realized_r = float(td["_rs"].sum())
            self.risk.state.realized_cost_r = float(td["_rc"].sum())
            # per-setup net R today (account.max_setup_daily_loss_r)
            has = "strategy" in td.columns and len(td)
            self.risk.state.realized_r_by_strategy = (
                {str(k): float(v) for k, v in td.groupby("strategy")["_rs"].sum().items()} if has else {})
            self.risk.state.realized_cost_r_by_strategy = (
                {str(k): float(v) for k, v in td.groupby("strategy")["_rc"].sum().items()} if has else {})
            # LL-LATCH after a restart: a setup that touched the limit at any point today (running net R in exit order)
            # stays stopped, even if it has since recovered
            if has:
                order = td.sort_values("exit_time", kind="stable") if "exit_time" in td.columns else td
                low = order.groupby("strategy")["_rs"].cumsum().groupby(order["strategy"]).min()
                self.risk.latch_setup_losses({str(k): float(v) for k, v in low.items()})
        self._restore_latches(sig)
        self._sync_open()
        if self.shadow is not None:                  # shadow lots / dedupe of today (own journal run; never live state)
            try:
                self.shadow.restore(today)
            except Exception as e:
                print(f"shadow restore failed: {type(e).__name__}: {e} (shadow starts empty)")

    # reasons risk.check() journals once a latch has fired; their presence in today's signals is the persisted record
    HALT_REASONS = ("daily loss limit", "halted", "scaled loss limit", "shock-v failsafe")
    SETUP_STOP_REASON = "setup daily loss limit"

    def _restore_latches(self, sig: pd.DataFrame):
        """HK-HALT-RESTART (2026-11-05): restore the day's sticky latches from today's journaled signals.

        The account halt (account.max_daily_loss_r) is sticky in memory: once risk.check() sees realized R at or below
        the limit it stays halted for the day, even if open lots then close green. restore() only re-derived it from the
        CURRENT realized R, so a successor job started after such a recovery traded again (Gen 11-05: halted 14:10 ET
        at <= -120R, journal net -119.7R by the 14:40 hand-over, the 14:49 successor took 32 entries). Every time a
        latch fires, risk.check() rejects the signal with its reason and the runner journals it, so those skips are the
        persisted record: the same latch, restored exactly (no new threshold, no stricter rule). The per-setup latch
        (LL-LATCH) is also rebuilt from its own skip reason, on top of the running-low check above."""
        if sig is None or not len(sig) or "reason" not in sig.columns:
            return
        skipped = sig[sig.status == "skipped"] if "status" in sig.columns else sig
        reasons = skipped["reason"].astype(str)
        if reasons.isin(self.HALT_REASONS).any():
            if not self.risk.state.halted:
                print("restore: account daily-loss halt fired earlier today - staying halted (no new entries)")
            self.risk.state.halted = True
        stopped = set(skipped.loc[reasons.str.startswith(self.SETUP_STOP_REASON), "strategy"].astype(str))   # + "(open)"
        if stopped - self.risk.state.setup_stopped:
            print(f"restore: setup daily-loss latch already fired today for {sorted(stopped)}")
        self.risk.state.setup_stopped |= stopped
        # WK-08: keep the LATCH-OPEN label and status across a hand-over (reporting only; no setup is latched here)
        self.risk.restore_open_hits(skipped.loc[reasons == SETUP_STOP_OPEN, "strategy"])
        # U9-ETB after a restart (blocked audit 2026-11-19): the once-per-setup/symbol/day ETB skip set was in memory
        # only, so the 14:15 hand-over job journaled every ETB skip again (Primary 33, On Deck 5 duplicate rows on
        # 11-19, each also priced again in the what-if run). Rebuild it from today's journaled ETB skips.
        if "symbol" in skipped.columns and "strategy" in skipped.columns:
            etb = skipped[reasons == "not shortable/ETB"]
            logged = self.__dict__.setdefault("_etb_logged", set())
            day = str(self.today) if getattr(self, "today", None) is not None else None
            for sym, st in zip(etb["symbol"].astype(str), etb["strategy"].astype(str)):
                if day:
                    logged.add((sym, st, day))

    def _restore_blocked(self, sig: pd.DataFrame):
        """retry_after_release state after a restart: blocked market entries, and which already used their retry."""
        for r in sig.itertuples():
            key = (r.symbol, r.strategy)
            if '"retry_after_release": true' in str(getattr(r, "info", "") or ""):
                self.blocked[key] = {"bar": int(r.bar_index), "done": True}
            elif r.status == "skipped" and r.reason in self._retry_reasons() and r.entry_type == "market":
                self.blocked.setdefault(key, {"bar": int(r.bar_index), "done": False, "side": int(r.side)})

    def _retry_reasons(self) -> tuple[str, ...]:
        """Blocks that retry_after_release may lift: the symbol held (one lot per symbol), or with stacked lots only an
        opposite-side holder or the lot cap."""
        return ("already in symbol", "twin held") if self.max_lots <= 1 else ("opposite side held", "lot cap", "twin held")

    def _retry_ready(self, key: tuple[str, str]) -> bool:
        """A blocked setup may look for one fresh signal once the symbol is no longer held (nor pending) by MCF."""
        b = self.blocked.get(key) if self.retry_after_release else None
        if not b or b["done"]:
            return False
        if key[0] not in self.risk.state.open_symbols and key[0] not in self.pending:
            return True
        if self.max_lots <= 1:
            return False
        lots = self.lots.get(key[0]) or {}     # stacked lots: room under the cap and every holder on the blocked side
        return bool(lots) and len(lots) < self.max_lots and b.get("side") is not None and \
            all(lot["side"] == b["side"] for lot in lots.values())

    def _restore_from_broker(self, today):
        """The broker is the source of truth for what MCF holds: the journal on the state branch can lag a
        crashed or cancelled job by a few minutes. Every MCF entry id is mcf-<strategy>-<symbol>-<YYYYMMDD>[-<HHMM>]."""
        after = pd.Timestamp(f"{today} 00:00", tz=NY).to_pydatetime()
        try:
            orders = self.broker.orders_today_with_prefix(COID_PREFIX, after)
        except Exception as e:
            print(f"broker restore skipped: {e}")
            return
        known = set(self.journal.open_orders(self.run_id).broker_order_id) | set(
            self.journal.signals(self.run_id, str(today)).broker_order_id.dropna())
        added = 0
        for o in orders:
            if o.filled_avg_price:
                self._fill_px[str(o.id)] = float(o.filled_avg_price)
            parsed = parse_coid(o.client_order_id)   # None: a lot's own exit (-x) or a flatten close, not an entry
            if parsed is None:
                continue
            strategy, symbol, _, hhmm = parsed
            if symbol != getattr(o, "symbol", symbol):
                continue
            coid = o.client_order_id
            self.seen.add((symbol, strategy))
            self.fired.add((symbol, strategy))
            self.open_strategy.setdefault(symbol, strategy)
            self.entered.add(coid)
            if hhmm and self.same_setup_reentry:
                self.moments.add((symbol, strategy, hhmm))
                self.last_entry[(symbol, strategy)] = max(self.last_entry.get((symbol, strategy), ""), hhmm)
            side = 1 if str(getattr(o.side, "value", o.side)).lower() == "buy" else -1
            lots = self.lots.setdefault(symbol, {})
            for k in [k for k, lot in lots.items() if k != coid and str(lot.get("order_id")) == str(o.id)]:
                lots[coid] = lots.pop(k)                 # the journal's lot for this order: key it by the broker's id
            lots.setdefault(coid, {}).update(strategy=strategy, side=side, order_id=str(o.id), coid=coid,
                                             qty=int(float(getattr(o, "filled_qty", None) or o.qty or 0)))
            if str(o.id) in known:
                continue
            stop = next((float(l.stop_price) for l in (o.legs or []) if getattr(l, "stop_price", None)), float("nan"))
            tgt = next((float(l.limit_price) for l in (o.legs or []) if getattr(l, "limit_price", None)), None)
            ref = float(o.filled_avg_price) if o.filled_avg_price else float("nan")
            meta = {"restored_from_broker": True}
            if _bt.of(self._strategy(strategy)) is not None:   # AV50: the broker leg may be the tight stop, not the R basis
                meta["stop_may_be_burst_tight"] = True
            self.journal.record_order(self.run_id, symbol, strategy, side, int(float(o.qty or 0)), ref, stop, tgt,
                                      str(o.id), "submitted", json.dumps(meta))
            added += 1
        if added:
            print(f"restored {added} MCF orders from the broker that the journal had not saved yet")

    def _restore_lots(self):
        """Open lots after a restart = today's entries whose journal order is not closed yet (reconcile closes a lot's
        order when its exit is paired; a symbol no longer held drops all its lots in _sync_open)."""
        try:
            orders = self.journal.open_orders(self.run_id)
        except Exception as e:
            print(f"lot restore skipped: {e}")
            return
        open_ids = set(orders.broker_order_id.astype(str))
        for sym in list(self.lots):
            for lot_id, lot in list(self.lots[sym].items()):
                if lot.get("order_id") is None or str(lot["order_id"]) not in open_ids:
                    self.lots[sym].pop(lot_id)
            if not self.lots[sym]:
                self.lots.pop(sym)

    @staticmethod
    def _needs_management(st) -> bool:
        """A setup whose open positions the runner manages each poll: breakeven / trail / time stop / SPY exit."""
        p = st.params
        return any(p.get(k) is not None for k in ("be_at_r", "trail_r", "time_stop_min", "spy_exit_pct"))

    def _restore_management(self):
        """Re-arm time stops / breakeven / trailing for MCF positions still open after a restart."""
        by_name = {s.name: s for s in self.strategies}
        keys = ("be_at_r", "trail_r", "trail_after_r", "time_stop_min", "time_stop_min_r", *_spy_exit.KEYS)
        try:
            held = self.broker.positions()
            orders = self.journal.open_orders(self.run_id)
        except Exception as e:
            print(f"management restore skipped: {e}")
            return
        if self.max_lots > 1:
            return self._restore_lot_management(by_name, keys, held, orders)
        for sym, strat in self.open_strategy.items():
            st = by_name.get(strat)
            if sym not in held or st is None or not self._needs_management(st):
                continue
            rec = orders[orders.symbol == sym].tail(1)
            if rec.empty:
                continue
            rec = rec.iloc[0]
            entry = float(getattr(held[sym], "avg_entry_price", rec.entry_ref) or rec.entry_ref)
            self.managed[sym] = {"side": int(rec.side), "entry": entry, "risk": abs(entry - float(rec.stop)),
                                 "stop": float(rec.stop), "t0": pd.Timestamp(rec.created_at).tz_convert(NY), "best": 0.0,
                                 "order_id": str(rec.broker_order_id), "spy0": None,
                                 **{k: st.params.get(k) for k in keys}}
            self.managed[sym]["trail_after_r"] = self.managed[sym]["trail_after_r"] or 1.0
            self.managed[sym]["time_stop_min_r"] = self.managed[sym]["time_stop_min_r"] or 0.0
        if self.managed:
            print(f"re-armed trade management for {len(self.managed)} open positions")

    def _restore_lot_management(self, by_name, keys, held, orders):
        """Stacked lots: one management state per lot, entry = that lot's own parent fill (the broker position's
        average price blends every lot on the symbol)."""
        oids = orders.broker_order_id.astype(str)
        for sym, lots in self.lots.items():
            if sym not in held:
                continue
            for lot_id, lot in lots.items():
                strat = lot.get("strategy")
                st = by_name.get(strat)
                if st is None or not self._needs_management(st):
                    continue
                rec = orders[oids == str(lot.get("order_id"))].tail(1)   # this lot's own order, not its setup's last
                if rec.empty:
                    continue
                rec = rec.iloc[0]
                entry = self._fill_px.get(str(rec.broker_order_id)) or float(rec.entry_ref)
                m = {"side": int(rec.side), "entry": entry, "risk": abs(entry - float(rec.stop)), "stop": float(rec.stop),
                     "t0": pd.Timestamp(rec.created_at).tz_convert(NY), "best": 0.0, "coid": lot.get("coid") or lot_id,
                     "strategy": strat, "order_id": str(rec.broker_order_id), "spy0": None,
                     **{k: st.params.get(k) for k in keys}}
                m["trail_after_r"] = m["trail_after_r"] or 1.0
                m["time_stop_min_r"] = m["time_stop_min_r"] or 0.0
                self.managed[(sym, lot_id)] = m
        if self.managed:
            print(f"re-armed trade management for {len(self.managed)} open lots")

    ADOPTED = "_adopted"            # HK-FLAT-1113: pseudo-setup of adopted lots (no journal row, never in setup stats)
    ADOPT_LOOKBACK_DAYS = 5         # prefixed orders this far back mark a held symbol as MCF's (overnight leftovers)

    def _adopt_orphans(self, today):
        """HK-FLAT-1113: a successor job adopts what the broker holds for this account's client-order prefix but the
        journal has no lot for (a predecessor killed before its last journal push, or a position left from an earlier
        day). Each one becomes an in-memory lot of the pseudo-setup ADOPTED, sized from the broker position, so the 15:55
        flatten closes it and LR5 sees it as expected. It is never journaled as an order or trade, so it stays out of
        every setup's stats. One alert per day (marker state/adopted/<date>.json). Never raises."""
        try:
            held = dict(self.broker.positions())
            after = (pd.Timestamp(f"{today} 00:00", tz=NY) - pd.Timedelta(days=self.ADOPT_LOOKBACK_DAYS)).to_pydatetime()
            orders = self.broker.orders_today_with_prefix(COID_PREFIX, after)
        except Exception as e:
            print(f"adopt check skipped: {type(e).__name__}: {e}")
            return []
        ours = {getattr(o, "symbol", None) for o in orders} - {None}
        adopted = []
        for sym in sorted(ours & set(held)):
            if self.lots.get(sym):
                continue
            p = held[sym]
            q = float(getattr(p, "qty", 0) or 0)
            side = str(getattr(getattr(p, "side", None), "value", getattr(p, "side", "")) or "").lower()
            sgn = -1 if (side == "short" or q < 0) else 1
            coid = f"{COID_PREFIX}{self.ADOPTED}-{sym}"
            self.lots.setdefault(sym, {})[coid] = {"strategy": self.ADOPTED, "side": sgn, "qty": int(abs(q)),
                                                   "order_id": None, "coid": coid, "adopted": True}
            self.open_strategy.setdefault(sym, self.ADOPTED)
            adopted.append({"symbol": sym, "qty": sgn * abs(q)})
        if not adopted:
            return adopted
        self.health["adopted"] = adopted
        print(f"ADOPTED {len(adopted)} broker positions with no journal lot (flattened at the close, not in setup stats): "
              + ", ".join(f"{a['symbol']} {a['qty']:+g}" for a in adopted))
        marker = Path(self.status_path).parent / "adopted" / f"{today}.json" if self.status_path else None
        try:
            prior = set(json.loads(marker.read_text())) if marker is not None and marker.exists() else set()
        except Exception:
            prior = set()
        new = sorted({a["symbol"] for a in adopted} - prior)
        if new:
            self._notify("adopted_positions", f"adopted broker positions with no journal lot: {new} "
                         "(closed by the flatten, excluded from setup stats)", key=f"adopted:{today}")
            if marker is not None:
                try:
                    marker.parent.mkdir(parents=True, exist_ok=True)
                    marker.write_text(json.dumps(sorted(prior | set(new))))
                except Exception as e:
                    print(f"adopt marker not written: {e}")
        return adopted

    ADOPT_OPEN_TRIES = 3

    def _close_adopted_at_open(self, now: pd.Timestamp):
        """KILL-FLAT open (owner 2026-11-16): when account.close_adopted_at_open equals today's date, the adopted lots
        (_adopt_orphans: broker positions with this account's prefix and no journal lot) are closed with market orders at
        the first poll at/after 09:30 ET instead of waiting for the 15:55 flatten. A symbol that also holds a normal
        journal lot is left alone (the flatten closes it). Nothing is journaled (never in setup stats); each close is
        logged and one alert is raised. Up to ADOPT_OPEN_TRIES polls for a close that does not go through."""
        acct = (self.cfg or {}).get("account") or {}
        if self.dry_run or str(acct.get("close_adopted_at_open") or "") != str(now.date()) or now.time() < t("09:30"):
            return
        st = self.__dict__.setdefault("_adopt_open", {"tries": 0, "done": False, "log": []})
        if st["done"]:
            return
        syms = sorted(s for s, lots in self.lots.items()
                      if lots and all(lot.get("strategy") == self.ADOPTED for lot in lots.values()))
        mixed = sorted(s for s, lots in self.lots.items() if any(lot.get("strategy") == self.ADOPTED for lot in lots.values())
                       and s not in syms)
        st["tries"] += 1
        try:
            held = dict(self.broker.positions())
        except Exception as e:
            print(f"adopted close at open: positions failed ({type(e).__name__}); retry next poll")
            held = {}
        left = []
        for sym in syms:
            p = held.get(sym)
            if p is None and held:
                ok = True
            else:
                try:
                    ok = bool(self.broker.close_mcf_position(sym, COID_PREFIX))
                except Exception as e:
                    print(f"adopted close {sym} failed: {type(e).__name__}: {e}")
                    ok = False
            rec = {"symbol": sym, "qty": getattr(p, "qty", None), "side": str(getattr(p, "side", "") or ""),
                   "last": getattr(p, "current_price", None), "at": str(now), "ok": ok}
            print(f"ADOPTED CLOSE AT OPEN {sym}: qty {rec['qty']} {rec['side']} market, last {rec['last']} "
                  f"-> {'closed' if ok else 'NOT closed'}")
            if ok:
                st["log"].append(rec)
                self.lots.pop(sym, None)
                if self.open_strategy.get(sym) == self.ADOPTED:
                    self.open_strategy.pop(sym)
            else:
                left.append(sym)
        if mixed:
            print(f"adopted close at open: {mixed} also hold journal lots: left for the 15:55 flatten")
        if not left or st["tries"] >= self.ADOPT_OPEN_TRIES:
            st["done"] = True
            self.health["adopted_closed_at_open"] = st["log"]
            self._notify("adopted_closed_at_open", f"closed {len(st['log'])} adopted lots at the open "
                         f"({', '.join(r['symbol'] for r in st['log']) or '-'})"
                         + (f"; NOT closed (flatten at 15:55 retries): {left}" if left else ""),
                         key=f"adopted_open:{now.date()}")

    UNOWNED_TRIES = 3

    def _close_unowned_once(self, now: pd.Timestamp):
        """T1X2 (owner 2026-12-01, "T1X2 = yes"; replaces the manual t1x workflow of 11-09/11-10). account.close_unowned_once
        {date, after, symbol, qty[, client_order_id]}: on `date` only, at the first poll at/after `after` (ET, default
        09:35) and before the flatten, ONE DAY market order closes `qty` shares (signed as held: +12 = long -> sell 12) of
        a position the broker holds and MCF never bought. Checks first, nothing sent when one fails (logged, one alert,
        not retried): whole non-zero qty; MCF has no lot / pending entry in the symbol; the broker holds exactly `qty`;
        the client id is not MCF-prefixed (reconcile never takes it for a lot); no open order in the symbol
        (broker.close_unowned). A broker error is retried at the next polls (UNOWNED_TRIES in all). Nothing journaled
        (never in setup stats). Inert on every other date; a restart cannot send it twice (fixed client id per day, and
        the held-quantity check fails once the shares are gone)."""
        spec = ((self.cfg or {}).get("account") or {}).get("close_unowned_once")
        if self.dry_run or not isinstance(spec, dict) or str(spec.get("date") or "") != str(now.date()):
            return
        st = self.__dict__.setdefault("_unowned", {"tries": 0, "done": False})
        if st["done"] or now.time() < t(str(spec.get("after") or "09:35")) or now.time() >= self.flatten:
            return
        sym = str(spec.get("symbol") or "").upper()
        coid = str(spec.get("client_order_id") or f"owner-t1x-{sym}-{now:%Y%m%d}")
        rec = {"symbol": sym, "qty": spec.get("qty"), "at": str(now), "client_order_id": coid}

        def finish(ok: bool, why: str):
            st["done"] = True
            rec.update(ok=ok, why=why)
            self.health["unowned_close"] = rec
            print(f"UNOWNED CLOSE {sym} {rec['qty']}: {'sent' if ok else 'NOT sent'} ({why})")
            self._notify("unowned_close", f"T1X2 close of {sym} {rec['qty']} (not MCF's): "
                         f"{'order sent' if ok else 'NOT sent'} - {why}", key=f"unowned:{sym}:{now.date()}")

        try:
            q = float(spec.get("qty"))
        except (TypeError, ValueError):
            return finish(False, f"qty {spec.get('qty')!r} is not a number")
        if not sym or q == 0 or q != int(q):
            return finish(False, "symbol missing or qty not a whole, non-zero number")
        if coid.startswith(COID_PREFIX):
            return finish(False, f"client id {coid} carries the MCF prefix {COID_PREFIX}")
        if self.lots.get(sym) or sym in self.pending or abs(self._expected_qty().get(sym, 0.0)) > 1e-9:
            return finish(False, f"MCF holds or has a pending lot in {sym}: left alone")
        st["tries"] += 1
        try:
            held = dict(self.broker.positions())
        except Exception as e:
            if st["tries"] >= self.UNOWNED_TRIES:
                return finish(False, f"positions failed ({type(e).__name__}) {st['tries']} times")
            print(f"unowned close {sym}: positions failed ({type(e).__name__}); retry next poll")
            return
        p = held.get(sym)
        if p is None:
            return finish(False, f"broker holds no {sym} (already closed?)")
        bq = float(getattr(p, "qty", 0) or 0)
        side = str(getattr(getattr(p, "side", None), "value", getattr(p, "side", "")) or "").lower()
        if side == "short" and bq > 0:
            bq = -bq
        rec["broker_qty"] = bq
        rec["last"] = _num(getattr(p, "current_price", None))
        if bq != q:
            return finish(False, f"broker holds {bq:g} {sym}, not the expected {q:g}")
        try:
            o = self.broker.close_unowned(sym, int(q), coid)
        except ValueError as e:
            return finish(False, str(e))
        except Exception as e:
            if st["tries"] >= self.UNOWNED_TRIES:
                return finish(False, f"order failed {st['tries']} times ({type(e).__name__}: {e})")
            print(f"unowned close {sym}: order failed ({type(e).__name__}: {e}); retry next poll")
            return
        rec["order_id"] = str(getattr(o, "id", "") or "")
        rec["status"] = str(getattr(getattr(o, "status", None), "value", getattr(o, "status", "")) or "")
        finish(True, f"DAY market {'sell' if q > 0 else 'buy'} {abs(int(q))}")

    def _mcf_symbols(self) -> set[str]:
        return set(self.open_strategy)

    PENDING_GRACE_S = 300

    def _sync_open(self):
        if not self.dry_run:
            self._held_pos = dict(self.broker.positions())    # LR5 reads the same snapshot (no second call)
            held = set(self._held_pos)
        else:
            held = self._mcf_symbols()
        now = _time.time()
        self.pending = {s: t0 for s, t0 in self.pending.items() if s not in held and now - t0 < self.PENDING_GRACE_S}
        self.risk.state.open_symbols = (held | set(self.pending)) & self._mcf_symbols()
        for sym in [s for s in self.lots if s not in self.risk.state.open_symbols]:
            self.lots.pop(sym)                        # flat and nothing pending: every lot on it is closed
        counts: dict[str, int] = {}
        if self.max_lots <= 1:
            for sym in self.risk.state.open_symbols:
                st = self.open_strategy.get(sym)
                counts[st] = counts.get(st, 0) + 1
            # holders only (twin check, live.block_twin_same_symbol); the lot cap / opposite side do not apply here
            self.risk.state.lots = {sym: ([(lot.get("strategy", lid), lot["side"])
                                           for lid, lot in self.lots.get(sym, {}).items()]
                                          or ([(self.open_strategy[sym], 0)] if sym in self.open_strategy else []))
                                    for sym in self.risk.state.open_symbols}
        else:                                         # slots and per-setup caps count lots
            self.risk.state.lots = {sym: [(lot.get("strategy", lid), lot["side"])
                                          for lid, lot in self.lots.get(sym, {}).items()]
                                    for sym in self.risk.state.open_symbols}
            # live.lot_cap_ignore_residual_frac (owner 2026-10-16, option B): a lot left with < frac of its original
            # quantity after a partial target fill no longer counts toward max_lots_per_symbol (it still holds shares,
            # so it still counts for the opposite-side check, slots and per-setup caps).
            frac = self.risk.residual_frac
            self.risk.state.residual = {
                sym: n for sym in self.risk.state.open_symbols
                if (n := sum(1 for lot in self.lots.get(sym, {}).values() if frac > 0 and lot.get("left") is not None
                             and lot.get("orig_qty") and 0 < lot["left"] < frac * lot["orig_qty"]))}
            for sym, lots in self.risk.state.lots.items():
                for st in [x for x, _ in lots] or [self.open_strategy.get(sym)]:
                    counts[st] = counts.get(st, 0) + 1
        self.risk.state.open_by_strategy = counts

    # ---------------------------------------------------------------- data
    def _client(self):
        if self.dc is None:
            from alpaca.data.historical import StockHistoricalDataClient

            self.dc = StockHistoricalDataClient(os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"])
        return self.dc

    def fetch(self, now: pd.Timestamp):
        """Fetch bars since the last poll (re-reading 2 minutes so late prints update the last bars)."""
        from alpaca.data.enums import DataFeed
        from alpaca.data.requests import StockBarsRequest
        from alpaca.data.timeframe import TimeFrame

        t0 = _time.time()
        start = pd.Timestamp(f"{now.date()} 09:30", tz=NY)
        if self.last_fetch is not None:
            start = max(start, self.last_fetch - pd.Timedelta(minutes=2))
        batch = int(self.live.get("fetch_batch", 400))

        def one(i):
            req = StockBarsRequest(symbol_or_symbols=self.watchlist[i:i + batch], timeframe=TimeFrame.Minute,
                                   start=start.to_pydatetime(), end=now.to_pydatetime(),
                                   feed=DataFeed(self.cfg["data"]["feed"]))
            try:
                return self._client().get_stock_bars(req).df
            except Exception as e:  # one failed batch must not stop the session
                print(f"fetch error batch {i}: {e}")
                return pd.DataFrame()

        from concurrent.futures import ThreadPoolExecutor

        with ThreadPoolExecutor(max_workers=8) as ex:
            frames = list(ex.map(one, range(0, len(self.watchlist), batch)))
        for df in frames:
            if df.empty:
                continue
            for sym, g in df.groupby(level=0):
                g = rth(normalize(g.droplevel(0)))
                if g.empty:
                    continue
                old = self.bars.get(sym)
                self.bars[sym] = g if old is None else pd.concat([old[old.index < g.index[0]], g])
        cut = now.floor("1min")
        last_min = cut - pd.Timedelta(minutes=1)
        self.health.update(polls=self.health["polls"] + 1, last_poll_s=round(_time.time() - t0, 1),
                           symbols_last_bar=sum(1 for b in self.bars.values() if len(b) and b.index[-1] >= last_min),
                           last_bar=str(last_min.time())[:5])
        self.last_fetch = cut
        # drop the still-forming bar
        return {s: b[b.index < cut] for s, b in self.bars.items()}

    def _load_index_priors(self, today) -> dict | None:
        """Daily priors of self.index_syms (see __init__): from self.priors, the rest via build_priors on the data
        client. Retried on the next polls (3 tries) while one is missing; a missing prior gives a NaN context column,
        so the setups that need it fire nothing (fail safe)."""
        if not self.index_syms and not self.market_cols:
            return None
        if self.index_priors is not None and (set(self.index_priors) >= self.index_syms or self._index_tries >= 3):
            return self.index_priors
        out = {s: self.priors[s] for s in self.index_syms if s in self.priors}
        if self.market_cols:   # ETFDISP: universe-wide pre-open values (NaN when the priors cannot give them)
            from ..strategies.lab_context import MARKET_KEY, market_daily

            out[MARKET_KEY] = market_daily(self.priors, self.market_cols)
            self.health["market_daily"] = {k: (None if v != v else round(v, 4)) for k, v in out[MARKET_KEY].items()}
        miss = sorted(self.index_syms - set(out))
        if miss:
            self._index_tries += 1
            try:
                from ..data.priors import build_priors

                out.update(build_priors(miss, today, feed=self.cfg["data"]["feed"],
                                        client=self.index_priors_client or self._client(), log=lambda m: None))
            except Exception as e:   # never fatal: the context column stays NaN
                print(f"index priors {miss}: {type(e).__name__}: {str(e)[:120]}")
        self.health["index_priors"] = sorted(out)
        self.index_priors = out
        return out

    def _top_n_pool(self) -> set[str] | None:
        """UNI1 (`universe.top_n`, Testing 2 from 2026-11-04): the names this account may trade, from today's priors
        (ADV >= top_n_min_adv, ranked by ADV x ATR%), plus pinned symbols. None when the account has no cap."""
        if not hasattr(self, "_top_n_cache"):
            from ..backtest.engine import pinned_symbols
            from ..data.universe import top_n_symbols

            rows = ((s, p.adv, (p.atr / p.prev_close * 100) if p.prev_close else float("nan"))
                    for s, p in self.priors.items())
            top = top_n_symbols(rows, self.cfg.get("universe", {}))
            self._top_n_cache = None if top is None else top | pinned_symbols(self.cfg)
            if top is not None:
                self.health["universe_top_n"] = len(top)
        return self._top_n_cache

    def _contexts(self, today_bars: dict[str, pd.DataFrame], today) -> list[DayContext]:
        ctxs = []
        ipri = self._load_index_priors(today)
        pool = self._top_n_pool()
        for sym, bars in today_bars.items():
            p = self.priors.get(sym)
            if p is None or bars.empty or (pool is not None and sym not in pool):
                continue
            ctx = DayContext(symbol=sym, date=today, bars=bars, prev_close=p.prev_close, prev_high=p.prev_high,
                             prev_low=p.prev_low, atr=p.atr, avg_dollar_volume=p.adv,
                             avg_cum_volume=p.avg_cum, avg_move=p.avg_move, prior5=getattr(p, "tail5", None),
                             sma20=getattr(p, "sma20", float("nan")), peers=today_bars, index_priors=ipri)
            if universe_ok(ctx, self.cfg):
                ctxs.append(ctx)
        orv = [c.rvol().iloc[min(4, len(c.bars) - 1)] for c in ctxs]
        ctxs, orv = in_play_filter(ctxs, orv, self.cfg)
        rank_contexts(ctxs)
        return ctxs

    # ---------------------------------------------------------------- trading
    def manage(self, now: pd.Timestamp, bars: dict):
        """Per-minute trade management mirroring simulate(): time stop, breakeven move, trailing stop.
        Uses completed 1-minute bars since entry; stop changes go to the broker-side stop order."""
        if not self.managed or self.dry_run:
            return
        held = set(self.broker.positions())
        for key, m in list(self.managed.items()):
            lot = isinstance(key, tuple)              # (symbol, lot id) when lots stack
            sym = key[0] if lot else key
            if sym not in held or (lot and key[1] not in self.lots.get(sym, {})):
                self.managed.pop(key)
                continue
            b = bars.get(sym)
            if b is None or b.empty or m["risk"] <= 0:
                continue
            since = b[b.index >= m["t0"].floor("1min")]
            if since.empty:
                continue
            fav = since["high"].max() if m["side"] == 1 else since["low"].min()
            m["best"] = max(m["best"], m["side"] * (fav - m["entry"]) / m["risk"])
            mins = (now - m["t0"]).total_seconds() / 60
            if m.get("spy_exit_pct") and self._spy_exit_due(key, m, now, bars, float(b["close"].iloc[-1])):
                if lot:
                    self._lot_time_stop(key, m, mins, label="SPY EXIT")
                    continue
                try:
                    if not self.broker.close_mcf_position(sym, COID_PREFIX):
                        raise RuntimeError("close not confirmed")
                    print(f"SPY EXIT {sym}: SPY {m.get('spy_move', 0.0):+.2f}% since entry")
                    self._tag_spy_exit(m)
                except Exception as e:
                    print(f"spy exit {sym} failed: {e}")
                self.managed.pop(sym)
                continue
            if m["time_stop_min"] and mins >= m["time_stop_min"] and m["best"] < m["time_stop_min_r"]:
                if lot:
                    self._lot_time_stop(key, m, mins)
                    continue
                try:
                    if not self.broker.close_mcf_position(sym, COID_PREFIX):
                        raise RuntimeError("close not confirmed")
                    print(f"TIME STOP {sym}: {mins:.0f} min, best {m['best']:.2f}R")
                except Exception as e:
                    print(f"time stop {sym} failed: {e}")
                self.managed.pop(sym)
                continue
            new = m["stop"]
            if m["be_at_r"] is not None and m["best"] >= m["be_at_r"]:
                new = max(new, m["entry"]) if m["side"] == 1 else min(new, m["entry"])
            if m["trail_r"] is not None and m["best"] >= m["trail_after_r"]:
                tr = m["entry"] + m["side"] * (m["best"] - m["trail_r"]) * m["risk"]
                new = max(new, tr) if m["side"] == 1 else min(new, tr)
            if m["side"] * (new - m["stop"]) > 0.005:
                try:
                    if lot:
                        self.broker.move_lot_stop(sym, m["coid"], stop_px(new, m["side"] == 1), COID_PREFIX)
                    else:
                        self.broker.move_stop(sym, stop_px(new, m["side"] == 1), COID_PREFIX)
                    print(f"STOP {sym} {m['stop']:.2f} -> {new:.2f} (best {m['best']:.2f}R)")
                    m["stop"] = new
                except Exception as e:
                    print(f"move stop {sym} failed: {e}")

    # ---------------------------------------------------------------- live scale-out (opt-in per setup)
    def _strategy(self, name):
        return next((s for s in self.strategies if getattr(s, "name", None) == name), None)

    def _cap_exempt(self, name) -> bool:
        """`scale_out_cap_exempt: true` on a setup (owner SO-1A 2026-11-02, the PDL-1a R2A legs in Testing 2): its lots
        scale out without using live.scale_out_max_per_day, and its banked orders do not count toward the cap."""
        st = self._strategy(name)
        return bool((getattr(st, "params", None) or {}).get("scale_out_cap_exempt"))

    def _live_scale_out(self, sig) -> bool:
        st = self._strategy(sig.strategy)
        return bool((getattr(st, "params", None) or {}).get("live_scale_out")) and bool(sig.scale_out_r)

    @staticmethod
    def _scale_state(side, stop, target, r, frac, t0, strategy) -> dict:
        return {"side": int(side), "stop": float(stop), "target": None if target is None else float(target),
                "r": float(r), "frac": float(frac or 0.5), "t0": t0, "entry": None, "risk": None,
                "strategy": strategy, "tries": 0}

    SCALE_TRIES = 5

    def scale_outs(self, now: pd.Timestamp, bars: dict):
        """Live scale-out, bar for bar as simulate() does it. Over the completed 1-minute bars since the entry (same
        window as manage()), in order: a bar that touches the lot's stop or its target ends it (the stop/target wins a
        bar that also touches the scale level - the broker leg closes the whole lot); the first bar whose high (long) /
        low (short) reaches entry + side x scale_out_r x R (entry = the lot's own fill, R = |entry - stop|) triggers:
        the broker cancels the lot's legs, sells the banked shares (floor(qty x scale_out_frac); a lot under 2 shares is
        never scaled) and protects the rest with its own OCO / stop at breakeven (AlpacaBroker.scale_out_lot). Stop
        moves of manage() apply as usual (to the protective stop once scaled)."""
        if not self.scaling or self.dry_run:
            return
        for key, s in list(self.scaling.items()):
            sym, coid = key
            if coid not in self.lots.get(sym, {}):
                self.scaling.pop(key)                     # released (closed) lot
                continue
            try:
                if s["entry"] is None:
                    px = self._fill_px.get(str(self.lots[sym][coid].get("order_id")))
                    if px is None:
                        f = self.broker.lot_fill(sym, coid, COID_PREFIX)
                        if f is None:
                            continue                      # entry not filled yet
                        px = f[1]
                    s["entry"] = float(px)
                    s["risk"] = s["side"] * (s["entry"] - s["stop"])
                    if s["risk"] <= 0:
                        print(f"scale-out {sym}/{s['strategy']}: no risk (entry {s['entry']} stop {s['stop']}); off")
                        self.scaling.pop(key)
                        continue
            except Exception as e:
                print(f"scale-out {sym}/{s['strategy']}: fill lookup failed: {e}")
                continue
            b = bars.get(sym)
            if b is None or b.empty:
                continue
            since = b[b.index >= s["t0"].floor("1min")]
            m = self.managed.get(key) or (self.managed.get(sym) if self.max_lots <= 1 else None)
            stop = float(m["stop"]) if m else s["stop"]
            verdict = self._scale_verdict(since, s, stop)
            if verdict is None:
                continue
            if verdict != "scale":
                self.scaling.pop(key)                     # the stop or target took the bar first: no scale-out
                continue
            if not s.get("started") and not self._cap_exempt(s["strategy"]) and not self._scale_cap_ok(now):
                self.scaling.pop(key)                     # the lot keeps its bracket unchanged
                print(f"scale-out {sym}/{s['strategy']}: daily cap live.scale_out_max_per_day reached; lot unchanged")
                continue
            s["started"] = True
            self._do_scale(key, s, m)

    def _scale_cap_ok(self, now: pd.Timestamp) -> bool:
        """live.scale_out_max_per_day (owner SO1 2026-10-19: try the new cancel/bank/protect method on a few paper lots
        first): counts today's banked (-s) orders at the broker, so the cap survives job restarts. None = no cap."""
        cap = self.live.get("scale_out_max_per_day")
        if cap is None:
            return True
        exempt = tuple(f"{COID_PREFIX}{getattr(st, 'name', '')}-" for st in (getattr(self, "strategies", None) or [])
                       if (getattr(st, "params", None) or {}).get("scale_out_cap_exempt"))
        try:
            day0 = now.tz_convert("America/New_York").normalize().to_pydatetime()
            n = sum(1 for o in self.broker.orders_today_with_prefix(COID_PREFIX, day0)
                    if (o.client_order_id or "").endswith("-s") and not (o.client_order_id or "").startswith(exempt or ("\0",)))
        except Exception as e:
            print(f"scale-out cap check failed ({e}); not scaling")
            return False
        return n < int(cap)

    @staticmethod
    def _scale_verdict(since: pd.DataFrame, s: dict, stop: float) -> str | None:
        side = s["side"]
        level = s["entry"] + side * s["r"] * s["risk"]
        for hi, lo in zip(since["high"].to_numpy(), since["low"].to_numpy()):
            if (lo <= stop) if side == 1 else (hi >= stop):
                return "stop"
            if s["target"] is not None and ((hi >= s["target"]) if side == 1 else (lo <= s["target"])):
                return "target"
            if side * ((hi if side == 1 else lo) - level) >= 0:
                return "scale"
        return None

    def _do_scale(self, key, s, m):
        sym, coid = key
        try:
            res = self.broker.scale_out_lot(sym, coid, s["frac"], COID_PREFIX)
        except Exception as e:
            res = {"status": "error", "error": str(e)[:200]}
        st = res.get("status")
        if st in ("scaled", "already"):
            self.scaling.pop(key, None)
            be = float(res.get("stop") or round(s["entry"], 2))
            if m is not None:                             # trade management never moves the stop back below breakeven
                m["stop"] = max(m["stop"], be) if s["side"] == 1 else min(m["stop"], be)
            lot = self.lots.get(sym, {}).get(coid)
            if lot is not None and st == "scaled":
                lot["scaled"] = res.get("qty")
            if st == "scaled":
                self.health.setdefault("scale_outs", []).append(
                    {"symbol": sym, "strategy": s["strategy"], "coid": coid, "qty": res.get("qty"),
                     "left": res.get("left"), "stop": be, "at": str(self._now)})
                print(f"SCALE-OUT {sym}/{s['strategy']}: banked {res.get('qty')} at +{s['r']:g}R, "
                      f"{res.get('left')} left, stop -> {be:.2f}")
            return
        if st == "closed_unprotected":                   # protection refused: the rest was closed at market
            self.scaling.pop(key, None)
            msg = (f"{sym} {s['strategy']} lot {coid}: scale-out banked {res.get('qty')}, but the broker refused the "
                   f"breakeven protection for the remaining {res.get('left')}; they were closed at market.")
            print(f"SCALE-OUT UNPROTECTED: {msg}")
            self.health.setdefault("scale_out_failed", []).append(msg)
            return
        if st in ("closed", "skip"):
            self.scaling.pop(key, None)
            print(f"scale-out {sym}/{s['strategy']}: {st} {res.get('qty', '')}".rstrip())
            return
        if st == "pending":
            return
        s["tries"] += 1
        print(f"scale-out {sym}/{s['strategy']} {st} (try {s['tries']}/{self.SCALE_TRIES}): {res.get('error', '')}")
        if s["tries"] >= self.SCALE_TRIES:
            self.scaling.pop(key, None)                   # the lot keeps its bracket (or its re-placed protection)
            msg = (f"{sym} {s['strategy']} lot {coid}: scale-out not completed after {s['tries']} tries ({st}). "
                   "The lot keeps its broker-side stop; the 15:55 flatten closes whatever it still holds.")
            print(f"SCALE-OUT FAILED: {msg}")             # no email (owner 2026-10-16: no mid-session alerts)
            self.health.setdefault("scale_out_failed", []).append(msg)

    def _restore_scaling(self):
        """Re-arm live scale-out for open lots of flagged setups after a restart (a lot already scaled is found by its
        -s order at the broker and dropped; one banked but not yet protected gets its -p protection then)."""
        try:
            orders = self.journal.open_orders(self.run_id)
        except Exception as e:
            print(f"scale-out restore skipped: {e}")
            return
        oids = orders.broker_order_id.astype(str)
        for sym, lots in self.lots.items():
            for lot_id, lot in lots.items():
                st = self._strategy(lot.get("strategy"))
                params = getattr(st, "params", None) or {}
                if not params.get("live_scale_out") or not params.get("scale_out_r"):
                    continue
                rec = orders[oids == str(lot.get("order_id"))].tail(1)
                if rec.empty:
                    continue
                rec = rec.iloc[0]
                tgt = None if rec.target is None or pd.isna(rec.target) else float(rec.target)
                self.scaling[(sym, lot.get("coid") or lot_id)] = self._scale_state(
                    int(rec.side), float(rec.stop), tgt, params["scale_out_r"], params.get("scale_out_frac", 0.5),
                    pd.Timestamp(rec.created_at).tz_convert(NY), lot.get("strategy"))
        if self.scaling:
            print(f"re-armed live scale-out for {len(self.scaling)} open lots")

    def _lot_time_stop(self, key, m, mins, label: str = "TIME STOP"):
        """Time stop for ONE lot: cancel its own legs and close exactly its quantity; other lots keep theirs. The SPY
        exit (label "SPY EXIT") closes through this same path and tags the lot's journal order (exit reason spy_exit)."""
        sym, lot_id = key
        strat = m.get("strategy", lot_id)
        try:
            ok = self.broker.close_mcf_lot(sym, m["coid"], COID_PREFIX)
        except Exception as e:
            print(f"{label.lower()} {sym}/{strat} failed: {e}")
            ok = False
        if not ok:
            print(f"{label.lower()} {sym}/{strat} not confirmed; retrying next poll")
            return
        if label == "SPY EXIT":
            print(f"SPY EXIT {sym}/{strat}: SPY {m.get('spy_move', 0.0):+.2f}% since entry, best {m['best']:.2f}R")
            self._tag_spy_exit(m)
        else:
            print(f"TIME STOP {sym}/{strat}: {mins:.0f} min, best {m['best']:.2f}R")
        self.managed.pop(key, None)
        self.lots.get(sym, {}).pop(lot_id, None)

    SPY_STALE_MIN = 3        # SPY's last completed bar older than this many minutes -> no SPY exit this poll

    def _spy_last(self, now: pd.Timestamp, bars: dict) -> float | None:
        """SPY's last completed 1-minute close when fresh (within SPY_STALE_MIN minutes), else None."""
        b = bars.get(_spy_exit.SPY)
        if b is None or b.empty:
            return None
        if b.index[-1] < now.floor("1min") - pd.Timedelta(minutes=self.SPY_STALE_MIN):
            return None
        return float(b["close"].iloc[-1])

    def _spy_at_entry(self, m, bars: dict) -> float | None:
        """spy0 of a lot whose entry poll had no SPY (or after a restart): SPY's close of the minute before the entry
        minute (the last completed bar at the entry poll), once the feed has it."""
        b = bars.get(_spy_exit.SPY)
        if b is None or b.empty:
            return None
        ref = m["t0"].floor("1min") - pd.Timedelta(minutes=1)
        row = b[b.index == ref]
        return float(row["close"].iloc[-1]) if len(row) else None

    def _spy_exit_due(self, key, m, now: pd.Timestamp, bars: dict, last_px: float) -> bool:
        """SPY-since-entry exit check for one managed lot (mcf/spy_exit.py). Missing / stale SPY: hold, logged once."""
        if m.get("spy0") is None:
            m["spy0"] = self._spy_at_entry(m, bars)
        spy = self._spy_last(now, bars)
        if m.get("spy0") is None or spy is None:
            if key not in self._spy_warned:
                self._spy_warned.add(key)
                print(f"spy exit {key}: SPY data missing or stale - no SPY exit while it is (logged once)")
            return False
        m["spy_move"] = _spy_exit.spy_move_pct(m["spy0"], spy) or 0.0
        under = m["side"] * (last_px - m["entry"]) < 0
        return _spy_exit.spy_exit_hit(m["side"], m["spy0"], spy, m["spy_exit_pct"],
                                      bool(m.get("spy_exit_only_losing")), under)

    def _tag_spy_exit(self, m):
        """Mark the lot's journal order so reconcile books its market close as exit reason spy_exit."""
        oid = m.get("order_id")
        if not oid:
            return
        try:
            self.journal.tag_order(str(oid), _spy_exit.TAG)
        except Exception as e:                        # journal tagging is bookkeeping; never blocks the exit
            print(f"spy exit tag {oid} failed: {e}")

    def _check_data(self, now: pd.Timestamp, bars: dict) -> bool:
        """True while the market data is stale: during the session (from data_stale_min after the open), fewer than
        data_stale_fresh_frac of the symbols have a completed bar in the last data_stale_min minutes. Sets
        health.data_stale, logs a warning, and alerts once per outage; on recovery the outage goes to
        health.data_outages."""
        n = max(len(self.watchlist), len(bars))
        start = pd.Timestamp(f"{now.date()} 09:30", tz=NY) + pd.Timedelta(minutes=self.stale_min)
        if n == 0 or now < start:
            return False
        cut = now.floor("1min") - pd.Timedelta(minutes=self.stale_min)
        last = [b.index[-1] for b in bars.values() if b is not None and len(b)]
        fresh = sum(1 for x in last if x >= cut)
        newest = max(last) if last else None
        cur = self.health.get("data_stale")
        if fresh >= max(1.0, self.stale_fresh_frac * n):
            if cur:
                mins = round((now - pd.Timestamp(cur["since"])).total_seconds() / 60, 1)
                self.health["data_outages"] = [*self.health.get("data_outages", []),
                                               {**cur, "until": str(now), "minutes": mins}]
                self.health["data_stale"] = None
                print(f"DATA RESUMED: {fresh} of {n} symbols fresh again after {mins} min (stale since {cur['since']})")
            return False
        if cur:
            cur.update(fresh=fresh, polls=cur.get("polls", 0) + 1,
                       stale_min=round((now - pd.Timestamp(cur["last_bar"])).total_seconds() / 60, 1)
                       if cur.get("last_bar") else None)
        else:
            cur = {"since": str(now), "last_bar": str(newest) if newest is not None else None, "fresh": fresh,
                   "of": n, "polls": 1, "threshold_min": self.stale_min,
                   "stale_min": round((now - newest).total_seconds() / 60, 1) if newest is not None else None}
            self.health["data_stale"] = cur
            msg = (f"DATA STALE: {fresh} of {n} symbols have a bar in the last {self.stale_min} min "
                   f"(newest bar {cur['last_bar'] or 'none'}, now {now:%H:%M:%S} ET). New entries paused; "
                   "open lots keep their broker-side stops and targets.")
            print(msg)   # no email alert (owner 2026-10-16); health.data_stale + dashboard only
        return True

    # ---------------------------------------------------------------- outage escalation (live.outage)
    def _outage_action(self, now, action: str, minutes: float, **detail):
        rec = {"at": str(now), "action": action, "minutes": round(float(minutes), 1), **detail}
        self.health["outage_actions"] = [*self.health.get("outage_actions", []), rec]
        print(f"OUTAGE {action.upper()} after {rec['minutes']} min: {detail}")   # log only; no email (owner 2026-10-16)

    def _escalate(self, now: pd.Timestamp, stale: bool):
        """Stale data: pause (already in effect) -> protect (breakeven for lots in profit) after protect_min of
        continuous staleness -> flatten every MCF position after flatten_min. Nothing happens while data is fresh."""
        if not stale:
            self._esc = None
            return
        if not self.outage["enabled"]:
            return
        since = (self.health.get("data_stale") or {}).get("since") or str(now)
        if self._esc is None or self._esc["since"] != since:
            self._esc = {"since": since, "done": set()}
        done = self._esc["done"]
        mins = (now - pd.Timestamp(since)).total_seconds() / 60
        if "pause" not in done:
            done.add("pause")
            self._outage_action(now, "pause", mins, reason="data stale", since=since)
        if mins >= self.outage["protect_min"] and "protect" not in done:
            done.add("protect")
            self._protect(now, mins, "data stale")
        if mins >= self.outage["flatten_min"] and "flatten" not in done:
            done.add("flatten")
            self._outage_flatten(now, mins, "data stale")

    def _protect(self, now, mins, reason):
        if self.dry_run:
            return self._outage_action(now, "protect", mins, reason=reason, dry_run=True)
        try:
            res = protect_open_lots(self.broker, COID_PREFIX)
        except Exception as e:
            return self._outage_action(now, "protect", mins, reason=reason, error=str(e)[:200])
        for mv in res["moved"]:                       # trade management must never move a protected stop back
            for key, m in self.managed.items():
                if (m.get("coid") or (key if isinstance(key, str) else None)) in (mv["coid"], mv["symbol"]):
                    s = m["side"]
                    m["stop"] = mv["new_stop"] if s * (mv["new_stop"] - m["stop"]) > 0 else m["stop"]
        self._outage_action(now, "protect", mins, reason=reason,
                            moved=[f"{x['symbol']} {x['coid']} -> {x['new_stop']}" for x in res["moved"]],
                            not_in_profit=len([x for x in res["skipped"] if x["why"] == "not in profit"]),
                            errors=[f"{x['coid']}: {x['error']}" for x in res["errors"]])

    def _outage_flatten(self, now, mins, reason, log_failure: bool = True) -> bool:
        try:
            self.flatten_mcf()
            ok = not self.health.get("flatten_failed")
            self._outage_action(now, "flatten", mins, reason=reason, left=self.health.get("flatten_failed") or [],
                                **({"dry_run": True} if self.dry_run else {}))
            return ok
        except Exception as e:
            if log_failure:
                self._outage_action(now, "flatten_failed", mins, reason=reason, error=str(e)[:200])
            else:
                print(f"outage flatten retry failed: {e}")
            return False

    def _broker_unreachable(self, now: pd.Timestamp, err: Exception):
        """The broker clock call failed (start of a poll). After flatten_min of continuous failures every MCF position is
        flattened (retried every poll until it goes through)."""
        if self._down is None:
            self._down = {"since": now, "flattened": False, "tries": 0}
            self._outage_action(now, "broker_unreachable", 0, error=str(err)[:200])
        mins = (now - self._down["since"]).total_seconds() / 60
        if self.outage["enabled"] and mins >= self.outage["flatten_min"] and not self._down["flattened"]:
            self._down["tries"] += 1                  # retried every poll; a failure is logged in health once
            self._down["flattened"] = self._outage_flatten(now, mins, "broker unreachable",
                                                           log_failure=self._down["tries"] == 1)

    def _broker_reachable(self, now: pd.Timestamp):
        """The broker answers again. If a flatten was due (flatten_min reached) but could not go through, finish it now."""
        if self._down is not None:
            mins = (now - self._down["since"]).total_seconds() / 60
            self._outage_action(now, "broker_restored", mins)
            if self.outage["enabled"] and mins >= self.outage["flatten_min"] and not self._down["flattened"]:
                self._outage_flatten(now, mins, "broker was unreachable")
            self._down = None

    def _alert(self, subject: str, text: str):
        """Best-effort email alert (same SMTP secrets as the brief / EOD email); never raises, never in a dry run."""
        if self.dry_run or not (os.environ.get("MCF_SMTP_USER") and os.environ.get("MCF_SMTP_PASSWORD")):
            return
        to = os.environ.get("MCF_EMAIL_TO") or (self.cfg.get("report") or {}).get("email_to")
        if not to:
            return
        try:
            from ..report.brief import DISCLAIMER, send_email

            send_email(subject, f"{text}\n\n{DISCLAIMER}", None, to)
        except Exception as e:
            print(f"alert email failed: {type(e).__name__}")

    def step(self, now: pd.Timestamp):
        t0 = _time.perf_counter()
        self._poll_quotes = {}
        self._poll_quote_x = {}
        self._step_bars, self._step_entries = None, False
        if self.shadow is not None:
            self.shadow.begin_poll()
        self._step(now)
        if self.shadow is not None and self._step_bars is not None:
            self._shadow_phase(now, (_time.perf_counter() - t0) * 1000)

    def _shadow_phase(self, now: pd.Timestamp, live_ms: float):
        """Shadow mode, after every real decision of this poll (mcf/execution/shadow.py). Errors never reach trading;
        after 20 of them shadow mode switches itself off for the rest of the job."""
        try:
            self.shadow.poll(now, self._step_bars, self.ctxs if self._step_entries else None, live_ms)
        except Exception as e:
            sh = self.shadow
            sh.errors += 1
            print(f"shadow poll failed ({sh.errors}): {type(e).__name__}: {str(e)[:200]} (no effect on trading)")
            if sh.errors >= 20:
                self.health["shadow"] = {**(self.health.get("shadow") or {}), "off": "20 errors"}
                self.shadow = None

    def _tap(self, strat, ctx, sigs, last: int, px: float):
        """Shadow-of-live: hand every signal the live loop draws to the shadow book (a copy), unchanged for live."""
        sh = self.shadow
        for sig in sigs:
            if sh is not None:
                try:
                    sh.offer(strat, ctx, sig, last, px, mode="of_live")
                except Exception as e:
                    print(f"shadow offer failed: {type(e).__name__}: {e}")
            yield sig

    def _step(self, now: pd.Timestamp):
        today = now.date()
        self._now = now
        bars = self.fetch(now)
        self._step_bars = bars
        self._open_marks(bars)                        # LR3: open lots' R after costs (the Primary halt counts it)
        self.manage(now, bars)
        self.scale_outs(now, bars)
        stale = self._check_data(now, bars)
        if getattr(getattr(self, "shock", None), "enabled", False):
            self._shock_poll(now, stale)              # SHOCK-V (off by default): entries off + alert, never a flatten
        if self.poll_log_dir:
            self._log_poll(now, bars, stale)
        self._escalate(now, stale)
        if stale:
            return                                    # stale data: no new entries (signals would use old bars)
        if self.kill is not None:
            return                                    # LR4 kill switch: no new entries (open lots keep their brackets)
        if self.flatten_only:
            return                                    # HK-FLAT-1113b: late successor, closing flatten only
        self.ctxs = {c.symbol: c for c in self._contexts(bars, today)}
        self._step_entries = True
        self._refresh_borrow(now)                     # U9-ETB: bulk borrow list (off unless shorts.borrow_prefetch)
        self._bt_precount(now)                        # AV50: B = this poll's signals per setup and decision bar
        for ctx in self.ctxs.values():
            last = len(ctx.bars) - 1
            px = float(ctx.bars["close"].iloc[-1])
            ties = []   # longs_first_on_ties: (signal, key) entered after every setup on this symbol was scanned
            for strat in self.strategies:
                if getattr(strat, "ticker_split", None) and not strat.trades_symbol(ctx.symbol):
                    continue   # split copy (ticker_split): the other testing account trades this half; never journaled
                key = (ctx.symbol, strat.name)
                retry = False
                if key in self.seen and not self.same_setup_reentry:   # re-entry: deduped per signal bar below
                    if not self._retry_ready(key):
                        continue
                    retry = True
                if not strat.eligible(ctx):
                    continue
                if self._borrow_blocked(strat, ctx.symbol, today):
                    continue   # U9-ETB: short-only setup, name not shortable/ETB, already journaled once today
                if self._bucket_done(strat, key, ctx):
                    continue   # lab setup: this 5-minute bucket was already evaluated for this symbol
                for sig in self._tap(strat, ctx, self._signals_of(strat, ctx, key), last, px):
                    if retry:
                        # only a fresh market signal on the latest bar, later than the blocked one; never a stale price
                        if sig.entry_type != "market" or sig.bar_index != last or sig.bar_index <= self.blocked[key]["bar"]:
                            continue
                        self.blocked[key]["done"] = True
                        sig.meta = {**sig.meta, "retry_after_release": True}
                        if self.longs_first_on_ties:
                            ties.append((sig, key))
                        else:
                            self._enter(sig, px, key, ctx, now)
                        break
                    if sig.entry_type == "market" and sig.bar_index != last:
                        continue
                    if self.same_setup_reentry and self._handled(key, sig, ctx, now):
                        continue   # this bar already handled, or not later than the setup's last entry here
                    if sig.entry_type == "stop":
                        if sig.bar_index >= last or last - sig.bar_index > sig.entry_valid_bars:
                            continue  # same validity window as the backtester's simulate()
                        seg = ctx.bars.iloc[sig.bar_index + 1:]
                        crossed = (seg["high"] >= sig.entry_price) if sig.side == 1 else (seg["low"] <= sig.entry_price)
                        if not crossed.any():
                            continue
                        first = int(np.argmax(crossed.to_numpy()))
                        if first < len(seg) - 1:
                            # the trigger traded on an earlier bar (e.g. while no job was running):
                            # a late entry would not be the setup the backtest measures
                            self._mark(key, sig, ctx, now)
                            self._log(sig, "skipped", f"missed: triggered at {seg.index[first]:%H:%M}", px, now)
                            continue
                    self._mark(key, sig, ctx, now)
                    if self.longs_first_on_ties:
                        ties.append((sig, key))
                        continue
                    self._enter(sig, px, key, ctx, now)
            # stable sort: longs before shorts, setup_order (scan order) kept within each side
            for sig, key in sorted(ties, key=lambda x: x[0].side != 1):
                self._enter(sig, px, key, ctx, now)

    # ---------------------------------------------------------------- AV50 burst tight stop (mcf/burst_tight.py)
    def _bucket_seen(self, strat, key, ctx) -> bool:
        """_bucket_done without recording: True when this lab setup already evaluated the latest bucket here."""
        db = getattr(strat, "decision_bucket", None)
        b = db(ctx) if db is not None else None
        if b is None:
            return False
        cur = self.lab_bucket.get(key[0])
        return cur is not None and cur[0] == b and key[1] in cur[1]

    def _bt_precount(self, now):
        """B of the AV50 burst test: every signal of a burst_tight_stop setup on the latest bar in this poll, per
        decision time (counted before any of them enters, so a lot sees the signals after it too). Uses the main loop's
        pre-filters without side effects; the signals are kept for the main loop (same objects, no second scan)."""
        self._bt_n, self._bt_sigs = {}, {}
        if not getattr(self, "burst_tight", False):
            return
        for strat in self.strategies:
            if _bt.of(strat) is None:
                continue
            for ctx in self.ctxs.values():
                if getattr(strat, "ticker_split", None) and not strat.trades_symbol(ctx.symbol):
                    continue
                key = (ctx.symbol, strat.name)
                if key in self.seen and not self.same_setup_reentry:
                    continue
                if not strat.eligible(ctx) or self._bucket_seen(strat, key, ctx):
                    continue
                last = len(ctx.bars) - 1
                sigs = list(strat.signals(ctx))
                self._bt_sigs[key] = (ctx.bars.index[-1], sigs)
                for sig in sigs:
                    if sig.entry_type != "market" or sig.bar_index != last:
                        continue
                    if self.same_setup_reentry and self._handled(key, sig, ctx, now):
                        continue
                    k = (strat.name, self._bt_time(sig, ctx, now))
                    self._bt_n[k] = self._bt_n.get(k, 0) + 1

    def _signals_of(self, strat, ctx, key):
        """strat.signals(ctx), reusing the AV50 pre-count's list for this symbol and bar."""
        hit = self._bt_sigs.pop(key, None) if getattr(self, "_bt_sigs", None) else None
        if hit is not None and len(ctx.bars) and hit[0] == ctx.bars.index[-1]:
            return hit[1]
        return strat.signals(ctx)

    def _bt_time(self, sig, ctx, now) -> pd.Timestamp:
        """Decision time m of the signal (the end of the 5-minute bucket its decision bar decides)."""
        return _bt.decision_time(_bt.hhmm_time(now.date(), self._moment(sig, ctx, now), NY))

    def _bt_booked(self, strategy: str, today) -> list:
        """Decision times of the lots of `strategy` booked today (submitted / dry-run, restored ones included), from
        their entry client ids (<setup>-<symbol>-<day>-<HHMM of the decision bar>; needs live.same_setup_reentry)."""
        out = []
        for coid in self.entered:
            p = parse_coid(coid)
            if p is None or p[0] != strategy or not p[3] or p[2] != f"{today:%Y%m%d}":
                continue
            out.append(_bt.decision_time(_bt.hhmm_time(today, p[3], NY)))
        return out

    def _bt_decide(self, sig, ctx, px, now) -> tuple[float | None, dict | None]:
        """(bracket stop for a burst lot when SPY is below VWAP, else None; journal tag or None for setups without
        burst_tight_stop). Sizing and the journal's R basis stay on sig.stop."""
        s = _bt.settings(getattr(self._strategy(sig.strategy), "params", None)) if getattr(self, "burst_tight", False) else None
        if s is None:
            return None, None
        m = self._bt_time(sig, ctx, now)
        prior = _bt.booked_before(self._bt_booked(sig.strategy, now.date()), m, s["burst_window_min"])
        n_now = (getattr(self, "_bt_n", None) or {}).get((sig.strategy, m), 1)
        spy = (getattr(self, "_step_bars", None) or {}).get(_bt.SPY)
        return _bt.decide(s, px, sig.stop, m, prior, n_now, spy)

    def _bucket_done(self, strat, key, ctx) -> bool:
        """GX1: True when this lab setup already evaluated the bucket the latest bar decides on this symbol; otherwise
        records it as evaluated now. Setups without decision_bucket (non-lab) are never held back."""
        db = getattr(strat, "decision_bucket", None)
        if db is None:
            return False
        b = db(ctx)
        if b is None:
            return False
        cur = self.lab_bucket.get(key[0])
        if cur is None or cur[0] != b:
            cur = self.lab_bucket[key[0]] = (b, set())
        if key[1] in cur[1]:
            return True
        cur[1].add(key[1])
        return False

    # ---------------------------------------------------------------- re-entry (live.same_setup_reentry)
    def _moment(self, sig, ctx, now) -> str:
        """HHMM (ET) of the signal's decision bar: the 'moment' a setup may use a symbol only once."""
        m = sig.meta.get("bar_time")
        if m:
            return m
        idx = getattr(getattr(ctx, "bars", None), "index", None)
        ts = idx[sig.bar_index] if isinstance(idx, pd.DatetimeIndex) and 0 <= sig.bar_index < len(idx) else now
        ts = pd.Timestamp(ts)
        m = f"{ts.tz_convert(NY) if ts.tzinfo else ts:%H%M}"
        sig.meta = {**sig.meta, "bar_time": m}           # journaled with the signal (restart dedupe)
        return m

    def _handled(self, key, sig, ctx, now) -> bool:
        """Re-entry: True for a signal bar this setup already handled on the symbol, or one not later than its last
        entry there (a re-entry needs a new signal, also for stop-entry setups)."""
        m = self._moment(sig, ctx, now)
        return (*key, m) in self.moments or (key in self.last_entry and m <= self.last_entry[key])

    def _mark(self, key, sig, ctx, now):
        self.seen.add(key)
        if self.same_setup_reentry:
            self.moments.add((*key, self._moment(sig, ctx, now)))

    def _coid(self, sig, ctx, now) -> str:
        base = f"{COID_PREFIX}{sig.strategy}-{sig.symbol}-{now:%Y%m%d}"
        return f"{base}-{self._moment(sig, ctx, now)}" if self.same_setup_reentry else base

    # ---------------------------------------------------------------- split-tape short gate
    def _split_tape(self, now) -> dict | None:
        """QQQ and IWM return from today's open (%) on their latest completed 1-minute bars, and the spread QQQ - IWM.
        None when either is missing or stale (> max_stale_min behind the last completed minute): the gate then does not
        block, and health carries a warning. Cached per poll minute."""
        cut = pd.Timestamp(now).floor("1min")
        if self._split_cache and self._split_cache[0] == cut:
            return self._split_cache[1]
        rets, why = {}, None
        for sym in SPLIT_TAPE_SYMBOLS:
            b = self.bars.get(sym)
            b = b[(b.index < cut) & (b.index.date == cut.date())] if b is not None and len(b) else None
            if b is None or b.empty:
                why = f"{sym} bars missing"
                break
            if b.index[-1] < cut - pd.Timedelta(minutes=1 + self.split_stale_min):
                why = f"{sym} bars stale (last {b.index[-1]:%H:%M})"
                break
            o = float(b["open"].iloc[0])
            if not o > 0:
                why = f"{sym} open missing"
                break
            rets[sym] = (float(b["close"].iloc[-1]) / o - 1) * 100
        if why:
            out = None
            self.health["split_tape_gate"] = {"warning": f"split-tape short gate not applied: {why}", "at": str(cut)}
            print(f"WARNING split-tape short gate: {why}; shorts not blocked")
        else:
            out = {"qqq_ret": round(rets["QQQ"], 4), "iwm_ret": round(rets["IWM"], 4),
                   "spread": round(rets["QQQ"] - rets["IWM"], 4)}
            self.health["split_tape_gate"] = {**out, "blocking": out["spread"] >= self.split_spread, "at": str(cut)}
        self._split_cache = (cut, out)
        return out

    def _quote(self, symbol: str):
        from alpaca.data.enums import DataFeed
        from alpaca.data.requests import StockLatestQuoteRequest

        q = self._client().get_stock_latest_quote(
            StockLatestQuoteRequest(symbol_or_symbols=symbol, feed=DataFeed(self.cfg["data"]["feed"])))[symbol]
        ts = getattr(q, "timestamp", None)
        if ts is not None:
            self._quote_ts[symbol] = pd.Timestamp(ts)
        else:
            self._quote_ts.pop(symbol, None)
        out = float(q.bid_price or 0), float(q.ask_price or 0)
        self._poll_quotes[symbol] = (*out, None if ts is None else pd.Timestamp(ts))   # shadow reuse (this poll only)
        try:                                                   # quote record only (sizes); never affects the decision
            self._poll_quote_x[symbol] = (getattr(q, "bid_size", None), getattr(q, "ask_size", None))
        except Exception:
            pass
        return out

    def _realism(self, sig, ctx, px, quote=None) -> tuple[bool, str, dict]:
        """Paper fills anything the price touches; skip what a real order book would not give us.
        quote: (bid, ask, timestamp) already fetched (shadow mode only); None = fetch the live quote (every real entry)."""
        info = {}
        qts = _UNSET
        if quote is not None:
            bid, ask, qts = quote
        else:
            try:
                bid, ask = self._quote(sig.symbol)
            except Exception as e:
                return False, f"no quote ({e.__class__.__name__})", info
        if bid <= 0 or ask <= 0 or ask < bid:
            return False, "no two-sided quote", info
        mid = (bid + ask) / 2
        spread = ask - bid
        info.update(bid=bid, ask=ask, spread_bps=round(spread / mid * 1e4, 1))
        ok, why = self._crosscheck(sig, ctx, px, mid, info, qts)
        if not ok:
            return False, why, info
        if info["spread_bps"] > self.live.get("max_spread_bps", 30):
            return False, f"spread {info['spread_bps']:.0f}bps > max", info
        risk_ps = abs(px - sig.stop)
        if risk_ps > 0 and spread / risk_ps > self.live.get("max_spread_risk_frac", 0.25):
            return False, f"spread is {spread / risk_ps:.0%} of stop distance", info
        # owner 2026-10-29 CF (Testing 1/2 only, forward test of research/bdi/p3_1029 A3): skip an entry whose round-trip
        # cost if it is stopped out (entry + exit slippage + the extra stop-exit slippage) exceeds live.max_stop_cost_r of R
        lim = self.live.get("max_stop_cost_r")
        own = self.risk.setup_cost_limits if hasattr(self, "risk") else {}
        if sig.strategy in own:                       # a guest keeps its home account's cost filter (GY-BENCH)
            lim = own[sig.strategy]
        if lim and risk_ps > 0:
            c = self.cfg.get("costs", {})
            one = float(c.get("slippage_per_share", 0.01)) + px * float(c.get("slippage_bps", 1.0)) / 1e4
            cost_r = (2 * one + float(c.get("stop_slippage_per_share", 0.02))) / risk_ps
            info["stop_cost_r"] = round(cost_r, 3)
            if cost_r > float(lim):
                return False, f"cost filter: stop-exit cost {cost_r:.2f}R > {float(lim):.2f}R", info
        if self.live.get("skip_passed_at_quote"):
            # U9-TGT (research/usage/u9_execleaks), after the spread / cost checks so their reasons keep priority: the
            # fill side of the quote is already at/through the target (the take-profit would fill at once for <= 1 cent,
            # or the broker rejects the bracket), or the exit side is at/through the stop (instant stop-out / broker
            # reject). Skip without sending an order.
            fill = ask if sig.side == 1 else bid
            exit_px = bid if sig.side == 1 else ask
            # Re-check (owner U9-TGT yes 2026-11-18, ledger re-check 2026-12-03): every skip carries `u9_skip` (target /
            # stop), the quote side used and the signal's reference price in the journal meta and the quote log, so
            # research/usage/u9_execleaks/RECHECK.md can re-score it on 10 recorded-quote sessions.
            if sig.target is not None and sig.side * (sig.target - fill) <= 0.01:
                info.update(u9_skip="target", u9_fill_side=round(fill, 4), u9_ref=round(float(px), 4))
                return False, f"target passed at quote ({fill:.2f} vs target {sig.target:.2f})", info
            if sig.side * (exit_px - sig.stop) <= 0.01:
                info.update(u9_skip="stop", u9_exit_side=round(exit_px, 4), u9_ref=round(float(px), 4))
                return False, f"stop passed at quote ({exit_px:.2f} vs stop {sig.stop:.2f})", info
        vol = ctx.bars["volume"].tail(5).mean()
        info["cap_qty"] = int(self.live.get("max_participation", 0.10) * vol)
        return True, "ok", info

    @staticmethod
    def _utcnow() -> pd.Timestamp:
        return pd.Timestamp.now(tz="UTC")

    def _crosscheck(self, sig, ctx, px, mid, info, qts=_UNSET) -> tuple[bool, str]:
        """Before any new entry: the bars the signal used are fresh and agree with the broker's live quote (owner
        2026-10-16, outage plan step 3). Rejections are journaled as skipped with a 'crosscheck:' reason.
        qts: the quote's timestamp when the caller has it (shadow mode); default = the one _quote recorded."""
        dev = abs(px - mid) / mid * 100
        info["quote_dev_pct"] = round(dev, 3)
        if qts is _UNSET:
            qts = self._quote_ts.get(sig.symbol)
        if qts is not None:
            qts = qts if qts.tzinfo else qts.tz_localize("UTC")
            info["quote_age_s"] = round(max(0.0, (self._utcnow() - qts).total_seconds()), 1)
        idx = getattr(getattr(ctx, "bars", None), "index", None)
        if self._now is not None and isinstance(idx, pd.DatetimeIndex) and len(idx):
            info["bar_age_min"] = round((self._now - idx[-1]).total_seconds() / 60, 2)
        if self.xc_dev and dev > self.xc_dev:
            return False, f"crosscheck: ref {px:.2f} vs quote mid {mid:.2f} ({dev:.2f}% > {self.xc_dev:g}%)"
        if self.xc_age and info.get("quote_age_s") is not None and info["quote_age_s"] > self.xc_age:
            return False, f"crosscheck: quote {info['quote_age_s']:.0f}s old > {self.xc_age:g}s"
        if self.xc_bar and info.get("bar_age_min") is not None and info["bar_age_min"] > self.xc_bar:
            return False, f"crosscheck: bar {info['bar_age_min']:.1f} min old > {self.xc_bar:g} min"
        return True, "ok"

    def _log(self, sig, status, why, ref, now, info=None, qty=0, order_id=None):
        self.journal.record_signal(
            self.run_id, str(now.date()), now.isoformat(), sig.symbol, sig.strategy, sig.side, ref, sig.stop,
            sig.target, sig.entry_type, sig.entry_price, int(sig.bar_index), status, why, qty, order_id,
            json.dumps({**(info or {}), **{k: (float(v) if isinstance(v, (np.floating, float)) else v)
                                           for k, v in sig.meta.items()}}, default=str))
        self._record_quote(sig, status, why, ref, now, info)

    def _record_quote(self, sig, status, why, ref, now, info):
        """Buffer the quote record of one journaled decision (see quote_log_dir). Never raises."""
        if not self.quote_log_dir:
            return
        try:
            info = info or {}
            rec = {"t": pd.Timestamp(now).isoformat(), "sym": sig.symbol, "strat": sig.strategy, "side": int(sig.side),
                   "status": status, "why": str(why)[:120], "ref": _num(ref), "stop": _num(sig.stop)}
            if "bid" in info and "ask" in info:
                q = self._poll_quotes.get(sig.symbol)
                qts = q[2] if q is not None and len(q) > 2 else None
                bs, az = self._poll_quote_x.get(sig.symbol, (None, None))
                rec.update(bid=_num(info["bid"]), ask=_num(info["ask"]), bs=_num(bs), az=_num(az),
                           qts=None if qts is None else pd.Timestamp(qts).isoformat(),
                           bps=_num(info.get("spread_bps")), age_s=_num(info.get("quote_age_s")))
            else:
                rec["bid"] = None                       # decided before any quote was fetched (no quote used)
            if info.get("u9_skip"):                     # U9-TGT re-check: which side of the quote decided the skip
                rec["u9"] = info["u9_skip"]
            if self._quote_buf_since is None:
                self._quote_buf_since = _time.time()
            self._quote_buf.append(json.dumps(rec, separators=(",", ":"), default=str))
        except Exception as e:
            print(f"quote record failed: {type(e).__name__}: {e}")

    def flush_quote_log(self, now: pd.Timestamp | None = None, force: bool = False) -> str | None:
        """Write the buffered quote records as one new gzip chunk <quote_log_dir>/<date>/<HHMMSS>.jsonl.gz (written
        once, like the poll log). Returns the path or None. Never raises."""
        if not self.quote_log_dir or not self._quote_buf:
            return None
        if not force and self._quote_buf_since is not None and \
                _time.time() - self._quote_buf_since < self.poll_log_flush_min * 60:
            return None
        try:
            import gzip

            now = pd.Timestamp(now if now is not None else self._now or pd.Timestamp.now(tz=NY))
            d = os.path.join(self.quote_log_dir, str(now.date()))
            os.makedirs(d, exist_ok=True)
            path = os.path.join(d, f"{now:%H%M%S}.jsonl.gz")
            k = 1
            while os.path.exists(path):
                path = os.path.join(d, f"{now:%H%M%S}-{k}.jsonl.gz")
                k += 1
            with gzip.open(path + ".tmp", "wt", compresslevel=9) as f:
                f.write("\n".join(self._quote_buf) + "\n")
            os.replace(path + ".tmp", path)
            self._quote_buf, self._quote_buf_since = [], None
            return path
        except Exception as e:
            print(f"quote log flush failed: {type(e).__name__}: {e}")
            return None

    # ---------------------------------------------------------------- U9-ETB borrow list
    def _refresh_borrow(self, now) -> None:
        """U9-ETB (research/usage/u9_execleaks): with shorts.borrow_prefetch, load the broker's whole shortable/ETB list
        with one read-only GET at the first entry poll and again every shorts.borrow_refresh_min minutes (0 = once).
        A failure is logged and the per-symbol can_short path is used as before. Never raises."""
        sh = self.cfg.get("shorts", {})
        if not sh.get("borrow_prefetch") or not hasattr(self.broker, "load_borrow"):
            return
        st = self.__dict__.setdefault("_borrow_state", {"at": None, "fails": 0})
        every = float(sh.get("borrow_refresh_min", 0) or 0)
        if st["at"] is not None and (every <= 0 or (now - st["at"]).total_seconds() < every * 60):
            return
        if st["fails"] >= 3:
            return
        try:
            n = self.broker.load_borrow()
            st["at"] = now
            self.health["borrow_list"] = {"symbols": n, "at": str(now)}
        except Exception as e:
            st["fails"] += 1
            print(f"borrow list load failed ({st['fails']}): {type(e).__name__}; per-symbol can_short used")

    def _borrow_blocked(self, strat, symbol: str, today) -> bool:
        """True for a short-only setup on a name the loaded borrow list marks not shortable/ETB once the skip has been
        journaled today (so the setup draws no further signals there). Never calls the broker."""
        if not self.cfg.get("shorts", {}).get("borrow_prefetch"):
            return False
        side = getattr(strat, "side", None)
        if side not in (-1, "short"):
            return False
        known = getattr(self.broker, "borrow_known", None)
        if known is None or known(symbol) is not False:
            return False
        return (symbol, strat.name, str(today)) in self.__dict__.get("_etb_logged", ())

    def _burst_note(self, strategy: str, ts) -> None:
        """Record one entry of `strategy` at `ts` for the burst brake (restart: from today's journaled entries)."""
        try:
            t = pd.Timestamp(ts)
            t = t.tz_localize(NY) if t.tzinfo is None else t.tz_convert(NY)
        except (TypeError, ValueError):
            return
        self.__dict__.setdefault("_burst", {}).setdefault(str(strategy), []).append(t)

    def _burst_count(self, strategy: str, now) -> int:
        """Entries of `strategy` in the rolling window ending at `now` (older ones are dropped)."""
        q = self.__dict__.get("_burst", {}).get(str(strategy))
        if not q:
            return 0
        lo = pd.Timestamp(now) - self.burst_window
        q[:] = [t for t in q if t > lo]
        return len(q)

    def _enter(self, sig, px, key, ctx, now):
        coid = self._coid(sig, ctx, now)
        if self.same_setup_reentry:
            self.moments.add((sig.symbol, sig.strategy, self._moment(sig, ctx, now)))
            last = self.last_entry.get((sig.symbol, sig.strategy))
            if coid in self.entered or (last is not None and self._moment(sig, ctx, now) <= last):
                return self._log(sig, "skipped", "same setup, same moment", px, now)   # never twice for one bar
        if now.time() < self.no_entry_before:
            self._log(sig, "shadow", f"before {self.no_entry_before:%H:%M} (owner rule)", px, now)
            return
        if sig.symbol in self.mismatch_block:             # LR5: broker vs journal mismatch on this symbol
            return self._log(sig, "skipped", "position mismatch", px, now)
        if getattr(self, "burst_max", 0) > 0:             # BRAKE-BURST: runaway entries of one setup
            nb = self._burst_count(sig.strategy, now)
            if nb >= self.burst_max:
                return self._log(sig, "skipped", "burst brake", px, now,
                                 {"burst_entries": nb, "burst_window_min": self.burst_window.total_seconds() / 60})
        if sig.side == -1:
            sh = self.cfg.get("shorts", {})
            if not sh.get("enabled", True):
                return self._log(sig, "skipped", "shorts disabled", px, now)
            if self.split_gate:
                gate = self._split_tape(now)
                if gate is not None and gate["spread"] >= self.split_spread:
                    return self._log(sig, "skipped", "split-tape short gate", px, now, gate)
            if sh.get("require_easy_to_borrow", True) and not self.broker.can_short(sig.symbol):
                k = (sig.symbol, sig.strategy, str(now.date()))
                logged = self.__dict__.setdefault("_etb_logged", set())
                if sh.get("borrow_prefetch") and k in logged:
                    return None                       # U9-ETB: journaled once per setup/symbol/day
                logged.add(k)
                return self._log(sig, "skipped", "not shortable/ETB", px, now)
        ok, why = self.risk.check(sig, px)
        if not ok:
            # logging only (playing-time report, 2026-10-12): which setup holds the symbol. Same decision, same reason.
            held = {"held_by": self.open_strategy.get(sig.symbol)} if why == "already in symbol" else None
            if why == SETUP_LOT_CAP:                          # per-setup max_lots_per_symbol: it holds its own cap
                held = {"held_by": [sig.strategy]}
            if why in ("opposite side held", "lot cap", "twin held"):                   # every setup holding a lot on the symbol
                held = {"held_by": list(dict.fromkeys(lot.get("strategy", lid)
                                                      for lid, lot in self.lots.get(sig.symbol, {}).items()))}
            if held and why in self._retry_reasons() and self.retry_after_release and sig.entry_type == "market":
                self.blocked.setdefault(key, {"bar": int(sig.bar_index), "done": False, "side": int(sig.side)})
            return self._log(sig, "skipped", why, px, now, held)
        ok, why, info = self._realism(sig, ctx, px)
        if not ok:
            return self._log(sig, "skipped", why, px, now, info)
        qty = self.risk.size(sig, px)
        if info.get("cap_qty") is not None and qty > info["cap_qty"]:
            info["size_capped_from"] = qty
            qty = info["cap_qty"]
        if qty < 1:
            return self._log(sig, "skipped", "size < 1 share after liquidity cap", px, now, info)
        if is_extended(ctx, self.cfg):
            info["tier"] = "extended"
        if getattr(getattr(self, "netbeta", None), "enabled", False):
            self._netbeta_tag(sig, info, px)            # B8 shadow (off by default): journal tag only, never blocks
        # AV50: a burst lot with SPY below VWAP gets the tight bracket stop; qty (above) and the journal's stop (the R
        # basis cost_r reads) stay on the ORIGINAL stop - the tight one is only in the tag and the broker order
        stop_tight, bt_tag = self._bt_decide(sig, ctx, px, now)
        if bt_tag is not None:
            info.update(bt_tag)
        order_sig = sig if stop_tight is None else _replace(sig, stop=stop_tight)
        self._spreadfloor_tag(sig, info, px, order_sig.stop)   # SPREADFLOOR log only (research/spreadfloor_1127): never blocks
        info["coid"] = coid                               # restart: the lot's id (several per setup/symbol/day)
        self._mtm_lot[coid] = (px, sig.stop)              # intraday tracker only (poll snapshot); never read by trading
        if self.dry_run:
            self.fired.add(key)
            self.open_strategy[sig.symbol] = sig.strategy
            self._entered(sig, coid, ctx, now)
            self.lots.setdefault(sig.symbol, {})[coid] = {"strategy": sig.strategy, "side": sig.side, "qty": qty,
                                                          "order_id": None, "coid": coid}
            print(f"DRY {sig.strategy} {sig.symbol} side={sig.side} qty={qty} ref={px:.2f} stop={order_sig.stop:.2f} {info}")
            return self._log(sig, "dry_run", "dry run", px, now, info, qty)
        try:
            o = self.broker.submit_bracket(order_sig, qty, coid)
        except Exception as e:  # broker rejects are journaled, not fatal
            return self._log(sig, "rejected", str(e)[:200], px, now, info, qty)
        self.fired.add(key)
        self.pending[sig.symbol] = _time.time()
        self.risk.state.trades_today += 1
        self.risk.state.open_symbols.add(sig.symbol)
        self.open_strategy[sig.symbol] = sig.strategy
        self._entered(sig, coid, ctx, now)
        self.lots.setdefault(sig.symbol, {})[coid] = {"strategy": sig.strategy, "side": sig.side, "qty": qty,
                                                      "order_id": str(o.id), "coid": coid}
        self._sync_open()
        self.journal.record_order(self.run_id, sig.symbol, sig.strategy, sig.side, qty, px, sig.stop,
                                  sig.target, str(o.id), "submitted", json.dumps(info, default=str))
        if sig.be_at_r is not None or sig.trail_r is not None or sig.time_stop_min or sig.spy_exit_pct:
            m = {"side": sig.side, "entry": px, "risk": abs(px - sig.stop), "stop": order_sig.stop,
                 "t0": now, "be_at_r": sig.be_at_r, "trail_r": sig.trail_r,
                 "trail_after_r": sig.trail_after_r, "time_stop_min": sig.time_stop_min,
                 "time_stop_min_r": sig.time_stop_min_r, "best": 0.0}
            if sig.spy_exit_pct:                       # SPYEXIT: SPY's last completed close at the entry poll
                m.update(spy_exit_pct=float(sig.spy_exit_pct), spy_exit_only_losing=bool(sig.spy_exit_only_losing),
                         spy0=self._spy_last(now, getattr(self, "_step_bars", None) or {}), order_id=str(o.id))
            if self.max_lots <= 1:
                self.managed[sig.symbol] = m
            else:
                self.managed[(sig.symbol, coid)] = {**m, "coid": coid, "strategy": sig.strategy}
        if self._live_scale_out(sig):
            self.scaling[(sig.symbol, coid)] = self._scale_state(sig.side, sig.stop, sig.target, sig.scale_out_r,
                                                                 sig.scale_out_frac, now, sig.strategy)
        self._log(sig, "submitted", "ok", px, now, info, qty, str(o.id))
        print(f"ENTER {sig.strategy} {sig.symbol} side={sig.side} qty={qty} ref={px:.2f} stop={sig.stop:.2f}"
              + (f" (burst tight stop {stop_tight:.2f})" if stop_tight is not None else ""))

    def _entered(self, sig, coid, ctx, now):
        self.entered.add(coid)
        self._burst_note(sig.strategy, now)
        if self.same_setup_reentry:
            k = (sig.symbol, sig.strategy)
            self.last_entry[k] = max(self.last_entry.get(k, ""), self._moment(sig, ctx, now))

    # ---------------------------------------------------------------- session
    def _set_session_close(self, now: pd.Timestamp, clock=None):
        """LR1: today's exchange close and the flatten time that follows from it. While the market is open the broker
        clock's next_close IS today's close; otherwise (pre-open, restart) the calendar is read (market_calendar)."""
        from .market_calendar import flatten_time, is_early_close, session_close

        close = None
        if clock is not None and getattr(clock, "is_open", False) and getattr(clock, "next_close", None) is not None:
            nc = pd.Timestamp(clock.next_close)
            nc = (nc.tz_localize("UTC") if nc.tzinfo is None else nc).tz_convert(NY)
            if nc.date() == now.date():
                close = nc.time().replace(second=0, microsecond=0)
        if close is None and self.session_close is not None:
            return
        if close is None:
            try:
                close = session_close(now.date(), self.broker if not self.dry_run else None,
                                      use_http=not self.dry_run)
            except Exception as e:                       # never fatal: keep the configured flatten
                print(f"session close lookup failed ({type(e).__name__}); flatten stays {self.flatten_cfg:%H:%M}")
                return
        if close != self.session_close:
            self.session_close = close
            self.flatten = flatten_time(self.flatten_cfg, close, self.flatten_lead_min)
            self.health.update(session_close=f"{close:%H:%M}", flatten_at=f"{self.flatten:%H:%M}",
                               early_close=is_early_close(close))
            if is_early_close(close):
                print(f"EARLY CLOSE today: market closes {close:%H:%M} ET, MCF flattens at {self.flatten:%H:%M} ET")

    def _after_close_flatten(self, now: pd.Timestamp):
        """LR1 safety net: the job found the market already closed for the day (e.g. it started after a 13:00 half-day
        close). Close whatever MCF still holds from today's orders (after hours: extended-hours limit), never anything
        else. A holiday or a flat book is a no-op."""
        if self.dry_run or self.session_done:
            return
        try:
            mine = {o.symbol for o in self.broker.orders_today_with_prefix(COID_PREFIX, now.normalize().to_pydatetime())}
            mine |= self._mcf_symbols()                   # HK-FLAT-1113b: adopted lots (earlier days) too
            held = sorted(mine & set(self.broker.positions()))
        except Exception as e:
            print(f"after-close check failed: {e}")
            return
        if held:
            self._notify("after_close_exposure", f"market closed with MCF positions still open: {held}; closing them "
                         "after hours (extended-hours limit orders)")
            self.flatten_mcf()

    def run(self, until: pd.Timestamp | None = None, poll_seconds: int = 60):
        """Trade until `until` (end of this job's slot) or the session flatten time."""
        clock = self.broker.clock()
        now = pd.Timestamp(clock.timestamp).tz_convert(NY)
        self._set_session_close(now, clock)
        self.restore(now.date())
        last_status = None
        while True:
            try:
                clock = self.broker.clock()
            except Exception as e:                    # broker API unreachable: escalate (live.outage), keep polling
                now = pd.Timestamp.now(tz=NY)
                if until is not None and now >= until:
                    print(f"slot ends {until:%H:%M} with the broker unreachable: handing over")
                    break
                print(f"broker clock failed: {e}")
                self._broker_unreachable(now, e)
                self._sleep(poll_seconds)
                continue
            now = pd.Timestamp(clock.timestamp).tz_convert(NY)
            self._broker_reachable(now)
            if until is not None and now >= until:
                print(f"slot ends {until:%H:%M}: handing over (broker-side stops stay in place)")
                break
            if not clock.is_open:
                if now.time() >= t("16:00") or pd.Timestamp(clock.next_open).tz_convert(NY).date() > now.date():
                    print("market closed for the day (after close, half-day close or holiday)")
                    self._after_close_flatten(now)
                    break
                self.write_status(now, "pre-open")
                self._sleep(min(30, max(1, (pd.Timestamp(clock.next_open).tz_convert(NY) - now).total_seconds())))
                continue
            self._set_session_close(now, clock)
            self._close_adopted_at_open(now)              # KILL-FLAT open: date-scoped, default off
            self._close_unowned_once(now)                 # T1X2: date-scoped one-shot close of a non-MCF position
            if now.time() >= self.flatten:
                self.flatten_mcf(retry_until=self._retry_deadline(now))
                self._shadow_flatten(now)                 # shadow lots close at the same flatten, after the real one
                self.session_done = True
                if not self.health.get("flatten_failed"):
                    self.risk.state.open_r = 0.0          # flat: no open marks left (status only)
                    self.risk.state.open_r_by_strategy = {}
                self._sleep(20)  # let the closing market orders fill before reconciling
                break
            self._kill_check(now)
            self.step(now)
            self._sync_open()
            self._check_positions(now)
            if last_status is None or now - last_status >= pd.Timedelta(minutes=self.live.get("status_every_min", 2)):
                self.reconcile(now.date())
                self.write_status(now, "trading")
                last_status = now
            self._sleep(max(1, poll_seconds - now.second % poll_seconds + 3))
        self.reconcile(now.date())
        if self.shadow is not None:                   # handover / close: shadow lot state for the next job
            try:
                self.shadow.flush(force=True)
            except Exception as e:
                print(f"shadow save failed: {type(e).__name__}: {e} (no effect on trading)")
        if now.time() >= self.flatten:
            self.what_if(now.date())
        self.write_status(now, "closed" if now.time() >= self.flatten else "handover")

    def _shadow_flatten(self, now: pd.Timestamp):
        if self.shadow is None:
            return
        try:
            self.shadow.flatten(now)
        except Exception as e:
            print(f"shadow flatten failed: {type(e).__name__}: {e} (no effect on trading)")

    FLATTEN_RETRY_S = 20

    def _retry_deadline(self, now: pd.Timestamp) -> pd.Timestamp:
        """LR7 / HK-FLAT-1113: the closing flatten keeps retrying until the calendar close + 5 min (16:05; 13:05 on a half
        day; after the close close_mcf_position sends extended-hours limits)."""
        close = self.session_close or t("16:00")
        return pd.Timestamp.combine(now.date(), close).tz_localize(NY) + pd.Timedelta(minutes=5)

    def _broker_now(self) -> pd.Timestamp:
        try:
            return pd.Timestamp(self.broker.clock().timestamp).tz_convert(NY)
        except Exception:
            return pd.Timestamp.now(tz=NY)

    def _close_pass(self, syms, attempt: str):
        for sym in syms:
            try:
                if not self.broker.close_mcf_position(sym, COID_PREFIX):
                    print(f"close {sym} not confirmed (pass {attempt})")
            except Exception as e:
                print(f"close {sym} failed: {e}")

    def _flatten_targets(self, base: set | None = None) -> set:
        """Every symbol MCF holds or traded today (local lots + the broker's prefixed orders, in case local state missed
        one). A failed order lookup keeps `base`."""
        mine = set(base or ()) | set(self._mcf_symbols())
        try:
            mine |= {o.symbol for o in self.broker.orders_today_with_prefix(
                COID_PREFIX, pd.Timestamp.now(tz=NY).normalize().to_pydatetime())}
        except Exception as e:
            print(f"order lookup failed: {e}")
        return mine

    def flatten_mcf(self, retry_until: pd.Timestamp | None = None):
        """Close MCF's own positions/orders only — never anything else on the account.

        LR7 (owner 2026-11-11): when symbols are still open after the 3 passes and `retry_until` is given (the closing
        flatten: calendar close + 5 min, HK-FLAT-1113), every FLATTEN_RETRY_S seconds their orders are cancelled and the
        close is retried for the full MCF position list until that time; then one more pass (after the close, close_mcf_position uses an extended-hours limit).
        Whatever is still open goes to health.flatten_failed and raises an alert (_notify); the watchdog (act on Primary
        until calendar close + 5 min) acts on health.flatten_failed too."""
        print("flatten time: closing MCF positions")
        if self.dry_run:
            return
        mine = self._flatten_targets()
        try:
            self.broker.cancel_orders_with_prefix(COID_PREFIX)
        except Exception as e:
            print(f"cancel by prefix failed: {e}")
        left = []
        for attempt in range(3):
            left = sorted(mine & set(self.broker.positions()))
            if not left:
                break
            self._close_pass(left, str(attempt + 1))
            self._sleep(3)
        left = sorted(mine & set(self.broker.positions()))
        retries = 0
        if left and retry_until is not None:
            print(f"FLATTEN: {left} still open after 3 passes; retrying every {self.FLATTEN_RETRY_S}s until "
                  f"{retry_until:%H:%M} ET")
            while left and self._broker_now() < retry_until:
                retries += 1
                self._sleep(self.FLATTEN_RETRY_S)
                try:
                    self.broker.cancel_orders_with_prefix(COID_PREFIX)
                except Exception as e:
                    print(f"cancel by prefix failed: {e}")
                mine = self._flatten_targets(mine)        # HK-FLAT-1113: the full MCF position list on every retry
                self._close_pass(sorted(mine & set(self.broker.positions())), f"retry {retries}")
                self._sleep(3)
                left = sorted(mine & set(self.broker.positions()))
                self.health["flatten_retry"] = {"retries": retries, "left": left, "until": str(retry_until)}
            if left:                                     # final pass at/after the close: extended-hours limit closes
                self._close_pass(left, "final")
                self._sleep(3)
                left = sorted(mine & set(self.broker.positions()))
        self.health["flatten_failed"] = left
        if left:
            try:
                pos = self.broker.positions()
            except Exception:
                pos = {}
            for sym in left:                             # HK-FLAT-1113: one line per leftover
                p = pos.get(sym)
                print(f"FLATTEN LEFTOVER {sym}: qty {getattr(p, 'qty', '?')} {getattr(p, 'side', '')} "
                      f"(lot setups: {sorted({l.get('strategy') for l in self.lots.get(sym, {}).values()}) or '-'})")
            print(f"FLATTEN FAILED: still open after 3 passes{f' and {retries} retries' if retries else ''}: {left}")
            self._notify("flatten_failed", f"flatten failed: MCF positions still open: {left}")
        else:
            print("flatten complete: no MCF positions open")

    # ---------------------------------------------------------------- alerts (LR5 / LR7)
    def _notify(self, kind: str, text: str, key: str | None = None):
        """Alert path (owner 2026-11-11; no mid-session emails, owner 2026-10-16): health.alerts in status.json (read by
        the dashboard and the half-hourly glitch check), a GitHub ::error:: annotation on the run, and a push to the
        repository secret MCF_ALERT_WEBHOOK when it is set (JSON {"text"}; nothing is sent while it is unset). Once per
        key per session. Never raises."""
        key = key or f"{kind}:{text}"
        if key in self._alerted:
            return
        self._alerted.add(key)
        acct = (self.cfg or {}).get("account_name", "primary")
        rec = {"at": str(self._now or pd.Timestamp.now(tz=NY)), "kind": kind, "account": acct, "text": text}
        self.health["alerts"] = [*self.health.get("alerts", []), rec][-50:]
        print(f"::error title=MCF {acct} {kind}::{text}", flush=True)
        url = os.environ.get("MCF_ALERT_WEBHOOK")
        if url and not self.dry_run:
            try:
                import urllib.request

                req = urllib.request.Request(url, method="POST", headers={"Content-Type": "application/json"},
                                             data=json.dumps({"text": f"MCF {acct} {kind}: {text}"}).encode())
                urllib.request.urlopen(req, timeout=10).close()
            except Exception as e:
                print(f"alert push failed: {type(e).__name__}")

    # ---------------------------------------------------------------- kill switch (LR4)
    def _kill_check(self, now: pd.Timestamp):
        """LR4 kill switch, checked every poll: the HALT flag (mcf.execution.kill.read_flag: the HALT.json file on the
        mcf-control branch, written by the manual kill.yml workflow; or a local file MCF_HALT_FILE). For this account
        (or "all"): mode "entries" = no new entries for the rest of the session; mode "flatten" = no new entries, and
        cancel + flatten every MCF order/position once (per flag). A read failure keeps the last known flag."""
        from .kill import flag_for, read_flag

        try:
            flags = read_flag(self.kill_git_dir)
        except Exception as e:
            print(f"kill flag read failed ({type(e).__name__}); keeping {self.kill and self.kill.get('mode')}")
            return
        if flags is None:                                 # unreadable: keep the last known state
            return
        f = flag_for(flags, (self.cfg or {}).get("account_name", "primary"))
        if f is None:
            if self.kill is not None:
                print("KILL SWITCH cleared: new entries allowed again")
            self.kill = None
            self.health["kill"] = None
            return
        if self.kill is None or self.kill.get("at") != f.get("at") or self.kill.get("mode") != f.get("mode"):
            self._notify("kill_switch", f"kill switch set: mode {f.get('mode')} (set {f.get('at')} by {f.get('by')})",
                         key=f"kill:{f.get('at')}:{f.get('mode')}")
        self.kill = f
        self.health["kill"] = {**f, "seen": str(now)}
        tag = f"{f.get('at')}:{f.get('mode')}"
        if f.get("mode") == "flatten" and tag not in self._kill_done:
            self._kill_done.add(tag)
            self.flatten_mcf(retry_until=now + pd.Timedelta(minutes=2))
            self.health["kill"]["flattened"] = self.health.get("flatten_failed") or []
            self._sync_open()

    # ---------------------------------------------------------------- broker vs journal positions (LR5)
    SPLIT_RATIOS = (2, 3, 4, 5, 8, 10, 20, 1 / 2, 1 / 3, 1 / 4, 1 / 5, 1 / 8, 1 / 10, 1 / 20)

    def _expected_qty(self) -> dict[str, float]:
        """Signed shares MCF's open lots should hold per symbol (lot quantity, less a partial exit / scale-out)."""
        out: dict[str, float] = {}
        for sym, lots in self.lots.items():
            for lot in lots.values():
                q = lot.get("left")
                if q is None:
                    q = float(lot.get("qty") or 0) - float(lot.get("scaled") or 0)
                out[sym] = out.get(sym, 0.0) + int(lot.get("side") or 0) * float(q)
        return out

    def _check_positions(self, now: pd.Timestamp):
        """LR5 (owner 2026-11-11), every poll on every account: broker quantity per symbol vs the open journal lots.
        A symbol the broker holds with no MCF lot (a phantom, e.g. SOXX in T1X), a quantity that differs from the lots
        (e.g. MTUM's fake 1:4 split on 11-05: 'corporate_action' when the ratio is a split ratio), or the wrong side, is
        flagged once it has persisted live.position_check.persist_polls polls (fills / reconcile lag clear sooner):
        health.position_mismatch, no new entries in that symbol for the rest of the session (mismatch_block), and an
        alert. Nothing is closed automatically: that stays the owner's decision. Symbols with an entry pending are
        skipped. Never raises."""
        if self.dry_run or not self.pos_check:
            return
        try:
            held = self._held_pos or self.broker.positions()
            exp = self._expected_qty()
            found: dict[str, dict] = {}
            for sym in sorted(set(held) | {s for s, q in exp.items() if abs(q) > 1e-9}):
                if sym in self.pending:
                    continue
                p = held.get(sym)
                bq = float(getattr(p, "qty", 0) or 0) if p is not None else 0.0
                side = str(getattr(getattr(p, "side", None), "value", getattr(p, "side", "")) or "").lower()
                if p is not None and side == "short" and bq > 0:
                    bq = -bq
                eq = exp.get(sym, 0.0)
                if abs(bq - eq) < 1e-6:
                    continue
                rec = {"symbol": sym, "broker_qty": bq, "journal_qty": eq,
                       "avg_entry_price": None if p is None else _num(getattr(p, "avg_entry_price", None))}
                if abs(eq) < 1e-9:
                    rec["kind"] = "unknown_symbol"       # held at the broker, no open MCF lot (phantom / not ours)
                elif abs(bq) < 1e-9:
                    rec["kind"] = "missing"              # lots open in the journal, broker flat
                elif (bq > 0) != (eq > 0):
                    rec["kind"] = "side_mismatch"
                else:
                    ratio = bq / eq
                    rec["kind"] = "corporate_action" if any(abs(ratio - k) < 0.02 * k for k in self.SPLIT_RATIOS) \
                        else "qty_mismatch"
                    rec["ratio"] = round(ratio, 4)
                found[sym] = rec
            for sym in list(self._pos_seen):
                if sym not in found or self._pos_seen[sym]["kind"] != found[sym]["kind"]:
                    self._pos_seen.pop(sym)
            flagged = []
            for sym, rec in found.items():
                seen = self._pos_seen.setdefault(sym, {"kind": rec["kind"], "since": str(now), "polls": 0})
                seen["polls"] += 1
                if seen["polls"] >= self.pos_persist:
                    flagged.append({**rec, "since": seen["since"], "polls": seen["polls"]})
                    if sym not in self.mismatch_block:
                        self.mismatch_block.add(sym)
                        self._notify("position_mismatch",
                                     f"{sym}: broker {rec['broker_qty']:g} vs journal lots {rec['journal_qty']:g} "
                                     f"({rec['kind']}); new entries in {sym} blocked; no automatic close",
                                     key=f"pos:{sym}:{rec['kind']}")
            self.health["position_mismatch"] = flagged
            self.health["position_check"] = {"at": str(now), "symbols": len(set(held) | set(exp)),
                                             "blocked": sorted(self.mismatch_block)}
        except Exception as e:
            print(f"position check failed: {type(e).__name__}: {e}")

    def reconcile(self, day):
        """Pair entry/exit fills from Alpaca into closed trades in the journal."""
        if self.dry_run:
            return
        from .reconcile import reconcile_day

        trades = reconcile_day(self.broker, self.journal, self.run_id, day, self.cfg)
        self._fill_px.update(trades.attrs.get("fills") or {})   # W8-DQ: open marks at the entry fill (status only)
        self._note_residuals(trades.attrs.get("residual") or {})
        self._excursions(trades)
        self.journal.add_trades(self.run_id, trades)
        self._release_closed_lots()
        if len(trades):
            today = trades[trades["date"] == str(day)].copy()   # late-recovered trades of earlier sessions don't count
            rc = cost_r(today) if len(today) else pd.Series(dtype=float)
            rs = rc if self.cost_r_stops else today["r_multiple"].astype(float)   # LR3 basis (see restore)
            self.risk.state.realized_r += float(rs.sum())
            self.risk.state.realized_cost_r += float(rc.sum())
            if "strategy" in today.columns and len(today):
                by = self.risk.state.realized_r_by_strategy
                byc = self.risk.state.realized_cost_r_by_strategy
                today["_rs"], today["_rc"] = rs, rc
                order = today.sort_values("exit_time", kind="stable") if "exit_time" in today.columns else today
                for k, v, vc in zip(order["strategy"], order["_rs"], order["_rc"]):   # trade by trade, in exit order:
                    by[str(k)] = by.get(str(k), 0.0) + float(v)
                    byc[str(k)] = byc.get(str(k), 0.0) + float(vc)
                    self.risk.latch_setup_losses({str(k): by[str(k)]})   # LL-LATCH: touching the limit latches
            print(f"reconciled {len(trades)} trades for {day}")
        if getattr(getattr(self, "shock", None), "enabled", False):
            self._shock_after_reconcile()

    def _note_residuals(self, residual: dict):
        """Status only: lots still open after a partial exit (e.g. a target leg that filled part of the lot and keeps
        working for the rest). They hold shares, so they stay open lots (lot cap unchanged); health.partial_lots
        shows how much of each is left (2026-10-15: SYNA 2 of 7, XRT 1 of 10 held for hours)."""
        out = []
        for sym, lots in self.lots.items():
            for lot in lots.values():
                r = residual.get(str(lot.get("order_id")))
                lot["left"] = r["left"] if r else None
                lot["orig_qty"] = r["qty"] if r else None     # after a scale-out: what the scale-out left
                if r:
                    out.append({"symbol": sym, "strategy": lot.get("strategy"), "left": r["left"], "qty": r["qty"],
                                **({"scaled_out": r["scaled"]} if r.get("scaled") else {})})
        self.health["partial_lots"] = out

    def _release_closed_lots(self):
        """A lot is released once reconcile has paired its exit (journal order closed) or found it never filled.
        Reconcile closes a lot's order only when the lot is flat at the broker: none of its own legs is still working
        and its whole filled quantity is accounted for by its own fills (legs, moved-stop replacements, -x exit) plus
        genuine flatten closes - never by a sibling lot's fill (2026-10-13 mispairing)."""
        if not self.lots:
            return
        try:
            open_ids = set(self.journal.open_orders(self.run_id).broker_order_id.astype(str))
        except Exception as e:
            print(f"lot release skipped: {e}")
            return
        changed = False
        for sym in list(self.lots):
            for lot_id, lot in list(self.lots[sym].items()):
                if lot.get("order_id") is not None and str(lot["order_id"]) not in open_ids:
                    self.lots[sym].pop(lot_id)
                    changed = True
            if not self.lots[sym]:
                self.lots.pop(sym)
        if changed:
            self._sync_open()

    def _excursions(self, trades: pd.DataFrame):
        """MFE / MAE in R for each journaled trade (one row per lot), from the 1-minute bars between its entry and exit."""
        for i, r in trades.iterrows() if len(trades) else []:
            try:
                b = self.bars.get(r["symbol"])
                risk = abs(float(r["entry"]) - float(r["stop"]))
                if b is None or b.empty or not risk or np.isnan(risk):
                    continue
                t0 = pd.Timestamp(r["entry_time"]).tz_convert(NY).floor("1min")
                seg = b[(b.index >= t0) & (b.index <= pd.Timestamp(r["exit_time"]).tz_convert(NY))]
                if seg.empty:
                    continue
                side, e = int(r["side"]), float(r["entry"])
                hi, lo = float(seg["high"].max()), float(seg["low"].min())
                trades.at[i, "mfe_r"] = side * ((hi if side == 1 else lo) - e) / risk
                trades.at[i, "mae_r"] = side * ((lo if side == 1 else hi) - e) / risk
            except Exception:
                continue

    def what_if(self, day):
        """Simulate every signal NOT taken (shadow / skipped) on the full day's bars, with backtest costs,
        so the dashboard can show what each rule and skip reason cost or saved."""
        sig = self.journal.signals(self.run_id, str(day))
        sig = sig[~sig.status.isin(["submitted"])] if len(sig) else sig
        if not len(sig):
            return
        from ..strategies.base import Signal

        costs, flat = Costs.from_cfg(self.cfg["costs"]), t(self.cfg["session"]["flatten_by"])
        rows = []
        for r in sig.itertuples():
            bars = self.bars.get(r.symbol)
            if bars is None or bars.empty:
                continue
            s = Signal(r.symbol, r.strategy, int(r.side), int(r.bar_index), float(r.stop),
                       None if pd.isna(r.target) else float(r.target), r.entry_type,
                       None if pd.isna(r.entry_price) else float(r.entry_price))
            tr = simulate(s, bars, flat, costs)
            if tr is not None:
                d = tr.__dict__.copy()
                d["meta"] = f"status={r.status};why={r.reason}"
                rows.append(d)
        if rows:
            wid = self.journal.get_or_create_run("whatif", "MCF what-if (signals not taken)")
            self.journal.add_trades(wid, pd.DataFrame(rows))
            print(f"what-if: simulated {len(rows)} signals not taken")

    # ---------------------------------------------------------------- poll input log (live.log_poll_inputs)
    def _log_poll(self, now: pd.Timestamp, bars: dict, stale: bool):
        """Buffer one compact record of this poll's inputs (see poll_record). Errors are printed, never raised."""
        t0 = _time.perf_counter()
        try:
            rec = poll_record(now, bars, self.watchlist, self.health, stale, self._poll_log_ms)
            try:   # intraday tracker: its own guard, so a snapshot error never drops the poll record either
                rec["mtm"] = self._mtm_snapshot(bars)
            except Exception as e:
                rec["mtm_err"] = type(e).__name__
            if self._poll_buf_since is None:
                self._poll_buf_since = _time.time()
            self._poll_buf.append(json.dumps(rec, separators=(",", ":")))
        except Exception as e:
            print(f"poll log failed: {type(e).__name__}: {e}")
        self._poll_log_ms = round((_time.perf_counter() - t0) * 1000, 2)

    def _mtm_restore(self):
        """Lot entry/stop of lots this process did not enter (restart), from today's journal signals, read once."""
        if not self._mtm_restored:
            self._mtm_restored = True
            try:
                sig = self.journal.signals(self.run_id, str(self.today or (self._now.date() if self._now else "")))
                for r in sig.itertuples():
                    if r.status in ("submitted", "dry_run"):
                        coid = _info(getattr(r, "info", None)).get("coid")
                        if coid and coid not in self._mtm_lot:
                            self._mtm_lot[coid] = (float(r.ref_price), float(r.stop))
            except Exception as e:
                print(f"mtm restore skipped: {type(e).__name__}")

    def _open_marks(self, bars: dict) -> float:
        """LR3: R after costs of the open lots, marked at the last completed bar: side x (last - entry) / |entry - stop|
        x share still held, less a market exit (max($0.01, 1 bp x last) per share, costs.live_model) per lot. Lots
        without a bar or a stop count 0. Sets risk.state.open_r. Never raises.
        LATCH-OPEN (risk.state.open_r_by_strategy only, read only when risk.latch_counts_open is on): a lot still held but
        without a mark this poll keeps its last mark (like SHOCK-V); a setup is unmarked only when such a lot never had
        one (inspector 11-27 #15). open_r (the LR3 halt) is unchanged: unmarked lots still count 0 there."""
        try:
            self._mtm_restore()
            m = (self.cfg.get("costs") or {}).get("live_model") or {}
            mmin, mbps = float(m.get("market_exit_min_per_share", 0.01)), float(m.get("market_exit_bps", 1.0))
            tot = 0.0
            by: dict[str, float] = {}                 # Friday switches: per-setup marks / unmarked setups (state only)
            unmarked: set[str] = set()
            marks: dict[str, float] = {}              # coid -> mark (SHOCK-V carry of lots gone before reconcile)
            # coid -> last real mark (LATCH-OPEN carry, state only). In memory only: after a restart held lots
            # are "unmarked" (closed R only, the pre-carry behaviour) until their next fresh mark.
            prev = self.__dict__.get("_latch_last") or {}
            carried = 0

            def _miss(coid, lot):
                nonlocal carried
                k = str(lot.get("strategy"))
                if str(coid) in prev:                 # held, no mark this poll: keep its last mark
                    by[k] = by.get(k, 0.0) + prev[str(coid)]
                    carried += 1
                else:
                    unmarked.add(k)

            for sym, lots in self.lots.items():
                b = bars.get(sym)
                if b is None or not len(b):
                    for coid, lot in lots.items():
                        _miss(coid, lot)
                    continue
                last = float(b["close"].iloc[-1])
                for coid, lot in lots.items():
                    entry, stop = self._mtm_lot.get(coid, (None, None))
                    entry = self._fill_px.get(str(lot.get("order_id"))) or entry
                    if entry is None or stop is None or not abs(float(entry) - float(stop)) > 0:
                        _miss(coid, lot)
                        continue
                    left, orig = lot.get("left"), lot.get("orig_qty")
                    frac = (float(left) / float(orig)) if left is not None and orig else 1.0
                    rps = abs(float(entry) - float(stop))
                    side = int(lot.get("side") or 0)
                    r = (side * (last - float(entry)) - max(mmin, mbps * last / 1e4)) / rps * frac
                    tot += r
                    k = str(lot.get("strategy"))
                    by[k] = by.get(k, 0.0) + r
                    marks[str(coid)] = r
            self.risk.state.open_r = tot
            self.risk.state.open_r_by_strategy = by
            self.risk.state.unmarked_setups = unmarked
            self.risk.state.open_marks_ok = True
            self._lot_marks = marks
            live = {str(c) for lots in self.lots.values() for c in lots}
            self._latch_last = {c: m for c, m in {**prev, **marks}.items() if c in live}
            self.risk.state.carried_marks = carried
            self.risk.state.carried_marks_total += carried
        except Exception as e:
            self.risk.state.open_marks_ok = False     # LATCH-OPEN / HS-SCALE then count closed R only
            print(f"open marks failed: {type(e).__name__}: {e}")
        return self.risk.state.open_r

    # ---------------------------------------------------------------- Friday 11-27 switches (all OFF by default)
    def _shock_poll(self, now: pd.Timestamp, stale: bool):
        """SHOCK-V: one sample of the account's closed + open R per poll (skipped when the data is stale or the marking
        pass failed). On a fire: no new entries for the rest of the session (sticky; restored after a restart from the
        journaled skip reason) + alert. Never flattens. Never raises."""
        try:
            st = self.risk.state
            ok = not stale and st.open_marks_ok
            val = self._shock_value() if ok else None
            x = self.risk.scaled.level()[0] if self.risk.scaled.enabled else None
            rec = self.shock.update(now, val, x)
            if rec is not None:
                if not st.halted:
                    st.halt_reason = "shock-v failsafe"
                st.halted = True
                print(f"SHOCK-V fired: {rec} - no new entries for the session (open lots keep their exits)")
                self._notify("shock-v", f"SHOCK-V glitch failsafe fired ({rec['rule']}: R {rec['r']:+.1f}, fall "
                             f"{max(rec['drop_v1'], rec['drop_v2']):.1f}R); no new entries for the session, nothing "
                             f"flattened", key="shock-v")
        except Exception as e:
            print(f"SHOCK-V check failed: {type(e).__name__}: {e} (no effect on trading)")

    def _shock_value(self) -> float:
        """Account closed + open R for SHOCK-V, with two corrections so a sample never jumps for bookkeeping reasons:
        - a lot still held but without a mark this poll (no bar) keeps its last mark (open_r counts it 0);
        - a lot that left self.lots before its exit is booked in closed R (_sync_open drops it once flat at the broker,
          reconcile books it every status_every_min) is carried at its last mark until reconcile has PAIRED its exit
          (its journal order closed: _shock_after_reconcile). A carried lot that is back in self.lots leaves the carry."""
        st = self.risk.state
        cur = self.__dict__.get("_lot_marks") or {}
        live = {str(c): lot for lots in self.lots.values() for c, lot in lots.items()}
        last = self.__dict__.setdefault("_shock_last", {})        # coid -> (last mark, order_id), lots in self.lots
        carry = self.__dict__.setdefault("_shock_carry", {})      # coid -> (last mark, order_id), gone, exit not booked
        for c, r in cur.items():
            last[c] = (float(r), live.get(c, {}).get("order_id"))
        for c in [c for c in last if c not in live]:
            carry[c] = last.pop(c)
        for c in [c for c in carry if c in live]:
            last[c] = carry.pop(c)
        held = sum(last[c][0] for c in live if c not in cur and c in last)
        return float(st.realized_r) + float(st.open_r) + held + sum(m for m, _ in carry.values())

    def _shock_after_reconcile(self):
        """SHOCK-V: after reconcile, lots gone from self.lots whose journal order is closed (exit paired, so in closed R,
        or never filled) leave the carry; gone lots still open in the journal stay carried. Journal unreadable: keep."""
        try:
            open_ids = set(self.journal.open_orders(self.run_id).broker_order_id.astype(str))
        except Exception as e:
            print(f"SHOCK-V carry kept: {type(e).__name__}")
            return
        live = {str(c) for lots in self.lots.values() for c in lots}
        last = self.__dict__.setdefault("_shock_last", {})
        carry = self.__dict__.setdefault("_shock_carry", {})
        for c in [c for c in last if c not in live]:
            carry[c] = last.pop(c)
        for c, (_, oid) in list(carry.items()):
            if oid is None or str(oid) not in open_ids:
                carry.pop(c)

    def _netbeta_lots(self):
        """(symbol, side, entry, stop, frac) of every open / pending lot, entry = the parent fill when known."""
        for sym, lots in self.lots.items():
            for coid, lot in lots.items():
                entry, stop = self._mtm_lot.get(coid, (None, None))
                entry = self._fill_px.get(str(lot.get("order_id"))) or entry
                left, orig = lot.get("left"), lot.get("orig_qty")
                frac = (float(left) / float(orig)) if left is not None and orig else 1.0
                yield sym, int(lot.get("side") or 0), entry, stop, frac

    def _netbeta_tag(self, sig, info: dict, px: float):
        """B8 shadow: tags the entry it WOULD block (info.netbeta_shadow, journaled with the signal) and counts it in
        status. Never blocks, never raises."""
        try:
            nb, skipped = self.netbeta.net(self._netbeta_lots())
            self.netbeta.evaluated += 1
            block = self.netbeta.judge(int(sig.side), nb)
            self.netbeta.last = {"at": str(self._now), "setup": sig.strategy, "symbol": sig.symbol,
                                 "side": int(sig.side), "nb": round(nb, 3), "would_block": bool(block),
                                 "unpriced_lots": skipped}
            if block:
                self.netbeta.would_block += 1
                self.netbeta.by_setup[sig.strategy] = self.netbeta.by_setup.get(sig.strategy, 0) + 1
                info["netbeta_shadow"] = {"nb": round(nb, 3), "budget": self.netbeta.budget, "would_block": True,
                                          "unpriced_lots": skipped}
        except Exception as e:
            print(f"B8 shadow failed: {type(e).__name__}: {e} (no effect on trading)")

    def _spreadfloor_tag(self, sig, info: dict, px: float, bracket_stop=None):
        """SPREADFLOOR shadow logger (mcf/execution/spreadfloor.py): tags the entry with its decision-time quoted spread,
        stop distance in spreads / bp / cents and whether a 6- / 8-spread floor WOULD have skipped it. Log only: runs
        after sizing, nothing reads it, never blocks, never raises. live.spreadfloor_log: false switches it off.
        bracket_stop: the broker order's stop when it differs from the journal stop (AV50 tight stop): logged as
        `bracket` alongside, the main fields stay on the journal stop."""
        try:
            if not self.live.get("spreadfloor_log", True):
                return
            from . import spreadfloor as _sf

            tag = _sf.fields(info.get("bid"), info.get("ask"), px, sig.stop)   # journal stop (the R basis)
            if bracket_stop is not None and bracket_stop != sig.stop and tag.get("quote"):   # AV50 tight bracket stop
                tag["bracket"] = _sf.fields(info.get("bid"), info.get("ask"), px, bracket_stop)
            info[_sf.KEY] = tag
        except Exception as e:
            print(f"spreadfloor log failed: {type(e).__name__}: {e} (no effect on trading)")

    def _safety_status(self) -> dict:
        try:
            d = self.risk.safety_status()
            d["shock_v"] = self.shock.status()
            d["netbeta_shadow"] = self.netbeta.status()
            return d
        except Exception as e:
            return {"error": type(e).__name__}

    def _mtm_snapshot(self, bars: dict) -> dict:
        """The poll's marked-to-market snapshot (see mtm_snapshot). Lot entry/stop of lots this process did not enter
        (restart) come from today's journal signals, read once. Reads state only; changes nothing the runner uses."""
        self._mtm_restore()
        st = self.risk.state
        # LR2: rr / rs are R after costs (the loss-stop basis is in status health.risk_state)
        return mtm_snapshot(self.lots, self._mtm_lot, bars, st.realized_cost_r, st.realized_cost_r_by_strategy,
                            self._fill_px)

    def flush_poll_log(self, now: pd.Timestamp | None = None, force: bool = False) -> str | None:
        """Write the buffered poll records as one new gzip chunk <poll_log_dir>/<date>/<HHMMSS>.jsonl.gz (each chunk is
        written once, so the state branch grows by the compressed size only). Flushed every poll_log_flush_min minutes
        and at handover / close. Returns the chunk path or None. Never raises."""
        if not self.poll_log_dir or not self._poll_buf:
            return None
        if not force and self._poll_buf_since is not None and \
                _time.time() - self._poll_buf_since < self.poll_log_flush_min * 60:
            return None
        try:
            import gzip

            now = pd.Timestamp(now if now is not None else self._now or pd.Timestamp.now(tz=NY))
            d = os.path.join(self.poll_log_dir, str(now.date()))
            os.makedirs(d, exist_ok=True)
            path = os.path.join(d, f"{now:%H%M%S}.jsonl.gz")
            k = 1
            while os.path.exists(path):                       # never rewrite a chunk that may be pushed already
                path = os.path.join(d, f"{now:%H%M%S}-{k}.jsonl.gz")
                k += 1
            with gzip.open(path + ".tmp", "wt", compresslevel=9) as f:
                f.write("\n".join(self._poll_buf) + "\n")
            os.replace(path + ".tmp", path)
            self._poll_buf, self._poll_buf_since = [], None
            return path
        except Exception as e:
            print(f"poll log flush failed: {type(e).__name__}: {e}")
            return None

    def write_status(self, now, phase):
        self.flush_poll_log(now, force=phase in ("closed", "handover"))
        self.flush_quote_log(now, force=phase in ("closed", "handover"))
        rs = self.risk.state      # visibility only (status health): the day's latches and counters a successor restores
        self.health["risk_state"] = {"halted": bool(rs.halted), "setup_stopped": sorted(rs.setup_stopped),
                                     "trades_today": int(rs.trades_today), "realized_r": round(float(rs.realized_r), 3),
                                     # LR3: what the loss stops count, and R after costs for display
                                     "r_basis": "R after costs" if self.cost_r_stops else "raw R",
                                     "open_r": round(float(rs.open_r), 3), "halt_counts_open": bool(self.risk.include_open),
                                     "realized_r_after_costs": round(float(rs.realized_cost_r), 3),
                                     # Friday 11-27 switches (all off by default): each one's state
                                     "safety": self._safety_status()}
        if not (self.status_path or self.on_status):
            return
        from ..report.live_status import build_status

        st = build_status(self, now, phase)
        if self.status_path:
            tmp = self.status_path + ".tmp"
            with open(tmp, "w") as f:
                json.dump(st, f, default=str, separators=(",", ":"))
            os.replace(tmp, self.status_path)
        if self.on_status:
            self.on_status(st)


def poll_record(now: pd.Timestamp, bars: dict, watchlist, health: dict, stale: bool, log_ms: float = 0.0) -> dict:
    """One poll's inputs, compactly (live.log_poll_inputs). Keys:
      t      poll time (ET, HH:MM:SS); ms = the fetch's wall time (ms); lms = the previous record's logging time (ms)
      n      watchlist size; got = symbols with at least one completed bar; fresh = symbols whose latest completed bar is
             the last completed minute (lm, HH:MM); exp = minutes 09:30..lm (a symbol trading every minute has exp bars)
      late   {"HHMM": [symbols]} symbols whose latest bar is older than lm, by that bar's minute
      miss   {"k": [symbols]} symbols holding exp - k bars (k > 0: minutes without a bar; only k != 0 listed)
      none   watchlist symbols without any bar (at most 50 listed; none_n = the count)
      stale  the runner's data-stale verdict this poll
    Everything a replay needs to rebuild each symbol's bar count (lab setups evaluate when a 5-minute bucket completes) and the
    data gaps the live runner saw."""
    cut = pd.Timestamp(now).floor("1min")
    lm = cut - pd.Timedelta(minutes=1)
    open_ = pd.Timestamp(f"{cut.date()} 09:30", tz=cut.tz)
    exp = max(0, int((lm - open_).total_seconds() // 60) + 1)
    late: dict[str, list] = {}
    miss: dict[str, list] = {}
    got = fresh = 0
    for s, b in bars.items():
        n = len(b) if b is not None else 0
        if not n:
            continue
        got += 1
        last = b.index[-1]
        if last >= lm:
            fresh += 1
        else:
            late.setdefault(f"{last:%H%M}", []).append(s)
        if n != exp:
            miss.setdefault(str(exp - n), []).append(s)
    none = sorted(set(watchlist) - {s for s, b in bars.items() if b is not None and len(b)})
    return {"t": f"{pd.Timestamp(now):%H:%M:%S}", "ms": round(float(health.get("last_poll_s") or 0) * 1000),
            "lms": log_ms, "n": len(watchlist), "got": got, "fresh": fresh, "lm": f"{lm:%H:%M}", "exp": exp,
            "late": late, "miss": miss, "none_n": len(none), "none": none[:50], "stale": bool(stale)}


MTM_INDEX = ("SPY", "QQQ", "IWM")


def mtm_snapshot(lots: dict, lot_info: dict, bars: dict, realized_r: float, realized_by: dict | None = None,
                 fill_px: dict | None = None) -> dict:
    """Compact marked-to-market snapshot of one account at one poll (intraday tracker, owner 2026-11-05). Only data the
    runner already holds: its lots, the completed 1-minute bars it fetched, the reconciled realized R. Keys:
      rr    realized R today (risk.state.realized_r: reconciled closed trades, costs as the journal books them)
      rs    realized R by setup (non-zero only)
      pos   open lots [symbol, setup, side, entry, last, uR, frac]: entry = the parent fill when the runner knows it, else
            the signal's reference price; uR = side x (last - entry) / |entry - initial stop| x frac (no costs), frac = the
            share of the lot still held after a partial exit (1 = all); last/uR null without a bar or a stop
      ur    sum of uR; nl / ns = open long / short lots; net / gross = signed / gross notional $ (last x shares held)
      idx   {"SPY": [last, % from the 09:30 open]} for SPY/QQQ/IWM when the runner fetched their bars (watchlist), else null
    Lots still pending a fill are counted as open (seconds)."""
    fill_px = fill_px or {}
    pos, ur, nl, ns, net, gross = [], 0.0, 0, 0, 0.0, 0.0
    for sym in sorted(lots):
        b = bars.get(sym)
        last = float(b["close"].iloc[-1]) if b is not None and len(b) else None
        for coid, lot in lots[sym].items():
            side = int(lot.get("side") or 0)
            entry, stop = lot_info.get(coid, (None, None))
            entry = fill_px.get(str(lot.get("order_id"))) or entry
            qty = float(lot.get("qty") or 0)
            left, orig = lot.get("left"), lot.get("orig_qty")
            frac = (float(left) / float(orig)) if left is not None and orig else 1.0
            r = None
            if last is not None and entry is not None and stop is not None and abs(float(entry) - float(stop)) > 0:
                r = side * (last - float(entry)) / abs(float(entry) - float(stop)) * frac
                ur += r
            if last is not None:
                net += side * last * qty * frac
                gross += last * qty * frac
            nl += side == 1
            ns += side == -1
            pos.append([sym, lot.get("strategy"), side, None if entry is None else round(float(entry), 4),
                        None if last is None else round(last, 4), None if r is None else round(r, 3), round(frac, 3)])
    idx = {}
    for s in MTM_INDEX:
        b = bars.get(s)
        if b is None or not len(b):
            idx[s] = None
            continue
        last = float(b["close"].iloc[-1])
        first = b.index[0]
        o = float(b["open"].iloc[0]) if f"{first:%H%M}" == "0930" else None
        idx[s] = [round(last, 4), None if not o else round((last / o - 1) * 100, 3)]
    return {"rr": round(float(realized_r or 0), 3),
            "rs": {k: round(float(v), 3) for k, v in (realized_by or {}).items() if round(float(v), 3)},
            "ur": round(ur, 3), "pos": pos, "nl": int(nl), "ns": int(ns), "net": round(net), "gross": round(gross),
            "idx": idx}


def read_poll_log(poll_dir: str, day: str) -> list[dict]:
    """Every poll record of `day` from its chunks (<poll_dir>/<day>/*.jsonl.gz), in poll order."""
    import glob
    import gzip

    out = []
    for p in sorted(glob.glob(os.path.join(poll_dir, str(day), "*.jsonl.gz"))):
        with gzip.open(p, "rt") as f:
            out += [json.loads(line) for line in f if line.strip()]
    return sorted(out, key=lambda r: r["t"])
