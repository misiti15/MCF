"""KM-01 analyst B: blind, independent replication of the PRIMARY test (P1) and the R-bridge.

Written from PREREG.md alone (v1_train.py / ANALYST_A.md / v1_results.json not read).
Targets are recomputed here from the 5-minute bar cache and the lot's entry time / price / side;
the builder's target columns are used ONLY for the agreement table.

    python research/kestrel/runs/2026-12-28-KM-move-target/replicate_b.py <v1.parquet> <m5.parquet> <out.json>

Source: Live lots (paper fills) + Alpaca SIP 5-minute bars. No simulator. Report only.
Educational only - not financial advice.
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd
from scipy.stats import spearmanr, t as tdist
from sklearn.ensemble import HistGradientBoostingRegressor

sys.path.insert(0, "research/kestrel/model")
from build_dataset import FEATURES  # noqa: E402  (v0 feature list, unchanged)

FORM = ["setup_n_prior", "setup_avg_prior", "setup_last10_prior", "setup_shrunk_prior", "fam_n_prior", "fam_avg_prior"]
HP = dict(learning_rate=0.05, max_iter=200, max_leaf_nodes=15, min_samples_leaf=200, l2_regularization=1.0,
          early_stopping=False, random_state=0)
MIN_TRAIN, BLOCK, PURGE = 20, 5, 1
EARLY = {"2026-11-27", "2026-12-24"}
TZ = "America/New_York"
M5 = pd.Timedelta(minutes=5)
BASE = ["strategy", "family", "symbol", "acct", "date", "entry_time", "exit_reason", "r", "entry", "stop", "exit",
        "exit_time", "prev_close"] + FEATURES
BUILDER = ["move30_atr", "move60_atr", "move60_r", "move60_atr_adj", "move30_atr_raw", "move60_atr_raw",
           "move60_r_raw", "r_gross", "trunc_60", "stale_60", "split_fix", "px_factor", "p60", "p30"]


# ---------------------------------------------------------------- targets (own code)
def last_bar(lots, bars, tcol, pref):
    """close / bar_end of the last bar with bar_end <= lots[tcol], per (symbol, date)."""
    L = lots[["i", "symbol", "date", tcol]].sort_values(tcol)
    B = bars[["symbol", "date", "bar_end", "close"]].sort_values("bar_end")
    m = pd.merge_asof(L, B, left_on=tcol, right_on="bar_end", by=["symbol", "date"], direction="backward")
    m = m.set_index("i").reindex(lots["i"])
    return m["close"].to_numpy(float), m["bar_end"].to_numpy()


def build_targets(T, bars):
    T = T.copy()
    T["i"] = np.arange(len(T))
    for c in ("entry_time",):
        T[c] = T[c].dt.tz_convert(TZ).astype(f"datetime64[ns, {TZ}]")
    bars = bars.copy()
    bars["timestamp"] = bars["timestamp"].dt.tz_convert(TZ).astype(f"datetime64[ns, {TZ}]")
    bars["bar_end"] = bars["timestamp"] + M5
    chh = bars["date"].map(lambda d: "13:00" if d in EARLY else "16:00")
    bars["C"] = pd.to_datetime(bars["date"] + " " + chh).dt.tz_localize(TZ).astype(f"datetime64[ns, {TZ}]")
    bars = bars[bars["bar_end"] <= bars["C"]]  # drops the 16:00-start bar and anything after the close
    chh = T["date"].map(lambda d: "13:00" if d in EARLY else "16:00")
    T["C"] = pd.to_datetime(T["date"] + " " + chh).dt.tz_localize(TZ).astype(f"datetime64[ns, {TZ}]")
    assert (T["entry_time"] < T["C"]).all()
    sb = bars  # all symbols, SPY included (35 Live lots are in SPY itself)
    spy = bars[bars.symbol == "SPY"]

    # price-basis factor (post-registration correction; measured from the entry fill and bars up to the
    # bar containing the entry, nothing later): entry / close of the last bar STARTING at or before t0
    L = T[["i", "symbol", "date", "entry_time", "entry"]].sort_values("entry_time")
    e = pd.merge_asof(L, bars[["symbol", "date", "timestamp", "low", "high", "close"]].sort_values("timestamp"),
                      left_on="entry_time", right_on="timestamp", by=["symbol", "date"]).set_index("i").reindex(T["i"])
    ratio = (e["entry"] / e["close"]).to_numpy(float)
    off = ((e["entry"] < e["low"] * 0.97) | (e["entry"] > e["high"] * 1.03)).to_numpy()
    cands = np.array(sorted({float(k) for k in range(2, 21)} | {1.0 / k for k in range(2, 21)} | {1.5, 2 / 3}))
    snap = cands[np.abs(np.log(ratio)[:, None] - np.log(cands)[None, :]).argmin(1)]
    T["b_factor"] = np.where(off, snap, 1.0)
    T["b_split"] = off.astype(int)
    T["b_ratio"] = ratio

    atr_bar = (T["atr_pct_prior"] / 100 * T["prev_close"]).to_numpy(float)  # bar (split-adjusted) basis
    stop_dist = (T["entry"] - T["stop"]).abs().to_numpy(float)
    side = T["side"].to_numpy(float)
    entry = T["entry"].to_numpy(float)
    f = T["b_factor"].to_numpy(float)
    bad = ~(np.isfinite(atr_bar) & (atr_bar > 0) & np.isfinite(stop_dist) & (stop_dist > 0))
    T["b_r_gross"] = side * (T["exit"] - T["entry"]) / stop_dist
    T["b_hold_min"] = (T["exit_time"] - T["entry_time"]).dt.total_seconds() / 60

    T["t0"] = T["entry_time"]
    spy_l = T.assign(symbol="SPY")
    s0, _ = last_bar(spy_l, spy, "t0", "s0")
    spy_open = spy.sort_values("timestamp").groupby("date")["open"].first()
    s0 = np.where(np.isfinite(s0), s0, T["date"].map(spy_open).to_numpy(float))
    t0v = T["entry_time"].to_numpy()
    for H in (30, 60):
        T["tH"] = np.minimum(T["entry_time"] + pd.Timedelta(minutes=H), T["C"])
        px, be = last_bar(T, sb, "tH", "p")
        ok = pd.notna(be) & (be > t0v)  # usable label bar must end strictly after t0
        px = np.where(ok, px, np.nan)
        assert (be[ok] <= T["C"].to_numpy()[ok]).all()
        T[f"b_trunc{H}"] = ((T["entry_time"] + pd.Timedelta(minutes=H)) > T["C"]).astype(int)
        gap = (T["tH"].to_numpy() - be) / np.timedelta64(1, "m")
        T[f"b_stale{H}"] = (ok & (gap > 15)).astype(int)
        raw = side * (px - entry)
        rep = side * (px * f - entry)
        T[f"b_move{H}_atr_raw"] = np.where(bad, np.nan, raw / atr_bar)
        T[f"b_move{H}_r_raw"] = np.where(bad, np.nan, raw / stop_dist)
        T[f"b_move{H}_atr"] = np.where(bad, np.nan, rep / (atr_bar * f))
        T[f"b_move{H}_r"] = np.where(bad, np.nan, rep / stop_dist)
        sp, sbe = last_bar(spy_l.assign(tH=T["tH"].to_numpy()), spy, "tH", "s")
        sp = np.where(pd.notna(sbe) & (sbe > t0v), sp, np.nan)
        T[f"b_spy_ret{H}"] = sp / s0 - 1
        T[f"b_move{H}_atr_adj"] = np.where(
            bad, np.nan, side * ((px * f / entry - 1) - (sp / s0 - 1)) * entry / (atr_bar * f))
    return T.drop(columns=["tH", "t0", "i"])


# ---------------------------------------------------------------- walk-forward (own code)
def prep(T):
    T = T.copy()
    top = T["family"].value_counts().index[:40]
    fam = T["family"].where(T["family"].isin(top), "other")
    cats = sorted(fam.unique())
    T["fam_code"] = fam.map({c: i for i, c in enumerate(cats)}).astype(int)
    return T


def fit_predict(tr, te, ycol, lo, hi, feats):
    tr = tr[tr[ycol].notna()]
    m = HistGradientBoostingRegressor(categorical_features=[feats.index("fam_code")], **HP)
    m.fit(tr[feats], tr[ycol].clip(lo, hi))
    return m.predict(te[feats])


def b1_setup_move(T, ycol, H):
    """setup's prior mean move: lots of the same setup whose label window end is strictly before this lot's t0."""
    C = T["C"]
    end = np.minimum(T["entry_time"] + pd.Timedelta(minutes=H), C)
    out = np.full(len(T), np.nan)
    df = pd.DataFrame({"s": T["strategy"].to_numpy(), "t0": T["entry_time"].to_numpy(), "end": end.to_numpy(),
                       "y": T[ycol].to_numpy(float), "pos": np.arange(len(T))})
    for _, g in df.groupby("s"):
        g2 = g[np.isfinite(g.y)].sort_values("end")
        ends = g2["end"].to_numpy()
        cs = np.concatenate([[0.0], np.cumsum(g2["y"].to_numpy())])
        k = np.searchsorted(ends, g["t0"].to_numpy(), side="left")  # number of prior lots with end < t0
        with np.errstate(invalid="ignore", divide="ignore"):
            out[g["pos"].to_numpy()] = np.where(k > 0, cs[k] / np.maximum(k, 1), np.nan)
    return out


def walk_forward(T):
    days = sorted(T.date.unique())
    feats = FEATURES + ["fam_code"]
    T = T.copy()
    T["b1_raw"] = b1_setup_move(T, "b_move60_atr", 60)
    rng = np.random.default_rng(0)
    preds = []
    for s in range(MIN_TRAIN + PURGE, len(days), BLOCK):
        tr = T[T.date.isin(days[:s - PURGE])]
        te = T[T.date.isin(days[s:s + BLOCK])].copy()
        assert max(tr.date) < min(te.date)
        te["mhat60"] = fit_predict(tr, te, "b_move60_atr", -2, 2, feats)          # M2 primary
        te["mhat30"] = fit_predict(tr, te, "b_move30_atr", -2, 2, feats)          # M1
        te["mhat60r"] = fit_predict(tr, te, "b_move60_r", -3, 3, feats)           # M3
        te["r_hat"] = fit_predict(tr, te, "r", -3, 3, feats)                      # M4 (v0 re-fit)
        trs = tr.copy()                                                           # M6 null: permute within session
        trs["y_shuf"] = trs.groupby("date")["b_move60_atr"].transform(lambda x: rng.permutation(x.to_numpy()))
        te["mhat60_shuf"] = fit_predict(trs, te, "y_shuf", -2, 2, feats)
        te["mhat60_rawtgt"] = fit_predict(tr, te, "b_move60_atr_raw", -2, 2, feats)  # literal-PREREG label (sens.)
        te["b_setup_avg"] = te["setup_avg_prior"].fillna(float(tr["r"].mean()))  # B4
        te["b_shrunk"] = te["setup_shrunk_prior"]                                # B5
        te["b_setup_move"] = te["b1_raw"].fillna(float(tr["b_move60_atr"].mean()))  # B1
        te["fold"] = s
        preds.append(te)
        print("fold", days[s], "..", days[min(s + BLOCK, len(days)) - 1], "train", len(tr), "test", len(te), flush=True)
    return pd.concat(preds, ignore_index=True)


# ---------------------------------------------------------------- metrics
def tstat(x):
    x = np.asarray([v for v in x if np.isfinite(v)], float)
    if len(x) < 3 or x.std(ddof=1) == 0:
        return float("nan")
    return float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x))))


def day_sp(P, s, y):
    out = {}
    Q = P[P[s].notna() & P[y].notna()]
    for d, g in Q.groupby("date"):
        if len(g) >= 20 and g[s].nunique() > 1:
            out[d] = spearmanr(g[s], g[y]).correlation
    return pd.Series(out, dtype=float)


def sp_stats(P, s, y):
    sp = day_sp(P, s, y)
    Q = P[P[s].notna() & P[y].notna()]
    t = tstat(sp)
    n = int(sp.notna().sum())
    return {"n_lots": int(len(Q)), "sessions": n, "mean": float(sp.mean()), "day_t": t,
            "p_one_sided": float(tdist.sf(t, n - 1)) if n > 2 else float("nan"),
            "share_pos": float((sp > 0).mean()), "pooled": float(spearmanr(Q[s], Q[y]).correlation)}, sp


def decile(P, s, y):
    rows = []
    Q = P[P[s].notna() & P[y].notna()]
    for d, g in Q.groupby("date"):
        if len(g) < 20:
            continue
        thr = g[s].quantile(0.9)
        top, rest = g[g[s] >= thr], g[g[s] < thr]
        if len(top) and len(rest):
            rows.append((d, top[y].mean(), rest[y].mean(), top[y].sum(), len(top)))
    G = pd.DataFrame(rows, columns=["date", "top", "rest", "top_sum", "top_n"])
    G["gap"] = G.top - G.rest
    Gs = G.sort_values("top_sum", ascending=False)
    wo1, wo2 = Gs.iloc[1:], Gs.iloc[2:]
    tot = G.top_sum.sum()
    return {"sessions": int(len(G)), "gap_mean": float(G.gap.mean()), "gap_t": tstat(G.gap),
            "gap_wo_best": float(wo1.gap.mean()), "top_lots": int(G.top_n.sum()), "top_total": float(tot),
            "top_avg": float(tot / G.top_n.sum()), "top_avg_wo_best": float(wo1.top_sum.sum() / wo1.top_n.sum()),
            "top_avg_wo_top2": float(wo2.top_sum.sum() / wo2.top_n.sum()),
            "top_best_share": float(G.top_sum.max() / tot) if tot > 0 else float("nan"),
            "top_day_t": tstat(G.top), "rest_avg": float(G.rest.mean()), "best_session": Gs.iloc[0]["date"]}, G


def robust(P, y):
    """pooled mean of y with day-clustered t (t of per-session mean), w/o best day, best-day share."""
    Q = P[P[y].notna()]
    g = Q.groupby("date")[y].agg(["sum", "mean", "size"]).sort_values("sum", ascending=False)
    tot = g["sum"].sum()
    return {"n": int(len(Q)), "avg": float(Q[y].mean()), "day_t": tstat(g["mean"]),
            "avg_wo_best": float(g["sum"].iloc[1:].sum() / g["size"].iloc[1:].sum()),
            "avg_wo_top2": float(g["sum"].iloc[2:].sum() / g["size"].iloc[2:].sum()),
            "best_day_share": float(g["sum"].iloc[0] / tot) if tot > 0 else float("nan")}


def agree(T, mine, theirs):
    a, b = T[mine].to_numpy(float), T[theirs].to_numpy(float)
    both = np.isfinite(a) & np.isfinite(b)
    d = np.abs(a[both] - b[both])
    return {"mine": mine, "builder": theirs, "n_mine": int(np.isfinite(a).sum()), "n_builder": int(np.isfinite(b).sum()),
            "nan_mismatch": int((np.isfinite(a) != np.isfinite(b)).sum()),
            "pearson": float(np.corrcoef(a[both], b[both])[0, 1]), "spearman": float(spearmanr(a[both], b[both]).correlation),
            "max_abs_diff": float(d.max()), "n_diff_gt_1e-6": int((d > 1e-6).sum())}


def main():
    v1, m5, out = sys.argv[1:4]
    raw = pd.read_parquet(v1)
    assert raw.date.max() <= "2026-12-24" and len(raw) == 47822
    T = build_targets(raw[BASE], pd.read_parquet(m5, columns=["symbol", "timestamp", "open", "high", "low", "close", "date"]))
    for c in BUILDER:
        T["bld_" + c] = raw[c].to_numpy()
    res = {"source": "Live lots (10 journals incl. Graveyard, run 1, paper fills, identical signals once) + "
                     "Alpaca SIP 5-minute bars; R = LR8 after costs", "rows": int(len(T))}

    # ---- target agreement with the builder
    pairs = [("b_move60_atr", "bld_move60_atr"), ("b_move30_atr", "bld_move30_atr"), ("b_move60_r", "bld_move60_r"),
             ("b_move60_atr_adj", "bld_move60_atr_adj"), ("b_move60_atr_raw", "bld_move60_atr_raw"),
             ("b_move30_atr_raw", "bld_move30_atr_raw"), ("b_move60_r_raw", "bld_move60_r_raw"),
             ("b_r_gross", "bld_r_gross"), ("b_factor", "bld_px_factor")]
    res["agreement"] = [agree(T, a, b) for a, b in pairs]
    res["flags"] = {"b_split": int(T.b_split.sum()), "builder_split_fix": int(T.bld_split_fix.sum()),
                    "split_flag_mismatch": int((T.b_split != T.bld_split_fix).sum()),
                    "split_symbols": sorted(T[T.b_split == 1].symbol.unique()),
                    "b_trunc60": int(T.b_trunc60.sum()), "builder_trunc60": int(T.bld_trunc_60.sum()),
                    "trunc60_mismatch": int((T.b_trunc60 != T.bld_trunc_60).sum()),
                    "b_trunc30": int(T.b_trunc30.sum()),
                    "b_stale60": int(T.b_stale60.sum()), "builder_stale60": int(T.bld_stale_60.sum()),
                    "stale60_mismatch": int((T.b_stale60 != T.bld_stale_60).sum()), "b_stale30": int(T.b_stale30.sum()),
                    "nan_move60_atr": int(T.b_move60_atr.isna().sum()), "nan_move30_atr": int(T.b_move30_atr.isna().sum()),
                    "nan_move60_r": int(T.b_move60_r.isna().sum()), "nan_move60_atr_adj": int(T.b_move60_atr_adj.isna().sum()),
                    "std_move60_atr_raw": float(T.b_move60_atr_raw.std()), "std_move60_atr": float(T.b_move60_atr.std()),
                    "max_abs_move60_atr_raw": float(T.b_move60_atr_raw.abs().max()),
                    "max_abs_move60_atr": float(T.b_move60_atr.abs().max())}
    for a in res["agreement"]:
        print(a)
    print(res["flags"])

    # ---- walk-forward
    P = walk_forward(prep(T))
    res["oos"] = {"rows": int(len(P)), "sessions": int(P.date.nunique()), "first": P.date.min(), "last": P.date.max(),
                  "folds": int(P.fold.nunique()), "avg_r": float(P.r.mean()), "split_lots": int(P.b_split.sum())}
    assert len(P) == 34811 and P.date.nunique() == 36

    crit = {k: float(tdist.isf(a, 35)) for k, a in (("bonf_0.0167", 0.05 / 3), ("holm_0.025", 0.025), ("0.05", 0.05))}
    res["critical_t_df35"] = crit

    # ---- move tests
    mv = {}
    sps = {}
    for name, s, y in [("P1_M2_mhat60_vs_move60_atr", "mhat60", "b_move60_atr"),
                       ("P2_M1_mhat30_vs_move30_atr", "mhat30", "b_move30_atr"),
                       ("P3_M3_mhat60r_vs_move60_r", "mhat60r", "b_move60_r"),
                       ("R1_mhat60_vs_move60_atr_adj", "mhat60", "b_move60_atr_adj"),
                       ("M6_shuf_vs_move60_atr", "mhat60_shuf", "b_move60_atr"),
                       ("B1_setup_move_vs_move60_atr", "b_setup_move", "b_move60_atr"),
                       ("B3_r_hat_vs_move60_atr", "r_hat", "b_move60_atr"),
                       ("size_mhat60_vs_abs_move", "mhat60", "abs_move60"),
                       ("size_abs_mhat60_vs_abs_move", "abs_mhat60", "abs_move60")]:
        if "abs_move60" not in P:
            P["abs_move60"] = P["b_move60_atr"].abs()
            P["abs_mhat60"] = P["mhat60"].abs()
        st, sp = sp_stats(P, s, y)
        mv[name] = {**st, "decile": decile(P, s, y)[0]}
        sps[name] = sp
    rng = np.random.default_rng(0)
    rr = []
    for _ in range(20):
        P["rand"] = rng.random(len(P))
        a = sp_stats(P, "rand", "b_move60_atr")[0]
        b = sp_stats(P, "rand", "r")[0]
        rr.append((a["mean"], a["day_t"], b["mean"], decile(P, "rand", "b_move60_atr")[0]["gap_mean"]))
    rr = np.array(rr)
    mv["B2_random_20_seeds"] = {"move60_day_sp_range": [float(rr[:, 0].min()), float(rr[:, 0].max())],
                                "move60_day_t_range": [float(rr[:, 1].min()), float(rr[:, 1].max())],
                                "move60_gap_range": [float(rr[:, 3].min()), float(rr[:, 3].max())],
                                "r_day_sp_range": [float(rr[:, 2].min()), float(rr[:, 2].max())]}
    res["move_tests"] = mv
    ps = sorted([(mv[k]["p_one_sided"], k) for k in mv if k[:2] in ("P1", "P2", "P3")])
    holm, alive = {}, True
    for (p, k), a in zip(ps, (0.05 / 3, 0.025, 0.05)):
        alive = alive and p <= a
        holm[k] = {"p": p, "alpha": a, "pass": bool(alive)}
    res["holm"] = holm
    p1 = mv["P1_M2_mhat60_vs_move60_atr"]
    P1 = bool(p1["mean"] > 0 and p1["day_t"] >= crit["bonf_0.0167"])
    r1 = mv["R1_mhat60_vs_move60_atr_adj"]
    R1 = bool(r1["mean"] > 0 and r1["day_t"] >= 2.0)

    # ---- sensitivities of P1 (reported; none can upgrade the verdict)
    sens = {}
    for name, Q, s, y in [
        ("split lots dropped (b_split=1)", P[P.b_split == 0], "mhat60", "b_move60_atr"),
        ("literal-PREREG label, model trained on repaired", P, "mhat60", "b_move60_atr_raw"),
        ("literal-PREREG label, model trained on literal", P, "mhat60_rawtgt", "b_move60_atr_raw"),
        ("builder's move60_atr column as Y", P, "mhat60", "bld_move60_atr"),
        ("longs only", P[P.side == 1], "mhat60", "b_move60_atr"),
        ("shorts only", P[P.side == -1], "mhat60", "b_move60_atr"),
        ("trunc_60 lots dropped", P[P.b_trunc60 == 0], "mhat60", "b_move60_atr"),
        ("entries >= 15:00 dropped", P[P.entry_time.dt.hour < 15], "mhat60", "b_move60_atr"),
        ("early-close sessions dropped", P[~P.date.isin(EARLY)], "mhat60", "b_move60_atr"),
        ("stale_60 lots dropped", P[P.b_stale60 == 0], "mhat60", "b_move60_atr"),
        ("Graveyard lots dropped from scoring", P[P.acct != "graveyard"], "mhat60", "b_move60_atr"),
        ("OOS before 2026-12-02", P[P.date < "2026-12-02"], "mhat60", "b_move60_atr"),
        ("OOS from 2026-12-02 (ARENA)", P[P.date >= "2026-12-02"], "mhat60", "b_move60_atr"),
    ]:
        sens[name] = sp_stats(Q, s, y)[0]
    res["p1_sensitivity"] = sens

    # ---- bridge (Y = realised LR8 r, all OOS lots)
    br = {}
    for s in ["mhat60", "mhat30", "mhat60r", "r_hat", "b_setup_avg", "b_shrunk"]:
        st, sp = sp_stats(P, s, "r")
        br[s] = {**st, "decile": decile(P, s, "r")[0]}
        sps["r|" + s] = sp
    paired = {}
    for b in ["r_hat", "b_setup_avg", "b_shrunk"]:
        d = (sps["r|mhat60"] - sps["r|" + b]).dropna()
        paired[b] = {"mean": float(d.mean()), "t": tstat(d), "sessions": int(len(d))}
    br["paired_mhat60_minus"] = paired
    br["pooled_oos_r"] = robust(P, "r")
    m = br["mhat60"]
    d = m["decile"]
    bar = {"1_spearman>0_t>=2": bool(m["mean"] > 0 and m["day_t"] >= 2),
           "2_gap>=0.10R_t>=2_wo_best>0": bool(d["gap_mean"] >= 0.10 and d["gap_t"] >= 2 and d["gap_wo_best"] > 0),
           "3_beats_B4_B5_t>=1.5": bool(all(paired[b]["mean"] > 0 and paired[b]["t"] >= 1.5 for b in ("b_setup_avg", "b_shrunk"))),
           "5_top_total>0_best_share<50%": bool(d["top_total"] > 0 and d["top_best_share"] < 0.5),
           "6_mhat60_minus_r_hat>0_t>=1.5": bool(paired["r_hat"]["mean"] > 0 and paired["r_hat"]["t"] >= 1.5)}
    br["bar"] = bar
    br["sens_split_dropped"] = {**sp_stats(P[P.b_split == 0], "mhat60", "r")[0],
                                "decile": decile(P[P.b_split == 0], "mhat60", "r")[0]}
    res["bridge"] = br
    m4 = br["r_hat"]["mean"]
    res["m4_reproduces_v0"] = {"day_spearman_vs_r": m4, "v0": 0.015, "within_0.005": bool(abs(m4 - 0.015) <= 0.005)}

    # ---- gap decomposition (descriptive; same lots, per-session means, R units)
    Q = P[P.mhat60.notna() & P.b_move60_r.notna()]
    rows = []
    for dte, g in Q.groupby("date"):
        if len(g) < 20:
            continue
        thr = g["mhat60"].quantile(0.9)
        top, rest = g[g.mhat60 >= thr], g[g.mhat60 < thr]
        rows.append({"date": dte, **{k: top[c].mean() - rest[c].mean() for k, c in
                                     (("a_move60_r", "b_move60_r"), ("b_r_gross", "b_r_gross"), ("c_r", "r"))},
                     "top_long_share": float((top.side == 1).mean()), "top_hold_med": top.b_hold_min.median(),
                     "rest_hold_med": rest.b_hold_min.median()})
    G = pd.DataFrame(rows)
    thr = Q.groupby("date")["mhat60"].transform(lambda x: x.quantile(0.9))
    istop = Q.mhat60 >= thr
    res["gap_decomposition"] = {
        "a_move60_r_gap": float(G.a_move60_r.mean()), "a_t": tstat(G.a_move60_r),
        "b_r_gross_gap": float(G.b_r_gross.mean()), "b_t": tstat(G.b_r_gross),
        "c_r_gap": float(G.c_r.mean()), "c_t": tstat(G.c_r),
        "geometry_a_minus_b": float((G.a_move60_r - G.b_r_gross).mean()),
        "costs_b_minus_c": float((G.b_r_gross - G.c_r).mean()),
        "top_long_share_mean": float(G.top_long_share.mean()),
        "hold_min_median_top": float(Q[istop].b_hold_min.median()), "hold_min_median_rest": float(Q[~istop].b_hold_min.median()),
        "exit_mix_top": Q[istop].exit_reason.value_counts(normalize=True).round(4).to_dict(),
        "exit_mix_rest": Q[~istop].exit_reason.value_counts(normalize=True).round(4).to_dict()}

    # ---- descriptive: pooled OOS signed move
    res["descriptive"] = {y: robust(P, "b_" + y) for y in ("move30_atr", "move60_atr", "move60_r")}

    if not P1:
        verdict = "FAIL (P1 does not pass: the move is not ranked)"
    elif not R1:
        verdict = "FAIL (market drift only: P1 passes, R1 fails)"
    elif all(bar.values()):
        verdict = "PASS (report signal)"
    else:
        verdict = "PROMISING (move rankable; bridge to R after costs fails)"
    res["P1_pass"], res["R1_holds"], res["bridge_all"], res["verdict"] = P1, R1, bool(all(bar.values())), verdict
    res["per_session"] = {"P1": {k: float(v) for k, v in sps["P1_M2_mhat60_vs_move60_atr"].items()},
                          "bridge_mhat60_vs_r": {k: float(v) for k, v in sps["r|mhat60"].items()}}
    json.dump(res, open(out, "w"), indent=1, default=str)
    P[["date", "strategy", "symbol", "acct", "side", "entry_time", "r", "b_move60_atr", "b_move30_atr", "b_move60_r",
       "mhat60", "mhat30", "mhat60r", "r_hat", "b_split"]].to_parquet(out.replace(".json", "_oos.parquet"))
    print(json.dumps({k: res[k] for k in res if k not in ("per_session", "agreement", "flags")}, indent=1, default=str))


if __name__ == "__main__":
    main()
