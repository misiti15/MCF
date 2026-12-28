"""KM-01 skeptic 1 (leak / label-construction lens). Independent re-fit of the registered primary model M2 and
attack checks (a)-(f). Everything beyond the registered M2 re-fit is POST-HOC, not pre-registered, decides nothing.

    python research/kestrel/runs/2026-12-28-KM-move-target/skeptic_leak.py <scratch dir> <stage>

Source: Live lots (paper fills, LR8 R) + cached Alpaca SIP 5-minute bars. No session after 2026-12-24.
Research only, report only. Educational only - not financial advice.
"""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingRegressor

sys.path.insert(0, "research/kestrel/model")
sys.path.insert(0, ".")
from build_dataset import FEATURES  # noqa: E402
from train import BLOCK, HP, MIN_TRAIN, PURGE, prep, tstat  # noqa: E402

S = Path(sys.argv[1])
STAGE = sys.argv[2]
FEATS = FEATURES + ["fam_code"]
ET = "America/New_York"
OUT = S / "skl"
OUT.mkdir(exist_ok=True)


def fit(tr, y, feats=FEATS):
    ok = y.notna()
    return HistGradientBoostingRegressor(categorical_features=[feats.index("fam_code")], **HP).fit(tr.loc[ok, feats], y[ok])


def folds(T, purge=PURGE):
    days = sorted(T.date.unique())
    for s in range(MIN_TRAIN + PURGE, len(days), BLOCK):       # same test blocks whatever the purge
        yield s, days[:s - purge], days[s:s + BLOCK]


def wf(T, ycol, clip, purge=PURGE, shuffle_seed=None, keep_models=False):
    pred = pd.Series(np.nan, index=T.index)
    models = {}
    for s, trd, ted in folds(T, purge):
        assert max(trd) < min(ted)
        tr = T[T.date.isin(trd)]
        y = tr[ycol].clip(-clip, clip)
        if shuffle_seed is not None:
            rng = np.random.default_rng(shuffle_seed)
            y = y.groupby(tr["date"]).transform(lambda v: rng.permutation(v.to_numpy()))
        m = fit(tr, y)
        te = T.date.isin(ted)
        pred[te] = m.predict(T.loc[te, FEATS])
        if keep_models:
            models[s] = (m, ted)
    return (pred, models) if keep_models else pred


def pds(P, s, y, minn=20):
    """per-session Spearman: mean, day t, sessions, share > 0"""
    out = []
    for _, g in P[[s, y, "date"]].dropna().groupby("date"):
        if len(g) >= minn and g[s].nunique() > 1 and g[y].nunique() > 1:
            out.append(spearmanr(g[s], g[y]).correlation)
    out = np.array(out)
    return {"mean": float(out.mean()), "t": tstat(out), "n": int(len(out)), "pos": float((out > 0).mean())}


def daymean(P, y):
    d = P.dropna(subset=[y]).groupby("date")[y].agg(["sum", "size", "mean"]).sort_values("sum", ascending=False)
    return {"lots": int(d["size"].sum()), "mean": float(d["sum"].sum() / d["size"].sum()), "day_t": tstat(d["mean"]),
            "wo_best_day": float(d["sum"].iloc[1:].sum() / d["size"].iloc[1:].sum()),
            "wo_top2_days": float(d["sum"].iloc[2:].sum() / d["size"].iloc[2:].sum()),
            "best_day_share": float(d["sum"].iloc[0] / d["sum"].sum()) if d["sum"].sum() > 0 else None}


def load():
    T = prep(pd.read_parquet(S / "v1.parquet"))
    assert len(T) == 47822 and T.date.max() <= "2026-12-24"
    return T


def naive(s):
    return s.dt.tz_convert("UTC").dt.tz_localize(None).astype("datetime64[ns]")


# ------------------------------------------------------------------ stage fit: independent M2 + reconciliation
def stage_fit():
    T = load()
    pred, models = wf(T, "move60_atr", 2.0, keep_models=True)
    T["mhat60_sk"] = pred
    P = T[pred.notna()].copy()
    A = pd.read_parquet(S / "v1_oos.parquet")
    k = lambda d: d.strategy + "|" + d.symbol + "|" + d.entry_time.astype(str)  # noqa: E731
    a = A.set_index(k(A))["mhat60"]
    P["mhat60_A"] = a.reindex(k(P)).values
    res = {"oos_rows": int(len(P)), "sessions": int(P.date.nunique()),
           "max_abs_diff_vs_A": float((P.mhat60_sk - P.mhat60_A).abs().max()),
           "P1_mine": pds(P, "mhat60_sk", "move60_atr"), "P1_A_scores": pds(P, "mhat60_A", "move60_atr")}
    # in-sample fit strength of the last fold model on its own training rows (overfit gauge)
    s_last = max(models)
    m, ted = models[s_last]
    trd = [d for d in sorted(T.date.unique()) if d < min(ted)][:-PURGE]
    tr = T[T.date.isin(trd)].copy()
    tr["fit"] = m.predict(tr[FEATS])
    res["in_sample_last_fold"] = pds(tr, "fit", "move60_atr")
    joblib.dump(models, OUT / "m2_models.joblib")
    P.to_parquet(OUT / "oos.parquet")
    json.dump(res, open(OUT / "fit.json", "w"), indent=1)
    print(json.dumps(res, indent=1))


# ------------------------------------------------------------------ stage a: permutation + univariate + groups
def stage_a():
    P = pd.read_parquet(OUT / "oos.parquet")
    models = joblib.load(OUT / "m2_models.joblib")
    base = pds(P, "mhat60_sk", "move60_atr")

    def repredict(X):
        out = pd.Series(np.nan, index=X.index)
        for s, (m, ted) in models.items():
            te = X.date.isin(ted)
            out[te] = m.predict(X.loc[te, FEATS])
        return out

    def perm(cols, seed):
        rng = np.random.default_rng(seed)
        X = P.copy()
        idx = X.groupby("date").indices
        for _, ii in idx.items():
            p = rng.permutation(len(ii))           # one permutation per session, applied to the whole group jointly
            for c in cols:
                X.iloc[ii, X.columns.get_loc(c)] = X[c].to_numpy()[ii][p]
        X["s"] = repredict(X)
        return pds(X, "s", "move60_atr")["mean"]

    groups = {"BAR_intraday": ["dist_vwap_atr", "from_open_atr", "range_pos", "range_so_far_atr", "or_pos", "rvol_so_far"],
              "SPY_state": ["spy_vs_open", "spy_vs_0950"],
              "FILL_price": ["dist_vwap_atr", "stop_pct", "stop_atr", "log_price", "tgt_r"],
              "SIGNALS_info": ["spread_bps", "stop_cost_r"],
              "FORM_R": ["setup_n_prior", "setup_avg_prior", "setup_last10_prior", "setup_shrunk_prior", "fam_n_prior", "fam_avg_prior"],
              "COUNTS": ["day_lots_before", "setup_lots_today_before", "sym_lots_today_before", "mins_from_open"],
              "DAILY": ["gap_pct", "gap_atr", "atr_pct_prior", "log_adv", "ret5d_prior"],
              "side+fam": ["side", "fam_code"]}
    rows = []
    for name, cols in list({f: [f] for f in FEATS}.items()) + list(groups.items()):
        v = [perm(cols, sd) for sd in range(5)]
        u = pds(P, name, "move60_atr") if name in P.columns and name != "fam_code" else None
        rows.append({"feature": name, "p1_perm_mean": float(np.mean(v)), "drop": float(base["mean"] - np.mean(v)),
                     "drop_sd": float(np.std(v, ddof=1)), "drop_min": float(base["mean"] - max(v)),
                     "drop_max": float(base["mean"] - min(v)),
                     "uni_spearman": u["mean"] if u else None, "uni_t": u["t"] if u else None,
                     "nan_share": float(P[name].isna().mean()) if name in P.columns else None})
        print(rows[-1], flush=True)
    json.dump({"base": base, "rows": rows}, open(OUT / "a.json", "w"), indent=1)


# ------------------------------------------------------------------ stage bars: alignment, rebased targets, rederive
def bars_for(T):
    B = pd.read_parquet(S / "cache" / "m5.parquet")
    B = B.sort_values(["symbol", "timestamp"]).reset_index(drop=True)
    for c in ("open", "high", "low", "close", "vwap"):
        B[c] = B[c].astype(float)
    B["start"] = naive(B["timestamp"])
    B["end"] = B["start"] + pd.Timedelta(minutes=5)
    return B


def stage_bars():
    T = load()
    B = bars_for(T)
    t0 = naive(T["entry_time"])
    L = pd.DataFrame({"symbol": T.symbol.values, "date": T.date.values, "t0": t0.values, "_i": np.arange(len(T))}).sort_values("t0")
    res = {}

    # (c1) bar containing the entry: start <= t0 < end ; fill inside its low/high ?
    cur = pd.merge_asof(L, B[["symbol", "date", "start", "end", "open", "high", "low", "close"]].sort_values("start"),
                        left_on="t0", right_on="start", by=["symbol", "date"], direction="backward").sort_values("_i").reset_index(drop=True)
    inbar = (cur["t0"] < cur["end"]).values
    e = (T["entry"] / T["px_factor"]).values       # bar basis
    tol = np.maximum(0.01, 0.0005 * e)
    inside = (e >= cur["low"].values - tol) & (e <= cur["high"].values + tol)
    res["entry_bar"] = {"lots_with_bar_containing_entry": int(inbar.sum()), "share": float(inbar.mean()),
                        "fill_inside_that_bar_low_high": float(inside[inbar].mean()),
                        "fill_outside_n": int((~inside[inbar]).sum())}
    # (c2) last closed bar (end <= t0) and its close ; next bar opening at/after t0
    prev = pd.merge_asof(L, B[["symbol", "date", "end", "close", "high", "low"]].rename(columns={"close": "lc", "high": "ph", "low": "pl"}).sort_values("end"),
                         left_on="t0", right_on="end", by=["symbol", "date"], direction="backward").sort_values("_i").reset_index(drop=True)
    nxt = pd.merge_asof(L, B[["symbol", "date", "start", "open"]].rename(columns={"start": "nstart", "open": "nopen"}).sort_values("nstart"),
                        left_on="t0", right_on="nstart", by=["symbol", "date"], direction="forward").sort_values("_i").reset_index(drop=True)
    T["sk_last_close"] = prev["lc"].values
    T["sk_feat_end"] = prev["end"].values
    T["sk_entry_bar_close"] = np.where(inbar, cur["close"].values, np.nan)
    T["sk_entry_bar_start"] = cur["start"].where(pd.Series(inbar)).values
    T["sk_next_open"] = nxt["nopen"].values
    T["sk_next_start"] = nxt["nstart"].values
    res["align"] = {"feat_end_le_t0": bool((prev["end"].isna() | (prev["end"] <= L.sort_values("_i")["t0"].values)).all()),
                    "builder_feat_bar_end_equal": bool((naive(T["feat_bar_end"]).values == T["sk_feat_end"].values)[T.feat_bar_end.notna().values].all()),
                    "secs_t0_minus_feat_end_quantiles": {str(q): float(v) for q, v in
                        ((t0 - T["sk_feat_end"]).dt.total_seconds().quantile([0, .01, .1, .5, .9, .99, 1])).items()},
                    "no_feature_bar": int(prev["end"].isna().sum())}
    # which close does the dataset's from_open_atr use: last closed bar (strict) or the bar containing the entry?
    dopen = B.groupby(["symbol", "date"])["open"].first().rename("dopen")
    T = T.join(dopen, on=["symbol", "date"])
    a = T["atr_usd_raw"]
    fo_strict = (T["sk_last_close"] - T["dopen"]) / a * T["side"]
    fo_leaky = (T["sk_entry_bar_close"] - T["dopen"]) / a * T["side"]
    ok = T["from_open_atr"].notna() & fo_strict.notna()
    res["from_open_atr_which_close"] = {
        "rows": int(ok.sum()), "max_abs_diff_strict": float((T["from_open_atr"] - fo_strict)[ok].abs().max()),
        "share_equal_strict_1e-6": float(((T["from_open_atr"] - fo_strict)[ok].abs() < 1e-6).mean()),
        "share_equal_entry_bar_close_1e-6": float(((T["from_open_atr"] - fo_leaky)[ok & fo_leaky.notna()].abs() < 1e-6).mean())}

    # (c3) decision time vs fill time (signals.ts vs trades.entry_time) - straight from the journals
    from mcf.research.shadow_calib import BRANCHES
    parts = []
    for acct, br in BRANCHES.items():
        con = sqlite3.connect(f"file:{S / 'j' / ('journal.db' if br == 'mcf-data' else br + '.db')}?mode=ro", uri=True)
        x = pd.read_sql("SELECT t.strategy, t.symbol, t.entry_time, t.signal_time, t.entry, t.meta AS tmeta, s.ts AS sig_ts, "
                        "s.ref_price, s.info FROM trades t JOIN runs r ON r.id=t.run_id LEFT JOIN signals s ON "
                        "s.broker_order_id=t.broker_order_id AND s.run_id=1 AND s.status='submitted' "
                        "WHERE t.run_id=1 AND r.kind='paper' AND t.exit_time IS NOT NULL", con)
        con.close()
        x["acct"] = acct
        parts.append(x)
    J = pd.concat(parts, ignore_index=True)
    J["entry_time"] = pd.to_datetime(J["entry_time"], utc=True, format="mixed").dt.tz_convert(ET)
    J["sig_ts"] = pd.to_datetime(J["sig_ts"], utc=True, format="mixed").dt.tz_convert(ET)
    J = J.drop_duplicates(["acct", "strategy", "symbol", "entry_time"])
    T = T.merge(J[["acct", "strategy", "symbol", "entry_time", "sig_ts", "ref_price", "info", "tmeta"]],
                on=["acct", "strategy", "symbol", "entry_time"], how="left")
    lag = (T["entry_time"] - T["sig_ts"]).dt.total_seconds()
    sig5 = naive(T["sig_ts"].dt.floor("5min"))
    crossed = (T["sk_feat_end"] > naive(T["sig_ts"])) & T["sig_ts"].notna()   # a feature bar closed AFTER the decision
    res["decision_vs_fill"] = {"signal_found": float(T.sig_ts.notna().mean()), "lag_s_quantiles": {str(q): float(v) for q, v in lag.quantile([0, .01, .5, .9, .99, 1]).items()},
                               "signal_after_fill_n": int((lag < 0).sum()),
                               "feature_bar_closed_between_decision_and_fill_n": int(crossed.sum()),
                               "share": float(crossed.mean())}
    T["sk_crossed"] = crossed.values
    T["sk_lag_s"] = lag.values

    # (d) rebased targets (scoring-only): same label price P60, different reference
    p60_bar = T["p60"] / T["px_factor"]
    lab_end = naive(T["label_bar_end60"])
    ok_next = T["sk_next_open"].notna() & (T["sk_next_start"] < lab_end) & T["move60_atr"].notna()
    T["mv60_from_next_open"] = (T["side"] * (p60_bar - T["sk_next_open"]) / a).where(ok_next)
    T["mv_fill_to_next_open"] = (T["side"] * (T["sk_next_open"] - e) / a).where(ok_next)
    T["mv_lastclose_to_fill"] = (T["side"] * (e - T["sk_last_close"]) / a).where(T["move60_atr"].notna())
    T["mv60_from_last_close"] = (T["side"] * (p60_bar - T["sk_last_close"]) / a).where(T["move60_atr"].notna())
    T["mv_ref_to_fill"] = (T["side"] * (T["entry"] - T["ref_price"]) / T["atr_usd"]).where(T["move60_atr"].notna())
    T["mv60_from_ref"] = (T["side"] * (T["p60"] - T["ref_price"]) / T["atr_usd"]).where(T["move60_atr"].notna())
    res["rebase_coverage"] = {"next_open_ok": int(ok_next.sum()), "of": int(T.move60_atr.notna().sum()),
                              "ref_price_ok": int(T.mv60_from_ref.notna().sum())}

    # (a2) re-derive features for 20 lots from raw bars / signals.info with a plain loop
    D = pd.read_parquet(S / "cache" / "daily.parquet").sort_values(["symbol", "date"])
    oos_days = sorted(T.date.unique())[21:]
    cand = T[T.date.isin(oos_days) & (T.split_fix == 0) & T.from_open_atr.notna() & (T.mins_from_open >= 25)]
    samp = cand.sample(20, random_state=7)
    rd = []
    for _, r in samp.iterrows():
        b = B[(B.symbol == r.symbol) & (B.date == r.date)]
        t = naive(pd.Series([r.entry_time]))[0]
        bb = b[b.end <= t]
        d = D[(D.symbol == r.symbol) & (D.date < r.date)].tail(15)
        pc = d.close.values
        tr_ = np.maximum(d.high.values[1:] - d.low.values[1:], np.maximum(abs(d.high.values[1:] - pc[:-1]), abs(d.low.values[1:] - pc[:-1])))
        atr = tr_[-14:].mean()
        prevc = pc[-1]
        vw = (bb.vwap * bb.volume).sum() / bb.volume.sum()
        sp = B[(B.symbol == "SPY") & (B.date == r.date)]
        spb = sp[sp.end <= t]
        mine = {"from_open_atr": (bb.close.iloc[-1] - b.open.iloc[0]) / atr * r.side,
                "dist_vwap_atr": (r.entry - vw) / atr * r.side,
                "range_pos": (bb.close.iloc[-1] - bb.low.min()) / (bb.high.max() - bb.low.min()) if bb.high.max() > bb.low.min() else np.nan,
                "spy_vs_open": (spb.close.iloc[-1] / sp.open.iloc[0] - 1) * 100 * r.side,
                "spy_vs_0950": (spb.close.iloc[-1] / sp[sp.timestamp.dt.strftime("%H:%M") == "09:45"].close.iloc[0] - 1) * 100 * r.side,
                "atr_pct_prior": atr / prevc * 100,
                "gap_pct": (D[(D.symbol == r.symbol) & (D.date == r.date)].open.iloc[0] / prevc - 1) * 100}
        info = json.loads(r["info"]) if isinstance(r["info"], str) else {}
        mine["spread_bps"] = info.get("spread_bps", np.nan)
        mine["stop_cost_r"] = info.get("stop_cost_r", np.nan)
        # label re-derivation
        lb = b[(b.end > t) & (b.end <= min(t + pd.Timedelta(minutes=60), naive(pd.Series([r.session_close]))[0]))]
        mine["move60_atr"] = r.side * (lb.close.iloc[-1] - r.entry) / (atr) if len(lb) else np.nan
        row = {"lot": f"{r.strategy}|{r.symbol}|{r.entry_time}", "sig_ts": str(r.sig_ts), "last_feat_bar_end_ET": str(bb.timestamp.iloc[-1] + pd.Timedelta(minutes=5)),
               "sig_before_fill": bool(r.sig_ts <= r.entry_time) if pd.notna(r.sig_ts) else None}
        for kk, v in mine.items():
            dv = r[kk]
            row[kk] = [None if pd.isna(v) else round(float(v), 6), None if pd.isna(dv) else round(float(dv), 6)]
        row["max_abs_diff"] = float(np.nanmax([abs(float(v) - float(r[kk])) for kk, v in mine.items() if pd.notna(v) and pd.notna(r[kk])]))
        rd.append(row)
    res["rederive20"] = {"max_abs_diff_all": float(max(x["max_abs_diff"] for x in rd)), "all_sig_before_fill": all(x["sig_before_fill"] for x in rd), "rows": rd}

    # (f) setup-form features: brute-force point-in-time recomputation for 20 lots + all-row purge-side facts
    samp2 = T[T.date.isin(oos_days) & (T.setup_n_prior > 0)].sample(20, random_state=11)
    ff = []
    for _, r in samp2.iterrows():
        prior = T[(T.strategy == r.strategy) & (T.exit_time < r.entry_time)].sort_values("exit_time")
        ff.append({"n": [int(len(prior)), int(r.setup_n_prior)], "avg": [float(prior.r.mean()), float(r.setup_avg_prior)],
                   "last10": [float(prior.r.tail(10).mean()), float(r.setup_last10_prior)],
                   "latest_prior_exit_before_entry": bool(prior.exit_time.max() < r.entry_time)})
    res["form_rederive20"] = {"max_abs_avg_diff": float(max(abs(x["avg"][0] - x["avg"][1]) for x in ff)),
                              "n_equal": all(x["n"][0] == x["n"][1] for x in ff),
                              "max_abs_last10_diff": float(max(abs(x["last10"][0] - x["last10"][1]) for x in ff))}
    T.drop(columns=["info", "tmeta"]).to_parquet(OUT / "bars.parquet")
    json.dump(res, open(OUT / "bars.json", "w"), indent=1, default=str)
    print(json.dumps({k: v for k, v in res.items() if k != "rederive20"}, indent=1, default=str))
    print("rederive20 max diff", res["rederive20"]["max_abs_diff_all"], res["rederive20"]["all_sig_before_fill"])
    for x in rd[:3]:
        print(x)


# ------------------------------------------------------------------ stage posthoc: extra fits (labelled post-hoc)
def stage_posthoc():
    T = pd.read_parquet(OUT / "bars.parquet")
    P0 = pd.read_parquet(OUT / "oos.parquet")
    assert (T.loc[P0.index, "entry_time"].values == P0["entry_time"].values).all()
    res = {}
    pr = {}
    pr["m_next_open"] = wf(T, "mv60_from_next_open", 2.0)
    pr["m_purge5"] = wf(T, "move60_atr", 2.0, purge=5)
    T2 = T.copy()
    T2.loc[T2.split_fix == 1, "dist_vwap_atr"] = np.nan
    T2["dist_vwap_lastclose"] = np.nan
    pr["m_no_splitfeat"] = wf(T2, "move60_atr", 2.0)
    for k in range(1, 31):
        pr[f"m_shuf{k}"] = wf(T, "move60_atr", 2.0, shuffle_seed=k)
        print("shuffle", k, flush=True)
    Q = T.loc[P0.index].copy()
    for c, v in pr.items():
        Q[c] = v.loc[P0.index].values
    Q["mhat60_sk"] = P0["mhat60_sk"].values
    Q.to_parquet(OUT / "posthoc.parquet")
    for c in pr:
        res[c] = {"vs_move60_atr": pds(Q, c, "move60_atr"), "vs_next_open": pds(Q, c, "mv60_from_next_open")}
        print(c, res[c], flush=True)
    json.dump(res, open(OUT / "posthoc.json", "w"), indent=1)


if __name__ == "__main__":
    {"fit": stage_fit, "a": stage_a, "bars": stage_bars, "posthoc": stage_posthoc}[STAGE]()
