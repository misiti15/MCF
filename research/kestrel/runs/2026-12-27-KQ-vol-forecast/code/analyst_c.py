"""KQ-01 analyst C - Live relevance of the next-hour range (DESCRIPTIVE ONLY, no gate, no verdict, no filter).

Educational only - not financial advice.

Source labels: lots = Live (journal run kind 'paper', run_id 1, mcf-data* branches); bars = Live session bars
(release bars-2026-MM, 1min packs); ATR14 / dv_med20 = the builder's daily/<day>.parquet (prior-day Alpaca daily bars).
Never opens panel_holdout.parquet; fits nothing; no forecast is scored.

Stages:
  python3 analyst_c.py lots     # pooled Live lots (deduped), R after LR8 costs  -> scratch/c/lots.parquet
  python3 analyst_c.py bars     # per session: download the 1min pack, measure, delete -> scratch/c/meas.parquet
  python3 analyst_c.py tables   # results/c_*.csv

Definitions (fixed before any table was looked at):
  m_e      = minute index (09:30 = 0) of the minute containing entry_time.
  1R       = |entry - stop| of the lot (the lot's own stop distance; 0.25 x ATR14 for the t1s1 default).
  rr60     = (max high - min low of the actual 1-min bars m_e+1 .. m_e+60) / 1R      ["how many R wide was the next hour"]
             only when the whole window lies inside the session (m_e + 60 <= last minute of the pack / half-day close).
  rr_exit  = the same over m_e+1 .. exit minute (descriptive extra, any length).
  pk_rr    = 1.5958 x sqrt(mean_per_bar Parkinson variance x 60) x entry / 1R over the L = min(60, m_e) one-minute
             bars BEFORE the entry minute (m_e-L .. m_e-1), forward-filled grid (a minute without a bar counts as
             zero range). 1.5958 = E[range] of a driftless Brownian motion per unit sd (PREREG section 4).
  pre_rr   = raw high-low range of the same pre-entry window x sqrt(60 / L) / 1R (sensitivity).
"""
from __future__ import annotations

import json
import math
import os
import sqlite3
import subprocess
import sys

import numpy as np
import pandas as pd

RUN = "/home/user/MCF-research/research/kestrel/runs/2026-12-27-KQ-vol-forecast"
S = "/home/user/kq01-scratch"
C = f"{S}/c"
RAW = f"{S}/raw_c"
JR = f"{S}/journals_c"
RES = f"{RUN}/results"
ARENA = ["mcf-data", "mcf-data-testing", "mcf-data-testing2", "mcf-data-explore1", "mcf-data-livelab",
         "mcf-data-testingd", "mcf-data-testinge", "mcf-data-testingf", "mcf-data-gen"]
GY = "mcf-data-graveyard"
D0, D1 = "2026-10-06", "2026-12-24"
HALF = {"2026-11-27": 209, "2026-12-24": 209}       # last RTH minute index of the two half-days (13:00 close)
ARENA_DAY = "2026-12-02"
CONFIGS: list[str] = []


def assert_unlocked(day: str) -> None:
    assert not ("2024-11-01" <= day <= "2025-02-28"), f"locked block: {day}"
    assert D0 <= day <= D1, day


# ------------------------------------------------------------------------------------------------------------ lots
def stage_lots() -> None:
    sys.path.insert(0, "/home/user/MCF-research")
    from mcf.costs import with_cost_r

    os.makedirs(C, exist_ok=True)
    frames, counts = [], {}
    for b in ARENA + [GY]:
        con = sqlite3.connect(f"file:{JR}/{b}.db?mode=ro", uri=True)
        kind = pd.read_sql("select id, kind from runs", con).set_index("id")["kind"].to_dict()
        assert kind.get(1) == "paper", (b, kind)
        t = pd.read_sql("select * from trades where run_id = 1 and date >= ? and date <= ?", con, params=(D0, D1))
        con.close()
        counts[b] = {"rows": len(t)}
        t = t[t["exit_time"].notna() & t["exit"].notna()]
        t = with_cost_r(t)                                   # r_multiple = R after LR8 costs, r_raw = raw broker R
        t["branch"] = b
        t["pool"] = "graveyard" if b == GY else "arena"
        counts[b]["closed"] = len(t)
        frames.append(t.drop(columns=["meta", "broker_order_id"], errors="ignore"))
    d = pd.concat(frames, ignore_index=True)
    d["sig_hm"] = d["signal_time"].astype(str).str.slice(11, 16)
    d["key"] = d["strategy"] + "|" + d["symbol"] + "|" + d["date"] + "|" + d["sig_hm"]
    # identical signals across ARENA accounts count once: the first branch in the PREREG order keeps ALL its lots
    a = d[d.pool == "arena"].copy()
    order = {b: i for i, b in enumerate(ARENA)}
    a["bo"] = a["branch"].map(order)
    first = a.groupby("key")["bo"].transform("min")
    n_dup = int((a["bo"] != first).sum())
    a = a[a["bo"] == first].drop(columns="bo")
    d = pd.concat([a, d[d.pool == "graveyard"]], ignore_index=True)
    for c in ("entry", "stop", "exit", "shares", "r_multiple", "r_raw"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d["risk"] = (d["entry"] - d["stop"]).abs()
    bad = ~(d["risk"] > 0) | d["r_multiple"].isna()
    counts["_dedup_dropped_arena"] = n_dup
    counts["_bad_risk_or_r"] = int(bad.sum())
    d = d[~bad]
    et = pd.to_datetime(d["entry_time"], utc=True).dt.tz_convert("America/New_York")
    xt = pd.to_datetime(d["exit_time"], utc=True).dt.tz_convert("America/New_York")
    d["m_e"] = (et.dt.hour * 60 + et.dt.minute - 570).astype(int)
    d["m_x"] = (xt.dt.hour * 60 + xt.dt.minute - 570).astype(int)
    d["hold_min"] = (xt - et).dt.total_seconds() / 60.0
    assert (et.dt.strftime("%Y-%m-%d") == d["date"]).all()
    d.to_parquet(f"{C}/lots.parquet", index=False)
    json.dump(counts, open(f"{C}/lots_counts.json", "w"), indent=1)
    print(json.dumps(counts, indent=1))
    print(d.groupby("pool").size(), d["m_e"].describe())


# ------------------------------------------------------------------------------------------------------------ bars
def measure_session(day: str, lots: pd.DataFrame, bars: pd.DataFrame) -> pd.DataFrame:
    ts = pd.to_datetime(bars["ts"], utc=True).dt.tz_convert("America/New_York")
    assert (ts.dt.strftime("%Y-%m-%d") == day).all(), day
    bars = bars.assign(m=(ts.dt.hour * 60 + ts.dt.minute - 570).astype(int))
    bars = bars[(bars.m >= 0) & (bars.m <= 389)]
    spy_last = int(bars.loc[bars.symbol == "SPY", "m"].max())
    m_end = min(spy_last, HALF.get(day, 389))
    out = []
    g = {s: b for s, b in bars[bars.symbol.isin(set(lots.symbol))].groupby("symbol")}
    for sym, ls in lots.groupby("symbol"):
        b = g.get(sym)
        H = np.full(390, np.nan); L = np.full(390, np.nan); Cl = np.full(390, np.nan)
        if b is not None:
            H[b.m.values] = b.high.values; L[b.m.values] = b.low.values; Cl[b.m.values] = b.close.values
        for r in ls.itertuples():
            me, mx = int(r.m_e), int(r.m_x)
            rec = {"id": r.id, "branch": r.branch, "m_end": m_end, "rng60": np.nan, "n60": 0, "full60": 0,
                   "rng_exit": np.nan, "pk_x": np.nan, "pre_rng": np.nan, "pre_L": 0, "pre_n": 0}
            if b is not None and 0 <= me <= 389:
                lo, hi = me + 1, me + 60
                rec["full60"] = int(hi <= m_end)
                if rec["full60"]:
                    h, l = H[lo:hi + 1], L[lo:hi + 1]
                    rec["n60"] = int(np.isfinite(h).sum())
                    if rec["n60"]:
                        rec["rng60"] = float(np.nanmax(h) - np.nanmin(l))
                if mx > me and mx <= m_end:
                    h, l = H[lo:mx + 1], L[lo:mx + 1]
                    if np.isfinite(h).any():
                        rec["rng_exit"] = float(np.nanmax(h) - np.nanmin(l))
                Lw = min(60, me)
                rec["pre_L"] = Lw
                if Lw >= 15:
                    h, l = H[me - Lw:me], L[me - Lw:me]
                    ok = np.isfinite(h)
                    rec["pre_n"] = int(ok.sum())
                    if rec["pre_n"]:
                        v = np.zeros(Lw)
                        v[ok] = np.log(h[ok] / l[ok]) ** 2 / (4.0 * math.log(2.0))
                        rec["pk_x"] = 1.5958 * math.sqrt(v.mean() * 60.0)          # fraction of price, 60-min scale
                        rec["pre_rng"] = float(np.nanmax(h) - np.nanmin(l)) * math.sqrt(60.0 / Lw)
            out.append(rec)
    return pd.DataFrame(out)


def stage_bars() -> None:
    os.makedirs(RAW, exist_ok=True)
    lots = pd.read_parquet(f"{C}/lots.parquet", columns=["id", "branch", "symbol", "date", "m_e", "m_x"])
    assets = json.load(open(f"{S}/meta/assets.json"))
    res, log = [], []
    for day in sorted(lots.date.unique()):
        assert_unlocked(day)
        tag = f"bars-{day[:7]}"
        name = f"1min-{day}.parquet"
        url = f"https://github.com/misiti15/mcf/releases/download/{tag}/{name}"
        fn = f"{RAW}/{name}"
        ok = False
        for _ in range(3):
            if subprocess.run(["curl", "-sSfL", "-o", fn, url]).returncode == 0:
                ok = True
                break
        if not ok:
            log.append({"day": day, "status": "download failed"})
            continue
        bars = pd.read_parquet(fn, columns=["symbol", "ts", "high", "low", "close"])
        m = measure_session(day, lots[lots.date == day], bars)
        m["date"] = day
        res.append(m)
        log.append({"day": day, "status": "ok", "lots": len(m), "m_end": int(m.m_end.iloc[0]),
                    "bars": len(bars), "tag": tag, "in_listing": tag in assets if isinstance(assets, dict) else None})
        os.remove(fn)
        print(log[-1], flush=True)
    pd.concat(res, ignore_index=True).to_parquet(f"{C}/meas.parquet", index=False)
    pd.DataFrame(log).to_csv(f"{C}/bars_log.csv", index=False)


# ---------------------------------------------------------------------------------------------------------- tables
def robust(g: pd.DataFrame) -> dict:
    """Bucket record: the one-big-day / WW-CLUSTER columns (same definitions as mcf/analytics/robust.py)."""
    n = len(g)
    if not n:
        return {"n": 0}
    day = g.groupby("date")["r_multiple"].agg(["size", "sum"]).sort_values(["sum"], ascending=False)
    tot = float(day["sum"].sum())
    nd = len(day)

    def wo(k):
        if nd <= k:
            return np.nan
        rest = day.iloc[k:]
        return float(rest["sum"].sum() / rest["size"].sum()) if rest["size"].sum() else np.nan

    means = (day["sum"] / day["size"]).values
    sd = means.std(ddof=1) if nd > 2 else 0.0
    t = float(means.mean() / (sd / math.sqrt(nd))) if nd > 2 and sd > 0 else np.nan
    best = float(day["sum"].iloc[0])
    ex = g["exit_reason"].astype(str)
    return {
        "n": n, "sessions": nd,
        "stop_rate": float((ex == "stop").mean()),
        "target_rate": float(ex.isin(["target", "scaled+target"]).mean()),
        "flat_time_rate": float(ex.isin(["flatten", "timestop", "scaled+flatten"]).mean()),
        "med_hold_min": float(g["hold_min"].median()),
        "avg_r_cost": float(g["r_multiple"].mean()), "avg_r_raw": float(g["r_raw"].mean()),
        "total_r_cost": tot,
        "avg_r_wo_best_day": wo(1), "avg_r_wo_top2_days": wo(2),
        "best_day_share": (best / tot) if tot > 0 else np.nan,      # NaN when the bucket total is <= 0
        "day_t": t,
    }


def table(d: pd.DataFrame, by: list[str], name: str, extra=None) -> pd.DataFrame:
    rows = []
    for k, g in d.groupby(by, observed=True, dropna=False):
        k = k if isinstance(k, tuple) else (k,)
        r = dict(zip(by, k))
        r.update(robust(g))
        if extra:
            r.update(extra(g))
        rows.append(r)
    t = pd.DataFrame(rows)
    t.to_csv(f"{RES}/c_{name}.csv", index=False, float_format="%.4f")
    CONFIGS.append(name)
    return t


def qdist(g: pd.DataFrame, col="rr60") -> dict:
    x = g[col].dropna()
    q = x.quantile([.05, .25, .5, .75, .95]) if len(x) else pd.Series([np.nan] * 5, index=[.05, .25, .5, .75, .95])
    return {f"{col}_n": len(x), f"{col}_mean": x.mean(), f"{col}_p05": q[.05], f"{col}_p25": q[.25],
            f"{col}_med": q[.5], f"{col}_p75": q[.75], f"{col}_p95": q[.95],
            f"{col}_share_lt2": (x < 2).mean(), f"{col}_share_gt8": (x > 8).mean()}


def diff_t(d: pd.DataFrame, col: str, hi, lo) -> dict:
    """Top-minus-bottom bucket: per-session difference of mean R after costs, day-clustered t."""
    a = d[d[col] == hi].groupby("date")["r_multiple"].mean()
    b = d[d[col] == lo].groupby("date")["r_multiple"].mean()
    x = (a - b).dropna()
    sd = x.std(ddof=1) if len(x) > 2 else 0
    return {"days": len(x), "mean_diff": x.mean() if len(x) else np.nan,
            "day_t": x.mean() / (sd / math.sqrt(len(x))) if sd and sd > 0 else np.nan}


def day_spearman(d: pd.DataFrame, x: str, y: str) -> dict:
    v = []
    for _, g in d.groupby("date"):
        if len(g) >= 20 and g[x].nunique() > 5 and g[y].nunique() > 1:
            v.append(g[x].rank().corr(g[y].rank()))
    v = np.array(v)
    sd = v.std(ddof=1) if len(v) > 2 else 0
    return {"days": len(v), "mean_rho": v.mean() if len(v) else np.nan,
            "day_t": v.mean() / (sd / math.sqrt(len(v))) if sd and sd > 0 else np.nan}


def family_of(s: str) -> str:
    s = str(s)
    return s.split("-", 1)[0] if "-" in s else s


def stage_tables() -> None:
    os.makedirs(RES, exist_ok=True)
    lots = pd.read_parquet(f"{C}/lots.parquet")
    meas = pd.read_parquet(f"{C}/meas.parquet")
    d = lots.merge(meas.drop(columns=["date"]), on=["id", "branch"], how="left", validate="1:1")
    dl = []
    for day in sorted(d.date.unique()):
        x = pd.read_parquet(f"{S}/daily/{day}.parquet", columns=["symbol", "atr14", "dv_med20", "prev_close"])
        x["date"] = day
        dl.append(x)
    d = d.merge(pd.concat(dl), on=["symbol", "date"], how="left")
    d["rr60"] = d["rng60"] / d["risk"]
    d["rr_exit"] = d["rng_exit"] / d["risk"]
    d["pk_rr"] = d["pk_x"] * d["entry"] / d["risk"]
    d["pre_rr"] = d["pre_rng"] / d["risk"]
    d["stop_frac"] = d["risk"] / d["atr14"]
    d["is_025"] = ((d["stop_frac"] - 0.25).abs() <= 0.02).astype(int)
    d["period"] = np.where(d["date"] >= ARENA_DAY, "from 2026-12-02 (ARENA-U2)", "before 2026-12-02")
    d["side_s"] = np.where(d["side"] > 0, "long", "short")
    d["family"] = d["strategy"].map(family_of)
    d["tod"] = pd.cut(d["m_e"], [-1, 59, 119, 209, 299, 400],
                      labels=["09:50-10:29", "10:30-11:29", "11:30-12:59", "13:00-14:29", "14:30+"])
    d["px"] = pd.cut(d["entry"], [0, 10, 30, 100, 1e9], right=False, labels=["<10", "10-30", "30-100", "100+"])
    d["stopped"] = (d["exit_reason"].astype(str) == "stop").astype(float)
    acc = {"lots_arena_deduped": int((d.pool == "arena").sum()), "lots_graveyard": int((d.pool == "graveyard").sum())}
    A = d[d.pool == "arena"].copy()
    G = d[d.pool == "graveyard"].copy()
    acc["arena_no_atr"] = int(A.atr14.isna().sum())
    acc["arena_window_past_close_or_pack_end"] = int((A.full60 != 1).sum())
    acc["arena_full60_no_bar"] = int(((A.full60 == 1) & A.rr60.isna()).sum())
    acc["arena_rr60_ok"] = int(A.rr60.notna().sum())
    acc["arena_pk_ok"] = int(A.pk_rr.notna().sum())
    acc["arena_pk_missing_window_lt15"] = int((A.pre_L < 15).sum())
    acc["arena_sessions"] = int(A.date.nunique())
    acc["arena_sessions_rr60"] = int(A[A.rr60.notna()].date.nunique())
    acc["arena_is_025_share"] = float(A.is_025.mean())
    acc["stop_frac_quantiles"] = A.stop_frac.quantile([.05, .25, .5, .75, .95]).round(4).to_dict()
    # ATR reproduction (skeptic item 11): lots tagged t1s1 in the name
    t1 = A[A.strategy.str.contains("t1s1") & A.atr14.notna()]
    acc["t1s1_lots"] = len(t1)
    acc["t1s1_median_abs_dev_from_0.25atr"] = float(((t1.risk / 0.25) / t1.atr14 - 1).abs().median())
    acc["t1s1_within_3pct"] = float((((t1.risk / 0.25) / t1.atr14 - 1).abs() <= 0.03).mean())
    by_branch = A.groupby("branch").size().to_dict()
    acc["arena_lots_by_branch_after_dedup"] = by_branch

    # 0 baseline record of the whole pool (context)
    table(A, ["pool"], "00_pool_all")
    table(A, ["period"], "00_pool_by_period")
    M = A[A.rr60.notna()].copy()
    table(M, ["pool"], "00_pool_measured")

    # 1 distribution of rr60 (descriptive cuts)
    dist = []
    for nm, cols in [("all", ["pool"]), ("period", ["period"]), ("tod", ["tod"]), ("px", ["px"]), ("liq", None),
                     ("side", ["side_s"]), ("is_025", ["is_025"]), ("family", ["family"]), ("exit_reason", ["exit_reason"])]:
        if nm == "liq":
            M["liq"] = pd.qcut(M["dv_med20"], 3, labels=["low", "mid", "high"])
            cols = ["liq"]
        for k, g in M.groupby(cols, observed=True):
            k = k[0] if isinstance(k, tuple) else k
            if nm == "family" and len(g) < 200:
                continue
            r = {"cut": nm, "bucket": str(k), "lots": len(g), "sessions": g.date.nunique()}
            r.update(qdist(g))
            r.update({"stop_rate": g.stopped.mean(), "avg_r_cost": g.r_multiple.mean(),
                      "med_stop_pct": (g.risk / g.entry).median() * 100, "med_hold_min": g.hold_min.median()})
            dist.append(r)
        CONFIGS.append(f"dist_{nm}")
    pd.DataFrame(dist).to_csv(f"{RES}/c_01_rr60_distribution.csv", index=False, float_format="%.4f")
    acc["liq_cuts_dv_med20"] = [float(v) for v in M["dv_med20"].quantile([1 / 3, 2 / 3]).values]
    x = M[M.rr_exit.notna()]
    pd.DataFrame([{**{"what": "rr_exit (range entry->exit / 1R)"}, **qdist(x, "rr_exit")}]).to_csv(
        f"{RES}/c_01b_rr_exit.csv", index=False, float_format="%.4f")
    CONFIGS.append("dist_rr_exit")

    # 2 ORACLE split (NOT tradable): quintiles of the realised rr60
    M["q_oracle"] = pd.qcut(M["rr60"], 5, labels=["Q1 narrow", "Q2", "Q3", "Q4", "Q5 wide"])
    ext = lambda g: {"rr60_lo": g.rr60.min(), "rr60_hi": g.rr60.max(), "rr60_med": g.rr60.median()}
    t_or = table(M, ["q_oracle"], "02_oracle_quintiles", ext)
    t_orp = table(M, ["period", "q_oracle"], "02_oracle_quintiles_by_period", ext)
    table(M, ["side_s", "q_oracle"], "02_oracle_quintiles_by_side", ext)
    # oracle within time-of-day (removes the clock): quintile inside each tod bucket
    M["q_oracle_tod"] = M.groupby("tod", observed=True)["rr60"].transform(
        lambda s: pd.qcut(s, 5, labels=["Q1 narrow", "Q2", "Q3", "Q4", "Q5 wide"]).astype(str))
    t_ort = table(M, ["q_oracle_tod"], "02_oracle_quintiles_within_tod", ext)
    table(M[M.is_025 == 1], ["q_oracle"], "02_oracle_quintiles_is025", ext)
    orc = {"all": diff_t(M, "q_oracle", "Q5 wide", "Q1 narrow"),
           "within_tod": diff_t(M, "q_oracle_tod", "Q5 wide", "Q1 narrow")}
    for p, g in M.groupby("period"):
        orc[p] = diff_t(g, "q_oracle", "Q5 wide", "Q1 narrow")
    orc["spearman_rr60_R"] = day_spearman(M, "rr60", "r_multiple")
    orc["spearman_rr60_stop"] = day_spearman(M, "rr60", "stopped")

    # 3 NON-oracle cut: pre-entry Parkinson range / 1R, terciles
    P = A[A.pk_rr.notna()].copy()
    lab = ["T1 quiet", "T2", "T3 active"]
    P["t_pk"] = pd.qcut(P["pk_rr"], 3, labels=lab)
    ext2 = lambda g: {"pk_rr_lo": g.pk_rr.min(), "pk_rr_hi": g.pk_rr.max(), "pk_rr_med": g.pk_rr.median()}
    t_pk = table(P, ["t_pk"], "03_pk_terciles", ext2)
    t_pkp = table(P, ["period", "t_pk"], "03_pk_terciles_by_period", ext2)
    table(P, ["side_s", "t_pk"], "03_pk_terciles_by_side", ext2)
    P["t_pk_tod"] = P.groupby("tod", observed=True)["pk_rr"].transform(lambda s: pd.qcut(s, 3, labels=lab).astype(str))
    t_pkt = table(P, ["t_pk_tod"], "03_pk_terciles_within_tod", ext2)
    table(P[P.is_025 == 1], ["t_pk"], "03_pk_terciles_is025", ext2)
    P2 = P[P.pre_rr.notna()].copy()
    P2["t_pre"] = pd.qcut(P2["pre_rr"], 3, labels=lab)
    table(P2, ["t_pre"], "03_prerange_terciles_sensitivity", ext2)
    pk = {"all": diff_t(P, "t_pk", "T3 active", "T1 quiet"), "within_tod": diff_t(P, "t_pk_tod", "T3 active", "T1 quiet")}
    for p, g in P.groupby("period"):
        pk[p] = diff_t(g, "t_pk", "T3 active", "T1 quiet")
    pk["spearman_pk_R"] = day_spearman(P, "pk_rr", "r_multiple")
    pk["spearman_pk_stop"] = day_spearman(P, "pk_rr", "stopped")
    # (removed after one run, see ANALYST_C.md "Failures first" item 1: rank correlations of the pre-entry reading with
    #  the realised next-hour range are a look at forecast skill on holdout dates; not computed, not reported.)

    # 3b sensitivity: the ATR-based 1R (0.25 x ATR14) as the denominator instead of the lot's |entry - stop|
    #    (removes the entry-slip mechanic: an adverse fill shrinks |entry - stop| and lowers R at the same time)
    A2 = A[A.atr14.notna()].copy()
    A2["rr60_atr"] = A2["rng60"] / (0.25 * A2["atr14"])
    A2["pk_atr"] = A2["pk_x"] * A2["entry"] / (0.25 * A2["atr14"])
    Ma = A2[A2.rr60_atr.notna()].copy()
    Ma["q_oracle_atr"] = pd.qcut(Ma["rr60_atr"], 5, labels=["Q1 narrow", "Q2", "Q3", "Q4", "Q5 wide"])
    table(Ma, ["q_oracle_atr"], "02_oracle_quintiles_atr025",
          lambda g: {"lo": g.rr60_atr.min(), "hi": g.rr60_atr.max(), "med": g.rr60_atr.median()})
    Pa = A2[A2.pk_atr.notna()].copy()
    Pa["t_pk_atr"] = pd.qcut(Pa["pk_atr"], 3, labels=lab)
    exa = lambda g: {"lo": g.pk_atr.min(), "hi": g.pk_atr.max(), "med": g.pk_atr.median()}
    table(Pa, ["t_pk_atr"], "03_pk_terciles_atr025", exa)
    table(Pa, ["period", "t_pk_atr"], "03_pk_terciles_atr025_by_period", exa)
    pk["atr025_all"] = diff_t(Pa, "t_pk_atr", "T3 active", "T1 quiet")
    for p, g in Pa.groupby("period"):
        pk["atr025 " + p] = diff_t(g, "t_pk_atr", "T3 active", "T1 quiet")
    orc["atr025_all"] = diff_t(Ma, "q_oracle_atr", "Q5 wide", "Q1 narrow")
    for p, g in P.groupby("period"):
        pk["within_tod " + p] = diff_t(g, "t_pk_tod", "T3 active", "T1 quiet")

    # 4 Graveyard, separate (never in the headline)
    GM = G[G.rr60.notna()].copy()
    if len(GM):
        GM["q_oracle"] = pd.qcut(GM["rr60"], 5, labels=["Q1 narrow", "Q2", "Q3", "Q4", "Q5 wide"])
        table(GM, ["q_oracle"], "04_graveyard_oracle_quintiles", ext)
    GP = G[G.pk_rr.notna()].copy()
    if len(GP):
        GP["t_pk"] = pd.qcut(GP["pk_rr"], 3, labels=lab)
        table(GP, ["t_pk"], "04_graveyard_pk_terciles", ext2)

    acc["oracle_top_minus_bottom"] = orc
    acc["pk_top_minus_bottom"] = pk
    acc["configs"] = CONFIGS
    acc["n_configs"] = len(CONFIGS)
    json.dump(acc, open(f"{RES}/c_summary.json", "w"), indent=1, default=float)
    d.drop(columns=["key"]).to_parquet(f"{C}/lots_measured.parquet", index=False)
    pd.set_option("display.width", 250, "display.max_columns", 40, "display.float_format", lambda v: f"{v:.3f}")
    print(json.dumps(acc, indent=1, default=float))
    for nm, t in [("oracle", t_or), ("oracle by period", t_orp), ("oracle within tod", t_ort), ("pk", t_pk),
                  ("pk by period", t_pkp), ("pk within tod", t_pkt)]:
        print("\n==", nm); print(t.to_string())
    print(pd.DataFrame(dist).to_string())


if __name__ == "__main__":
    {"lots": stage_lots, "bars": stage_bars, "tables": stage_tables}[sys.argv[1]]()
