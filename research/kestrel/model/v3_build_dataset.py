"""Kestrel-M v3 dataset (KM-03 "within-setup ranking", report only): the v2 rows and the 30 v0 / v2 inputs, with
the "Corrections for anyone building v3" of V2_RESULTS.md applied, as registered in
research/kestrel/runs/2026-12-31-KM-within-setup/PREREG.md section 10.

    python research/kestrel/model/v3_build_dataset.py pull  <journal dir> <bar cache dir>
    python research/kestrel/model/v3_build_dataset.py build <journal dir> <bar cache dir> <out.parquet>

pull : v2's paced pull, unchanged (imported from v2_build_dataset.py): Alpaca SIP daily + 5-minute RTH bars, GET
       only, keys from the environment (never printed or written), one request page at a time with a 2.6 s sleep
       after EVERY page (<= 23 pages / minute), cached per date so a restart resumes. No 1-minute pull.
build: cache only, no request. Rows and features by the v0 / v1 / v2 functions (imported, never edited).
What differs from v2 (all from the v2 corrections):
  1. COST BASIS: `r` = mcf.costs.cost_r_lr8 on a frame whose `meta` column is the lot's trades.meta, so the
     `exit_parts=` of a multi-part exit is parsed by mcf.costs.parts_from_row (v0-v2 handed it signals.info and
     costed those lots as one part). trades.meta is used for COSTING ONLY. `r_v2basis` keeps the old value (audit).
  2. ENTRY-TIME FIELDS: spread_bps / stop_cost_r from signals.info of the same broker order; ref_price, signal
     stop / target and signal time from the signals row. Never from trades.meta.
  3. FILL-BUILT INPUTS FLAGGED: stop_pct, stop_atr, tgt_r, log_price, dist_vwap_atr are computed from the FILL
     (FILL_BUILT below). The five decision-time versions (`*_dec`, ref = signals.ref_price, the fill where it is
     missing, counted in `ref_missing`) are added beside them.
  4. TWINS: `twin_key` = symbol|date|side|entry minute, `twin_n` = lots in that group, `sym_seq` = order of the
     lot within (setup, symbol, session).
  5. PRICE BASIS: v1's check on every lot (px_factor / split_fix), unsettled lots dropped and counted, as v2.
The six running-record columns (setup_* / fam_* "form") are built on the v3 `r` and feed the W6 baseline only.
Source: Live (paper fills), run 1, all ten journals, identical signals once, LR8 cost basis on `r`.
Date fence: SQL `date <= 2026-12-24` / `day <= 2026-12-24` at load and again on the ET entry date; no bar after
2026-12-24 (sessions from 2026-12-28 are reserved for KM-09 / KM-11 / KM-17). The locked block
2024-11-01..2025-02-28 is never read (asserted).
No model is fitted here, no score is computed and the outcome is never crossed with a feature.
Report only: nothing here is, or may be described as, a live per-setup filter (rule 26, STOP2).
Educational only - not financial advice. Research only: no orders, nothing on the trading path.
"""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_dataset as v0  # noqa: E402
import v1_build_dataset as v1  # noqa: E402
import v2_build_dataset as v2  # noqa: E402
from mcf.config import load_config  # noqa: E402
from mcf.costs import cost_r_lr8  # noqa: E402
from mcf.research.shadow_calib import BRANCHES  # noqa: E402

ET = v0.ET
FIRST_ALLOWED, LAST_ALLOWED = v2.FIRST_ALLOWED, v2.LAST_ALLOWED
assert LAST_ALLOWED == "2026-12-24" and v2.SLEEP_S >= 2.6          # fence and pace are v2's, checked here
ID_COLS = list(v2.ID_COLS)
FEATURES = list(v0.FEATURES)                                         # the 30 v0 / v2 inputs
FORM_COLS = ["setup_n_prior", "setup_avg_prior", "setup_last10_prior", "setup_shrunk_prior", "fam_n_prior",
             "fam_avg_prior"]                                        # W6 only; never a v3 input, score or baseline
FILL_BUILT = ["stop_pct", "stop_atr", "tgt_r", "log_price", "dist_vwap_atr"]     # computed from the fill
DEC_COLS = ["stop_pct_dec", "stop_atr_dec", "tgt_r_dec", "log_price_dec", "dist_vwap_atr_dec"]
GEOD = ["stop_pct_dec", "stop_atr_dec", "tgt_r_dec", "log_price_dec", "spread_bps", "stop_cost_r", "mins_from_open",
        "side"]
STATE = ["gap_pct", "gap_atr", "atr_pct_prior", "log_adv", "ret5d_prior", "dist_vwap_atr_dec", "from_open_atr",
         "range_pos", "range_so_far_atr", "or_pos", "rvol_so_far", "spy_vs_open", "spy_vs_0950", "day_lots_before",
         "setup_lots_today_before", "sym_lots_today_before"]
OUTCOME_COLS = ["r", "r_v2basis", "r_gross", "has_exit_parts"]
AUDIT_COLS = ["exit_reason", "exit_time", "hold_min", "entry", "stop", "target", "exit", "stop_dist", "ref_price",
              "ref_missing", "sig_ts", "slip_r", "prev_close", "px_factor", "split_fix", "dist_vwap_atr_v0",
              "feat_bar_end", "twin_key", "twin_n", "sym_seq"]
# extra audit columns (not in PREREG section 10; never inputs): the signal row's own stop / target, whether a
# signals row was found, the entry-bar basis ratio, share count (to see what a part-exit covers)
EXTRA_AUDIT = ["sig_stop", "sig_target", "sig_missing", "basis_f", "shares"]
assert not (set(GEOD + STATE) & set(FORM_COLS)) and not (set(GEOD + STATE) & set(FILL_BUILT))
assert len(GEOD) == 8 and len(STATE) == 16


# ---------------------------------------------------------------- trades (date fence in SQL; two cost bases)
def load_trades(jdir: Path) -> tuple[pd.DataFrame, dict]:
    """v2.load_trades (same joins, fence, de-duplication) with two changes: trades.meta comes along as
    `trade_meta` and is what cost_r_lr8 sees for `r`; the signals row also gives ref_price / stop / target / ts.
    After this function `meta` is signals.info again (decision time), so the v0 feature functions never see
    trades.meta."""
    cfg, parts, info = load_config(), [], {}
    for acct, br in BRANCHES.items():
        p = jdir / ("journal.db" if br == "mcf-data" else f"{br}.db")
        con = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
        x = pd.read_sql(
            "SELECT t.id, strategy, symbol, side, date, signal_time, entry_time, exit_time, entry, stop, target, exit, "
            "exit_reason, shares, pnl, pnl_adj, r_multiple, t.meta AS trade_meta, t.broker_order_id FROM trades t "
            "JOIN runs r ON r.id = t.run_id WHERE t.run_id = 1 AND r.kind = 'paper' AND exit_time IS NOT NULL "
            "AND t.date <= ?", con, params=(LAST_ALLOWED,))
        s = pd.read_sql("SELECT broker_order_id, info AS sig_info, ref_price, stop AS sig_stop, target AS sig_target, "
                        "ts AS sig_ts FROM signals WHERE run_id = 1 AND status = 'submitted' "
                        "AND broker_order_id IS NOT NULL AND day <= ?", con,
                        params=(LAST_ALLOWED,)).drop_duplicates("broker_order_id")
        s["sig_found"] = 1
        x = x.merge(s, on="broker_order_id", how="left")
        con.close()
        x["acct"] = acct
        parts.append(x)
    T = pd.concat(parts, ignore_index=True)
    T["entry_time"] = pd.to_datetime(T["entry_time"], utc=True, format="mixed").dt.tz_convert(ET)
    T["exit_time"] = pd.to_datetime(T["exit_time"], utc=True, format="mixed").dt.tz_convert(ET)
    info["sql_date_ne_et_date"] = int((T["date"] != T["entry_time"].dt.strftime("%Y-%m-%d")).sum())
    T["date"] = T["entry_time"].dt.strftime("%Y-%m-%d")
    T = T[T.date <= LAST_ALLOWED].reset_index(drop=True)          # second fence, on the ET entry date
    info["closed_run1_before_dedup"] = len(T)
    T["sig_missing"] = T["sig_found"].isna().astype(int)
    T["has_exit_parts"] = T["trade_meta"].fillna("").astype(str).str.contains("exit_parts=", regex=False).astype(int)
    # ---- cost basis: v2 (signals.info as meta) for the audit column, v3 (trades.meta) for `r`
    T["meta"] = T["sig_info"]
    T["r_v2basis"] = cost_r_lr8(T, cfg).astype(float)
    T["meta"] = T["trade_meta"]
    T["r"] = cost_r_lr8(T, cfg).astype(float)
    T["meta"] = T["sig_info"]                                      # decision-time info only from here on
    T = T.drop(columns=["trade_meta", "sig_info", "sig_found"])
    ok3 = T.r.notna() & np.isfinite(T.r)
    ok2 = T.r_v2basis.notna() & np.isfinite(T.r_v2basis)
    info["r_finite_v3_not_v2"] = int((ok3 & ~ok2).sum())
    info["r_finite_v2_not_v3"] = int((ok2 & ~ok3).sum())
    T = T[ok3]
    info["after_r_filter"] = len(T)
    T["k"] = T.strategy + "|" + T.symbol + "|" + T.date + "|" + T.entry_time.dt.strftime("%H:%M")
    order = {a: i for i, a in enumerate(BRANCHES)}
    T = T.sort_values("acct", key=lambda s: s.map(order), kind="mergesort").drop_duplicates("k")
    T["lot_id"] = T["acct"] + ":" + T["id"].astype(str)
    return T.sort_values("entry_time").reset_index(drop=True), info


def pull(jdir: Path, cache: Path) -> None:
    """v2's paced pull, as it is. It loads the lots with v2.load_trades (same rows as load_trades above: the fence,
    joins and de-duplication key are identical; BUILD_CHECKS compares the counts)."""
    v2.pull(jdir, cache)


def decision_geometry(T: pd.DataFrame) -> pd.DataFrame:
    """The five fill-built inputs with the decision's reference price in place of the fill (PREREG section 5; the
    formulas of runs/2026-12-30-KM-never-worked/skeptic_leak.py). stop / target are the lot's journal levels."""
    T["ref_missing"] = T["ref_price"].isna().astype(int)
    ref = T["ref_price"].where(T["ref_price"].notna(), T["entry"])
    T["stop_pct_dec"] = (ref - T["stop"]).abs() / ref * 100
    T["stop_atr_dec"] = T["stop_pct_dec"] / T["atr_pct_prior"]
    T["tgt_r_dec"] = ((T["target"] - ref).abs() / (ref - T["stop"]).abs()).where(T["target"].notna())
    T["log_price_dec"] = np.log(ref.clip(lower=0.5))
    a_usd = T["atr_pct_prior"] / 100 * T["prev_close"]             # ATR$ on the bar basis
    T["dist_vwap_atr_dec"] = T["dist_vwap_atr"] + T["side"] * (ref - T["entry"]) / T["px_factor"] / a_usd
    # audit only: where the fill landed against the decision price, in R (known at the fill, never an input)
    T["slip_r"] = T["side"] * (T["entry"] - T["ref_price"]) / T["stop_dist"]
    for c in ("stop_atr_dec", "tgt_r_dec", "dist_vwap_atr_dec", "slip_r"):
        T[c] = T[c].replace([np.inf, -np.inf], np.nan)
    return T


def twin_columns(T: pd.DataFrame) -> pd.DataFrame:
    T["twin_key"] = (T["symbol"] + "|" + T["date"] + "|" + T["side"].astype(int).astype(str) + "|"
                     + T["entry_time"].dt.strftime("%H:%M"))
    T["twin_n"] = T.groupby("twin_key")["twin_key"].transform("size").astype(int)
    o = T.sort_values(["entry_time", "lot_id"], kind="mergesort")
    T["sym_seq"] = o.groupby(["strategy", "symbol", "date"]).cumcount().reindex(T.index).astype(int)
    return T


def build(jdir: Path, cache: Path, out: str) -> None:
    assert (cache / "daily.parquet").exists() and (cache / "m5.parquet").exists(), "bar cache missing: run pull"
    T, info = load_trades(jdir)
    assert T.date.max() <= LAST_ALLOWED and T.date.min() >= FIRST_ALLOWED, (T.date.min(), T.date.max())
    assert not ((T.date >= v0.LOCK_START) & (T.date <= v0.LOCK_END)).any()
    # ---- v0 pipeline, same calls in the same order as build_dataset.main() / v2.build (meta = signals.info)
    T = v0.journal_feats(v0.meta_feats(T))
    T = v0.setup_form(T)                             # running records on the v3 `r` (W6 baseline only)
    D = v0.fetch_daily(cache, [], "", "")            # cache hit only (asserted above)
    T = v0.daily_feats(T, D)
    B = v0.fetch_intraday(cache, T[["symbol", "date"]].drop_duplicates())
    assert B.date.max() <= LAST_ALLOWED and D.date.max() <= LAST_ALLOWED
    assert D.date.min() > v0.LOCK_END and B.date.min() > v0.LOCK_END
    T = v0.intraday_feats(T, B)
    # ---- v1 / v2 corrections: price basis on every lot, dist_vwap_atr on the bar basis
    T["basis_f"] = v2.basis_audit(T, B).values
    T["px_factor"] = v1.price_basis(T, B).values
    T["split_fix"] = (T["px_factor"] != 1.0).astype(int)
    resid = T["basis_f"] / T["px_factor"]
    T["basis_unsettled"] = ((resid < 0.8) | (resid > 1.25)).astype(int)
    a = T["atr_pct_prior"] / 100 * T["prev_close"]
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
    # ---- audit / outcome columns
    T["stop_dist"] = (T["entry"] - T["stop"]).abs()
    ok = np.isfinite(T["stop_dist"]) & (T["stop_dist"] > 0)
    T["hold_min"] = (T["exit_time"] - T["entry_time"]).dt.total_seconds() / 60
    T["r_gross"] = (T["side"] * (T["exit"] - T["entry"]) / T["stop_dist"]).where(ok)
    T["sig_ts"] = pd.to_datetime(T["sig_ts"], utc=True, format="mixed").dt.tz_convert(ET)
    n0 = len(T)
    bad_stop, unsettled = ~ok, T["basis_unsettled"] == 1
    info.update(rows_before_drops=n0, dropped_bad_stop=int(bad_stop.sum()),
                dropped_basis_unsettled=int((unsettled & ~bad_stop).sum()))
    T[bad_stop | unsettled][["lot_id", "strategy", "symbol", "date", "entry", "stop", "basis_f", "px_factor"]].to_csv(
        str(out) + ".dropped.csv", index=False)
    T = T[~(bad_stop | unsettled)].reset_index(drop=True)
    T = decision_geometry(T)
    T = T.sort_values("entry_time", kind="mergesort").reset_index(drop=True)
    T = twin_columns(T)
    cols = ID_COLS + FEATURES + DEC_COLS + OUTCOME_COLS + AUDIT_COLS + EXTRA_AUDIT
    assert len(set(cols)) == len(cols) and T["lot_id"].is_unique
    assert set(GEOD + STATE) <= set(cols)
    T[cols].to_parquet(out)
    info.update(rows=len(T), sessions=int(T.date.nunique()), setups=int(T.strategy.nunique()),
                date_min=T.date.min(), date_max=T.date.max(), split_fix=int(T.split_fix.sum()),
                split_symbols=int(T[T.split_fix == 1].symbol.nunique()),
                r_differs_from_v2basis=int(((T.r - T.r_v2basis).abs() > 1e-9).sum()),
                has_exit_parts=int(T.has_exit_parts.sum()), ref_missing=int(T.ref_missing.sum()),
                sig_missing=int(T.sig_missing.sum()),
                bars_date_min=B.date.min(), bars_date_max=B.date.max(), daily_date_min=D.date.min(),
                daily_date_max=D.date.max(), columns=cols, fill_built=FILL_BUILT, form_cols_w6_only=FORM_COLS,
                geod=GEOD, state=STATE)
    Path(str(out) + ".info.json").write_text(json.dumps(info, indent=1, default=str))
    print(json.dumps({k: v for k, v in info.items() if k != "columns"}, indent=1, default=str))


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
