"""Kestrel-M v2 dataset (KM-02 "never-worked lots at entry"): the v0 rows and features with the v1 corrections,
plus the never-worked labels registered in research/kestrel/runs/2026-12-30-KM-never-worked/PREREG.md.

    python research/kestrel/model/v2_build_dataset.py pull  <journal dir> <bar cache dir>
    python research/kestrel/model/v2_build_dataset.py build <journal dir> <bar cache dir> <out.parquet>

pull : Alpaca SIP daily + 5-minute RTH bars (GET only; keys from the environment, never printed), one request page
       at a time with a sleep after every page (<= 25 requests / minute), cached per date so a restart resumes;
       then written as daily.parquet / m5.parquet in the format build_dataset.py (v0) reads.
build: cache only, no request. Features by the v0 functions (imported, never edited; signals.info only), v1's
       price-basis check on every lot, `dist_vwap_atr` on the bar basis, labels from the journal MFE and from
       5-minute bars over the lot's OWN holding period ("Live lots + bars": not a simulator, ENG1-A).
Source: Live (paper fills), run 1, all ten journals, identical signals once, LR8 cost basis on `r`.
Date fence: SQL `date <= 2026-12-24` at load (sessions from 2026-12-28 are reserved for KM-09 / KM-11) and no bar
request after 2026-12-24. The locked block 2024-11-01..2025-02-28 is never read (asserted).
No model is fitted here and the labels are never crossed with features.
Educational only - not financial advice. Research only: no orders, nothing on the trading path.
"""
from __future__ import annotations

import os
import sqlite3
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_dataset as v0  # noqa: E402
import v1_build_dataset as v1  # noqa: E402
from mcf.config import load_config  # noqa: E402
from mcf.costs import cost_r_lr8  # noqa: E402
from mcf.research.shadow_calib import BRANCHES  # noqa: E402

ET = v0.ET
FIRST_ALLOWED = "2026-10-06"
LAST_ALLOWED = "2026-12-24"            # later sessions are reserved for the frozen forward re-score
NW_THRESHOLD = 0.15                    # fixed (PREREG section 4)
L_RULE_OVERALL, L_RULE_CLASS, L_RULE_CLASS_MIN = 0.05, 0.10, 200
SLEEP_S = 2.6                          # after EVERY request page: <= 23 pages / minute
URL = "https://data.alpaca.markets/v2/stocks/bars"
FEATURES = list(v0.FEATURES)           # the 30 v0 inputs (dist_vwap_atr corrected); nothing else is a model input
ID_COLS = ["lot_id", "strategy", "family", "symbol", "acct", "date", "entry_time"]
NWFORM_COLS = [f"setup_nw_{x}_prior_{lab}" for lab in ("j", "bar", "pct") for x in ("n", "k")]
LABEL_COLS = ["mfe_r_j", "mfe_missing", "mfe_bar_r", "mfe_bar_wide_r", "n_label_bars", "mfe_pct", "mfe_pct_j",
              "mfe_pct_bar", "nw_j", "nw_bar", "nw_pct", "nw", "primary_label"]
AUDIT_COLS = ["r", "r_gross", "mae_r_j", "exit_reason", "exit_time", "hold_min", "entry", "stop", "target", "exit",
              "stop_dist", "prev_close", "px_factor", "split_fix", "dist_vwap_atr_v0", "feat_bar_end",
              "first_label_bar_start", "basis_f", "mfe_j_twin"]


# ---------------------------------------------------------------- trades (date fence in SQL)
def load_trades(jdir: Path) -> tuple[pd.DataFrame, dict]:
    """v0.load_trades with the same joins, cost basis and de-duplication, but (a) the date fence is applied in SQL
    so no row after LAST_ALLOWED is ever loaded, (b) the journal's mfe_r / mae_r come along as LABEL ingredients.
    `meta` is signals.info of the same broker order (decision time), never trades.meta."""
    cfg, parts, info = load_config(), [], {}
    for acct, br in BRANCHES.items():
        p = jdir / ("journal.db" if br == "mcf-data" else f"{br}.db")
        con = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
        x = pd.read_sql(
            "SELECT t.id, strategy, symbol, side, date, signal_time, entry_time, exit_time, entry, stop, target, exit, "
            "exit_reason, shares, pnl, pnl_adj, r_multiple, mfe_r, mae_r, t.broker_order_id FROM trades t "
            "JOIN runs r ON r.id = t.run_id WHERE t.run_id = 1 AND r.kind = 'paper' AND exit_time IS NOT NULL "
            "AND t.date <= ?", con, params=(LAST_ALLOWED,))
        s = pd.read_sql("SELECT broker_order_id, info AS meta FROM signals WHERE run_id = 1 AND status = 'submitted' "
                        "AND broker_order_id IS NOT NULL AND day <= ?", con,
                        params=(LAST_ALLOWED,)).drop_duplicates("broker_order_id")
        x = x.merge(s, on="broker_order_id", how="left")
        con.close()
        x["acct"] = acct
        parts.append(x)
    T = pd.concat(parts, ignore_index=True)
    T["entry_time"] = pd.to_datetime(T["entry_time"], utc=True, format="mixed").dt.tz_convert(ET)
    T["exit_time"] = pd.to_datetime(T["exit_time"], utc=True, format="mixed").dt.tz_convert(ET)
    info["sql_date_ne_et_date"] = int((T["date"] != T["entry_time"].dt.strftime("%Y-%m-%d")).sum())
    T["date"] = T["entry_time"].dt.strftime("%Y-%m-%d")
    T = T[T.date <= LAST_ALLOWED]                      # second fence, on the ET entry date
    info["closed_run1_before_dedup"] = len(T)
    info["mfe_present_before_dedup"] = int(T.mfe_r.notna().sum())
    T["r"] = cost_r_lr8(T, cfg).astype(float)
    T = T[T.r.notna() & np.isfinite(T.r)]
    info["after_r_filter"] = len(T)
    T["k"] = T.strategy + "|" + T.symbol + "|" + T.date + "|" + T.entry_time.dt.strftime("%H:%M")
    # audit only: the journal MFE a twin account holds for the same signal (never used to fill a label)
    T["mfe_j_twin"] = T.groupby("k")["mfe_r"].transform("first")
    order = {a: i for i, a in enumerate(BRANCHES)}
    T = T.sort_values("acct", key=lambda s: s.map(order), kind="mergesort").drop_duplicates("k")
    T["lot_id"] = T["acct"] + ":" + T["id"].astype(str)
    return T.sort_values("entry_time").reset_index(drop=True), info


# ---------------------------------------------------------------- bars (Alpaca GET only, one page per request)
def _pages(params: dict, log) -> list[dict]:
    import requests
    hdr = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
    rows, token = [], None
    while True:
        q = dict(params, limit=10000, adjustment="split", feed="sip")
        if token:
            q["page_token"] = token
        for k in range(5):
            try:
                r = requests.get(URL, headers=hdr, params=q, timeout=90)
                time.sleep(SLEEP_S)                     # throttle: after every request, success or not
                if r.status_code == 200:
                    break
                log(f"http {r.status_code}, retry {k}")
                time.sleep(15 * (k + 1))
            except Exception as e:  # noqa: BLE001
                log(f"request error {type(e).__name__}, retry {k}")
                time.sleep(15 * (k + 1))
        else:
            raise RuntimeError("request failed 5 times")
        j = r.json()
        for sym, bars in (j.get("bars") or {}).items():
            for b in bars:
                rows.append((sym, b["t"], b["o"], b["h"], b["l"], b["c"], b["v"], b.get("vw")))
        token = j.get("next_page_token")
        if not token:
            return rows


def pull(jdir: Path, cache: Path) -> None:
    def log(m):
        print(time.strftime("%H:%M:%S"), m, flush=True)
    T, _ = load_trades(jdir)
    assert T.date.max() <= LAST_ALLOWED and not ((T.date >= v0.LOCK_START) & (T.date <= v0.LOCK_END)).any()
    cols = ["symbol", "timestamp", "open", "high", "low", "close", "volume", "vwap"]
    (cache / "m5").mkdir(parents=True, exist_ok=True)
    (cache / "daily").mkdir(parents=True, exist_ok=True)
    n_req = 0
    # ---- daily: same window as v0 (50 calendar days before the first lot .. the last allowed session)
    syms = sorted(set(T.symbol) | {"SPY"})
    d0 = (pd.Timestamp(T.date.min()) - pd.Timedelta(days=50)).strftime("%Y-%m-%d")
    assert d0 > v0.LOCK_END
    for i in range(0, len(syms), 100):
        p = cache / "daily" / f"{i:05d}.parquet"
        if p.exists():
            continue
        rows = _pages(dict(symbols=",".join(syms[i:i + 100]), timeframe="1Day", start=f"{d0}T00:00:00-04:00",
                           end=f"{LAST_ALLOWED}T23:59:00-05:00"), log)
        n_req += 1
        pd.DataFrame(rows, columns=cols).to_parquet(p)
        log(f"daily chunk {i} symbols {len(syms[i:i + 100])} bars {len(rows)}")
    # ---- 5-minute RTH bars for every (symbol, date) with a Live lot, + SPY every date
    for d, g in T[["symbol", "date"]].drop_duplicates().groupby("date"):
        p = cache / "m5" / f"{d}.parquet"
        if p.exists():
            continue
        assert FIRST_ALLOWED <= d <= LAST_ALLOWED
        ds = sorted(set(g.symbol) | {"SPY"})
        off = pd.Timestamp(f"{d} 09:30", tz=ET).strftime("%z")
        off = off[:3] + ":" + off[3:]
        rows = []
        for i in range(0, len(ds), 100):                # 100 symbols x <= 79 bars: one page
            rows += _pages(dict(symbols=",".join(ds[i:i + 100]), timeframe="5Min", start=f"{d}T09:30:00{off}",
                                end=f"{d}T16:00:00{off}"), log)
        pd.DataFrame(rows, columns=cols).to_parquet(p)
        log(f"m5 {d} symbols {len(ds)} bars {len(rows)}")
    # ---- assemble in the v0 cache format
    D = pd.concat([pd.read_parquet(p) for p in sorted((cache / "daily").glob("*.parquet"))], ignore_index=True)
    D["date"] = pd.to_datetime(D["timestamp"], utc=True).dt.tz_convert(ET).dt.strftime("%Y-%m-%d")
    D = D[["symbol", "date", "open", "high", "low", "close", "volume"]]
    assert D.date.max() <= LAST_ALLOWED and D.date.min() > v0.LOCK_END
    D.to_parquet(cache / "daily.parquet")
    B = pd.concat([pd.read_parquet(p) for p in sorted((cache / "m5").glob("*.parquet"))], ignore_index=True)
    B["timestamp"] = pd.to_datetime(B["timestamp"], utc=True).dt.tz_convert(ET)
    B["date"] = B["timestamp"].dt.strftime("%Y-%m-%d")
    for k in ("open", "high", "low", "close", "vwap"):
        B[k] = B[k].astype("float32")
    assert B.date.max() <= LAST_ALLOWED and B.date.min() >= FIRST_ALLOWED
    B.to_parquet(cache / "m5.parquet")
    log(f"PULL DONE daily rows {len(D)} m5 rows {len(B)}")


# ---------------------------------------------------------------- v1 corrections
def basis_audit(T: pd.DataFrame, B: pd.DataFrame) -> pd.Series:
    """Per lot: entry fill / mid of the 5-minute bar that contains it (bar basis). NaN = no bar contains the entry.
    Uses only the entry fill and its own bar (as v1.price_basis)."""
    cur = pd.merge_asof(
        T[["symbol", "date", "entry_time", "entry"]].assign(_i=np.arange(len(T))).sort_values("entry_time"),
        B[["symbol", "date", "timestamp", "low", "high"]].sort_values("timestamp"),
        left_on="entry_time", right_on="timestamp", by=["symbol", "date"], direction="backward").sort_values("_i")
    inbar = (cur["entry_time"] - cur["timestamp"]) < pd.Timedelta(minutes=5)
    return pd.Series((cur["entry"] / ((cur["low"].astype(float) + cur["high"].astype(float)) / 2)).where(inbar).values,
                     index=T.index)


# ---------------------------------------------------------------- labels (never features)
def add_labels(T: pd.DataFrame, B: pd.DataFrame) -> pd.DataFrame:
    """Journal MFE and bar-rebuilt MFE over the lot's own holding period.
    label bars = 5-minute bars of (symbol, entry date) that START at or after t0 and END at or before exit_time;
    wide bars  = bars that overlap [t0, exit_time] at all (start <= exit_time and end > t0): upper bracket."""
    T = T.reset_index(drop=True).copy()
    T["stop_dist"] = (T["entry"] - T["stop"]).abs()
    ok = np.isfinite(T["stop_dist"]) & (T["stop_dist"] > 0)
    T["hold_min"] = (T["exit_time"] - T["entry_time"]).dt.total_seconds() / 60
    T["r_gross"] = (T["side"] * (T["exit"] - T["entry"]) / T["stop_dist"]).where(ok)
    T["mfe_r_j"] = T["mfe_r"].astype(float)
    T["mae_r_j"] = T["mae_r"].astype(float)
    T["mfe_missing"] = T["mfe_r_j"].isna().astype(int)

    t0 = v1._naive(T["entry_time"]).values.astype("datetime64[ns]").astype("int64")
    t1 = v1._naive(T["exit_time"]).values.astype("datetime64[ns]").astype("int64")
    five = 5 * 60 * 10**9
    Bs = B[["symbol", "date", "timestamp", "high", "low"]].sort_values(["symbol", "date", "timestamp"])
    grp = {k: (v1._naive(g["timestamp"]).values.astype("datetime64[ns]").astype("int64"),
               g["high"].values.astype(float), g["low"].values.astype(float))
           for k, g in Bs.groupby(["symbol", "date"], sort=False)}
    side, entry, sd, pf = T["side"].values, T["entry"].values, T["stop_dist"].values, T["px_factor"].values
    n_bars = np.zeros(len(T), dtype=int)
    best = np.full(len(T), np.nan)
    best_w = np.full(len(T), np.nan)
    first_start = np.full(len(T), np.iinfo("int64").min, dtype="int64")
    for i, key in enumerate(zip(T["symbol"].values, T["date"].values)):
        g = grp.get(key)
        if g is None:
            continue
        ts, hi, lo = g
        a = np.searchsorted(ts, t0[i], side="left")              # first bar with start >= t0
        b = np.searchsorted(ts + five, t1[i], side="right")      # bars with end <= exit_time
        ext = hi if side[i] == 1 else lo
        if b > a:
            n_bars[i] = b - a
            best[i] = (side[i] * (ext[a:b] * pf[i] - entry[i])).max()
            first_start[i] = ts[a]
            assert ts[a] >= t0[i] and ts[b - 1] + five <= t1[i]
        aw = np.searchsorted(ts + five, t0[i], side="right")     # first bar with end > t0
        bw = np.searchsorted(ts, t1[i], side="right")            # bars with start <= exit_time
        if bw > aw:
            best_w[i] = (side[i] * (ext[aw:bw] * pf[i] - entry[i])).max()
    rg = T["r_gross"].values
    with np.errstate(invalid="ignore"):
        mb = np.fmax(np.fmax(0.0, rg), best / sd)
        mw = np.fmax(np.fmax(0.0, rg), best_w / sd)
    T["n_label_bars"] = n_bars
    T["mfe_bar_r"] = pd.Series(mb).where(ok).values
    T["mfe_bar_wide_r"] = pd.Series(mw).where(ok).values
    fs = pd.Series(pd.to_datetime(np.where(n_bars > 0, first_start, 0)))
    T["first_label_bar_start"] = fs.where(n_bars > 0).dt.tz_localize("UTC").dt.tz_convert(ET).values
    T["first_label_bar_start"] = pd.to_datetime(T["first_label_bar_start"], utc=True).dt.tz_convert(ET)
    return T


def nw_flag(mfe: pd.Series) -> pd.Series:
    """1.0 = never worked (MFE < 0.15), 0.0 = worked, NaN = no label."""
    return (mfe < NW_THRESHOLD).astype(float).where(mfe.notna())


def l_rule(T: pd.DataFrame) -> dict:
    """PREREG section 4, applied once from missing counts only."""
    overall = float(T["mfe_missing"].mean())
    by = T.groupby(T["exit_reason"].fillna("(none)"))["mfe_missing"].agg(["size", "sum", "mean"])
    big = by[by["size"] >= L_RULE_CLASS_MIN]
    cond_i = overall <= L_RULE_OVERALL
    cond_ii = not (big["mean"] > L_RULE_CLASS).any()
    return {"missing_share": overall, "cond_i": bool(cond_i), "cond_ii": bool(cond_ii),
            "primary": "nw_j" if (cond_i and cond_ii) else "nw_bar",
            "classes_over": {k: float(v) for k, v in big[big["mean"] > L_RULE_CLASS]["mean"].items()}}


def nw_form(T: pd.DataFrame) -> pd.DataFrame:
    """NWFORM ingredients: per label, n = same-setup lots CLOSED strictly before this lot's entry time that carry
    the label, k = how many of them never worked (expanding, any account; same convention as v0.setup_form)."""
    closed = T[["strategy", "exit_time", "nw_j", "nw_bar", "nw_pct"]].sort_values("exit_time")
    ce = closed["exit_time"].dt.tz_convert("UTC").dt.tz_localize(None).values
    cs = closed["strategy"].values
    lab = closed[["nw_j", "nw_bar", "nw_pct"]].values.astype(float)
    te = T["entry_time"].dt.tz_convert("UTC").dt.tz_localize(None).values
    acc: dict[str, np.ndarray] = {}
    out = np.zeros((len(T), 6))
    ci = 0
    for j, st in enumerate(T["strategy"].values):
        while ci < len(closed) and ce[ci] < te[j]:
            a = acc.setdefault(cs[ci], np.zeros(6))
            v = lab[ci]
            has = ~np.isnan(v)
            a[0::2] += has
            a[1::2] += np.where(has, v, 0.0)
            ci += 1
        if st in acc:
            out[j] = acc[st]
    for c, col in enumerate(NWFORM_COLS):
        T[col] = out[:, c].astype(int)
    return T


def build(jdir: Path, cache: Path, out: str) -> None:
    assert (cache / "daily.parquet").exists() and (cache / "m5.parquet").exists(), "bar cache missing: run pull"
    T, info = load_trades(jdir)
    assert T.date.max() <= LAST_ALLOWED and T.date.min() >= FIRST_ALLOWED, (T.date.min(), T.date.max())
    assert not ((T.date >= v0.LOCK_START) & (T.date <= v0.LOCK_END)).any()
    # ---- v0 pipeline, same calls in the same order as build_dataset.main()
    T = v0.journal_feats(v0.meta_feats(T))
    T = v0.setup_form(T)
    D = v0.fetch_daily(cache, [], "", "")            # cache hit only (asserted above)
    T = v0.daily_feats(T, D)
    B = v0.fetch_intraday(cache, T[["symbol", "date"]].drop_duplicates())
    assert B.date.max() <= LAST_ALLOWED and D.date.max() <= LAST_ALLOWED
    assert D.date.min() > v0.LOCK_END and B.date.min() > v0.LOCK_END
    T = v0.intraday_feats(T, B)
    # ---- v1 corrections: price basis on every lot, dist_vwap_atr on the bar basis
    T["basis_f"] = basis_audit(T, B).values
    T["px_factor"] = v1.price_basis(T, B).values
    T["split_fix"] = (T["px_factor"] != 1.0).astype(int)
    # a lot whose basis cannot be settled: off the bar basis by more than 20% after the repair (dropped, counted)
    resid = T["basis_f"] / T["px_factor"]
    T["basis_unsettled"] = ((resid < 0.8) | (resid > 1.25)).astype(int)
    a = T["atr_pct_prior"] / 100 * T["prev_close"]                       # ATR$ on the bar basis
    T["dist_vwap_atr_v0"] = T["dist_vwap_atr"]
    T["dist_vwap_atr"] = (T["entry"] / T["px_factor"] - T["vwap_so_far"]) / a * T["side"]
    same = T["split_fix"] == 0
    assert np.allclose(T.loc[same, "dist_vwap_atr"], T.loc[same, "dist_vwap_atr_v0"], rtol=0, atol=1e-12,
                       equal_nan=True)
    # ---- point-in-time audit column: the last bar the features may use
    X = B[["symbol", "date", "timestamp", "close"]].copy()
    X["bar_end"] = v1._naive(X["timestamp"] + pd.Timedelta(minutes=5))
    L = pd.DataFrame({"symbol": T["symbol"], "date": T["date"], "t0": v1._naive(T["entry_time"])})
    fbe = v1._asof(L, "t0", X[["symbol", "date", "bar_end", "close"]], ["symbol", "date"])["bar_end"]
    assert (fbe.isna() | (fbe.values <= L["t0"].values)).all(), "feature bar after entry"
    T["feat_bar_end"] = pd.to_datetime(fbe.values).tz_localize("UTC").tz_convert(ET)
    # ---- labels
    T = add_labels(T, B)
    fl = T["first_label_bar_start"]
    assert (fl.isna() | (fl >= T["entry_time"])).all(), "label bar before entry"
    n0 = len(T)
    bad_stop = ~(np.isfinite(T["stop_dist"]) & (T["stop_dist"] > 0))
    unsettled = T["basis_unsettled"] == 1
    info.update(rows_before_drops=n0, dropped_bad_stop=int(bad_stop.sum()),
                dropped_basis_unsettled=int((unsettled & ~bad_stop).sum()))
    T[bad_stop | unsettled][["lot_id", "strategy", "symbol", "date", "entry", "stop", "basis_f", "px_factor"]].to_csv(
        str(out) + ".dropped.csv", index=False)
    T = T[~(bad_stop | unsettled)].reset_index(drop=True)
    T["nw_j"] = nw_flag(T["mfe_r_j"])
    T["nw_bar"] = nw_flag(T["mfe_bar_r"])
    rule = l_rule(T)
    T["primary_label"] = rule["primary"]
    T["mfe_pct_j"] = T["mfe_r_j"] * T["stop_pct"]
    T["mfe_pct_bar"] = T["mfe_bar_r"] * T["stop_pct"]
    T["mfe_pct"] = T["mfe_pct_j"] if rule["primary"] == "nw_j" else T["mfe_pct_bar"]
    T["nw_pct"] = nw_flag(T["mfe_pct"])
    T["nw"] = T[rule["primary"]]
    T = nw_form(T)
    T = T.sort_values("entry_time", kind="mergesort").reset_index(drop=True)
    T[ID_COLS + FEATURES + NWFORM_COLS + LABEL_COLS + AUDIT_COLS].to_parquet(out)
    info.update(rows=len(T), sessions=int(T.date.nunique()), setups=int(T.strategy.nunique()),
                date_min=T.date.min(), date_max=T.date.max(), split_fix=int(T.split_fix.sum()),
                split_symbols=int(T[T.split_fix == 1].symbol.nunique()), l_rule=rule,
                bars_date_min=B.date.min(), bars_date_max=B.date.max(), daily_date_min=D.date.min(),
                daily_date_max=D.date.max())
    import json
    Path(str(out) + ".info.json").write_text(json.dumps(info, indent=1, default=str))
    print(json.dumps(info, indent=1, default=str))


def main():
    mode, jdir, cache = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    if mode == "pull":
        pull(jdir, cache)
    elif mode == "build":
        build(jdir, cache, sys.argv[4])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
