"""Kestrel-M v6 (KM-06): ONE point-in-time builder of entry features for Live lots, with a "known at" stamp per
column (the registry). Pre-registered in research/kestrel/runs/2027-01-02-KM-feature-library/PREREG.md section 2.

    python research/kestrel/model/v6_features.py build <journal dir> <bar cache dir> <out dir>
    python research/kestrel/model/v6_features.py selftest

    import v6_features as v6
    ids, features, labels, audit, registry = v6.build(journals_dir, bar_cache_dir)          # the five outputs
    raw = v6.load_raw(journals_dir, bar_cache_dir); B = v6.build_from_raw(raw, plugins=[...])  # battery / plug-ins

What it is: the v0 30 inputs + v3's 5 decision-time (`*_dec`) columns + `fam_code`, NO new feature. The formulas
are the v0 / v1 / v2 / v3 functions, imported and never edited (build_dataset.py, v1_/v2_/v3_build_dataset.py).
What is new code here (each item is listed in BUILD.md "Deviations"):
  1. loader: journal rows are read into frames (trades WITHOUT the `exit_time IS NOT NULL` filter, signals apart) so
     the leak battery can delete or perturb the future and rebuild; lots still open are kept only on request.
  2. the four signal-time geometry columns are built from the SIGNALS ROW only (ref_price, stop, target); where a
     lot has no signals row they are missing (v3 fell back to the fill on 3 lots: a K2 value under a K1 name).
  3. the split-basis table (symbol -> ratio, last off-basis date) is bar-cache metadata, computed once at load with
     v1.price_basis and carried with the cache; no rebuild re-derives it from a cut or perturbed world.
  4. `fam_code` is coded from TRAINING sessions only (train.prep codes it on the whole window).
  5. four frames (ids / features / labels / audit) and a registry; a label or audit column cannot be requested as
     a feature; a source of class K3 (exit fields, trades.meta, mfe / mae, R) is refused as a feature source.
Known-at classes, ordered: K0 prior close < K1 signal time < K2 fill < K3 outcome.
As-of rules: a K0 column reads daily bars of EARLIER sessions only; a K1 column may add today's open and the
signals row; a K2 column may add the fill and 5-minute bars that CLOSED at or before the fill (bar start + 5 min
<= fill time: a bar stamped at or after the fill is never read, nor is the bar that holds the fill), lots entered
before the fill and lots closed before the fill.
Source: Live (paper fills), run 1, ten journals incl. Graveyard as data, identical signals once, R after LR8 costs
(mcf.costs.cost_r_lr8 on trades.meta, COSTING ONLY). Fence: sessions 2026-10-06..2026-12-24, asserted at every
load; sessions from 2026-12-28 are reserved and never queried; the locked block 2024-11-01..2025-02-28 is never read.
No model is fitted here, no score is computed, no outcome is crossed with a feature. Report only: nothing here is,
or may be worded as, a live filter, gate, skip, cap or size (rule 26).
Educational only - not financial advice. Research only: no orders, nothing on the trading path.
"""
from __future__ import annotations

import copy
import hashlib
import json
import sqlite3
import sys
from dataclasses import dataclass, field, replace
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_dataset as v0  # noqa: E402
import v1_build_dataset as v1  # noqa: E402
import v2_build_dataset as v2  # noqa: E402
import v3_build_dataset as v3  # noqa: E402
from mcf.config import load_config  # noqa: E402
from mcf.costs import cost_r_lr8  # noqa: E402
from mcf.research.shadow_calib import BRANCHES  # noqa: E402

ET = v0.ET
FIRST_ALLOWED, LAST_ALLOWED = v3.FIRST_ALLOWED, v3.LAST_ALLOWED
assert (FIRST_ALLOWED, LAST_ALLOWED) == ("2026-10-06", "2026-12-24")
LOCK_START, LOCK_END = v0.LOCK_START, v0.LOCK_END
FAM_TOP, FAM_TRAIN_SESSIONS = 40, 20              # train.prep's top 40; PLAN.md section 4's first training window

# ------------------------------------------------------------------ pinned bar cache (pulled 2027-01-02, v3 pull)
PINNED_BARS = {"pull_date": "2027-01-02",
               "daily_sha256": "b71ad746131622b61d87c90f56a2f3e62d0920d5c04a2f54ce4e134246e133e1",
               "m5_sha256": "25eda0544f9e881b5080a211a19453097f0afaac3cf32ae2c2607b66cae29b7b",
               "daily_rows": 218061, "m5_rows": 1889002}

# ------------------------------------------------------------------ known-at classes and the source table (fixed)
K = ["K0", "K1", "K2", "K3"]
K_TEXT = {"K0": "prior close", "K1": "signal time", "K2": "fill", "K3": "outcome"}
SOURCE_CLASS = {
    "static:setup_name": "K0",                       # strategy / family name
    "daily_bars:prior_sessions": "K0",               # daily bars with date < session date
    "journal_history:training_sessions": "K0",       # lots of whole EARLIER sessions (fold training window)
    "bar_cache:basis_table": "K0",                   # cache metadata: split ratio between trade date and pull date
    "daily_bars:today_open": "K1",                   # today's open print (09:30; no signal before 09:50)
    "signals_row": "K1",                             # signals.ts / side / ref_price / stop / target
    "signals.info": "K1",                            # decision-time quote JSON (insert-only)
    "m5_bars:closed_by_signal": "K1",                # 5-minute bars with end <= signal stamp (no library column)
    "trades:entry_fields": "K2",                     # trades.entry / entry_time / stop / target / shares
    "m5_bars:closed_by_fill": "K2",                  # 5-minute bars with end <= fill time
    "journal_history:entered_before_fill": "K2",     # lots with entry_time < this fill
    "journal_history:closed_before_fill": "K2",      # lots with exit_time < this fill (their R included)
    # ---- K3: refused as a feature source
    "trades:exit_fields": "K3",                      # exit, exit_time, exit_reason, pnl, pnl_adj, r_multiple
    "trades.meta": "K3",                             # exit tokens are appended to it (A1); costing only
    "journal:mfe_mae": "K3",
    "labels:r": "K3",
}
K1_RAW_FIELDS = ["ref_price", "sig_stop", "sig_target", "sig_ts", "sig_info"]
K3_RAW_FIELDS = ["exit", "exit_time", "exit_reason", "pnl", "pnl_adj", "r_multiple", "mfe_r", "mae_r", "trade_meta"]

# ------------------------------------------------------------------ column lists (v0 / v3, unchanged)
ID_COLS = ["lot_id", "strategy", "family", "symbol", "acct", "date", "entry_time", "side"]
V0_FEATURES = list(v0.FEATURES)                      # the 30 v0 inputs
DEC_COLS = list(v3.DEC_COLS)
FEATURE_COLS = V0_FEATURES + DEC_COLS                # the 35 feature columns
GEOD, STATE = list(v3.GEOD), list(v3.STATE)          # named subsets (v3)
FILL_BUILT, FORM_COLS = list(v3.FILL_BUILT), list(v3.FORM_COLS)
LABEL_COLS = list(v3.OUTCOME_COLS)                   # r, r_v2basis, r_gross, has_exit_parts
AUDIT_COLS = list(v3.AUDIT_COLS) + list(v3.EXTRA_AUDIT)
LABEL_FILE_EXTRA = ["exit_reason", "exit_time", "hold_min"]      # K3 outcome facts written beside the labels file
assert len(FEATURE_COLS) == 35 and len(AUDIT_COLS) == 25 and len(LABEL_COLS) == 4
assert len(ID_COLS + [c for c in FEATURE_COLS if c != "side"] + LABEL_COLS + AUDIT_COLS) == 71

PATH_COLS = ["mins_from_open", "spy_vs_open", "spy_vs_0950", "day_lots_before", "setup_lots_today_before",
             "sym_lots_today_before"]
COST_TIED = ["spread_bps", "stop_cost_r", "stop_pct", "stop_pct_dec", "stop_atr", "stop_atr_dec", "log_price",
             "log_price_dec"]
M5_COLS = ["dist_vwap_atr", "dist_vwap_atr_dec", "from_open_atr", "range_pos", "range_so_far_atr", "or_pos",
           "rvol_so_far", "spy_vs_open", "spy_vs_0950"]

_S = {"day0": "daily_bars:prior_sessions", "open": "daily_bars:today_open", "sig": "signals_row",
      "info": "signals.info", "ent": "trades:entry_fields", "m5": "m5_bars:closed_by_fill",
      "ent_b": "journal_history:entered_before_fill", "cls_b": "journal_history:closed_before_fill",
      "basis": "bar_cache:basis_table", "name": "static:setup_name", "train": "journal_history:training_sessions"}
_MISS = {"none": "never missing by construction",
         "norow": "no signals row for the lot's broker order",
         "quote": "no signals row, or the key is absent from signals.info",
         "costf": "structural: written only where the cost filter is on (by account and date) / no signals row",
         "notgt": "structural: the setup has no target",
         "hist": "fewer than 5 earlier daily bars in the cache for the symbol, or no daily bar for the session",
         "bar": "no 5-minute bar closed before the fill, or a daily input is missing",
         "or": "fill before 09:45, zero opening range, or no closed bar",
         "spy950": "structural: fill before 09:50",
         "rec": "structural: the setup / family has no lot closed before this fill"}
# name: (formula, sources, known_at, missing cause, quote key checked by the battery's plain reader)
_SPEC = {
    "side": ("trade side (+1 long / -1 short) = the signal's side", ["sig"], "K1", "none", "row.side"),
    "mins_from_open": ("minutes from 09:30 ET to the FILL minute", ["ent"], "K2", "none", None),
    "stop_pct": ("|fill - stop| / fill x 100", ["ent"], "K2", "none", None),
    "stop_atr": ("stop_pct / atr_pct_prior", ["ent", "day0"], "K2", "hist", None),
    "tgt_r": ("|target - fill| / |fill - stop|", ["ent"], "K2", "notgt", None),
    "log_price": ("ln(max(fill, 0.5))", ["ent"], "K2", "none", None),
    "spread_bps": ("signals.info['spread_bps'] (decision-time quoted spread, bps)", ["info"], "K1", "quote",
                   "info.spread_bps"),
    "stop_cost_r": ("signals.info['stop_cost_r'] (the cost filter's own decision-time arithmetic)", ["info"], "K1",
                    "costf", "info.stop_cost_r"),
    "day_lots_before": ("Live lots (any setup, identical signals once) entered this session before this fill",
                        ["ent_b"], "K2", "none", None),
    "setup_lots_today_before": ("the same, this setup only", ["ent_b"], "K2", "none", None),
    "sym_lots_today_before": ("the same, this symbol only", ["ent_b"], "K2", "none", None),
    "setup_n_prior": ("number of this setup's lots CLOSED before this fill", ["cls_b"], "K2", "none", None),
    "setup_avg_prior": ("mean R (LR8) of those lots", ["cls_b"], "K2", "rec", None),
    "setup_last10_prior": ("mean R (LR8) of the last 10 of those lots", ["cls_b"], "K2", "rec", None),
    "setup_shrunk_prior": ("n/(n+150) x avg + 150/(n+150) x (-0.10) (C3-BAR2 form)", ["cls_b"], "K2", "none", None),
    "fam_n_prior": ("number of the family's lots CLOSED before this fill", ["cls_b"], "K2", "none", None),
    "fam_avg_prior": ("mean R (LR8) of those lots", ["cls_b"], "K2", "rec", None),
    "gap_pct": ("(today's open / prior close - 1) x 100", ["open", "day0"], "K1", "hist", None),
    "gap_atr": ("gap_pct / atr_pct_prior", ["open", "day0"], "K1", "hist", None),
    "atr_pct_prior": ("14-day ATR (>= 5 earlier days) / prior close x 100, earlier sessions only", ["day0"], "K0",
                      "hist", None),
    "log_adv": ("log10(max(20-day mean of close x volume, 1e5)), earlier sessions only", ["day0"], "K0", "hist",
                None),
    "ret5d_prior": ("(prior close / close 5 sessions before it - 1) x 100", ["day0"], "K0", "hist", None),
    "dist_vwap_atr": ("side x (fill / basis ratio - VWAP of closed bars) / ATR$", ["ent", "m5", "day0", "basis"],
                      "K2", "bar", None),
    "from_open_atr": ("side x (last closed bar's close - first bar's open) / ATR$", ["m5", "day0", "sig"], "K2",
                      "bar", None),
    "range_pos": ("(last closed close - low so far) / (high so far - low so far), closed bars", ["m5"], "K2", "bar",
                  None),
    "range_so_far_atr": ("(high so far - low so far) / ATR$, closed bars", ["m5", "day0"], "K2", "bar", None),
    "or_pos": ("(last closed close - 09:30-09:45 low) / (09:30-09:45 range), from 09:45", ["m5"], "K2", "or", None),
    "rvol_so_far": ("volume of closed bars / 20-day mean daily volume (earlier sessions)", ["m5", "day0"], "K2",
                    "bar", None),
    "spy_vs_open": ("side x (SPY last closed close / SPY first bar's open - 1) x 100", ["m5", "sig"], "K2", "bar",
                    None),
    "spy_vs_0950": ("side x (SPY last closed close / SPY 09:45 bar's close - 1) x 100, fills from 09:50",
                    ["m5", "sig", "ent"], "K2", "spy950", None),
    "stop_pct_dec": ("|ref_price - signal stop| / ref_price x 100", ["sig"], "K1", "norow", "row.stop_pct_dec"),
    "stop_atr_dec": ("stop_pct_dec / atr_pct_prior", ["sig", "day0"], "K1", "hist", None),
    "tgt_r_dec": ("|signal target - ref_price| / |ref_price - signal stop|", ["sig"], "K1", "notgt",
                  "row.tgt_r_dec"),
    "log_price_dec": ("ln(max(ref_price, 0.5))", ["sig"], "K1", "norow", "row.log_price_dec"),
    "dist_vwap_atr_dec": ("dist_vwap_atr + side x (ref_price - fill) / basis ratio / ATR$ (the fill where the "
                          "signals row is missing)", ["sig", "ent", "m5", "day0", "basis"], "K2", "bar", None),
    "fam_code": ("index of the family among the sorted top-40 families (by lot count) of the TRAINING sessions; "
                 "every other family = 'other'", ["name", "train"], "K0", "none", None),
}


def _library_registry() -> dict:
    out = {}
    for name, (formula, src, kat, miss, qk) in _SPEC.items():
        sources = [_S[s] for s in src]
        worst = max(K.index(SOURCE_CLASS[s]) for s in sources)
        assert worst < 3, f"{name}: a K3 source is refused as a feature source"
        assert K.index(kat) >= worst, f"{name}: stamp earlier than a source"
        grp = [g for g, cols in (("v0", V0_FEATURES), ("GEOD", GEOD), ("STATE", STATE)) if name in cols]
        out[name] = {"formula": formula, "sources": sources, "known_at": kat, "known_at_text": K_TEXT[kat],
                     "fill_built": name in FILL_BUILT, "cost_tied": name in COST_TIED, "path": name in PATH_COLS,
                     "record_built": name in FORM_COLS, "m5_built": name in M5_COLS,
                     "bar_built": any(s.startswith(("m5_bars", "daily_bars")) for s in sources),
                     "groups": grp, "missing_cause": _MISS[miss], "quote_key": qk, "plugin": False}
    return out


LIBRARY_REGISTRY = _library_registry()
assert set(LIBRARY_REGISTRY) == set(FEATURE_COLS) | {"fam_code"}


# ------------------------------------------------------------------ raw data (the only reader of journals / bars)
@dataclass
class Raw:
    trades: pd.DataFrame        # run-1 paper trades of the ten journals, OPEN lots included, date <= last
    signals: pd.DataFrame       # submitted signals rows (one per broker order), day <= last
    daily: pd.DataFrame         # symbol, date, open, high, low, close, volume
    m5: pd.DataFrame            # symbol, timestamp (ET, bar START), open, high, low, close, volume, vwap, date
    sessions: list              # every session date of the fenced window (full world; worlds inherit it)
    px_table: dict              # symbol -> (journal price / bar price, last off-basis date): cache metadata
    manifest: dict = field(default_factory=dict)
    journals_dir: str | None = None
    cache_dir: str | None = None
    last: str = LAST_ALLOWED

    def derive(self, **kw) -> "Raw":
        """A world derived from this one (cut / perturbed / sampled): frames replaced, metadata inherited."""
        return replace(self, **kw)


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def bar_manifest(cache: Path, daily: pd.DataFrame | None = None, m5: pd.DataFrame | None = None) -> dict:
    m = {"daily_sha256": _sha256(Path(cache) / "daily.parquet"), "m5_sha256": _sha256(Path(cache) / "m5.parquet"),
         "pinned": dict(PINNED_BARS)}
    if daily is not None:
        m.update(daily_rows=int(len(daily)), m5_rows=int(len(m5)), daily_date_min=str(daily.date.min()),
                 daily_date_max=str(daily.date.max()), m5_date_min=str(m5.date.min()), m5_date_max=str(m5.date.max()))
    m["match"] = bool(m["daily_sha256"] == PINNED_BARS["daily_sha256"] and m["m5_sha256"] == PINNED_BARS["m5_sha256"])
    return m


def _et(s: pd.Series) -> pd.Series:
    return pd.to_datetime(s, utc=True, format="mixed").dt.tz_convert(ET)


def assert_fence(trades: pd.DataFrame, signals: pd.DataFrame, daily: pd.DataFrame, m5: pd.DataFrame,
                 last: str = LAST_ALLOWED) -> None:
    """The date fence and the locked block, asserted on every frame a build reads."""
    assert last <= LAST_ALLOWED, "sessions after 2026-12-24 are reserved (KM-09 / 11 / 17 / 19)"
    if len(trades):
        d = trades["entry_time"].dt.strftime("%Y-%m-%d")
        assert d.max() <= last and d.min() >= FIRST_ALLOWED, (d.min(), d.max())
        assert not ((d >= LOCK_START) & (d <= LOCK_END)).any()
    if len(signals) and signals["sig_ts"].notna().any():
        assert signals["sig_ts"].dropna().dt.strftime("%Y-%m-%d").max() <= last
    if len(m5):
        assert m5["date"].max() <= last and m5["date"].min() > LOCK_END
    if len(daily):
        assert daily["date"].max() <= last and daily["date"].min() > LOCK_END


def load_raw(journals_dir, bar_cache_dir, last: str = LAST_ALLOWED) -> Raw:
    """NEW CODE (deviation 1). Same joins, fence and filters as v3.load_trades except: journal rows stay in frames,
    the `exit_time IS NOT NULL` filter moves to build_from_raw, and the signals rows are kept apart. Read-only."""
    assert last <= LAST_ALLOWED, "sessions after 2026-12-24 are reserved (KM-09 / 11 / 17 / 19)"
    jdir, cache = Path(journals_dir), Path(bar_cache_dir)
    assert (cache / "daily.parquet").exists() and (cache / "m5.parquet").exists(), "bar cache missing (no pull here)"
    tp, sp = [], []
    for acct, br in BRANCHES.items():
        p = jdir / ("journal.db" if br == "mcf-data" else f"{br}.db")
        con = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
        x = pd.read_sql(
            "SELECT t.id, strategy, symbol, side, date, signal_time, entry_time, exit_time, entry, stop, target, exit, "
            "exit_reason, shares, pnl, pnl_adj, r_multiple, mfe_r, mae_r, t.meta AS trade_meta, t.broker_order_id "
            "FROM trades t JOIN runs r ON r.id = t.run_id WHERE t.run_id = 1 AND r.kind = 'paper' "
            "AND entry_time IS NOT NULL AND t.date <= ?", con, params=(last,))
        s = pd.read_sql("SELECT broker_order_id, info AS sig_info, ref_price, stop AS sig_stop, target AS sig_target, "
                        "ts AS sig_ts, side AS sig_side, day AS sig_day FROM signals WHERE run_id = 1 "
                        "AND status = 'submitted' AND broker_order_id IS NOT NULL AND day <= ?", con,
                        params=(last,)).drop_duplicates("broker_order_id")
        con.close()
        x["acct"], s["acct"] = acct, acct
        tp.append(x)
        sp.append(s)
    T, S = pd.concat(tp, ignore_index=True), pd.concat(sp, ignore_index=True)
    T["entry_time"], T["exit_time"] = _et(T["entry_time"]), _et(T["exit_time"])
    T = T[T["entry_time"].dt.strftime("%Y-%m-%d") <= last].reset_index(drop=True)     # second fence: ET entry date
    assert (S["sig_day"] <= last).all()
    S["sig_ts"] = _et(S["sig_ts"])
    S = S.drop(columns=["sig_day"])
    D, B = pd.read_parquet(cache / "daily.parquet"), pd.read_parquet(cache / "m5.parquet")
    assert_fence(T, S, D, B, last)
    raw = Raw(trades=T, signals=S, daily=D, m5=B, sessions=sorted(T["entry_time"].dt.strftime("%Y-%m-%d").unique()),
              px_table={}, manifest=bar_manifest(cache, D, B), journals_dir=str(jdir), cache_dir=str(cache), last=last)
    raw.px_table = basis_table(raw)
    return raw


def _dedup_sort(T: pd.DataFrame) -> pd.DataFrame:
    """Identical signals journaled by more than one account count once (v0 key and account order), then entry order.
    mergesort throughout (v0-v3 used the default sort for the last step: same result, no lot shares a fill stamp)."""
    T = T.copy()
    T["date"] = T["entry_time"].dt.strftime("%Y-%m-%d")
    T["k"] = T["strategy"] + "|" + T["symbol"] + "|" + T["date"] + "|" + T["entry_time"].dt.strftime("%H:%M")
    order = {a: i for i, a in enumerate(BRANCHES)}
    T = T.sort_values("acct", key=lambda s: s.map(order), kind="mergesort").drop_duplicates("k")
    T["lot_id"] = T["acct"] + ":" + T["id"].astype(str)
    return T.sort_values("entry_time", kind="mergesort").reset_index(drop=True)


def basis_table(raw: Raw) -> dict:
    """Split-basis table of the bar cache (deviation 3): v1.price_basis on the closed, de-duplicated lots of the
    FULL fenced data -> {symbol: (ratio, last off-basis date)}. It describes the cache (bars are split-adjusted as
    of the pull date, fills are as traded), so it travels with the cache into every derived world."""
    T = _dedup_sort(raw.trades[raw.trades["exit_time"].notna()])
    if not len(T) or not len(raw.m5):
        return {}
    px = v1.price_basis(T, raw.m5)
    off = T[px.values != 1.0].assign(px=px.values[px.values != 1.0])
    out = {}
    for sym, g in off.groupby("symbol"):
        assert g["px"].nunique() == 1, sym
        out[sym] = (float(g["px"].iloc[0]), str(g["date"].max()))
    return out


def px_from_table(T: pd.DataFrame, table: dict) -> np.ndarray:
    f = T["symbol"].map({s: v[0] for s, v in table.items()})
    last_off = T["symbol"].map({s: v[1] for s, v in table.items()})
    return np.where(f.notna().values & (T["date"].values <= last_off.fillna("").values), f.fillna(1.0).values, 1.0)


# ------------------------------------------------------------------ costing (trades.meta: COSTING ONLY)
_CFG: dict = {}
_R_MEMO: dict = {}
_COST_KEYS = ["acct", "id", "date", "side", "entry", "stop", "target", "shares", "pnl", "pnl_adj", "r_multiple",
              "exit", "exit_reason", "meta"]


def lr8_r(T: pd.DataFrame, meta_col: str) -> pd.Series:
    """R after LR8 costs per row (mcf.costs.cost_r_lr8, row-wise), NaN for a lot without an exit. Memoised on the
    row's own costing fields so that rebuilds of derived worlds only re-cost rows that changed."""
    if "cfg" not in _CFG:
        _CFG["cfg"] = load_config()
    out = pd.Series(np.nan, index=T.index, dtype=float)
    X = T[T["exit_time"].notna()].copy()
    if not len(X):
        return out
    X["meta"] = X[meta_col]
    h = pd.util.hash_pandas_object(X[_COST_KEYS].astype({"meta": "object", "exit_reason": "object"}),
                                   index=False).values
    miss = np.array([k not in _R_MEMO for k in h])
    if miss.any():
        r = cost_r_lr8(X[miss], _CFG["cfg"]).astype(float).values
        _R_MEMO.update(zip(h[miss], r))
    out.loc[X.index] = [_R_MEMO[k] for k in h]
    return out


# ------------------------------------------------------------------ feature stages
_M5_OUT = ["last_close", "cum_v", "cum_pv", "day_open", "day_hi", "day_lo", "or_hi", "or_lo", "vwap_so_far",
           "dist_vwap_atr", "from_open_atr", "range_pos", "range_so_far_atr", "or_pos", "rvol_so_far", "spy_last",
           "spy_open", "spy_0950", "spy_vs_open", "spy_vs_0950"]


def bar_stage(T: pd.DataFrame, D: pd.DataFrame, B: pd.DataFrame, table: dict, basis_repair: bool = True
              ) -> pd.DataFrame:
    """Daily and 5-minute features by the v0 functions (imported), then v1's basis repair of dist_vwap_atr (v2 / v3).
    The as-of rule lives in v0.daily_feats (shift(1): earlier sessions only; today's open for the gap) and in
    v0.intraday_feats (merge_asof backward on bar END <= fill time)."""
    if len(D):
        T = v0.daily_feats(T, D)
    else:                                            # a world with no daily bar at all
        T = T.reset_index(drop=True)
        for c in ("prev_close", "atr_pct_prior", "adv20_prior", "vol20_prior", "ret5d_prior", "gap_pct", "gap_atr",
                  "log_adv", "stop_atr"):
            T[c] = np.nan
    if len(B):
        T = v0.intraday_feats(T, B)
        T["basis_f"] = v2.basis_audit(T, B).values
        X = B[["symbol", "date", "timestamp", "close"]].copy()
        X["bar_end"] = v1._naive(X["timestamp"] + pd.Timedelta(minutes=5))
        L = pd.DataFrame({"symbol": T["symbol"], "date": T["date"], "t0": v1._naive(T["entry_time"])})
        fbe = v1._asof(L, "t0", X[["symbol", "date", "bar_end", "close"]], ["symbol", "date"])["bar_end"]
        assert (fbe.isna() | (fbe.values <= L["t0"].values)).all(), "feature bar after the fill"
        T["feat_bar_end"] = pd.to_datetime(fbe.values).tz_localize("UTC").tz_convert(ET)
    else:                                            # a world with no 5-minute bar at all (K0 as-of worlds)
        for c in _M5_OUT + ["basis_f"]:
            T[c] = np.nan
        T["feat_bar_end"] = pd.Series(pd.NaT, index=T.index, dtype=f"datetime64[ns, {ET}]")
    T["px_factor"] = px_from_table(T, table) if basis_repair else 1.0
    T["split_fix"] = (T["px_factor"] != 1.0).astype(int)
    resid = T["basis_f"] / T["px_factor"]
    T["basis_unsettled"] = ((resid < 0.8) | (resid > 1.25)).astype(int)
    a = T["atr_pct_prior"] / 100 * T["prev_close"]
    T["dist_vwap_atr_v0"] = T["dist_vwap_atr"]
    T["dist_vwap_atr"] = (T["entry"] / T["px_factor"] - T["vwap_so_far"]) / a * T["side"]
    return T


def decision_geometry(T: pd.DataFrame, strict: bool = True) -> pd.DataFrame:
    """v3.decision_geometry (imported) gives ref_missing, slip_r and dist_vwap_atr_dec. strict (default, deviation
    2): the four signal-time columns are rebuilt from the signals row alone and are missing without one."""
    T = v3.decision_geometry(T)
    if strict:
        ref, stp, tgt = T["ref_price"], T["sig_stop"], T["sig_target"]
        T["stop_pct_dec"] = (ref - stp).abs() / ref * 100
        T["stop_atr_dec"] = T["stop_pct_dec"] / T["atr_pct_prior"]
        T["tgt_r_dec"] = ((tgt - ref).abs() / (ref - stp).abs()).where(tgt.notna())
        T["log_price_dec"] = np.log(ref.clip(lower=0.5))
        for c in ("stop_atr_dec", "tgt_r_dec"):
            T[c] = T[c].replace([np.inf, -np.inf], np.nan)
    return T


def fam_code(family: pd.Series, date: pd.Series, train_dates=None, top: int = FAM_TOP) -> pd.Series:
    """train.prep's coding with the top families counted on `train_dates` only (deviation 4). train_dates=None is
    the whole-window coding of train.prep (a known fault, A5: kept for the as-published v0 read and plant P10)."""
    tr = family if train_dates is None else family[date.isin(list(train_dates))]
    keep = list(tr.value_counts().index[:top])
    fam = family.where(family.isin(keep), "other")
    cats = sorted(fam.unique()) if train_dates is None else sorted(set(keep) | {"other"})
    return fam.map({c: i for i, c in enumerate(cats)}).astype(int)


# ------------------------------------------------------------------ plug-ins (scratch plants; never library edits)
class Ctx:
    """Handed to every plug-in after the library columns exist. `W` is the working frame, one row per lot, with
    every raw field (K3 fields included: a plant needs them, the library never reads them for a feature). Join
    bars by the (symbol, date) key columns of W, never by re-deriving a date from a timestamp."""

    def __init__(self, W, raw, registry, opts):
        self.W, self.raw, self.registry, self.opts = W, raw, registry, opts
        self.labels: list[str] = []

    def add_feature(self, name, values, sources, known_at, formula="", flags=(), quote_key=None, replace=False,
                    force=False, **extra):
        """Add (or with replace=True overwrite) a feature column. A K3 source, or a stamp earlier than a source,
        is refused unless force=True (the battery's planted faults use force=True and must then be caught)."""
        assert replace or (name not in self.registry and name not in self.W.columns), f"{name} exists"
        unknown = [s for s in sources if s not in SOURCE_CLASS]
        worst = max([K.index(SOURCE_CLASS[s]) for s in sources if s in SOURCE_CLASS] or [0])
        if not force:
            assert not unknown, f"{name}: unknown source {unknown}"
            assert worst < 3, f"{name}: a K3 source is refused as a feature source"
            assert K.index(known_at) >= worst, f"{name}: stamp earlier than a source"
        self.W[name] = np.asarray(values) if not isinstance(values, pd.Series) else values.values
        e = {"formula": formula, "sources": list(sources), "known_at": known_at, "known_at_text": K_TEXT[known_at],
             "fill_built": "fill_built" in flags, "cost_tied": "cost_tied" in flags, "path": "path" in flags,
             "record_built": "record_built" in flags,
             "m5_built": any(s.startswith("m5_bars") for s in sources) or "m5_built" in flags,
             "bar_built": any(s.startswith(("m5_bars", "daily_bars")) for s in sources) or "bar_built" in flags,
             "groups": [], "missing_cause": "", "quote_key": quote_key, "plugin": True}
        e.update(extra)
        self.registry[name] = e

    def restamp(self, name, known_at, sources=None):
        """Change a column's declared stamp (and sources) without touching its values (plants P08 / P09)."""
        self.registry[name] = dict(self.registry[name], known_at=known_at, known_at_text=K_TEXT[known_at],
                                   plugin=True, **({"sources": list(sources)} if sources is not None else {}))

    def add_label(self, name, values):
        self.W[name] = np.asarray(values) if not isinstance(values, pd.Series) else values.values
        self.labels.append(name)


class Built:
    """(ids, features, labels, audit, registry) - unpacks as the five registered outputs; `.work` is the working
    frame (audit use and plug-ins only), `.info` the build counts."""

    def __init__(self, ids, features, labels, audit, registry, work, info):
        self.ids, self.features, self.labels, self.audit, self.registry = ids, features, labels, audit, registry
        self.work, self.info = work, info

    def __iter__(self):
        return iter((self.ids, self.features, self.labels, self.audit, self.registry))


# ------------------------------------------------------------------ the builder
def build_from_raw(raw: Raw, *, include_open: bool = False, strict: bool = True, basis_repair: bool = True,
                   cost_meta: str = "trade_meta", r_override: pd.Series | None = None,
                   fam_train_dates="first20", plugins=()) -> Built:
    """One row per Live lot. Options exist for the battery only:
    include_open  keep lots that have no exit yet (labels missing) - needed after a cut deletes the future;
    strict=False  v3's fallback to the fill on lots without a signals row (bit-parity mode for Bar I);
    basis_repair=False / cost_meta='sig_info'  re-create catalogue faults B1 / B3 (plants P15 / P17);
    r_override    Series lot_id -> R replacing the costed R BEFORE the record columns are built (L9);
    fam_train_dates  'first20' (sessions 1..20 of the window), a list of dates, 'whole' (train.prep) or None."""
    assert cost_meta in ("trade_meta", "sig_info")
    assert_fence(raw.trades, raw.signals, raw.daily, raw.m5, raw.last)
    info: dict = {"options": {"include_open": include_open, "strict": strict, "basis_repair": basis_repair,
                              "cost_meta": cost_meta, "r_override": r_override is not None,
                              "plugins": [getattr(p, "__name__", str(p)) for p in plugins]}}
    T = raw.trades.merge(raw.signals.assign(sig_found=1), on=["acct", "broker_order_id"], how="left")
    assert len(T) == len(raw.trades)
    T["date"] = T["entry_time"].dt.strftime("%Y-%m-%d")
    T["sig_missing"] = T["sig_found"].isna().astype(int)
    T["has_exit_parts"] = T["trade_meta"].fillna("").astype(str).str.contains("exit_parts=", regex=False).astype(int)
    closed = T["exit_time"].notna()
    info["rows_run1"], info["open_lots"] = int(len(T)), int((~closed).sum())
    T["r_v2basis"] = lr8_r(T, "sig_info")            # audit column (v0-v2 cost basis)
    T["r"] = lr8_r(T, cost_meta)                     # trades.meta -> parts_from_row: costing only
    ok = closed & T["r"].notna() & np.isfinite(T["r"])
    info["closed_run1_before_dedup"] = int(closed.sum())
    info["closed_r_not_finite"] = int((closed & ~ok).sum())
    T = T[ok | ~closed] if include_open else T[ok]
    T = _dedup_sort(T)
    info["after_dedup"] = int(len(T))
    if r_override is not None:
        T["r"] = T["lot_id"].map(r_override).where(T["exit_time"].notna()).astype(float)
    # ---- v0 pipeline on decision-time info only (meta = signals.info; the v0 parser never sees trades.meta)
    T["meta"] = T["sig_info"]
    T = v0.journal_feats(v0.meta_feats(T))
    T = v0.setup_form(T)                             # lots CLOSED before this fill (exit_time < entry_time)
    T = bar_stage(T, raw.daily, raw.m5, raw.px_table, basis_repair)
    T["stop_dist"] = (T["entry"] - T["stop"]).abs()
    good = np.isfinite(T["stop_dist"]) & (T["stop_dist"] > 0)
    T["hold_min"] = (T["exit_time"] - T["entry_time"]).dt.total_seconds() / 60
    T["r_gross"] = (T["side"] * (T["exit"] - T["entry"]) / T["stop_dist"]).where(good)
    # Deviation 6: v2 / v3 DROPPED a lot whose fill is off its own 5-minute bar after the repair (0 lots in the
    # reference data). That bar is not closed at the fill, so row membership would depend on a later price: the
    # library keeps the lot, counts it, and the battery's L2 fails the build on any such lot.
    bad_stop, unsettled = ~good, T["basis_unsettled"] == 1
    info.update(rows_before_drops=int(len(T)), dropped_bad_stop=int(bad_stop.sum()),
                basis_unsettled=int(unsettled.sum()), basis_unsettled_lot_ids=T.loc[unsettled, "lot_id"].tolist()[:500])
    T = T[~bad_stop].reset_index(drop=True)
    T = decision_geometry(T, strict)
    T = T.sort_values("entry_time", kind="mergesort").reset_index(drop=True)
    T = v3.twin_columns(T)
    registry = copy.deepcopy(LIBRARY_REGISTRY)
    feats = list(FEATURE_COLS)
    if fam_train_dates is not None:
        td = (raw.sessions[:FAM_TRAIN_SESSIONS] if isinstance(fam_train_dates, str) and fam_train_dates == "first20"
              else None if isinstance(fam_train_dates, str) and fam_train_dates == "whole" else sorted(fam_train_dates))
        T["fam_code"] = fam_code(T["family"], T["date"], td).values
        registry["fam_code"]["train_end"] = None if td is None else (max(td) if len(td) else None)
        registry["fam_code"]["train_sessions"] = None if td is None else len(td)
        feats.append("fam_code")
    else:
        registry.pop("fam_code")
    ctx = Ctx(T, raw, registry, info["options"])
    for p in plugins:
        p(ctx)
    T = ctx.W
    feats += [c for c in registry if c not in feats]
    for c in feats:
        registry[c]["missing_share"] = round(float(T[c].isna().mean()), 6) if len(T) else None
        registry[c]["dtype"] = str(T[c].dtype)
    assert T["lot_id"].is_unique
    info.update(rows=int(len(T)), sessions=int(T["date"].nunique()), setups=int(T["strategy"].nunique()),
                symbols=int(T["symbol"].nunique()), date_min=T["date"].min() if len(T) else None,
                date_max=T["date"].max() if len(T) else None, split_fix=int(T["split_fix"].sum()),
                split_symbols=int(T.loc[T["split_fix"] == 1, "symbol"].nunique()),
                r_differs_from_v2basis=int(((T["r"] - T["r_v2basis"]).abs() > 1e-9).sum()),
                has_exit_parts=int(T["has_exit_parts"].sum()), ref_missing=int(T["ref_missing"].sum()),
                sig_missing=int(T["sig_missing"].sum()), lots_per_acct=T["acct"].value_counts().to_dict())
    labels = LABEL_COLS + ctx.labels
    reg = {"version": "v6", "source": "Live (paper fills, run 1), ten journals incl. Graveyard, identical signals "
           "once, R after LR8 costs", "fence": [FIRST_ALLOWED, raw.last], "classes": K_TEXT,
           "source_classes": SOURCE_CLASS, "columns": {c: registry[c] for c in feats}, "ids": ID_COLS,
           "labels": labels, "audit": AUDIT_COLS, "label_start_default": {"r": "K2", "r_gross": "K2"},
           "manifest": raw.manifest, "px_table": {s: list(v) for s, v in raw.px_table.items()}, "build": info}
    return Built(T[ID_COLS].copy(), T[["lot_id"] + feats].copy(), T[["lot_id"] + labels].copy(),
                 T[["lot_id"] + AUDIT_COLS].copy(), reg, T, info)


def build(journals_dir, bar_cache_dir, last: str = LAST_ALLOWED, **kw) -> Built:
    """-> (ids, features, labels, audit, registry). The one call a study needs."""
    return build_from_raw(load_raw(journals_dir, bar_cache_dir, last), **kw)


# ------------------------------------------------------------------ guards
def feature_names(registry: dict) -> list[str]:
    return list(registry["columns"])


def select(built: Built, names) -> pd.DataFrame:
    """The requested feature columns (+ lot_id). A label, audit or unknown column raises."""
    reg = built.registry
    for n in names:
        if n in reg["labels"] or n in reg["audit"]:
            raise KeyError(f"{n} is a label / audit column and can never be requested as a feature")
        if n not in reg["columns"]:
            raise KeyError(f"{n} is not a registered feature")
    return built.features[["lot_id"] + list(names)]


def check_label(names, registry: dict, label_start_class: str) -> dict:
    """FAIL for every requested feature whose known-at class is LATER than the class at which the study's label
    starts (e.g. a label that starts at the signal, K1, with a fill-built K2 input)."""
    assert label_start_class in K
    out = {}
    for n in names:
        if n not in registry["columns"]:
            out[n] = "FAIL (not a registered feature)"
            continue
        ka = registry["columns"][n]["known_at"]
        out[n] = "PASS" if K.index(ka) <= K.index(label_start_class) else f"FAIL ({ka} input, label starts at {label_start_class})"
    return out


def check_sources(registry: dict) -> dict:
    """Provenance of every registered column against the fixed source table (the battery's L1 calls this)."""
    out = {}
    for n, e in registry["columns"].items():
        bad = []
        for s in e["sources"]:
            if s not in SOURCE_CLASS:
                bad.append(f"unknown source {s}")
            elif s == "trades.meta":
                bad.append("trades.meta as a feature source")
            elif SOURCE_CLASS[s] == "K3":
                bad.append(f"K3 source {s}")
            elif K.index(e["known_at"]) < K.index(SOURCE_CLASS[s]):
                bad.append(f"stamped {e['known_at']} but source {s} is {SOURCE_CLASS[s]}")
        if not e["sources"]:
            bad.append("no declared source")
        out[n] = bad
    return out


# ------------------------------------------------------------------ files
def write_outputs(B: Built, outdir) -> dict:
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    B.ids.merge(B.features.drop(columns=["side"]), on="lot_id").to_parquet(out / "v6_features.parquet")
    B.labels.merge(B.audit[["lot_id"] + LABEL_FILE_EXTRA], on="lot_id").to_parquet(out / "v6_labels.parquet")
    B.audit.to_parquet(out / "v6_audit.parquet")
    (out / "v6_registry.json").write_text(json.dumps(B.registry, indent=1, default=str))
    return {k: str(out / k) for k in ("v6_features.parquet", "v6_labels.parquet", "v6_audit.parquet",
                                      "v6_registry.json")}


# ------------------------------------------------------------------ self-test (synthetic bars; no journal, no model)
def _synthetic_raw() -> Raw:
    rng = np.random.default_rng(6)
    days = [d.strftime("%Y-%m-%d") for d in pd.bdate_range("2026-10-06", "2026-11-17")]
    d0, d1 = days[-2], days[-1]
    drows, mrows = [], []
    for sym, base in (("AAA", 50.0), ("BBB", 20.0), ("SPY", 600.0)):
        px = base * np.exp(np.cumsum(rng.normal(0, 0.01, len(days))))
        for d, c in zip(days, px):
            o = c * (1 + rng.normal(0, 0.004))
            drows.append((sym, d, o, max(o, c) * 1.01, min(o, c) * 0.99, c, int(rng.integers(5e5, 2e6))))
        for d in (d0, d1):
            o = [r for r in drows if r[0] == sym and r[1] == d][0][2]
            p = o * np.exp(np.cumsum(rng.normal(0, 0.002, 78)))
            for i in range(78):
                ts = pd.Timestamp(f"{d} 09:30", tz=ET) + pd.Timedelta(minutes=5 * i)
                op = o if i == 0 else p[i - 1]
                mrows.append((sym, ts, op, max(op, p[i]) * 1.001, min(op, p[i]) * 0.999, p[i],
                              int(rng.integers(1e3, 5e4)), (op + p[i]) / 2, d))
    D = pd.DataFrame(drows, columns=["symbol", "date", "open", "high", "low", "close", "volume"])
    B = pd.DataFrame(mrows, columns=["symbol", "timestamp", "open", "high", "low", "close", "volume", "vwap", "date"])
    B["timestamp"] = B["timestamp"].astype(f"datetime64[us, {ET}]")
    for k in ("open", "high", "low", "close", "vwap"):
        B[k] = B[k].astype("float32")

    def lot(i, sym, d, hhmmss, exit_hhmm, side, setup, reason, pnl_r):
        et = pd.Timestamp(f"{d} {hhmmss}", tz=ET)
        bar = B[(B.symbol == sym) & (B.timestamp <= et)].iloc[-1]
        entry = float(bar["close"])
        stop = entry * (1 - 0.01 * side)
        tgt = entry * (1 + 0.02 * side)
        sh = 100
        pnl = pnl_r * abs(entry - stop) * sh
        ex = entry + side * pnl / sh
        info = json.dumps({"bid": entry - 0.01, "ask": entry + 0.01, "spread_bps": 4.0 + i, "stop_cost_r": 0.05})
        meta = info + (";touch_fill" if reason == "target" else "") + ";costs=lr8"
        t = dict(id=i, strategy=setup, symbol=sym, side=side, date=d, signal_time=None, entry_time=et,
                 exit_time=pd.Timestamp(f"{d} {exit_hhmm}", tz=ET), entry=entry, stop=stop, target=tgt, exit=ex,
                 exit_reason=reason, shares=sh, pnl=pnl, pnl_adj=pnl - 1.0, r_multiple=pnl_r, mfe_r=max(pnl_r, 0.2),
                 mae_r=min(pnl_r, -0.1), trade_meta=meta, broker_order_id=f"o{i}", acct="primary")
        s = dict(broker_order_id=f"o{i}", sig_info=info, ref_price=entry - 0.02 * side, sig_stop=stop,
                 sig_target=tgt, sig_ts=et - pd.Timedelta(seconds=40), sig_side=side, acct="primary")
        return t, s
    spec = [(1, "AAA", d0, "10:12:30", "10:40:00", 1, "FAM-a", "target", 2.0),
            (2, "BBB", d0, "11:03:10", "12:00:00", -1, "FAM-b", "stop", -1.0),
            (3, "AAA", d1, "10:02:10", "11:31:00", 1, "FAM-a", "stop", -1.0),     # closes AFTER lot 4's fill
            (4, "BBB", d1, "10:47:20", "11:10:00", -1, "FAM-b", "target", 2.0),
            (5, "AAA", d1, "11:20:05", "12:05:00", 1, "FAM-a", "flatten", 0.3),   # lot 4 closed before, lot 3 not
            (6, "BBB", d1, "12:30:00", "13:00:00", 1, "OTH-c", "stop", -1.0)]     # fill exactly on a bar boundary
    ts_ = [lot(*x) for x in spec]
    T, S = pd.DataFrame([t for t, _ in ts_]), pd.DataFrame([s for _, s in ts_])
    for c in ("entry_time", "exit_time"):
        T[c] = T[c].astype(f"datetime64[us, {ET}]")
    S["sig_ts"] = S["sig_ts"].astype(f"datetime64[us, {ET}]")
    raw = Raw(trades=T, signals=S, daily=D, m5=B, sessions=[d0, d1], px_table={}, manifest={"synthetic": True})
    raw.px_table = basis_table(raw)
    return raw


def _same(a: pd.Series, b: pd.Series) -> bool:
    x, y = pd.to_numeric(a, errors="coerce").astype(float).values, pd.to_numeric(b, errors="coerce").astype(float).values
    return bool(((x == y) | (np.isnan(x) & np.isnan(y))).all())


def selftest() -> int:
    """Synthetic bars prove the as-of rule: a feature cannot see a bar stamped at or after its as-of time, and the
    test has teeth (changing the last bar a feature MAY see changes it)."""
    raw = _synthetic_raw()
    base = build_from_raw(raw, fam_train_dates=[raw.sessions[0]])
    F, W, reg = base.features.set_index("lot_id"), base.work.set_index("lot_id"), base.registry["columns"]
    fails, n = [], 0

    def check(name, cond):
        nonlocal n
        n += 1
        print(("ok   " if cond else "FAIL ") + name)
        if not cond:
            fails.append(name)

    check("6 synthetic lots, 36 registered columns", len(F) == 6 and len(reg) == 36)
    m5c = [c for c in reg if reg[c]["m5_built"]]
    k0 = [c for c in reg if reg[c]["known_at"] == "K0"]
    k01 = [c for c in reg if reg[c]["known_at"] in ("K0", "K1")]
    for lid in F.index:                                           # one lot at a time: its own as-of times
        w = W.loc[lid]
        fill, d = w["entry_time"], w["date"]
        B, D = raw.m5.copy(), raw.daily.copy()
        end = B["timestamp"] + pd.Timedelta(minutes=5)
        # (1) every bar NOT closed at the fill (this includes the bar that holds the fill and any bar stamped at
        #     or after it) is rewritten; daily bars of the session (except its open) and of later dates too
        fut = (end > fill) & (B["date"] == d)
        for k in ("open", "high", "low", "close", "vwap"):
            B.loc[fut, k] = (B.loc[fut, k] * 1.5).astype("float32")
        B.loc[fut, "volume"] = B.loc[fut, "volume"] * 7
        for k in ("high", "low", "close"):
            D.loc[D["date"] >= d, k] = D.loc[D["date"] >= d, k] * 1.5
        D.loc[D["date"] > d, "open"] = D.loc[D["date"] > d, "open"] * 1.5
        D.loc[D["date"] >= d, "volume"] = D.loc[D["date"] >= d, "volume"] * 7
        alt = build_from_raw(raw.derive(m5=B, daily=D), fam_train_dates=[raw.sessions[0]]).features.set_index("lot_id")
        check(f"{lid}: no feature moves when bars stamped at/after the fill (and unclosed) are rewritten",
              all(_same(F.loc[[lid], c], alt.loc[[lid], c]) for c in reg))
        # (2) the same with those bars physically deleted
        B2 = raw.m5[~fut]
        D2 = raw.daily[raw.daily["date"] <= d].copy()
        D2.loc[D2["date"] == d, ["high", "low", "close"]] = np.nan
        alt = build_from_raw(raw.derive(m5=B2, daily=D2, trades=raw.trades[raw.trades.entry_time <= fill]),
                             include_open=True, fam_train_dates=[raw.sessions[0]]).features.set_index("lot_id")
        bar_cols = [c for c in reg if reg[c]["bar_built"]]
        check(f"{lid}: bar features identical after deleting them", all(_same(F.loc[[lid], c], alt.loc[[lid], c])
                                                                       for c in bar_cols))
        # (3) teeth: rewrite the LAST bar the features may see (end <= fill) -> 5-minute columns must move
        B3 = raw.m5.copy()
        own = (end <= fill) & (B3["date"] == d)
        last_end = end[own & (B3["symbol"] == w["symbol"])].max()
        hit = own & (end == last_end)
        for k in ("open", "high", "low", "close", "vwap"):
            B3.loc[hit, k] = (B3.loc[hit, k] * 1.03).astype("float32")
        alt = build_from_raw(raw.derive(m5=B3), fam_train_dates=[raw.sessions[0]]).features.set_index("lot_id")
        moved = [c for c in m5c if not _same(F.loc[[lid], c], alt.loc[[lid], c])]
        check(f"{lid}: teeth - rewriting the last closed bar moves 5-minute columns ({len(moved)} of {len(m5c)})",
              len(moved) >= 5)
        # (4) K0 / K1 columns ignore every 5-minute bar and the fill price
        T4 = raw.trades.copy()
        T4.loc[T4["id"] == w["id"], "entry"] *= 1.002
        B4 = raw.m5.copy()
        for k in ("open", "high", "low", "close", "vwap"):
            B4[k] = (B4[k] * 1.2).astype("float32")
        alt = build_from_raw(raw.derive(m5=B4, trades=T4, px_table=raw.px_table),
                             fam_train_dates=[raw.sessions[0]]).features.set_index("lot_id")
        check(f"{lid}: K0 / K1 columns ignore the fill price and all 5-minute bars",
              all(_same(F.loc[[lid], c], alt.loc[[lid], c]) for c in k01))
        # (5) K0 columns ignore today's daily bar entirely; teeth on the prior close
        D5 = raw.daily.copy()
        D5.loc[D5["date"] == d, ["open", "high", "low", "close"]] *= 1.3
        alt = build_from_raw(raw.derive(daily=D5), fam_train_dates=[raw.sessions[0]]).features.set_index("lot_id")
        check(f"{lid}: K0 columns ignore today's daily bar", all(_same(F.loc[[lid], c], alt.loc[[lid], c]) for c in k0))
        D6 = raw.daily.copy()
        prev = D6.loc[(D6["date"] < d) & (D6["symbol"] == w["symbol"]), "date"].max()
        D6.loc[(D6["date"] == prev) & (D6["symbol"] == w["symbol"]), "close"] *= 1.05
        alt = build_from_raw(raw.derive(daily=D6), fam_train_dates=[raw.sessions[0]]).features.set_index("lot_id")
        check(f"{lid}: teeth - rewriting the prior close moves K0 columns",
              sum(not _same(F.loc[[lid], c], alt.loc[[lid], c]) for c in k0) >= 2)
    # (6) a fill exactly on a bar boundary reads the bar that ENDS there, not the one stamped there
    w6 = W.loc["primary:6"]
    check("boundary fill: last feature bar ends at the fill", w6["feat_bar_end"] == w6["entry_time"])
    # (7) record columns: closed-before-fill only
    check("record: lot 5 counts lot 1 (closed earlier) but not lot 3 (still open at its fill)",
          F.loc["primary:5", "setup_n_prior"] == 1 and F.loc["primary:3", "setup_n_prior"] == 1
          and F.loc["primary:4", "setup_n_prior"] == 1)
    # (8) own K3 fields never reach a feature
    T8 = raw.trades.copy()
    T8["exit_reason"] = "stop"
    T8["trade_meta"] = T8["trade_meta"].str.replace(";touch_fill", "", regex=False) + ";junk"
    T8["mfe_r"], T8["mae_r"] = 9.0, -9.0
    alt = build_from_raw(raw.derive(trades=T8), fam_train_dates=[raw.sessions[0]]).features.set_index("lot_id")
    check("K3: rewriting exit_reason / trades.meta suffix / mfe / mae moves no feature",
          all(_same(F[c], alt[c]) for c in reg))
    # (9) guards
    try:
        select(base, ["r"])
        check("guard: a label cannot be requested as a feature", False)
    except KeyError:
        check("guard: a label cannot be requested as a feature", True)
    try:
        select(base, ["exit_reason"])
        check("guard: an audit column cannot be requested as a feature", False)
    except KeyError:
        check("guard: an audit column cannot be requested as a feature", True)

    def bad_plugin(ctx):
        ctx.add_feature("leak", ctx.W["exit"].values, ["trades:exit_fields"], "K2")
    try:
        build_from_raw(raw, plugins=[bad_plugin])
        check("guard: a K3 source is refused", False)
    except AssertionError:
        check("guard: a K3 source is refused", True)
    cl = check_label(FILL_BUILT + ["spread_bps"], base.registry, "K1")
    check("check_label: fill-built inputs FAIL against a label that starts at the signal, spread_bps passes",
          all(cl[c].startswith("FAIL") for c in FILL_BUILT) and cl["spread_bps"] == "PASS")
    check("check_sources: the library registry is clean", not any(check_sources(base.registry).values()))
    # (10) a lot without a signals row: signal-time columns are missing, never the fill
    alt = build_from_raw(raw.derive(signals=raw.signals[raw.signals.broker_order_id != "o2"]),
                         fam_train_dates=[raw.sessions[0]]).features.set_index("lot_id")
    check("no signals row: the 4 signal-time geometry columns and the quote columns are missing",
          alt.loc["primary:2", ["stop_pct_dec", "stop_atr_dec", "tgt_r_dec", "log_price_dec", "spread_bps"]].isna().all())
    # (11) open lots survive a cut only on request, with features and no label
    T11 = raw.trades.copy()
    T11.loc[T11["id"] == 5, ["exit", "exit_time", "exit_reason", "pnl", "pnl_adj", "r_multiple"]] = [np.nan, pd.NaT, None, np.nan, np.nan, np.nan]
    a11 = build_from_raw(raw.derive(trades=T11), include_open=True, fam_train_dates=[raw.sessions[0]])
    check("open lot: kept on request, label missing, features equal",
          len(a11.features) == 6 and a11.labels.set_index("lot_id").loc["primary:5", "r"] != a11.labels.set_index("lot_id").loc["primary:5", "r"]
          and all(_same(F.loc[["primary:5"], c], a11.features.set_index("lot_id").loc[["primary:5"], c]) for c in reg))
    print(f"selftest: {n - len(fails)} of {n} checks passed")
    return 1 if fails else 0


def main():
    if len(sys.argv) >= 2 and sys.argv[1] == "selftest":
        raise SystemExit(selftest())
    if len(sys.argv) == 5 and sys.argv[1] == "build":
        B = build(sys.argv[2], sys.argv[3])
        paths = write_outputs(B, sys.argv[4])
        print(json.dumps({k: v for k, v in B.info.items() if k != "basis_unsettled_lot_ids"}, indent=1, default=str))
        print(json.dumps({"manifest_match": B.registry["manifest"].get("match"), "files": paths}, indent=1))
        return
    raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
