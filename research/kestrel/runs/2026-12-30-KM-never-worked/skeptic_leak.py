"""KM-02 adversarial skeptic, leaks and data lens (2026-12-30). Tries to break analyst A's registered run.

    python research/kestrel/runs/2026-12-30-KM-never-worked/skeptic_leak.py <journal dir> <bar cache dir> \
        <ds_v2.parquet> <oos_scores_v2.parquet> <out.json>
    python research/kestrel/runs/2026-12-30-KM-never-worked/skeptic_leak.py pull1m <bar cache dir> <ds_v2.parquet> \
        <oos_scores_v2.parquet>      (optional, before the main run: 1-minute bars for a sample of OOS lots)

Source: Live lots (paper fills), R after LR8 costs (mcf.costs.cost_r_lr8), sessions 2026-10-06..2026-12-24 only:
every SQL statement here carries `date <= '2026-12-24'` / `day <= '2026-12-24'`; the locked block
2024-11-01..2025-02-28 is never read (asserted on every frame). The main run makes no request (cache only).
`pull1m` is the only mode that calls Alpaca: GET only, keys from the environment (never printed), raw SIP 1-minute
bars for dates 2026-10-13..2026-12-24 only, 5 s sleep after every request (<= 12 requests / minute), cached.
Registered fits (M1, M2, M3) are re-fitted with v2_train's own functions and compared with analyst A's scores.
Everything else fitted here is POST-HOC, NOT PRE-REGISTERED, counted in `posthoc_configs`, and decides nothing.
trades.meta / mfe_r / exit fields are read as AUDIT columns only, never as model inputs.
Report only. Educational only - not financial advice.
"""
from __future__ import annotations

import json
import re
import sqlite3
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
sys.path.insert(0, ".")
sys.path.insert(0, "research/kestrel/model")
import build_dataset as v0b  # noqa: E402
import v2_train as A  # noqa: E402  (defs only; main() is not run)
from mcf.config import load_config  # noqa: E402
from mcf.costs import cost_r_lr8  # noqa: E402
from mcf.research.shadow_calib import BRANCHES  # noqa: E402
from train import BLOCK, HP, MIN_TRAIN, PURGE, tstat  # noqa: E402

LAST, FIRST, ET = "2026-12-24", "2026-10-06", "America/New_York"
EARLY_CLOSE = {"2026-11-27", "2026-12-24"}
RES: dict = {"source": "Live lots (paper fills), LR8 R after costs, sessions 2026-10-06..2026-12-24; OOS 2026-11-04..2026-12-24",
             "rule_change_context": "ARENA from session 2026-12-02 inside the OOS window; LR8 basis on every row"}


def fence(df, col):
    assert df[col].max() <= LAST, (col, df[col].max())
    assert not ((df[col] >= v0b.LOCK_START) & (df[col] <= v0b.LOCK_END)).any()


def rnd(x, k=4):
    if isinstance(x, dict):
        return {str(a): rnd(b, k) for a, b in x.items()}
    if isinstance(x, (list, tuple)):
        return [rnd(v, k) for v in x]
    if isinstance(x, (float, np.floating)):
        return None if not np.isfinite(x) else round(float(x), k)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    return x


def p1(P, ycol, m1, m2, b1, m3=None):
    """per-session AUC block: M1, M2, B1 (and M3) on label ycol, paired differences with day t."""
    s1, a1 = A.auc_sum(P, m1, ycol)
    out = {"lots": s1["n_lots"], "sessions": s1["sessions"], "M1": s1["auc_day_mean"], "M1_t": s1["day_t"],
           "M1_wo_best": s1["auc_mean_wo_best"], "M1_wo_best2": s1["auc_mean_wo_best2"], "M1_pooled": s1["auc_pooled"]}
    for k, c in [("M2", m2), ("B1", b1), ("M3", m3)]:
        if c is None:
            continue
        s, a = A.auc_sum(P, c, ycol)
        d = A.paired(a1, a)
        out.update({k: s["auc_day_mean"], f"{k}_t": s["day_t"], f"M1-{k}": d["mean"], f"M1-{k}_t": d["t"]})
    return out


def one_auc(P, col, ycol):
    s, _ = A.auc_sum(P, col, ycol)
    return {"lots": s["n_lots"], "sessions": s["sessions"], "auc": s["auc_day_mean"], "t": s["day_t"], "pooled": s["auc_pooled"]}


def m1_sample(D, P):
    """lots whose 1-minute bars are pulled: every lot (all sessions with a journal MFE) where the journal says worked
    and the 5-minute bar label says never-worked, plus 1,500 random scored OOS lots (default_rng(20261230))."""
    S = P[P.nw.notna()]
    dis = D[(D.nw_j == 0) & (D.nw_bar == 1)].lot_id
    rs = np.random.default_rng(20261230).choice(S.lot_id.to_numpy(), 1500, replace=False)
    return set(dis), set(rs)


def one_min_table(cache, L):
    """Per lot, from the cached raw 1-minute bars: the journal's own window rebuilt (floor of the entry minute .. exit),
    the same without the exit-minute bar, the window starting at the first bar AFTER the entry minute, and the
    entry-minute bar alone. Favourable excursion from the entry fill in units of |entry - stop|."""
    rows = []
    for d, g in L.groupby("date"):
        f = cache / "m1_skeptic" / f"{d}.parquet"
        if not f.exists():
            continue
        assert FIRST <= d <= LAST
        b = pd.read_parquet(f)
        b["ts"] = pd.to_datetime(b["timestamp"], utc=True)
        assert b.ts.dt.tz_convert(ET).dt.strftime("%Y-%m-%d").max() <= LAST
        bb = {k: v.sort_values("ts") for k, v in b.groupby("symbol")}
        for r_ in g.itertuples():
            v = bb.get(r_.symbol)
            if v is None:
                continue
            t0, t1 = r_.entry_time.tz_convert("UTC"), r_.exit_time.tz_convert("UTC")
            t0f, t1f = t0.floor("1min"), t1.floor("1min")
            ext, ts, risk_ = (v["high"].to_numpy() if r_.side == 1 else v["low"].to_numpy()), v["ts"], abs(r_.entry - r_.stop)

            def mfe(mask):
                x = ext[mask.to_numpy()]
                return r_.side * ((x.max() if r_.side == 1 else x.min()) - r_.entry) / risk_ if len(x) else np.nan
            rows.append((r_.lot_id, mfe((ts >= t0f) & (ts <= t1)), mfe((ts >= t0f) & (ts < t1f)), mfe((ts > t0f) & (ts <= t1)),
                         mfe(ts == t0f), int(((ts > t0f) & (ts <= t1)).sum())))
    return pd.DataFrame(rows, columns=["lot_id", "mfe_rep", "mfe_rep_noexitmin", "mfe_post", "mfe_entrymin", "n_post_bars"])


def pull1m(cache, ds_path, oos_path):
    import os
    import time

    import requests
    D, P = pd.read_parquet(ds_path), pd.read_parquet(oos_path)
    D, P = D[D.date <= LAST], P[P.date <= LAST]
    dis, rs = m1_sample(D, P)
    W = D[D.lot_id.isin(dis | rs)][["symbol", "date"]].drop_duplicates()
    assert W.date.max() <= LAST and W.date.min() >= FIRST
    out = cache / "m1_skeptic"
    out.mkdir(parents=True, exist_ok=True)
    hdr = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
    n_req = 0
    for d, g in W.groupby("date"):
        f = out / f"{d}.parquet"
        if f.exists():
            continue
        assert FIRST <= d <= LAST
        off = pd.Timestamp(f"{d} 09:30", tz=ET).strftime("%z")
        off = off[:3] + ":" + off[3:]
        syms, rows = sorted(g.symbol), []
        for i in range(0, len(syms), 25):                       # 25 symbols x <= 391 bars: one page
            token = None
            while True:
                q = dict(symbols=",".join(syms[i:i + 25]), timeframe="1Min", start=f"{d}T09:30:00{off}", end=f"{d}T16:00:00{off}",
                         limit=10000, adjustment="raw", feed="sip")
                if token:
                    q["page_token"] = token
                for k in range(4):
                    try:
                        r = requests.get("https://data.alpaca.markets/v2/stocks/bars", headers=hdr, params=q, timeout=90)
                        ok = r.status_code == 200
                    except Exception:  # noqa: BLE001
                        ok = False
                    n_req += 1
                    time.sleep(5.0)                             # after every request, success or not
                    if ok:
                        break
                    time.sleep(20 * (k + 1))
                else:
                    raise RuntimeError("request failed 4 times")
                j = r.json()
                for sym, bars in (j.get("bars") or {}).items():
                    rows += [(sym, b["t"], b["h"], b["l"]) for b in bars]
                token = j.get("next_page_token")
                if not token:
                    break
        pd.DataFrame(rows, columns=["symbol", "timestamp", "high", "low"]).to_parquet(f)
        print(time.strftime("%H:%M:%S"), "m1", d, "symbols", len(syms), "bars", len(rows), "requests so far", n_req, flush=True)
    print("PULL1M DONE requests", n_req, flush=True)


def main():
    if sys.argv[1] == "pull1m":
        return pull1m(Path(sys.argv[2]), sys.argv[3], sys.argv[4])
    jdir, cache, ds_path, oos_path, out_json = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5]
    run_dir = Path(__file__).resolve().parent

    # =============================================================== 0. raw journals (date fence in SQL)
    tp, sp = [], []
    for acct, br in BRANCHES.items():
        con = sqlite3.connect(f"file:{jdir / ('journal.db' if br == 'mcf-data' else br + '.db')}?mode=ro", uri=True)
        t = pd.read_sql("SELECT t.* FROM trades t JOIN runs r ON r.id = t.run_id WHERE t.run_id = 1 AND r.kind = 'paper' "
                        "AND t.exit_time IS NOT NULL AND t.date <= ?", con, params=(LAST,))
        s = pd.read_sql("SELECT id AS sig_id, broker_order_id, ts AS sig_ts, ref_price, stop AS sig_stop, target AS sig_target, "
                        "entry_type, info FROM signals WHERE run_id = 1 AND status = 'submitted' AND broker_order_id IS NOT NULL "
                        "AND day <= ?", con, params=(LAST,))
        con.close()
        t["acct"], s["acct"] = acct, acct
        tp.append(t)
        sp.append(s)
    RAW, SIG = pd.concat(tp, ignore_index=True), pd.concat(sp, ignore_index=True)
    fence(RAW, "date")
    RAW["lot_id"] = RAW["acct"] + ":" + RAW["id"].astype(str)
    RAW["entry_ts"] = pd.to_datetime(RAW["entry_time"], utc=True, format="mixed")
    RAW["exit_ts"] = pd.to_datetime(RAW["exit_time"], utc=True, format="mixed")
    RAW["et_date"] = RAW["entry_ts"].dt.tz_convert(ET).dt.strftime("%Y-%m-%d")
    fence(RAW, "et_date")
    RAW["r_lr8"] = cost_r_lr8(RAW, load_config()).astype(float)
    assert SIG.duplicated(["acct", "broker_order_id"]).sum() == 0

    D = pd.read_parquet(ds_path)
    D = D[D.date <= LAST].reset_index(drop=True)
    P = pd.read_parquet(oos_path)
    P = P[P.date <= LAST].reset_index(drop=True)
    fence(D, "date")
    fence(P, "date")
    assert len(D) == 47822 and len(P) == 34811 and D.date.min() >= FIRST

    # =============================================================== 6. date fence (static + data)
    fz = {"ds_v2_dates": [D.date.min(), D.date.max()], "oos_dates": [P.date.min(), P.date.max()],
          "ds_max_entry_time": str(D.entry_time.max()), "ds_max_exit_time": str(D.exit_time.max()),
          "raw_trades_loaded": int(len(RAW)), "raw_max_date": RAW.date.max()}
    B = pd.read_parquet(cache / "m5.parquet")
    Dd = pd.read_parquet(cache / "daily.parquet")
    fence(B, "date")
    fence(Dd, "date")
    assert B.date.min() >= FIRST and Dd.date.min() > v0b.LOCK_END
    files = sorted(p.stem for p in (cache / "m5").glob("*.parquet"))
    fz.update({"m5_dates": [B.date.min(), B.date.max()], "m5_max_timestamp": str(B.timestamp.max()),
               "daily_dates": [Dd.date.min(), Dd.date.max()], "m5_cache_files": [files[0], files[-1], len(files)],
               "m5_cache_files_after_fence": [f for f in files if f > LAST]})
    sql_audit = {}
    for f in ["research/kestrel/model/v2_build_dataset.py", "research/kestrel/model/v2_train.py",
              str(run_dir / "build_checks.py")]:
        src = Path(f).read_text()
        stm = re.findall(r'"(SELECT[^"]*(?:"\s*\n\s*f?"[^"]*)*)"', src)
        stm = [re.sub(r'"\s*\n\s*f?"', "", s) for s in stm]
        nofence = [s[:90] for s in stm if ("FROM trades" in s or "FROM signals" in s) and not re.search(r"(date|day) <= ", s)]
        dates = sorted(set(re.findall(r"20\d\d-\d\d-\d\d", src)))
        sql_audit[Path(f).name] = {"select_statements": len(stm), "journal_selects_without_date_fence": nofence,
                                   "date_literals": dates, "literal_after_fence": [d for d in dates if d > LAST],
                                   "calls_v0_load_trades": bool(re.search(r"v0b?\.load_trades\(", src)),
                                   "alpaca_request_code": bool(re.search(r"requests\.get|StockHistoricalDataClient", src))}
    fz["scripts"] = sql_audit
    pl = (cache.parent / "pull.log")
    if pl.exists():
        md = re.findall(r"m5 (\d{4}-\d\d-\d\d)", pl.read_text())
        fz["pull_log_m5_dates"] = [min(md), max(md), len(md)] if md else []
    RES["6_date_fence"] = fz
    print("date fence", json.dumps(rnd(fz))[:600], flush=True)

    # =============================================================== 1. look-ahead audit
    X = D.merge(RAW[["lot_id", "broker_order_id", "entry_ts", "exit_ts", "mfe_r", "meta", "r_lr8", "stop", "target",
                     "entry", "slip_bps"]].rename(columns={"stop": "t_stop", "target": "t_target", "entry": "t_entry",
                                                           "mfe_r": "raw_mfe"}), on="lot_id", how="left", validate="1:1")
    X = X.merge(SIG, on=["acct", "broker_order_id"], how="left", validate="m:1")
    assert len(X) == len(D) and X.entry_ts.notna().all()

    def pj(m):
        m = str(m)
        try:
            return json.loads(m[:m.rfind("}") + 1])
        except Exception:  # noqa: BLE001
            return {}
    I, M = X["info"].map(pj), X["meta"].map(pj)
    la = {}
    for k in ["spread_bps", "stop_cost_r"]:
        iv, mv = I.map(lambda d: d.get(k)).astype(float), M.map(lambda d: d.get(k)).astype(float)
        la[f"{k}_dataset_equals_signals_info"] = int((np.isclose(X[k], iv) | (X[k].isna() & iv.isna())).sum())
        la[f"{k}_trades_meta_missing_where_info_has"] = int((mv.isna() & iv.notna()).sum())
        la[f"{k}_trades_meta_differs"] = int((~np.isclose(mv, iv) & mv.notna() & iv.notna()).sum())
    sig_ts = pd.to_datetime(X["sig_ts"], utc=True, format="mixed")
    lag = (X["entry_ts"] - sig_ts).dt.total_seconds()
    la.update({"lots": int(len(X)), "lots_without_signals_row": int(X.sig_ts.isna().sum()),
               "signal_ts_after_entry_fill": int((lag < 0).sum()),
               "fill_minus_signal_seconds": rnd(lag.describe(percentiles=[.05, .5, .95]).to_dict(), 1),
               "stop_equals_signals_stop": int(np.isclose(X["stop"], X.sig_stop).sum()),
               "target_equals_signals_target": int((np.isclose(X["target"], X.sig_target) | (X["target"].isna() & X.sig_target.isna())).sum()),
               "raw_mfe_equals_dataset": bool((np.isclose(X.raw_mfe, X.mfe_r_j) | (X.raw_mfe.isna() & X.mfe_r_j.isna())).all()),
               "r_equals_cost_r_lr8_recomputed_maxabs": float((X.r - X.r_lr8).abs().max()),
               "entry_time_equals_raw": bool((X.entry_time.dt.tz_convert("UTC") == X.entry_ts).all()),
               "exit_time_equals_raw": bool((X.exit_time.dt.tz_convert("UTC") == X.exit_ts).all()),
               "info_keys": pd.Series([k for d in I for k in d]).value_counts().head(14).to_dict()})
    bid, ask = I.map(lambda d: d.get("bid")).astype(float), I.map(lambda d: d.get("ask")).astype(float)
    risk = (X["entry"] - X["stop"]).abs()
    X["slip_r"] = X["side"] * (X["entry"] - X["ref_price"]) / risk          # fill vs the decision's reference price, in R
    X["fill_vs_quote_r"] = X["side"] * (X["entry"] - np.where(X["side"] > 0, ask, bid)) / risk
    X["tgt_nom"] = (X.sig_target - X.ref_price).abs() / (X.ref_price - X.sig_stop).abs()
    dr = (X.r - X.r_lr8)
    hasparts = X["meta"].fillna("").str.contains("exit_parts=")
    la["r_vs_true_lr8"] = {"lots_differing_>1e-9": int((dr.abs() > 1e-9).sum()), "of_which_multi_part_exit_before_2026-11-12": int(((dr.abs() > 1e-9) & hasparts & (X.date < "2026-11-12")).sum()),
                           "multi_part_exit_lots_before_2026-11-12": int((hasparts & (X.date < "2026-11-12")).sum()),
                           "in_OOS": int(((dr.abs() > 1e-9) & (X.date >= "2026-11-04")).sum()), "max_abs": float(dr.abs().max()),
                           "mean_dataset_minus_true_on_those": float(dr[dr.abs() > 1e-9].mean()), "sum_R": float(dr.sum()),
                           "cause": "cost_r_lr8 reads exit_parts from the frame's `meta`; the loader puts signals.info there, so "
                                    "pre-2026-11-12 multi-part exits are costed as one part"}
    la["fill_derived_features"] = ["stop_pct", "stop_atr", "tgt_r", "log_price", "dist_vwap_atr", "(mins_from_open: fill time)"]
    la["slip_r_fill_minus_ref_over_risk"] = rnd(X.slip_r.describe(percentiles=[.05, .25, .5, .75, .95]).to_dict(), 3)
    la["fill_minus_decision_quote_r"] = rnd(X.fill_vs_quote_r.describe(percentiles=[.05, .25, .5, .75, .95]).to_dict(), 3)
    la["fill_exactly_at_decision_quote_share"] = float((X.fill_vs_quote_r.abs() < 1e-9).mean())
    la["spearman_tgt_r_minus_nominal_vs_slip_r"] = float((X.tgt_r - X.tgt_nom).corr(X.slip_r, method="spearman"))
    la["nominal_tgt_r_values"] = X.tgt_nom.round(2).value_counts().head(8).to_dict()

    # ---- 1b. independent dedup + raw-timestamp recomputation of the form / never-worked-form features on 200 lots
    R2 = RAW.copy()
    R2["k"] = R2.strategy + "|" + R2.symbol + "|" + R2.et_date + "|" + R2.entry_ts.dt.tz_convert(ET).dt.strftime("%H:%M")
    R2["ord"] = R2.acct.map({a: i for i, a in enumerate(BRANCHES)})
    R2 = R2[np.isfinite(R2.r_lr8)].sort_values(["ord", "id"], kind="mergesort").drop_duplicates("k")
    la["independent_dedup_same_lot_ids"] = bool(set(R2.lot_id) == set(D.lot_id))
    U = R2.merge(D[["lot_id", "family", "nw_bar", "nw_pct", "r"]].rename(columns={"r": "r_ds"}), on="lot_id")   # bar / pct labels are dataset-built
    U["nwj"] = (U.mfe_r < 0.15).astype(float).where(U.mfe_r.notna())
    Ds = D.set_index("lot_id")
    rng = np.random.default_rng(20261230)
    oos_ids = D.loc[D.date >= "2026-11-04", "lot_id"].to_numpy()
    samp = rng.choice(oos_ids, 200, replace=False)
    Ui = U.set_index("lot_id")
    mism, would_differ_if_entered, close_gap, true_avg_gap = {}, 0, [], []
    for lid in samp:
        me = Ui.loc[lid]
        same = U[U.strategy == me.strategy]
        prior = same[same.exit_ts < me.entry_ts].sort_values("exit_ts", kind="mergesort")
        fam = U[(U.family == me.family) & (U.exit_ts < me.entry_ts)]
        n = len(prior)
        true_avg_gap.append(abs(prior.r_lr8.mean() - prior.r_ds.mean()) if n else 0.0)
        mine = {"setup_n_prior": n, "setup_avg_prior": prior.r_ds.mean() if n else np.nan,
                "setup_last10_prior": prior.r_ds.tail(10).mean() if n else np.nan,
                "fam_n_prior": len(fam), "fam_avg_prior": fam.r_ds.mean() if len(fam) else np.nan,
                "setup_nw_n_prior_j": int(prior.nwj.notna().sum()), "setup_nw_k_prior_j": int(prior.nwj.fillna(0).sum()),
                "setup_nw_n_prior_bar": int(prior.nw_bar.notna().sum()), "setup_nw_k_prior_bar": int(prior.nw_bar.fillna(0).sum()),
                "setup_nw_n_prior_pct": int(prior.nw_pct.notna().sum()), "setup_nw_k_prior_pct": int(prior.nw_pct.fillna(0).sum()),
                "day_lots_before": int(((U.et_date == me.et_date) & (U.entry_ts < me.entry_ts)).sum()),
                "setup_lots_today_before": int(((same.et_date == me.et_date) & (same.entry_ts < me.entry_ts)).sum()),
                "sym_lots_today_before": int(((U.et_date == me.et_date) & (U.symbol == me.symbol) & (U.entry_ts < me.entry_ts)).sum())}
        for k, v in mine.items():
            d = Ds.at[lid, k]
            ok = (pd.isna(v) and pd.isna(d)) or (not pd.isna(v) and not pd.isna(d) and abs(float(v) - float(d)) < 1e-8)
            if not ok:
                mism.setdefault(k, []).append((lid, None if pd.isna(v) else float(v), None if pd.isna(d) else float(d)))
        ent = same[same.entry_ts < me.entry_ts]                      # the LEAKY alternative: entered, not yet closed
        would_differ_if_entered += int(len(ent) != n)
        if n:
            close_gap.append(float((me.entry_ts - prior.exit_ts.max()).total_seconds()))
    cg = np.array(close_gap)
    la["form_features_200_lots_raw_timestamps"] = {
        "lots": 200, "features_checked": 14, "mismatches": {k: len(v) for k, v in mism.items()},
        "mismatch_examples": {k: v[:3] for k, v in mism.items()},
        "lots_where_ENTERED_before_differs_from_CLOSED_before": would_differ_if_entered,
        "latest_prior_close_within_60s_of_entry": int((cg < 60).sum()), "within_5s": int((cg < 5).sum()),
        "max_shift_in_setup_avg_prior_from_the_r_costing_defect": float(np.max(true_avg_gap))}
    ties = int(D.duplicated(["date", "entry_time"], keep=False).sum())
    la["lots_with_an_exact_entry_time_tie_same_day"] = ties

    # ---- 1c. intraday / daily features of the same 200 lots from the per-date bar files (bars that END <= entry)
    feat_bad = {}
    Dx = Dd.sort_values(["symbol", "date"])
    for lid in samp:
        me, dsr = Ui.loc[lid], Ds.loc[lid]
        d, sym, t0 = me.et_date, me.symbol, me.entry_ts
        b = pd.read_parquet(cache / "m5" / f"{d}.parquet")
        b["ts"] = pd.to_datetime(b["timestamp"], utc=True)
        g = b[(b.symbol == sym)].sort_values("ts")
        past = g[g.ts + pd.Timedelta(minutes=5) <= t0]
        dd = Dx[(Dx.symbol == sym) & (Dx.date < d)].tail(21)
        today = Dx[(Dx.symbol == sym) & (Dx.date == d)]
        if not len(past) or len(dd) < 15 or not len(today):
            continue
        pc = dd.close.shift(1)
        tr_ = np.maximum(dd.high - dd.low, np.maximum((dd.high - pc).abs(), (dd.low - pc).abs()))
        prev_close = float(dd.close.iloc[-1])
        atr = float(tr_.tail(14).mean())
        vwap = float((past.vw * past.v).sum() / past.v.sum()) if "vw" in past else float((past.vwap * past.volume).sum() / past.volume.sum())
        hi, lo, last, op = float(past["high"].max()), float(past["low"].min()), float(past["close"].iloc[-1]), float(g["open"].iloc[0])
        vol = float(past["volume"].sum())
        sp_ = b[b.symbol == "SPY"].sort_values("ts")
        spast = sp_[sp_.ts + pd.Timedelta(minutes=5) <= t0]
        side = int(me.side)
        mine = {"gap_pct": (float(today.open.iloc[0]) / prev_close - 1) * 100, "atr_pct_prior": atr / prev_close * 100,
                "dist_vwap_atr": (float(me.entry) / float(dsr.px_factor) - vwap) / atr * side,
                "from_open_atr": (last - op) / atr * side, "range_pos": (last - lo) / (hi - lo) if hi > lo else np.nan,
                "range_so_far_atr": (hi - lo) / atr if hi > lo else np.nan,
                "rvol_so_far": vol / float(dd.volume.tail(20).mean()),
                "spy_vs_open": (float(spast.close.iloc[-1]) / float(sp_.open.iloc[0]) - 1) * 100 * side if len(spast) else np.nan}
        for k, v in mine.items():
            dv = dsr[k]
            if pd.isna(v) and pd.isna(dv):
                continue
            if pd.isna(v) or pd.isna(dv) or abs(float(v) - float(dv)) > 1e-4 * max(1.0, abs(float(dv))):   # bars are float32
                feat_bad.setdefault(k, []).append((lid, None if pd.isna(v) else float(v), None if pd.isna(dv) else float(dv)))
    la["bar_features_200_lots_recomputed"] = {"features_checked": 8, "mismatches": {k: len(v) for k, v in feat_bad.items()},
                                              "examples": {k: v[:2] for k, v in feat_bad.items()}}
    RES["1_look_ahead"] = la
    print("look-ahead", json.dumps(rnd(la), default=str)[:1500], flush=True)

    # =============================================================== working OOS frame with audit columns
    aud = X[["lot_id", "r_lr8", "slip_r", "tgt_nom", "ref_price", "sig_stop", "sig_target", "entry", "stop", "px_factor", "prev_close",
             "exit_time", "basis_f", "mfe_bar_wide_r", "mae_r_j"] + [f for f in A.F_FULL if f in X.columns and f not in P.columns]]
    Q = P.merge(aud, on="lot_id", how="left", validate="1:1")
    Q["sec"] = Q.entry_time.dt.second + Q.entry_time.dt.microsecond / 1e6
    clock = Q.exit_time.dt.hour * 60 + Q.exit_time.dt.minute
    eod = np.where(Q.date.isin(EARLY_CLOSE), 12 * 60 + 50, 15 * 60 + 50)
    later = Q.exit_time.dt.strftime("%Y-%m-%d") != Q.date
    Q["path"] = Q.exit_reason.where(Q.exit_reason != "flatten", np.where(later, "flatten (later day)", np.where(clock >= eod, "flatten (end of day)", "flatten (intraday)")))
    Q["nw_jfix"] = (np.fmax(Q.mfe_r_j, Q.r_gross) < 0.15).astype(float).where(Q.mfe_r_j.notna())   # journal MFE floored at the realised exit
    # ---- clean label: journal label with the entry-minute bar taken out and floored at the realised exit.
    # A lot can change only if (journal worked, 5-min bar label never-worked) -> decided on raw 1-minute bars starting
    # AFTER the entry minute; or (journal never-worked, 5-min bar label worked) -> worked (the bars or the exit show it).
    dis_all, rs_ids = m1_sample(D, P)
    Lall = X[X.lot_id.isin(dis_all | rs_ids)][["lot_id", "symbol", "date", "entry_time", "exit_time", "side", "entry", "stop"]]
    M1T = one_min_table(cache, Lall)
    have_m1 = len(M1T) > 0
    Dc = D[["lot_id", "nw_j", "nw_bar", "r_gross"]].merge(M1T, on="lot_id", how="left")
    post = (np.fmax(np.fmax(Dc.mfe_post, Dc.r_gross), 0) < 0.15).astype(float)
    dj = (Dc.nw_j == 0) & (Dc.nw_bar == 1)
    Dc["nw_clean"] = Dc.nw_j
    Dc.loc[dj, "nw_clean"] = post[dj].where(Dc.lot_id.isin(M1T.lot_id)[dj])           # no 1-minute bars -> no clean label
    Dc.loc[(Dc.nw_j == 1) & (Dc.nw_bar == 0), "nw_clean"] = 0.0
    D["nw_clean"] = Dc["nw_clean"].values
    Q = Q.merge(D[["lot_id", "nw_clean"]], on="lot_id", how="left")
    S = Q[Q.nw.notna()].copy()

    # =============================================================== 3. label audit
    lab = {}
    # -- 3a. pre-fill prices inside the journal label: the entry-minute bar is counted from its start
    nb = S[S.nw_bar == 1].copy()
    nb["jw"] = 1 - nb.nw_j
    lab["P(journal says worked | bar label never-worked)"] = {
        "all": float(nb.jw.mean()), "lots": int(len(nb)),
        "by_entry_second_of_minute": rnd(nb.groupby(pd.cut(nb.sec, [0, 10, 20, 30, 40, 50, 60], right=False).astype(str)).jw.agg(["mean", "size"]).to_dict("index"), 3),
        "by_slip_r_decile": rnd(nb.assign(dc=pd.qcut(nb.slip_r, 10, labels=False, duplicates="drop")).groupby("dc").agg(slip_r=("slip_r", "mean"), share=("jw", "mean"), n=("jw", "size")).to_dict("index"), 3)}
    nb["secb"] = pd.cut(nb.sec, [0, 20, 40, 60], right=False).astype(str)
    nb["slipb"] = np.where(nb.slip_r < -0.15, "slip_r < -0.15 (favourable)", np.where(nb.slip_r > 0.2, "slip_r > +0.20 (adverse)", "middle"))
    lab["P(journal worked | bar never-worked) by entry second x slip"] = rnd(
        nb.groupby(["slipb", "secb"]).jw.agg(["mean", "size"]).reset_index().to_dict("records"), 3)
    S["slip_dec"] = pd.qcut(S.slip_r, 10, labels=False, duplicates="drop")
    lab["by_slip_r_decile_all_scored_OOS"] = rnd(S.groupby("slip_dec").agg(
        slip_r=("slip_r", "mean"), nw_j=("nw_j", "mean"), nw_bar=("nw_bar", "mean"), nw_jfix=("nw_jfix", "mean"),
        avg_r=("r", "mean"), p_nw=("p_nw", "mean"), p_geo=("p_geo", "mean"), n=("r", "size")).to_dict("index"), 3)
    sl = {}
    for c, y in [("slip_r", "nw_j"), ("slip_r", "nw_bar"), ("slip_r", "nw_jfix")]:
        sl[f"{c} vs {y}"] = one_auc(S, c, y)
    S["neg_slip"] = -S.slip_r
    S["jw_err"] = ((S.nw_j == 0) & (S.nw_bar == 1)).astype(float)
    sl["-slip_r vs [journal worked & bar never-worked]"] = one_auc(S, "neg_slip", "jw_err")
    lab["slip_auc"] = sl
    # share of the disagreement that is the pre-fill artefact (rough): excess over the first-10-seconds / mid-slip rate
    base = nb[(nb.sec < 10) & (nb.slip_r.between(-0.05, 0.12))].jw.mean()
    lab["prefill_artefact_estimate"] = {"baseline_rate_first_10s_mid_slip": float(base), "observed_rate": float(nb.jw.mean()),
                                        "excess_lots_OOS": float((nb.jw.mean() - base) * len(nb)),
                                        "excess_share_of_bar_never_worked": float(nb.jw.mean() - base),
                                        "excess_share_of_all_scored_lots": float((nb.jw.mean() - base) * len(nb) / len(S))}
    # -- 3b. exit paths
    def path_tab(G):
        return {"lots": int(len(G)), "mfe_missing": float(G.mfe_r_j.isna().mean()), "nw_j": float(G.nw_j.mean()),
                "nw_bar": float(G.nw_bar.mean()), "agree": float((G.nw_j == G.nw_bar)[G.nw_j.notna()].mean()),
                "mfe_j_below_gross_exit_by>0.02R": float((G.mfe_r_j < G.r_gross - 0.02)[G.mfe_r_j.notna()].mean()),
                "mfe_j<0": float((G.mfe_r_j < 0)[G.mfe_r_j.notna()].mean()),
                "nw_j=1_but_gross_R>=0.15": int(((G.nw_j == 1) & (G.r_gross >= 0.15)).sum()),
                "nw_j=0_but_bar_never_worked": int(((G.nw_j == 0) & (G.nw_bar == 1)).sum()),
                "median_hold_min": float(G.hold_min.median()), "avg_r": float(G.r.mean())}
    lab["by_exit_path_OOS"] = rnd({k: path_tab(G) for k, G in Q.groupby("path")}, 3)
    lab["by_exit_path_OOS"]["ALL"] = rnd(path_tab(Q), 3)
    fl = Q[Q.path == "flatten (intraday)"]
    lab["intraday_flatten_clusters"] = (fl.groupby(["date", fl.exit_time.dt.strftime("%H:%M")]).size().sort_values(ascending=False).head(8)
                                        .rename_axis(["date", "clock"]).reset_index(name="lots").to_dict("records"))
    # -- 3c. target-capped lots: a target closer than 0.15R to the fill caps the MFE below the threshold
    S["tb"] = pd.cut(S.tgt_r, [0, .15, .2, .3, .45, .6, .9, 1.2, 50]).astype(str).replace("nan", "no target")
    top = A.flag_top(S, "p_nw") == 1
    S["m1_flag"] = top.astype(int)
    lab["by_fill_based_tgt_r_OOS"] = rnd(S.groupby("tb").agg(
        lots=("r", "size"), nw_j=("nw_j", "mean"), nw_bar=("nw_bar", "mean"), mean_p_nw=("p_nw", "mean"),
        avg_r=("r", "mean"), exit_at_target=("exit_reason", lambda s: float(s.isin(["target", "scaled+target"]).mean())),
        nominal_tgt=("tgt_nom", "median"), share_of_M1_flagged=("m1_flag", lambda s: float(s.sum() / top.sum()))).to_dict("index"), 3)
    cap = S.tgt_r < 0.15
    lab["target_capped(<0.15R)"] = {"lots": int(cap.sum()), "share_of_scored": float(cap.mean()),
                                    "share_of_M1_top_decile": float((cap & top).sum() / top.sum()),
                                    "setups": S[cap].strategy.value_counts().head(6).to_dict(),
                                    "nw_j_rate": float(S[cap].nw_j.mean()), "exit_at_target": float(S[cap].exit_reason.isin(["target", "scaled+target"]).mean()),
                                    "group": rnd(A.group_robust(S[cap]), 3)}
    lowp = pd.qcut(S.p_nw.rank(method="first"), 10, labels=False) == 0
    lab["groups_cited(Live, LR8 R)"] = rnd({
        "all scored OOS lots": A.group_robust(S), "target-capped (tgt_r < 0.15)": A.group_robust(S[cap]),
        "favourable-slip tail (slip_r < -0.15)": A.group_robust(S[S.slip_r < -0.15]),
        "lowest tenth of p_nw (pooled)": A.group_robust(S[lowp]),
        "journal worked, bar label never-worked": A.group_robust(S[(S.nw_j == 0) & (S.nw_bar == 1)]),
        "journal never-worked, gross exit >= 0.15R": A.group_robust(S[(S.nw_j == 1) & (S.r_gross >= 0.15)])}, 3)
    lab["lowest_tenth_of_p_nw"] = {"slip_r_mean": float(S[lowp].slip_r.mean()), "share_slip_r<-0.15": float((S[lowp].slip_r < -0.15).mean()),
                                   "nw_j": float(S[lowp].nw_j.mean()), "nw_bar": float(S[lowp].nw_bar.mean()),
                                   "all_lots_share_slip_r<-0.15": float((S.slip_r < -0.15).mean())}
    # -- 3d. suspect sets and re-scores of the REGISTERED fits (no refit)
    cur = pd.merge_asof(Q[["lot_id", "symbol", "date", "entry_time", "entry", "px_factor"]].sort_values("entry_time"),
                        B[["symbol", "date", "timestamp", "low", "high"]].sort_values("timestamp"),
                        left_on="entry_time", right_on="timestamp", by=["symbol", "date"], direction="backward")
    inbar = (cur.entry_time - cur.timestamp) < pd.Timedelta(minutes=5)
    e = cur.entry / cur.px_factor
    tol = np.maximum(0.01, e * 5e-4)
    cur["outbar"] = (inbar & ((e > cur.high.astype(float) + tol) | (e < cur.low.astype(float) - tol))).astype(int)
    Q = Q.merge(cur[["lot_id", "outbar"]], on="lot_id", how="left")
    S = S.merge(cur[["lot_id", "outbar"]], on="lot_id", how="left")
    sus = {"no full 5-min bar (n_label_bars = 0)": S.n_label_bars == 0, "held under 1 minute": S.hold_min < 1,
           "split-repaired": S.split_fix == 1, "journal MFE below gross exit by > 0.02R": S.mfe_r_j < S.r_gross - 0.02,
           "journal MFE < 0": S.mfe_r_j < 0, "journal and bar labels disagree": S.nw_j != S.nw_bar,
           "target-capped (tgt_r < 0.15)": S.tgt_r < 0.15, "target near-capped (tgt_r < 0.30)": S.tgt_r < 0.30,
           "intraday flatten (halt / watchdog / shock)": S.path == "flatten (intraday)",
           "fill outside its own 5-min bar": S.outbar == 1, "favourable-slip tail (slip_r < -0.15)": S.slip_r < -0.15,
           "target / scaled+target exits": S.exit_reason.isin(["target", "scaled+target"])}
    union = (sus["no full 5-min bar (n_label_bars = 0)"] | sus["split-repaired"] | sus["journal MFE below gross exit by > 0.02R"]
             | sus["journal MFE < 0"] | sus["journal and bar labels disagree"] | sus["target-capped (tgt_r < 0.15)"]
             | sus["intraday flatten (halt / watchdog / shock)"] | sus["fill outside its own 5-min bar"])
    resc = {"primary nw_j, all scored lots (reproduces analyst A)": p1(S, "nw_j", "p_nw", "p_geo", "b_setup_nw", "p_known"),
            "nw_bar, all 34,811 OOS lots (registered fits, no refit)": p1(Q, "nw_bar", "p_nw", "p_geo", "b_setup_nw", "p_known"),
            "nw_jfix = journal MFE floored at the gross exit": p1(S, "nw_jfix", "p_nw", "p_geo", "b_setup_nw", "p_known")}
    for k, m in sus.items():
        resc[f"nw_j, dropped: {k} ({int(m.sum())} lots)"] = p1(S[~m], "nw_j", "p_nw", "p_geo", "b_setup_nw", "p_known")
    resc[f"nw_j, dropped: ALL suspects ({int(union.sum())} lots)"] = p1(S[~union], "nw_j", "p_nw", "p_geo", "b_setup_nw", "p_known")
    resc[f"nw_bar, dropped: ALL suspects ({int(union.sum())} lots)"] = p1(S[~union], "nw_bar", "p_nw", "p_geo", "b_setup_nw", "p_known")
    for k in ["target-capped (tgt_r < 0.15)", "target near-capped (tgt_r < 0.30)"]:
        m = Q.tgt_r < (0.15 if "0.15" in k else 0.30)
        resc[f"nw_bar, dropped: {k} ({int(m.sum())} lots)"] = p1(Q[~m], "nw_bar", "p_nw", "p_geo", "b_setup_nw", "p_known")
    lab["rescore_registered_fits"] = rnd(resc)
    lab["suspect_counts"] = {k: int(m.sum()) for k, m in sus.items()} | {"ALL (union, see script)": int(union.sum()), "scored": int(len(S))}
    RES["3_label"] = lab
    print("label", json.dumps(rnd(resc))[:2500], flush=True)

    # =============================================================== 2 + 5. re-fits: registered (check) and post-hoc
    T = D.merge(aud[["lot_id", "slip_r", "ref_price", "sig_stop", "sig_target"]], on="lot_id", how="left")
    # decision-time geometry: the same five columns with the decision's reference price in place of the fill
    ref = T.ref_price.where(T.ref_price.notna(), T.entry)
    T["stop_pct__d"] = (ref - T["stop"]).abs() / ref * 100
    T["stop_atr__d"] = T["stop_pct__d"] / T["atr_pct_prior"]
    T["tgt_r__d"] = ((T["target"] - ref).abs() / (ref - T["stop"]).abs()).where(T["target"].notna())
    T["log_price__d"] = np.log(ref.clip(lower=0.5))
    a_usd = T["atr_pct_prior"] / 100 * T["prev_close"]
    T["dist_vwap_atr__d"] = T["dist_vwap_atr"] + T["side"] * (ref - T["entry"]) / T["px_factor"] / a_usd
    FILL = ["stop_pct", "stop_atr", "tgt_r", "log_price", "dist_vwap_atr"]
    for f in A.F_FULL:
        if f in T.columns:
            T[f"mis__{f}"] = T[f].isna().astype(int)
    T["nw_clean"] = D["nw_clean"].values
    assert (T.lot_id.values == D.lot_id.values).all()

    def prior_counts(lab_col):
        """n, k of the same setup's lots CLOSED strictly before this lot's entry that carry the label (as v2 nw_form)."""
        n_, k_ = np.zeros(len(T)), np.zeros(len(T))
        for _, g in T.groupby("strategy"):
            cl = g.sort_values("exit_time", kind="mergesort")
            ex = cl.exit_time.dt.tz_convert("UTC").dt.tz_localize(None).to_numpy()
            cn = np.concatenate([[0], np.cumsum(cl[lab_col].notna().to_numpy().astype(float))])
            ck = np.concatenate([[0], np.cumsum(cl[lab_col].fillna(0).to_numpy())])
            pos = np.searchsorted(ex, g.entry_time.dt.tz_convert("UTC").dt.tz_localize(None).to_numpy(), side="left")
            n_[g.index], k_[g.index] = cn[pos], ck[pos]
        return n_, k_
    nj, kj = prior_counts("nw_j")
    assert (nj == T.setup_nw_n_prior_j).all() and (kj == T.setup_nw_k_prior_j).all()     # my counter = the builder's
    T["setup_nw_n_prior_clean"], T["setup_nw_k_prior_clean"] = prior_counts("nw_clean")
    days = sorted(T.date.unique())
    preds, models = [], {}
    fold_audit = []
    for s in range(MIN_TRAIN + PURGE, len(days), BLOCK):
        test_days, train_days = days[s:s + BLOCK], days[:s - PURGE]
        tr, te = T[T.date.isin(train_days)].copy(), T[T.date.isin(test_days)].copy()
        fold_audit.append({"fold": s, "train_last": train_days[-1], "purged": days[s - PURGE:s], "test_first": test_days[0],
                           "test_last": test_days[-1], "train_lots_exiting_at_or_after_first_test_entry": int((tr.exit_time >= te.entry_time.min()).sum()),
                           "train_lots_exiting_after_train_last_day": int((tr.exit_time.dt.strftime("%Y-%m-%d") > train_days[-1]).sum()),
                           "sessions_between_train_and_test": int(days.index(test_days[0]) - days.index(train_days[-1]) - 1)})
        tr["fam_code"], te["fam_code"] = A.fam_codes(tr["family"], te["family"])
        top40 = set(tr["family"].value_counts().index[:40])
        fold_audit[-1]["test_lots_in_family_other"] = int((~te["family"].isin(top40)).sum())
        ptr = {lab_: float(tr[col].mean()) for lab_, col in A.LABS.items()}
        out = te[["lot_id"]].copy()
        fits = {}
        for lab_ in ("j", "bar"):
            trl, tel = A.with_nwform(tr, lab_, ptr[lab_]), A.with_nwform(te, lab_, ptr[lab_])
            ok = trl[A.LABS[lab_]].notna()
            y = trl.loc[ok, A.LABS[lab_]]
            # decision-time frames: overwrite the five fill-built columns
            trd, ted = trl.copy(), tel.copy()
            for f in FILL:
                trd[f], ted[f] = trd[f"{f}__d"], ted[f"{f}__d"]
            cfgs = [("M1", A.F_FULL, trl, tel), ("M2", A.F_GEO, trl, tel), ("M1d", A.F_FULL, trd, ted), ("M2d", A.F_GEO, trd, ted)]
            if lab_ == "j":
                cfgs += [("M3", A.F_KNOWN, trl, tel), ("COST2", ["spread_bps", "stop_cost_r"], trl, tel),
                         ("MISS", [f"mis__{f}" for f in A.F_FULL if f"mis__{f}" in trl.columns], trl, tel)]
            for name, feats, a_, b_ in cfgs:
                m = A.fit_clf(a_[ok], y, feats)
                out[f"{name}_{lab_}"] = m.predict_proba(b_[feats])[:, 1]
                fits[f"{name}_{lab_}"] = m
            if lab_ == "j":
                out["setup_nw_rate_prior_j"] = tel["setup_nw_rate_prior"].values
                out["setup_nw_n_prior_ck"] = tel["setup_nw_n_prior"].values
        # post-hoc: M1 / M2 fitted on the clean label, NWFORM from the clean label
        pc_ = float(tr["nw_clean"].mean())
        trc, tec = A.with_nwform(tr, "clean", pc_), A.with_nwform(te, "clean", pc_)
        okc = trc["nw_clean"].notna()
        for name, feats in [("M1", A.F_FULL), ("M2", A.F_GEO)]:
            out[f"{name}_clean"] = A.fit_clf(trc[okc], trc.loc[okc, "nw_clean"], feats).predict_proba(tec[feats])[:, 1]
        out["B1_clean"] = tec["setup_nw_rate_prior"].values
        out["fam_code_ck"], out["fold_ck"] = te["fam_code"].values, s
        preds.append(out)
        models[s] = fits["M1_j"]
        print("fold", test_days[0], "fits", len(fits), flush=True)
    G = pd.concat(preds, ignore_index=True)
    Q = Q.merge(G, on="lot_id", how="left", validate="1:1")
    S = Q[Q.nw.notna()].copy()
    rep = {"folds": fold_audit,
           "max_abs_diff_vs_analyst": {"p_nw": float((Q.M1_j - Q.p_nw).abs().max()), "p_geo": float((Q.M2_j - Q.p_geo).abs().max()),
                                       "p_known": float((Q.M3_j - Q.p_known).abs().max()), "p_nw_bar": float((Q.M1_bar - Q.p_nw_bar).abs().max()),
                                       "b_setup_nw": float((Q.setup_nw_rate_prior_j - Q.b_setup_nw).abs().max())},
           "fam_code_training_only_matches": bool((Q.fam_code_ck == Q.fam_code).all()), "fold_matches": bool((Q.fold_ck == Q.fold).all()),
           "hp": HP}
    RES["4b_folds_and_reproduction"] = rep
    print("reproduction", json.dumps(rnd(rep["max_abs_diff_vs_analyst"], 8)), flush=True)

    # ---- 2a. permutation audit, 5 seeds (analyst A: 1 seed), on nw_j and scored against nw_bar as well
    base_j = A.auc_sum(S, "p_nw", "nw")[0]["auc_day_mean"]
    base_b = A.auc_sum(Q, "p_nw", "nw_bar")[0]["auc_day_mean"]
    Te = T.set_index("lot_id").loc[Q.lot_id].reset_index()
    Te["fam_code"], Te["fold"] = Q.fam_code.values, Q.fold.values
    Te["setup_nw_n_prior"], Te["setup_nw_rate_prior"] = Q.setup_nw_n_prior.values, Q.setup_nw_rate_prior.values
    Te["nw"], Te["nw_bar"] = Q.nw.values, Q.nw_bar.values
    chk = np.zeros(len(Te))
    for s, m in models.items():
        mk = (Te.fold == s).values
        chk[mk] = m.predict_proba(Te.loc[mk, A.F_FULL])[:, 1]
    assert np.abs(chk - Q.p_nw.values).max() < 1e-9
    perm = {}
    for f in A.F_FULL:
        dj, db = [], []
        for seed in range(5):
            r_ = np.random.default_rng(seed)
            W = Te.copy()
            W[f] = W.groupby("date")[f].transform(lambda v: r_.permutation(v.to_numpy()))
            pp = np.zeros(len(W))
            for s, m in models.items():
                mk = (W.fold == s).values
                pp[mk] = m.predict_proba(W.loc[mk, A.F_FULL])[:, 1]
            W["pp"] = pp
            dj.append(base_j - A.auc_sum(W[W.nw.notna()], "pp", "nw")[0]["auc_day_mean"])
            db.append(base_b - A.auc_sum(W, "pp", "nw_bar")[0]["auc_day_mean"])
        perm[f] = {"drop_nw_j_mean": float(np.mean(dj)), "drop_nw_j_sd": float(np.std(dj, ddof=1)), "drop_nw_j_max": float(np.max(dj)),
                   "drop_scored_on_nw_bar_mean": float(np.mean(db))}
    perm = dict(sorted(perm.items(), key=lambda kv: -kv[1]["drop_nw_j_mean"]))
    # ---- 2b. missingness audit, every input with a missing value OOS; within session and within (session, account)
    miss = {}
    for f in A.F_FULL:
        if f not in S.columns or S[f].isna().sum() == 0:
            continue
        W = S.assign(mis=S[f].isna())
        Dm = W.groupby(["date", "mis"])["nw"].agg(["mean", "size"]).unstack("mis")
        o = {"missing_share_OOS": float(W.mis.mean())}
        if Dm["size"].shape[1] == 2:
            Dm = Dm[(Dm["size"].fillna(0) >= 5).all(axis=1)]
            if len(Dm) > 2:
                d = Dm[("mean", True)] - Dm[("mean", False)]
                o.update({"sessions": int(len(Dm)), "nw_missing": float(Dm[("mean", True)].mean()), "nw_present": float(Dm[("mean", False)].mean()),
                          "diff": float(d.mean()), "day_t": tstat(d)})
                Db = W.groupby(["date", "mis"])["nw_bar"].mean().unstack("mis").loc[Dm.index]
                o.update({"diff_on_nw_bar": float((Db[True] - Db[False]).mean()), "day_t_on_nw_bar": tstat(Db[True] - Db[False])})
        cell = W.groupby(["date", "acct"])["mis"].mean()
        o["share_of_(session,account)_cells_all_or_none"] = float(((cell == 0) | (cell == 1)).mean())
        Wc = W.groupby(["date", "strategy"])["mis"].mean()
        o["share_of_(session,setup)_cells_all_or_none"] = float(((Wc == 0) | (Wc == 1)).mean())
        # inside setups: missing-minus-present never-worked rate within (session, setup) cells that hold both
        c = W.groupby(["date", "strategy", "mis"])["nw"].agg(["mean", "size"]).unstack("mis").dropna()
        if len(c):
            c = c[(c[("size", True)] >= 3) & (c[("size", False)] >= 3)]
            if len(c):
                w = np.minimum(c[("size", True)], c[("size", False)])
                g = ((c[("mean", True)] - c[("mean", False)]) * w).groupby(level=0).sum() / w.groupby(level=0).sum()
                o.update({"inside_setup_cells": int(len(c)), "inside_setup_diff": float(g.mean()), "inside_setup_day_t": tstat(g),
                          "inside_setup_sessions": int(len(g))})
        miss[f] = o
    scr = S.assign(mis=S.stop_cost_r.isna())
    miss_acct = scr.groupby("acct").agg(lots=("mis", "size"), missing=("mis", "mean"), nw=("nw", "mean")).round(3).to_dict("index")
    RES["2_permutation_and_missingness"] = {
        "base_auc_nw_j": base_j, "base_auc_scored_on_nw_bar": base_b, "permutation_5_seeds": rnd(perm),
        "features_over_0.02": [k for k, v in perm.items() if v["drop_nw_j_mean"] > 0.02],
        "missingness": rnd(miss, 4), "stop_cost_r_missing_by_account_OOS": miss_acct,
        "MISS_model_posthoc(missing flags only)": one_auc(S, "MISS_j", "nw"),
        "MISS_model_vs_nw_bar": one_auc(Q, "MISS_j", "nw_bar")}
    print("perm top", list(perm.items())[:4], flush=True)

    # ---- grid: fill-built vs decision-time geometry x journal vs bar label (post-hoc except M1/M2 on nw_j, M1 on nw_bar)
    grid = {}
    for lab_, ycol, b1, frame in [("j", "nw_j", "b_setup_nw", S), ("bar", "nw_bar", "setup_nw_rate_prior_bar", Q)]:
        grid[f"fill-built features | fit and scored on {ycol}"] = p1(frame, ycol, f"M1_{lab_}", f"M2_{lab_}", b1)
        grid[f"decision-time geometry | fit and scored on {ycol}"] = p1(frame, ycol, f"M1d_{lab_}", f"M2d_{lab_}", b1)
        _, a1 = A.auc_sum(frame, f"M1_{lab_}", ycol)
        _, a1d = A.auc_sum(frame, f"M1d_{lab_}", ycol)
        _, a2 = A.auc_sum(frame, f"M2_{lab_}", ycol)
        _, a2d = A.auc_sum(frame, f"M2d_{lab_}", ycol)
        grid[f"paired fill-built minus decision-time | {ycol}"] = {"M1": rnd(A.paired(a1, a1d)), "M2": rnd(A.paired(a2, a2d))}
    grid["cross: fit on nw_j, scored on nw_bar (all OOS)"] = p1(Q, "nw_bar", "M1_j", "M2_j", "setup_nw_rate_prior_bar")
    grid["cross: fit on nw_bar, scored on nw_j"] = p1(S, "nw_j", "M1_bar", "M2_bar", "b_setup_nw")
    grid["cross: decision-time fit on nw_j, scored on nw_bar"] = p1(Q, "nw_bar", "M1d_j", "M2d_j", "setup_nw_rate_prior_bar")
    # the cleanest cell with target-capped lots out of the scoring (no refit)
    unc = ~(Q.tgt_r < 0.15)
    unc30 = ~(Q.tgt_r < 0.30)
    grid["fit on nw_bar, scored on nw_bar, target-capped (<0.15R) lots dropped"] = p1(Q[unc], "nw_bar", "M1_bar", "M2_bar", "setup_nw_rate_prior_bar")
    grid["fit on nw_bar, scored on nw_bar, near-capped (<0.30R) lots dropped"] = p1(Q[unc30], "nw_bar", "M1_bar", "M2_bar", "setup_nw_rate_prior_bar")
    grid["decision-time fit on nw_bar, scored on nw_bar, near-capped (<0.30R) dropped"] = p1(Q[unc30], "nw_bar", "M1d_bar", "M2d_bar", "setup_nw_rate_prior_bar")
    Sc = Q[Q.nw_clean.notna()]
    clean = {"lots_with_clean_label_OOS": int(len(Sc)), "rate_nw_clean_OOS": float(Sc.nw_clean.mean()), "rate_nw_j_same_lots": float(Sc.nw_j.mean()),
             "labels_changed_vs_nw_j_OOS": {"worked -> never-worked (entry-minute bar only)": int(((Sc.nw_j == 0) & (Sc.nw_clean == 1)).sum()),
                                            "never-worked -> worked (exit or bars show >= 0.15R)": int(((Sc.nw_j == 1) & (Sc.nw_clean == 0)).sum())},
             "registered fits scored on nw_clean": p1(Sc, "nw_clean", "p_nw", "p_geo", "b_setup_nw", "p_known"),
             "registered fits scored on nw_clean, B1 from the clean label": p1(Sc, "nw_clean", "p_nw", "p_geo", "B1_clean", "p_known"),
             "own fits on nw_clean (post-hoc)": p1(Sc, "nw_clean", "M1_clean", "M2_clean", "B1_clean"),
             "bar-label fits scored on nw_clean": p1(Sc, "nw_clean", "M1_bar", "M2_bar", "B1_clean"),
             "decision-time fits (on nw_j) scored on nw_clean": p1(Sc, "nw_clean", "M1d_j", "M2d_j", "B1_clean"),
             "registered fits on nw_clean, target-capped (<0.15R) dropped": p1(Sc[~(Sc.tgt_r < 0.15)], "nw_clean", "p_nw", "p_geo", "b_setup_nw", "p_known"),
             "own fits on nw_clean, target-capped (<0.15R) dropped": p1(Sc[~(Sc.tgt_r < 0.15)], "nw_clean", "M1_clean", "M2_clean", "B1_clean"),
             "own fits on nw_clean, near-capped (<0.30R) dropped": p1(Sc[~(Sc.tgt_r < 0.30)], "nw_clean", "M1_clean", "M2_clean", "B1_clean"),
             "stop_atr alone vs nw_clean": one_auc(Sc, "stop_atr", "nw_clean"), "slip_r alone vs nw_clean": one_auc(Sc, "slip_r", "nw_clean")}
    _, ac1 = A.auc_sum(Sc, "p_nw", "nw_clean")
    _, aj1 = A.auc_sum(Sc, "p_nw", "nw_j")
    _, ac2 = A.auc_sum(Sc, "p_geo", "nw_clean")
    _, aj2 = A.auc_sum(Sc, "p_geo", "nw_j")
    clean["paired: same fit, nw_j minus nw_clean"] = {"M1": rnd(A.paired(aj1, ac1)), "M2": rnd(A.paired(aj2, ac2))}
    for c in ["p_nw", "M1_clean"]:
        b, _ = A.bridge(Sc, c)
        clean[f"bridge {c} (flag = top tenth)"] = {"V1": b["V1"]["gap_mean"], "V1_t": b["V1"]["gap_t"], "V2": b["V2"]["gap_mean"], "V2_t": b["V2"]["gap_t"],
                                                   "V2b": b["V2b"]["gap_mean"], "V2b_t": b["V2b"]["gap_t"],
                                                   "flagged": {k: b["flagged"][k] for k in ["lots", "sessions", "avg", "avg_wo_best_day", "avg_wo_top2_days", "avg_wo_worst_day", "best_day_share", "day_t"]},
                                                   "flagged_nw_clean_rate": float(Sc.loc[A.flag_top(Sc, c) == 1, "nw_clean"].mean())}
    for c in ["p_nw", "p_geo", "M1_clean", "M1_bar"]:
        sp_, _ = A.day_spearman(Sc, c, "r")
        clean[f"spearman {c} vs LR8 R"] = {"mean": sp_["day_spearman_mean"], "t": sp_["day_t"]}
    clean["groups(Live, LR8 R)"] = {
        "worked -> never-worked (entry-minute bar only)": A.group_robust(Sc[(Sc.nw_j == 0) & (Sc.nw_clean == 1)]),
        "never-worked -> worked": A.group_robust(Sc[(Sc.nw_j == 1) & (Sc.nw_clean == 0)]),
        "never-worked by the clean label": A.group_robust(Sc[Sc.nw_clean == 1]), "worked by the clean label": A.group_robust(Sc[Sc.nw_clean == 0])}
    b, _ = A.bridge(Sc, "p_nw_bar")
    clean["bridge p_nw_bar (M5, flag = top tenth)"] = {"V1": b["V1"]["gap_mean"], "V1_t": b["V1"]["gap_t"], "V1_wo_most_neg": b["V1"]["gap_wo_most_negative"],
                                                       "V2": b["V2"]["gap_mean"], "V2_t": b["V2"]["gap_t"], "V2b": b["V2b"]["gap_mean"], "V2b_t": b["V2b"]["gap_t"],
                                                       "V2b_covered": b["V2b"]["flagged_covered_share"],
                                                       "flagged": b["flagged"], "rest": b["rest"]}
    RES["3g_clean_label"] = rnd(clean)
    print("clean", json.dumps(rnd(clean))[:3500], flush=True)
    RES["3e_grid_posthoc"] = rnd(grid)
    print("grid", json.dumps(rnd(grid))[:3000], flush=True)

    # =============================================================== 5. is the score a cost model in disguise?
    S["spread_r"] = S.spread_bps / 100 / S.stop_pct                      # the quoted spread in units of the stop distance
    S["inv_stop_atr"], S["inv_stop_pct"], S["neg_tgt_r"] = -S.stop_atr, -S.stop_pct, -S.tgt_r
    S["abs_slip_r"] = S.slip_r.abs()
    cost = {}
    for c in ["spread_r", "spread_bps", "stop_cost_r", "inv_stop_atr", "inv_stop_pct", "neg_tgt_r", "slip_r", "abs_slip_r", "mins_from_open"]:
        cost[c] = {"vs_nw_j": one_auc(S, c, "nw_j"), "vs_nw_bar": one_auc(S, c, "nw_bar")}
    for y in ["nw_j", "nw_bar"]:
        _, a_sa = A.auc_sum(S, "stop_atr", y)
        _, a_m1 = A.auc_sum(S, "p_nw", y)
        _, a_m2 = A.auc_sum(S, "p_geo", y)
        cost[f"stop_atr alone (no fit, wider stop in ATRs = higher score) vs {y}"] = {
            **one_auc(S, "stop_atr", y), "M1_minus_stop_atr": rnd(A.paired(a_m1, a_sa)), "M2_minus_stop_atr": rnd(A.paired(a_m2, a_sa))}
    S["sa_q"] = pd.qcut(S.stop_atr, 5, labels=False, duplicates="drop")
    cost["by_stop_atr_fifth (1 = tightest stop in ATRs)"] = rnd(S.groupby("sa_q").agg(
        stop_atr=("stop_atr", "median"), stop_pct=("stop_pct", "median"), nw_j=("nw_j", "mean"), nw_bar=("nw_bar", "mean"),
        avg_r=("r", "mean"), mean_p_nw=("p_nw", "mean"), n=("r", "size")).to_dict("index"), 3)
    cost["by_stop_atr_fifth_groups(Live, LR8 R)"] = rnd({str(int(q)): A.group_robust(g) for q, g in S.groupby("sa_q")}, 3)
    tp = A.flag_top(S, "p_nw") == 1
    cost["M1_top_decile_vs_rest_medians"] = {"stop_atr": [float(S[tp].stop_atr.median()), float(S[~tp].stop_atr.median())],
                                             "stop_pct": [float(S[tp].stop_pct.median()), float(S[~tp].stop_pct.median())],
                                             "tgt_r": [float(S[tp].tgt_r.median()), float(S[~tp].tgt_r.median())],
                                             "slip_r": [float(S[tp].slip_r.median()), float(S[~tp].slip_r.median())]}
    Sx = S[~(S.tgt_r < 0.15)]
    cost["stop_atr alone, target-capped lots dropped"] = {"vs_nw_j": one_auc(Sx, "stop_atr", "nw_j"), "vs_nw_bar": one_auc(Sx, "stop_atr", "nw_bar")}
    cost["COST2 fit (spread_bps + stop_cost_r), post-hoc"] = {"vs_nw_j": one_auc(S, "COST2_j", "nw_j"), "vs_nw_bar": one_auc(S, "COST2_j", "nw_bar")}
    cost["M4 p_nogeo (registered: no geometry, no cost columns)"] = {"vs_nw_j": one_auc(S, "p_nogeo", "nw_j"), "vs_nw_bar": one_auc(S, "p_nogeo", "nw_bar")}
    _, aM1 = A.auc_sum(S, "p_nw", "nw_j")
    _, aC = A.auc_sum(S, "COST2_j", "nw_j")
    cost["paired M1 - COST2 (nw_j)"] = rnd(A.paired(aM1, aC))
    cs = {}
    for c in ["p_nw", "p_geo", "p_known", "p_nogeo", "p_nw_bar", "M1d_j", "M1d_bar"]:
        sp1, _ = A.day_spearman(S, c, "slip_r")
        sp2, _ = A.day_spearman(S.assign(a=S.slip_r.abs()), c, "a")
        sp3, _ = A.day_spearman(S, c, "spread_r")
        cs[c] = {"spearman_vs_slip_r": sp1["day_spearman_mean"], "t": sp1["day_t"], "spearman_vs_abs_slip_r": sp2["day_spearman_mean"],
                 "spearman_vs_spread_r": sp3["day_spearman_mean"], "t_spread": sp3["day_t"]}
    cost["score_vs_cost_rank_correlation"] = cs
    # bridge to R, both directions (does the FAIL on R survive the label / capped-lot fixes?)
    br = {}
    for name, frame in [("all scored lots", S), ("target-capped (<0.15R) dropped", S[~(S.tgt_r < 0.15)]),
                        ("near-capped (<0.30R) dropped", S[~(S.tgt_r < 0.30)])]:
        for c in ["p_nw", "p_geo", "p_nw_bar", "M1d_bar", "M2_bar"]:
            b, _ = A.bridge(frame, c)
            br[f"{name} | {c}"] = {"V1": b["V1"]["gap_mean"], "V1_t": b["V1"]["gap_t"], "V1_wo_most_neg": b["V1"]["gap_wo_most_negative"],
                                   "V2": b["V2"]["gap_mean"], "V2_t": b["V2"]["gap_t"], "V2b": b["V2b"]["gap_mean"], "V2b_t": b["V2b"]["gap_t"],
                                   "flagged": {k: b["flagged"][k] for k in ["lots", "sessions", "avg", "avg_wo_best_day", "avg_wo_top2_days",
                                                                            "avg_wo_worst_day", "best_day_share", "day_t"]},
                                   "flagged_nw_j_rate": b["flagged_nw_rate"]}
    Sfix = S.assign(r=S.r_lr8, r_dm=S.r_lr8 - S.setup_r_train_shrunk)
    b, _ = A.bridge(Sfix, "p_nw")
    br["all scored lots, r re-costed with trades.meta exit parts | p_nw"] = {"V1": b["V1"]["gap_mean"], "V1_t": b["V1"]["gap_t"], "V2": b["V2"]["gap_mean"], "V2_t": b["V2"]["gap_t"]}
    cost["bridge_to_R"] = br
    RES["5_cost_in_disguise"] = rnd(cost)
    print("cost", json.dumps(rnd({k: v for k, v in cost.items() if k != "bridge_to_R"}))[:2500], flush=True)
    print("bridge", json.dumps(rnd(br))[:2500], flush=True)

    # =============================================================== 3f. raw 1-minute bars: the journal's own window, rebuilt
    if have_m1:
        Z = Q.merge(M1T, on="lot_id", how="inner")
        Z["in_dis"], Z["in_rs"] = Z.lot_id.isin(dis_all), Z.lot_id.isin(rs_ids)
        Z["nw_rep"] = (Z.mfe_rep < 0.15).astype(float).where(Z.mfe_rep.notna())
        Z["nw_post"] = (np.fmax(np.fmax(Z.mfe_post, Z.r_gross), 0) < 0.15).astype(float)   # entry-minute bar left out, floored at the realised exit
        Z["flip"] = ((Z.nw_j == 0) & (Z.nw_post == 1)).astype(float)                       # "worked" rests on the entry-minute bar alone
        Z["secb"] = pd.cut(Z.sec, [0, 20, 40, 60], right=False).astype(str)
        Z["slipb"] = np.where(Z.slip_r < -0.15, "slip_r < -0.15 (favourable)", np.where(Z.slip_r > 0.2, "slip_r > +0.20 (adverse)", "middle"))
        ok = Z.mfe_rep.notna() & Z.mfe_r_j.notna()
        d1 = (Z.mfe_rep - Z.mfe_r_j)[ok].abs()
        d2 = (Z.mfe_rep_noexitmin - Z.mfe_r_j).abs().fillna(np.inf)[ok]
        d3 = (Z.mfe_post - Z.mfe_r_j).abs().fillna(np.inf)[ok]
        Rs = Z[Z.in_rs & Z.nw_j.notna()]
        Ds_ = Z[Z.in_dis]
        both1, both0 = Rs[(Rs.nw_j == 1) & (Rs.nw_bar == 1)], Rs[(Rs.nw_j == 0) & (Rs.nw_bar == 0)]
        # paired pooled-AUC difference (journal label minus post-entry-minute label), session-cluster bootstrap
        bs = np.random.default_rng(7)
        dts = sorted(Rs.date.unique())
        byd = {d: g for d, g in Rs.groupby("date")}
        diffs = []
        for _ in range(500):
            Bq = pd.concat([byd[d] for d in bs.choice(dts, len(dts))])
            diffs.append(A.auc(Bq.nw_j, Bq.p_nw) - A.auc(Bq.nw_post, Bq.p_nw))
        om = {"requests_made_by_pull1m": "133 GET requests (109 + 24), raw SIP 1-minute bars, dates 2026-10-13..2026-12-24, 5 s apart", "lots_with_1min_bars": int(len(Z)),
              "random_sample_lots": int(len(Rs)), "disagreement_lots_OOS": int(len(Ds_)),
              "disagreement_lots_all_sessions_with_bars": int(M1T.lot_id.isin(dis_all).sum()), "disagreement_lots_all_sessions": int(len(dis_all)),
              "journal_window_rebuilt_(floor of entry minute .. exit)": {
                  "lots": int(ok.sum()), "abs_diff_vs_journal_mfe_median": float(d1.median()), "within_0.005R": float((d1 <= 0.005).mean()),
                  "within_0.02R": float((d1 <= 0.02).mean()), "within_0.02R_with_or_without_the_exit_minute_bar": float((np.minimum(d1, d2) <= 0.02).mean()),
                  "label_agreement_rebuilt_vs_journal": float((Z.nw_rep == Z.nw_j)[ok].mean()),
                  "window_starting_AFTER_the_entry_minute_within_0.02R": float((d3 <= 0.02).mean())},
              "random_sample": {
                  "nw_j": float(Rs.nw_j.mean()), "nw_rebuilt": float(Rs.nw_rep.mean()), "nw_bar_5min": float(Rs.nw_bar.mean()),
                  "nw_without_entry_minute_bar": float(Rs.nw_post.mean()),
                  "worked_only_through_the_entry_minute_bar_share_of_lots": float(Rs.flip.mean()), "those_lots": int(Rs.flip.sum()),
                  "same_as_share_of_journal_worked": float(Rs.flip.sum() / (Rs.nw_j == 0).sum()),
                  "check_(journal nw, bar nw) lots that 1-min bars call worked": [int((both1.nw_post == 0).sum()), int(len(both1))],
                  "check_(journal worked, bar worked) lots that 1-min bars call never-worked": [int((both0.nw_post == 1).sum()), int(len(both0))],
                  "by_entry_second": rnd(Rs.groupby("secb").agg(flip=("flip", "mean"), entry_minute_bar_alone_ge_0p15R=("mfe_entrymin", lambda x: float((x >= 0.15).mean())), n=("flip", "size")).to_dict("index"), 3),
                  "by_slip": rnd(Rs.groupby("slipb").agg(flip=("flip", "mean"), nw_j=("nw_j", "mean"), nw_post=("nw_post", "mean"), nw_bar=("nw_bar", "mean"),
                                                         avg_r=("r", "mean"), n=("flip", "size")).to_dict("index"), 3),
                  "by_slip_x_second": rnd(Rs.groupby(["slipb", "secb"]).flip.agg(["mean", "size"]).reset_index().to_dict("records"), 3),
                  "pooled_auc": {c: {"vs_nw_j": float(A.auc(Rs.nw_j, Rs[c])), "vs_nw_without_entry_minute": float(A.auc(Rs.nw_post, Rs[c])),
                                     "vs_nw_bar": float(A.auc(Rs.nw_bar, Rs[c]))} for c in ["p_nw", "p_geo", "M1_bar", "M1d_j", "slip_r"]},
                  "p_nw_pooled_auc_nw_j_minus_post_bootstrap_by_session": {"mean": float(np.mean(diffs)), "p2.5": float(np.percentile(diffs, 2.5)), "p97.5": float(np.percentile(diffs, 97.5))}},
              "disagreement_set_OOS(journal worked, 5-min bar label never-worked)": {
                  "worked_only_through_the_entry_minute_bar": float(Ds_[Ds_.date >= "2026-11-04"].flip.mean()),
                  "lots": int((Ds_.date >= "2026-11-04").sum()), "those_lots": int(Ds_[Ds_.date >= "2026-11-04"].flip.sum()),
                  "by_entry_second": rnd(Ds_.groupby("secb").flip.agg(["mean", "size"]).to_dict("index"), 3),
                  "by_slip": rnd(Ds_.groupby("slipb").flip.agg(["mean", "size"]).to_dict("index"), 3)}}
        RES["3f_one_minute_bars"] = rnd(om)
        print("1min", json.dumps(rnd(om))[:3000], flush=True)

    # =============================================================== 4. duplicates / overlapping lots
    Q["minute"] = Q.entry_time.dt.floor("1min")
    Q["tw_n"] = Q.groupby(["symbol", "date", "side", "minute"])["lot_id"].transform("size")
    Q["sds_n"] = Q.groupby(["symbol", "date", "side"])["lot_id"].transform("size")
    Q["sd_n"] = Q.groupby(["symbol", "date"])["lot_id"].transform("size")
    Q["sd_sides"] = Q.groupby(["symbol", "date"])["side"].transform("nunique")
    S = Q[Q.nw.notna()].copy()
    tw = S[S.tw_n > 1]
    c = tw.groupby(["symbol", "date", "side", "minute"]).agg(m=("nw_j", "mean"), n=("nw_j", "size"), k=("strategy", "nunique"), a=("acct", "nunique"))
    c = c[c.n > 1]
    pbar = float(S.nw_j.mean())
    # pairwise agreement inside twin clusters vs expected from independent lots of the same sessions
    pairs_same, pairs_tot = 0.0, 0.0
    for (_, _, _, _), g in tw.groupby(["symbol", "date", "side", "minute"]):
        n, k = len(g), g.nw_j.sum()
        if n > 1:
            pairs_tot += n * (n - 1) / 2
            pairs_same += k * (k - 1) / 2 + (n - k) * (n - k - 1) / 2
    icc = {}
    for key, nm in [(["symbol", "date", "side", "minute"], "same symbol-side-minute"), (["symbol", "date", "side"], "same symbol-day-side"),
                    (["date", "strategy"], "same session-setup")]:
        g = S.groupby(key)["nw_j"]
        n, m = g.transform("size"), g.transform("mean")
        dm = S.nw_j - S.groupby("date").nw_j.transform("mean")
        gm = dm.groupby([S[k] for k in key]).transform("mean")
        # one-way ANOVA ICC on the session-demeaned label
        k0 = (len(S) - (S.groupby(key).size() ** 2).sum() / len(S)) / (S.groupby(key).ngroups - 1)
        msb = ((gm ** 2).groupby([S[k] for k in key]).sum()).sum() / (S.groupby(key).ngroups - 1)
        msw = ((dm - gm) ** 2).sum() / (len(S) - S.groupby(key).ngroups)
        icc[nm] = {"clusters": int(S.groupby(key).ngroups), "lots_in_clusters_of_2+": float((n > 1).mean()), "icc": float((msb - msw) / (msb + (k0 - 1) * msw))}
    dup = {"oos_scored_lots": int(len(S)),
           "share_with_a_twin_same_symbol_side_entry_minute": float((S.tw_n > 1).mean()),
           "twin_cluster_sizes": S.tw_n.value_counts().sort_index().head(8).to_dict(),
           "twin_clusters_with_2+_setups": float((c.k > 1).mean()), "twin_clusters_with_2+_accounts": float((c.a > 1).mean()),
           "twin_pair_label_agreement": float(pairs_same / pairs_tot), "expected_if_independent": float(pbar ** 2 + (1 - pbar) ** 2),
           "share_sharing_symbol_day_side": float((S.sds_n > 1).mean()), "share_symbol_day_with_both_sides": float((S.sd_sides > 1).mean()),
           "icc_of_session_demeaned_label": icc,
           "identical_signal_dedup_key_duplicates_in_dataset": int(D.assign(k=D.strategy + "|" + D.symbol + "|" + D.date + "|" + D.entry_time.dt.strftime("%H:%M")).duplicated("k").sum())}
    one_min = S.sort_values("entry_time").groupby(["date", "symbol", "side", "minute"], as_index=False).first()
    one_sds = S.sort_values("entry_time").groupby(["date", "symbol", "side"], as_index=False).first()
    one_sd = S.sort_values("entry_time").groupby(["date", "symbol"], as_index=False).first()
    dup["rescore"] = {"one lot per symbol-side-entry-minute": p1(one_min, "nw_j", "p_nw", "p_geo", "b_setup_nw", "p_known"),
                      "first lot per symbol-day-side": p1(one_sds, "nw_j", "p_nw", "p_geo", "b_setup_nw", "p_known"),
                      "first lot per symbol-day": p1(one_sd, "nw_j", "p_nw", "p_geo", "b_setup_nw", "p_known"),
                      "lots with no twin only": p1(S[S.tw_n == 1], "nw_j", "p_nw", "p_geo", "b_setup_nw", "p_known"),
                      "lots with a twin only": p1(S[S.tw_n > 1], "nw_j", "p_nw", "p_geo", "b_setup_nw", "p_known")}
    dup["crowding_features_permutation_drop"] = {f: perm[f]["drop_nw_j_mean"] for f in ["day_lots_before", "setup_lots_today_before", "sym_lots_today_before"]}
    # B1 with a 5-minute knowledge lag (prior lots must have closed >= 5 min before the entry): no-fit score
    Ts = T.sort_values("exit_time")
    lagn, lagk = np.zeros(len(T)), np.zeros(len(T))
    for st, g in T.groupby("strategy"):
        cl = g.sort_values("exit_time")
        ex = cl.exit_time.dt.tz_convert("UTC").dt.tz_localize(None).to_numpy()
        has = cl.nw_j.notna().to_numpy().astype(float)
        kk = cl.nw_j.fillna(0).to_numpy()
        cn, ck = np.concatenate([[0], np.cumsum(has)]), np.concatenate([[0], np.cumsum(kk)])
        cut = (g.entry_time.dt.tz_convert("UTC").dt.tz_localize(None) - pd.Timedelta(minutes=5)).to_numpy()
        pos = np.searchsorted(ex, cut, side="left")
        lagn[g.index], lagk[g.index] = cn[pos], ck[pos]
    T["n5"], T["k5"] = lagn, lagk
    Q = Q.merge(T[["lot_id", "n5", "k5"]], on="lot_id", how="left")
    Q["b1_lag5"] = (Q.k5 + 50 * Q.b_rate) / (Q.n5 + 50)
    S = Q[Q.nw.notna()].copy()
    dup["B1_with_5min_knowledge_lag"] = {"auc": one_auc(S, "b1_lag5", "nw_j"), "registered_B1": one_auc(S, "b_setup_nw", "nw_j"),
                                         "lots_whose_n_changes": float((S.n5 != S.setup_nw_n_prior).mean())}
    RES["4_duplicates"] = rnd(dup)
    print("dup", json.dumps(rnd(dup))[:2500], flush=True)

    # =============================================================== 7. the shuffled-label null is not centred on 0.5
    sh = [f"p_shuf_{i:02d}" for i in range(30)]
    S["null_mean"] = S[sh].mean(axis=1)
    S["scr_present"] = S.stop_cost_r.notna().astype(float)
    nl = {"mean_null_score_auc_vs_nw_j": one_auc(S, "null_mean", "nw_j"),
          "stop_cost_r_present_flag_auc_vs_nw_j": one_auc(S, "scr_present", "nw_j"),
          "day_spearman_null_mean_vs_stop_cost_r_present": A.day_spearman(S, "null_mean", "scr_present")[0],
          "day_spearman_null_mean_vs_p_nw": A.day_spearman(S, "null_mean", "p_nw")[0],
          "nw_rate_by_training_session_first_21_vs_rest": [float(D[D.date < "2026-11-04"].nw_j.mean()), float(D[D.date >= "2026-11-04"].nw_j.mean())],
          "stop_cost_r_present_share_by_period": {"<2026-10-30": float(D[D.date < "2026-10-30"].stop_cost_r.notna().mean()),
                                                  "2026-10-30..11-13": float(D[(D.date >= "2026-10-30") & (D.date <= "2026-11-13")].stop_cost_r.notna().mean()),
                                                  ">=2026-11-16": float(D[D.date >= "2026-11-16"].stop_cost_r.notna().mean())}}
    RES["7_null_centre"] = rnd(nl)
    RES["posthoc_configs"] = {"count": 9, "list": ["M1 on the clean label", "M2 on the clean label", "M2 features on nw_bar", "M1 decision-time geometry on nw_j", "M2 decision-time geometry on nw_j",
                                                    "M1 decision-time geometry on nw_bar", "M2 decision-time geometry on nw_bar",
                                                    "COST2 (spread_bps + stop_cost_r) on nw_j", "MISS (missing flags only) on nw_j"],
                              "fits": 9 * 8, "registered_refits_for_checking": "M1, M2, M3 on nw_j and M1 on nw_bar (= M5), 4 x 8 fits",
                              "no_fit_scores_read": ["stop_atr", "spread_r", "spread_bps", "stop_cost_r", "-stop_atr", "-stop_pct", "-tgt_r", "slip_r", "|slip_r|",
                                                     "mins_from_open", "B1 with a 5-minute lag", "mean of the 30 null scores", "stop_cost_r present flag"],
                              "note": "all post-hoc, not pre-registered; none decides a verdict"}
    json.dump(rnd(RES, 5), open(out_json, "w"), indent=1, default=str)
    print("written", out_json)


if __name__ == "__main__":
    main()
