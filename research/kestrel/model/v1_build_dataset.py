"""Kestrel-M v1 dataset (KM-01 "predict the move, not R"): the v0 rows and features, UNCHANGED, plus label-side
columns registered in research/kestrel/runs/2026-12-28-KM-move-target/PREREG.md section 4.

    python research/kestrel/model/v1_build_dataset.py <journal dir> <bar cache dir> <out.parquet> [v0.parquet] [last_date]

Features: built by the v0 functions (build_dataset.py, imported, never edited) - point in time, signals.info only.
Labels: returns measured on cached 5-minute bars that END strictly AFTER the entry time ("Live lots + bars").
This is NOT a simulator: no alternative stop, target or time exit is simulated (rule 31 / ENG1-A).
Source: Live (paper fills), run 1, all ten journals, LR8 cost basis on `r`. No session after 2026-12-24.
Educational only - not financial advice. Research only: no orders, nothing on the trading path.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_dataset as v0  # noqa: E402

ET = v0.ET
LAST_ALLOWED = "2026-12-24"                      # later sessions are reserved for KM-09
EARLY_CLOSE = {"2026-11-27", "2026-12-24"}       # NYSE 13:00 ET closes inside the window
HORIZONS = (30, 60)
STALE_MIN = 15
V0_KEEP = ["strategy", "family", "symbol", "acct", "date", "entry_time", "exit_reason", "r"] + v0.FEATURES
LABEL_COLS = (["entry", "stop", "target", "exit", "exit_time", "prev_close", "px_factor", "split_fix", "atr_usd_raw",
               "atr_usd", "stop_dist", "session_close",
               "hold_min", "r_gross", "feat_bar_end", "first_label_bar_end", "spy_t0", "spy_t0_is_open"]
              + [f"{c}{h}" for h in HORIZONS for c in ("p", "label_bar_end", "trunc_", "stale_", "miss_", "spy_p",
                                                        "spy_ret")]
              + ["move30_atr", "move60_atr", "move30_r", "move60_r", "move30_atr_adj", "move60_atr_adj",
                 "move30_atr_raw", "move60_atr_raw", "move30_r_raw", "move60_r_raw"])


def _naive(s: pd.Series) -> pd.Series:
    """tz-aware ET -> naive UTC ns (the same join key convention as v0.intraday_feats)."""
    return s.dt.tz_convert("UTC").dt.tz_localize(None).astype("datetime64[ns]")


def _asof(left: pd.DataFrame, on: str, right: pd.DataFrame, by: list[str], direction="backward",
          exact=True) -> pd.DataFrame:
    """merge_asof that gives the result back in `left`'s row order."""
    l2 = left[[on] + by].copy()
    l2["_i"] = np.arange(len(l2))
    m = pd.merge_asof(l2.sort_values(on), right.sort_values("bar_end"), left_on=on, right_on="bar_end", by=by,
                      direction=direction, allow_exact_matches=exact)
    return m.sort_values("_i").reset_index(drop=True)


def price_basis(T: pd.DataFrame, B: pd.DataFrame) -> pd.Series:
    """Journal prices are the prices traded that day; the bar cache is split-adjusted as of the pull date, so lots
    BEFORE a later split sit on a different price basis than their bars (found in the build checks: e.g. entry 207
    against bars near 69 for a 3-for-1). px_factor = journal price / bar price for the lot's symbol-day: 1.0 unless
    the entry fill is far outside the 5-minute bar that contains it on every lot of that symbol up to a date, then
    the clean split ratio (n or 1/n). Uses only the entry fill and the bar containing the entry: no later price."""
    cur = pd.merge_asof(
        T[["symbol", "date", "entry_time", "entry"]].assign(_i=np.arange(len(T))).sort_values("entry_time"),
        B[["symbol", "date", "timestamp", "low", "high"]].sort_values("timestamp"),
        left_on="entry_time", right_on="timestamp", by=["symbol", "date"], direction="backward").sort_values("_i")
    inbar = (cur["entry_time"] - cur["timestamp"]) < pd.Timedelta(minutes=5)
    cur["f"] = (cur["entry"] / ((cur["low"] + cur["high"]) / 2)).where(inbar)
    cur["off"] = (cur["f"] < 0.8) | (cur["f"] > 1.25)
    out = pd.Series(1.0, index=np.arange(len(T)))
    for sym, g in cur[cur.symbol.isin(cur.loc[cur.off, "symbol"].unique())].groupby("symbol"):
        last_off = g.loc[g.off, "date"].max()
        pre = g[g.date <= last_off]
        fr = float(pre["f"].median())
        f = float(round(fr)) if fr > 1 else 1.0 / round(1.0 / fr)
        # one split per symbol in the window: every lot up to the last off-basis day is off by the same clean ratio
        assert (pre["f"].isna() | ((pre["f"] / f - 1).abs() < 0.03)).all(), (sym, fr, f)
        assert ((g[g.date > last_off]["f"].dropna() - 1).abs() < 0.2).all(), sym
        out.loc[pre["_i"].values] = f
    return pd.Series(out.values, index=T.index)


def add_labels(T: pd.DataFrame, B: pd.DataFrame) -> pd.DataFrame:
    T = T.reset_index(drop=True).copy()
    T["px_factor"] = price_basis(T, B).values
    T["split_fix"] = (T["px_factor"] != 1.0).astype(int)
    t0 = _naive(T["entry_time"])
    close_h = np.where(T["date"].isin(EARLY_CLOSE), 13, 16)
    C_et = pd.to_datetime(T["date"]).dt.tz_localize(ET) + pd.to_timedelta(close_h, unit="h")
    C = _naive(C_et)
    T["session_close"] = C_et
    T["atr_usd_raw"] = T["atr_pct_prior"] / 100 * T["prev_close"]     # registered formula, bar (split-adjusted) basis
    T["atr_usd"] = T["atr_usd_raw"] * T["px_factor"]                 # same ATR in the journal's price basis
    T["stop_dist"] = (T["entry"] - T["stop"]).abs()
    ok_atr = np.isfinite(T["atr_usd"]) & (T["atr_usd"] > 0)
    ok_stop = np.isfinite(T["stop_dist"]) & (T["stop_dist"] > 0)
    T["hold_min"] = (T["exit_time"] - T["entry_time"]).dt.total_seconds() / 60
    T["r_gross"] = (T["side"] * (T["exit"] - T["entry"]) / T["stop_dist"]).where(ok_stop)

    X = B[["symbol", "date", "timestamp", "open", "close"]].copy()
    X["bar_end"] = _naive(X["timestamp"] + pd.Timedelta(minutes=5))
    X["close"] = X["close"].astype(float)
    bars = X[["symbol", "date", "bar_end", "close"]]
    spy = X[X.symbol == "SPY"][["date", "bar_end", "close"]]
    spy_open = X[X.symbol == "SPY"].sort_values("timestamp").groupby("date")["open"].first().astype(float)

    L = pd.DataFrame({"symbol": T["symbol"], "date": T["date"], "t0": t0})
    # audit columns: last bar the FEATURES may use (ends at or before t0) and first bar the LABELS may use (ends after t0)
    T["feat_bar_end"] = _asof(L, "t0", bars, ["symbol", "date"])["bar_end"].values
    T["first_label_bar_end"] = _asof(L, "t0", bars, ["symbol", "date"], "forward", exact=False)["bar_end"].values
    s0 = _asof(L, "t0", spy, ["date"])
    T["spy_t0_is_open"] = s0["close"].isna().values
    T["spy_t0"] = s0["close"].fillna(T["date"].map(spy_open).reset_index(drop=True)).values

    for h in HORIZONS:
        raw_end = t0 + pd.Timedelta(minutes=h)
        L["tend"] = np.minimum(raw_end, C)
        m = _asof(L, "tend", bars, ["symbol", "date"])           # last bar with bar_end <= min(t0+H, C)
        good = (m["bar_end"].values > t0.values) & m["close"].notna().values   # ... and bar_end > t0
        praw = np.where(good, m["close"].values, np.nan)                  # bar basis
        be = pd.Series(m["bar_end"].values).where(good)
        T[f"p{h}"] = praw * T["px_factor"].values                         # journal basis (= praw on 99.6% of lots)
        T[f"label_bar_end{h}"] = be.values
        T[f"trunc_{h}"] = (raw_end > C).astype(int).values
        T[f"stale_{h}"] = (good & ((L["tend"] - be) > pd.Timedelta(minutes=STALE_MIN)).values).astype(int)
        ms = _asof(L, "tend", spy, ["date"])
        sgood = (ms["bar_end"].values > t0.values) & ms["close"].notna().values
        T[f"spy_p{h}"] = np.where(sgood, ms["close"].values, np.nan)
        T[f"spy_ret{h}"] = T[f"spy_p{h}"] / T["spy_t0"] - 1
        d = T["side"] * (T[f"p{h}"] - T["entry"])
        T[f"move{h}_atr"] = (d / T["atr_usd"]).where(ok_atr & ok_stop)       # PREREG: ATR$ or stop_dist bad -> NaN
        T[f"move{h}_r"] = (d / T["stop_dist"]).where(ok_atr & ok_stop)
        adj = T["side"] * ((T[f"p{h}"] / T["entry"] - 1) - T[f"spy_ret{h}"]) * T["entry"] / T["atr_usd"]
        T[f"move{h}_atr_adj"] = adj.where(ok_atr & ok_stop)
        T[f"miss_{h}"] = T[f"move{h}_atr"].isna().astype(int)
        # literal PREREG formula with no basis repair (differs only where split_fix = 1; kept for the record)
        draw = T["side"] * (praw - T["entry"])
        T[f"move{h}_atr_raw"] = (draw / T["atr_usd_raw"]).where(ok_atr & ok_stop)
        T[f"move{h}_r_raw"] = (draw / T["stop_dist"]).where(ok_atr & ok_stop)

    # PREREG section 9.2, asserted on every row: feature bars end at or before t0, label bars end strictly after t0
    f, fl = T["feat_bar_end"], T["first_label_bar_end"]
    assert (f.isna() | (f <= t0)).all(), "feature bar after entry"
    assert (fl.isna() | (fl > t0)).all(), "label bar not after entry"
    for h in HORIZONS:
        be = T[f"label_bar_end{h}"]
        assert (be.isna() | ((be > t0) & (be <= C) & (be <= t0 + pd.Timedelta(minutes=h)) & (be >= fl))).all()
    for c in ["feat_bar_end", "first_label_bar_end"] + [f"label_bar_end{h}" for h in HORIZONS]:
        T[c] = pd.to_datetime(T[c]).dt.tz_localize("UTC").dt.tz_convert(ET)
    return T


def assert_matches_v0(T: pd.DataFrame, v0_path: str) -> None:
    V = pd.read_parquet(v0_path)
    assert len(V) == len(T), (len(V), len(T))
    for c in ["strategy", "family", "symbol", "acct", "date", "exit_reason"]:
        assert (V[c].fillna("") == T[c].fillna("")).all(), c
    assert (V["entry_time"].values == T["entry_time"].values).all(), "entry_time"
    assert np.allclose(V["r"].values, T["r"].values, rtol=0, atol=1e-9), "r"
    for c in v0.FEATURES:
        a, b = V[c].astype(float).values, T[c].astype(float).values
        assert (np.isnan(a) == np.isnan(b)).all(), f"{c} nan pattern"
        assert np.allclose(a, b, rtol=0, atol=1e-9, equal_nan=True), f"{c} values"
    print(f"v0 identity OK: {len(T)} rows, key columns, r and {len(v0.FEATURES)} features identical (1e-9)", flush=True)


def main():
    jdir, cache, out = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    v0_path = sys.argv[4] if len(sys.argv) > 4 else None
    last = sys.argv[5] if len(sys.argv) > 5 else LAST_ALLOWED
    assert last <= LAST_ALLOWED, "sessions after 2026-12-24 are reserved for KM-09"
    assert (cache / "daily.parquet").exists() and (cache / "m5.parquet").exists(), "bar cache missing: no new pulls"
    # ---- v0 pipeline, same calls in the same order as build_dataset.main()
    T = v0.load_trades(jdir, last)
    assert not ((T.date >= v0.LOCK_START) & (T.date <= v0.LOCK_END)).any()
    assert T.date.max() <= LAST_ALLOWED
    T = v0.journal_feats(v0.meta_feats(T))
    T = v0.setup_form(T)
    D = v0.fetch_daily(cache, [], "", "")        # cache hit only (asserted above)
    T = v0.daily_feats(T, D)
    B = v0.fetch_intraday(cache, T[["symbol", "date"]].drop_duplicates())
    assert B.date.max() <= LAST_ALLOWED and D.date.max() <= LAST_ALLOWED
    assert D.date.min() > v0.LOCK_END and B.date.min() > v0.LOCK_END
    T = v0.intraday_feats(T, B)
    # ---- labels (bars after entry)
    T = add_labels(T, B)
    if v0_path:
        assert_matches_v0(T, v0_path)
    T[V0_KEEP + LABEL_COLS].to_parquet(out)
    print("rows", len(T), "dates", T.date.min(), T.date.max(), "setups", T.strategy.nunique(),
          "sessions", T.date.nunique(), flush=True)
    tg = ["move30_atr", "move60_atr", "move30_r", "move60_r", "move30_atr_adj", "move60_atr_adj", "r_gross"]
    print("target coverage", T[tg].notna().mean().round(4).to_dict())
    print("split_fix lots", int(T.split_fix.sum()), "symbols", T[T.split_fix == 1].symbol.nunique())
    print("trunc", {h: round(float(T[f"trunc_{h}"].mean()), 4) for h in HORIZONS},
          "stale", {h: int(T[f"stale_{h}"].sum()) for h in HORIZONS})


if __name__ == "__main__":
    main()
