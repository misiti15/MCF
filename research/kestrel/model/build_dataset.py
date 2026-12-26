"""Kestrel-M v0 dataset: one row per Live closed lot (every account incl. Graveyard, run 1), LR8 R after costs,
with POINT-IN-TIME features only (everything computed from data stamped strictly before the entry minute).

    python research/kestrel/model/build_dataset.py <journal dir> <bar cache dir> <out.parquet> [last_date]

<journal dir> holds <branch>.db for every account (mcf-data = journal.db), extracted read-only with
`git show origin/<branch>:journal.db`. <bar cache dir> receives Alpaca SIP bars (GET only; keys read from the
environment, never printed): daily bars per symbol and 5-minute RTH bars per (symbol, trade date).
Educational only - not financial advice. Research only: no orders, nothing on the trading path.
"""
from __future__ import annotations

import json
import os
import sqlite3
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, ".")
from mcf.config import load_config  # noqa: E402
from mcf.costs import cost_r_lr8  # noqa: E402
from mcf.research.shadow_calib import BRANCHES, family_of  # noqa: E402

LOCK_START, LOCK_END = "2024-11-01", "2025-02-28"  # never read
ET = "America/New_York"


# ---------------------------------------------------------------- trades
def load_trades(jdir: Path, last: str) -> pd.DataFrame:
    cfg, parts = load_config(), []
    for acct, br in BRANCHES.items():
        p = jdir / ("journal.db" if br == "mcf-data" else f"{br}.db")
        con = sqlite3.connect(str(p))
        x = pd.read_sql(
            "SELECT t.id, strategy, symbol, side, date, signal_time, entry_time, exit_time, entry, stop, target, exit, "
            "exit_reason, shares, pnl, pnl_adj, r_multiple, t.broker_order_id FROM trades t JOIN runs r ON r.id = t.run_id "
            "WHERE t.run_id = 1 AND r.kind = 'paper' AND exit_time IS NOT NULL", con)
        # LEAK FIX (v0 audit): trades.meta is rewritten at some exits (target fills lose the entry quote), so the
        # decision-time quote is taken from the SIGNALS row of the same broker order, written at the decision.
        s = pd.read_sql("SELECT broker_order_id, info AS meta FROM signals WHERE run_id = 1 AND status = 'submitted' "
                        "AND broker_order_id IS NOT NULL", con).drop_duplicates("broker_order_id")
        x = x.merge(s, on="broker_order_id", how="left")
        con.close()
        x["acct"] = acct
        parts.append(x)
    T = pd.concat(parts, ignore_index=True)
    T["entry_time"] = pd.to_datetime(T["entry_time"], utc=True, format="mixed").dt.tz_convert(ET)
    T["exit_time"] = pd.to_datetime(T["exit_time"], utc=True, format="mixed").dt.tz_convert(ET)
    T["date"] = T["entry_time"].dt.strftime("%Y-%m-%d")
    T = T[T.date <= last]
    T["r"] = cost_r_lr8(T, cfg).astype(float)
    T = T[T.r.notna() & np.isfinite(T.r)]
    # identical signals journaled by more than one account count once (same convention as DECAY-1222)
    T["k"] = T.strategy + "|" + T.symbol + "|" + T.date + "|" + T.entry_time.dt.strftime("%H:%M")
    order = {a: i for i, a in enumerate(BRANCHES)}
    T = T.sort_values("acct", key=lambda s: s.map(order), kind="mergesort").drop_duplicates("k")
    return T.sort_values("entry_time").reset_index(drop=True)


def meta_feats(T: pd.DataFrame) -> pd.DataFrame:
    def parse(m):
        try:
            return json.loads(str(m))
        except Exception:  # noqa: BLE001
            return {}
    M = T["meta"].map(parse)
    T["spread_bps"] = M.map(lambda d: d.get("spread_bps")).astype(float)
    T["stop_cost_r"] = M.map(lambda d: d.get("stop_cost_r")).astype(float)
    T["quote_dev_pct"] = M.map(lambda d: d.get("quote_dev_pct")).astype(float)
    return T


def journal_feats(T: pd.DataFrame) -> pd.DataFrame:
    T["side"] = T["side"].astype(int)
    t = T["entry_time"]
    T["mins_from_open"] = (t.dt.hour * 60 + t.dt.minute) - (9 * 60 + 30)
    T["stop_pct"] = (T["entry"] - T["stop"]).abs() / T["entry"] * 100
    T["tgt_r"] = ((T["target"] - T["entry"]).abs() / (T["entry"] - T["stop"]).abs()).where(T["target"].notna())
    T["log_price"] = np.log(T["entry"].clip(lower=0.5))
    T["family"] = T["strategy"].map(family_of)
    # session pile-up: lots of ANY setup already entered today before this one (point in time)
    T["day_lots_before"] = T.groupby("date").cumcount()
    T["setup_lots_today_before"] = T.groupby(["date", "strategy"]).cumcount()
    T["sym_lots_today_before"] = T.groupby(["date", "symbol"]).cumcount()
    return T


def setup_form(T: pd.DataFrame) -> pd.DataFrame:
    """Running record of the setup (and family) using only lots CLOSED before this lot's entry time."""
    out_n, out_avg, out_last10, fam_n, fam_avg = [], [], [], [], []
    by_setup: dict[str, list] = {}
    by_fam: dict[str, list] = {}
    closed = T[["strategy", "family", "exit_time", "r"]].sort_values("exit_time")
    ce = closed["exit_time"].dt.tz_convert("UTC").dt.tz_localize(None).values
    cs, cf, cr = closed["strategy"].values, closed["family"].values, closed["r"].values
    te = T["entry_time"].dt.tz_convert("UTC").dt.tz_localize(None).values
    ci = 0
    for j, (st, fm) in enumerate(zip(T["strategy"].values, T["family"].values)):
        while ci < len(closed) and ce[ci] < te[j]:
            by_setup.setdefault(cs[ci], []).append(cr[ci])
            by_fam.setdefault(cf[ci], []).append(cr[ci])
            ci += 1
        s = by_setup.get(st, [])
        f = by_fam.get(fm, [])
        out_n.append(len(s))
        out_avg.append(np.mean(s) if s else np.nan)
        out_last10.append(np.mean(s[-10:]) if s else np.nan)
        fam_n.append(len(f))
        fam_avg.append(np.mean(f) if f else np.nan)
    T["setup_n_prior"] = out_n
    T["setup_avg_prior"] = out_avg
    T["setup_last10_prior"] = out_last10
    n = T["setup_n_prior"].astype(float)
    # shrunk estimate, C3-BAR2 form: n/(n+150)*avg + 150/(n+150)*(-0.10)
    T["setup_shrunk_prior"] = (n / (n + 150)) * T["setup_avg_prior"].fillna(-0.10) + (150 / (n + 150)) * -0.10
    T["fam_n_prior"] = fam_n
    T["fam_avg_prior"] = fam_avg
    return T


# ---------------------------------------------------------------- bars (Alpaca GET only)
def _client():
    from alpaca.data.historical import StockHistoricalDataClient
    return StockHistoricalDataClient(os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"])


def _get(client, syms, tf, start, end):
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.requests import StockBarsRequest
    req = StockBarsRequest(symbol_or_symbols=list(syms), timeframe=tf, start=start, end=end,
                           adjustment=Adjustment.SPLIT, feed=DataFeed.SIP)
    for k in range(4):
        try:
            df = client.get_stock_bars(req).df
            return df.reset_index() if len(df) else pd.DataFrame()
        except Exception as e:  # noqa: BLE001
            msg = str(e)[:120]
            time.sleep(3 * (k + 1))
    print("fetch failed", tf, start, len(syms), msg, flush=True)
    return pd.DataFrame()


def fetch_daily(cache: Path, syms: list[str], start: str, end: str) -> pd.DataFrame:
    p = cache / "daily.parquet"
    if p.exists():
        return pd.read_parquet(p)
    from alpaca.data.timeframe import TimeFrame
    c, parts = _client(), []
    for i in range(0, len(syms), 200):
        parts.append(_get(c, syms[i:i + 200], TimeFrame.Day, pd.Timestamp(start, tz=ET), pd.Timestamp(end, tz=ET)))
    D = pd.concat(parts, ignore_index=True)
    D["date"] = pd.to_datetime(D["timestamp"]).dt.tz_convert(ET).dt.strftime("%Y-%m-%d")
    D = D[["symbol", "date", "open", "high", "low", "close", "volume"]]
    D.to_parquet(p)
    return D


def fetch_intraday(cache: Path, pairs: pd.DataFrame) -> pd.DataFrame:
    """5-minute bars 09:30-16:00 for every (symbol, date) that has a Live lot (+ SPY every date)."""
    p = cache / "m5.parquet"
    if p.exists():
        return pd.read_parquet(p)
    from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
    c, parts = _client(), []
    tf = TimeFrame(5, TimeFrameUnit.Minute)
    for d, g in pairs.groupby("date"):
        syms = sorted(set(g.symbol) | {"SPY"})
        s, e = pd.Timestamp(f"{d} 09:30", tz=ET), pd.Timestamp(f"{d} 16:00", tz=ET)
        for i in range(0, len(syms), 150):
            x = _get(c, syms[i:i + 150], tf, s, e)
            if len(x):
                parts.append(x[["symbol", "timestamp", "open", "high", "low", "close", "volume", "vwap"]])
        print("m5", d, len(syms), flush=True)
    B = pd.concat(parts, ignore_index=True)
    B["timestamp"] = pd.to_datetime(B["timestamp"]).dt.tz_convert(ET)
    B["date"] = B["timestamp"].dt.strftime("%Y-%m-%d")
    for k in ("open", "high", "low", "close", "vwap"):
        B[k] = B[k].astype("float32")
    B.to_parquet(p)
    return B


# ---------------------------------------------------------------- market features
def daily_feats(T: pd.DataFrame, D: pd.DataFrame) -> pd.DataFrame:
    D = D.sort_values(["symbol", "date"]).copy()
    g = D.groupby("symbol")
    D["prev_close"] = g["close"].shift(1)
    tr = np.maximum(D["high"] - D["low"], np.maximum((D["high"] - D["prev_close"]).abs(),
                                                      (D["low"] - D["prev_close"]).abs()))
    D["tr"] = tr
    # everything below uses ONLY prior days (shift 1): known before today's open
    D["atr14_prior"] = g["tr"].transform(lambda s: s.shift(1).rolling(14, min_periods=5).mean())
    D["dvol"] = D["close"] * D["volume"]
    D["adv20_prior"] = g["dvol"].transform(lambda s: s.shift(1).rolling(20, min_periods=5).mean())
    D["vol20_prior"] = g["volume"].transform(lambda s: s.shift(1).rolling(20, min_periods=5).mean())
    D["ret5d_prior"] = g["close"].transform(lambda s: s.shift(1) / s.shift(6) - 1)
    D["gap_pct"] = (D["open"] / D["prev_close"] - 1) * 100  # today's open: known from 09:30
    D["atr_pct_prior"] = D["atr14_prior"] / D["prev_close"] * 100
    keep = ["symbol", "date", "prev_close", "atr_pct_prior", "adv20_prior", "vol20_prior", "ret5d_prior", "gap_pct"]
    T = T.merge(D[keep], on=["symbol", "date"], how="left")
    T["gap_atr"] = T["gap_pct"] / T["atr_pct_prior"]
    T["log_adv"] = np.log10(T["adv20_prior"].clip(lower=1e5))
    T["stop_atr"] = T["stop_pct"] / T["atr_pct_prior"]
    T["ret5d_prior"] = T["ret5d_prior"] * 100
    return T


def intraday_feats(T: pd.DataFrame, B: pd.DataFrame) -> pd.DataFrame:
    """Use only 5-min bars that CLOSED at or before the entry minute (bar start + 5 min <= entry time)."""
    B = B.sort_values(["symbol", "timestamp"])
    B["end"] = B["timestamp"] + pd.Timedelta(minutes=5)
    B["pv"] = B["vwap"].astype(float) * B["volume"]
    g = B.groupby(["symbol", "date"])
    B["cum_v"] = g["volume"].cumsum()
    B["cum_pv"] = g["pv"].cumsum()
    B["day_open"] = g["open"].transform("first")
    B["day_hi"] = g["high"].cummax()
    B["day_lo"] = g["low"].cummin()
    first15 = B["timestamp"].dt.strftime("%H:%M") < "09:45"
    orh = B[first15].groupby(["symbol", "date"])["high"].max().rename("or_hi")
    orl = B[first15].groupby(["symbol", "date"])["low"].min().rename("or_lo")
    B = B.join(orh, on=["symbol", "date"]).join(orl, on=["symbol", "date"])
    B["or_hi"] = B["or_hi"].where(B["end"] >= B["timestamp"].dt.normalize() + pd.Timedelta(hours=9, minutes=45))
    B["or_lo"] = B["or_lo"].where(B["or_hi"].notna())
    cols = ["symbol", "date", "end", "close", "cum_v", "cum_pv", "day_open", "day_hi", "day_lo", "or_hi", "or_lo"]
    X = B[cols].rename(columns={"end": "bar_end", "close": "last_close"})
    X["bar_end"] = X["bar_end"].dt.tz_convert("UTC").dt.tz_localize(None).astype("datetime64[ns]")
    T = T.copy()
    T["et_naive"] = T["entry_time"].dt.tz_convert("UTC").dt.tz_localize(None).astype("datetime64[ns]")
    T["_ord"] = np.arange(len(T))
    T = T.sort_values("et_naive")
    X = X.sort_values("bar_end")
    T = pd.merge_asof(T, X, left_on="et_naive", right_on="bar_end", by=["symbol", "date"],
                      direction="backward", allow_exact_matches=True)
    T["vwap_so_far"] = T["cum_pv"] / T["cum_v"]
    a = T["atr_pct_prior"] / 100 * T["prev_close"]
    T["dist_vwap_atr"] = (T["entry"] - T["vwap_so_far"]) / a * T["side"]
    T["from_open_atr"] = (T["last_close"] - T["day_open"]) / a * T["side"]
    rng = (T["day_hi"] - T["day_lo"]).replace(0, np.nan)
    T["range_pos"] = (T["last_close"] - T["day_lo"]) / rng
    T["range_so_far_atr"] = rng / a
    orr = (T["or_hi"] - T["or_lo"]).replace(0, np.nan)
    T["or_pos"] = (T["last_close"] - T["or_lo"]) / orr
    T["rvol_so_far"] = T["cum_v"] / T["vol20_prior"]
    # SPY state at entry: vs today's open and vs the 09:50 bar close (direction anchored after 09:50)
    S = B[B.symbol == "SPY"][["date", "end", "close", "day_open", "timestamp"]].copy()
    s950 = S[S["timestamp"].dt.strftime("%H:%M") == "09:45"].set_index("date")["close"].rename("spy_0950")
    S = S.join(s950, on="date")
    S["end"] = S["end"].dt.tz_convert("UTC").dt.tz_localize(None).astype("datetime64[ns]")
    S = S.rename(columns={"close": "spy_last", "day_open": "spy_open"}).sort_values("end")
    T = pd.merge_asof(T.sort_values("et_naive"), S[["date", "end", "spy_last", "spy_open", "spy_0950"]],
                      left_on="et_naive", right_on="end", by="date", direction="backward")
    T["spy_vs_open"] = (T["spy_last"] / T["spy_open"] - 1) * 100 * T["side"]
    after950 = T["mins_from_open"] >= 20
    T["spy_vs_0950"] = ((T["spy_last"] / T["spy_0950"] - 1) * 100 * T["side"]).where(after950)
    return T.sort_values("_ord").drop(columns=["_ord", "end", "bar_end"]).reset_index(drop=True)


FEATURES = ["side", "mins_from_open", "stop_pct", "stop_atr", "tgt_r", "log_price", "spread_bps", "stop_cost_r",
            "day_lots_before", "setup_lots_today_before", "sym_lots_today_before",
            "setup_n_prior", "setup_avg_prior", "setup_last10_prior", "setup_shrunk_prior", "fam_n_prior",
            "fam_avg_prior", "gap_pct", "gap_atr", "atr_pct_prior", "log_adv", "ret5d_prior",
            "dist_vwap_atr", "from_open_atr", "range_pos", "range_so_far_atr", "or_pos", "rvol_so_far",
            "spy_vs_open", "spy_vs_0950"]


def main():
    jdir, cache, out = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    last = sys.argv[4] if len(sys.argv) > 4 else "2026-12-24"
    cache.mkdir(parents=True, exist_ok=True)
    T = load_trades(jdir, last)
    assert not ((T.date >= LOCK_START) & (T.date <= LOCK_END)).any()
    T = journal_feats(meta_feats(T))
    T = setup_form(T)
    syms = sorted(set(T.symbol) | {"SPY"})
    d0 = (pd.Timestamp(T.date.min()) - pd.Timedelta(days=50)).strftime("%Y-%m-%d")
    D = fetch_daily(cache, syms, d0, (pd.Timestamp(last) + pd.Timedelta(days=1)).strftime("%Y-%m-%d"))
    T = daily_feats(T, D)
    B = fetch_intraday(cache, T[["symbol", "date"]].drop_duplicates())
    T = intraday_feats(T, B)
    keep = ["strategy", "family", "symbol", "acct", "date", "entry_time", "exit_reason", "r"] + FEATURES
    T[keep].to_parquet(out)
    cov = T[FEATURES].notna().mean().round(3).to_dict()
    print("rows", len(T), "dates", T.date.min(), T.date.max(), "setups", T.strategy.nunique(),
          "sessions", T.date.nunique(), flush=True)
    print("coverage", cov)


if __name__ == "__main__":
    main()
