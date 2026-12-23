"""FASTVAL baseline scorer: how close is a fast setup-evaluation method to LIVE trading?

Educational only - not financial advice. Research only.

Every fastval approach scores itself with `score()` (trade-level methods) or `score_setup_level()` (methods that only
produce a per-setup avg R). Live truth = baseline/live_trades.parquet (journal run 1, all accounts, LR8 R after costs,
deduped on setup+symbol+entry_time), restricted to the 24 baseline setups (baseline/setups.csv) and the split
(baseline/split.json). NEVER tune on split="holdout"; score the hold-out once, after your PREREG.md.

pred_trades_df columns (required): setup, symbol, entry_time, r
    entry_time: tz-aware timestamp / ISO string (any zone), or naive = America/New_York
    r: R after costs (LR8 basis or harsher), per lot
  optional: account (needed only when cover names accounts), side

cover: which sessions the method simulated. A DataFrame / list of dicts with column `date` (YYYY-MM-DD) and optionally
    `account`; or an iterable of date strings. Live trades outside the cover are not counted (and neither are pred
    trades). Default: every live session date between the first and last pred date (all accounts).

scope:
    "all"    every live trade in the cover
    "clean"  drops setup-days where live hit an ARENA / account resource limit for that setup (skip reasons in
             RESOURCE below: -2R setup latch, account halt, burst brake, slots/lot caps, twin / opposite side ...),
             pred trades on those setup-days are dropped too. A method that does not model the account book should
             be judged on "clean" first, and on "all" second.

Viability bar (fastval PREREG, anchored to config/effective_sessions.json 0.35 tier):
  B1 match >= 95% (same setup + symbol + entry within 2 min, one-to-one) and extra <= 2% (unmatched pred / live)
  B2 per-trade R bias on matched pairs within +/-0.01R and not significantly optimistic (session-clustered 95% CI
     lower bound <= 0)
  B3 per-setup avg R (all trades in scope, matched or not) Pearson >= 0.90 vs live and same sign on >= 90% of setups
     (setups with >= MIN_N live trades and >= MIN_N pred trades in scope)
  B4 speed: seconds_per_setup_session x 60 <= 3600 (one new setup over 60 past sessions in <= 1 hour here)
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
NY = "America/New_York"
TOL_S = 120
MIN_N = 10
RESOURCE = ("halted", "daily loss limit", "setup daily loss limit", "max trades/day", "max concurrent positions",
            "max positions for this setup", "twin held", "already in symbol", "opposite side held", "lot cap",
            "position mismatch", "same setup, same moment", "scaled loss limit", "shock-v", "burst brake")


# ------------------------------------------------------------------------------------------------------------ loading
def _utc(s) -> pd.Series:
    s = pd.Series(s)
    if isinstance(s.dtype, pd.DatetimeTZDtype):
        return s.dt.tz_convert("UTC")
    if pd.api.types.is_datetime64_dtype(s.dtype):
        return s.dt.tz_localize(NY).dt.tz_convert("UTC")
    st = s.astype(str)
    aware = st.str.contains(r"(?:[+-]\d\d:?\d\d|Z)$", regex=True)
    out = pd.Series(pd.NaT, index=s.index, dtype="datetime64[ns, UTC]")
    if aware.any():
        out[aware] = pd.to_datetime(st[aware], utc=True, format="ISO8601")
    if (~aware).any():
        out[~aware] = pd.to_datetime(st[~aware], format="ISO8601").dt.tz_localize(NY).dt.tz_convert("UTC")
    return out


def load_live() -> pd.DataFrame:
    t = pd.read_parquet(HERE / "live_trades.parquet")
    t["entry_utc"] = _utc(t["entry_time"])
    return t


def split() -> dict:
    return json.loads((HERE / "split.json").read_text())


def setups_for(which: str = "holdout") -> list[str]:
    sp = split()
    if which == "all":
        return sp["calibration"] + sp["holdout"]
    return sp[which]


def bound_setup_days() -> set[tuple[str, str]]:
    """(setup, date) pairs where live skipped a signal of that setup for an account-resource reason."""
    s = pd.read_parquet(HERE / "live_signals.parquet", columns=["setup", "day", "status", "reason"])
    s = s[s.status.isin(["skipped", "rejected"])]
    r = s.reason.fillna("").str.lower()
    hit = np.zeros(len(s), bool)
    for k in RESOURCE:
        hit |= r.str.contains(k, regex=False).values
    hit |= s.status.eq("rejected").values
    b = s[hit]
    return set(zip(b.setup, b.day.astype(str).str[:10]))


# ----------------------------------------------------------------------------------------------------------- matching
def _match(live: pd.DataFrame, pred: pd.DataFrame, tol: int = TOL_S) -> list[tuple[int, int]]:
    """One-to-one pairs (live index, pred index): same setup, symbol, date; |entry dt| <= tol s; nearest first."""
    pairs = []
    pg = {k: g for k, g in pred.groupby(["setup", "symbol", "date"])}
    for k, lg in live.groupby(["setup", "symbol", "date"]):
        g = pg.get(k)
        if g is None:
            continue
        lt = lg.entry_utc.values.astype("datetime64[ns]").astype(np.int64)
        pt = g.entry_utc.values.astype("datetime64[ns]").astype(np.int64)
        d = np.abs(lt[:, None] - pt[None, :]) / 1e9
        cand = sorted((d[i, j], i, j) for i, j in zip(*np.where(d <= tol)))
        ul, up = set(), set()
        for _, i, j in cand:
            if i in ul or j in up:
                continue
            ul.add(i); up.add(j)
            pairs.append((lg.index[i], g.index[j]))
    return pairs


def _cover_mask(df: pd.DataFrame, cover: pd.DataFrame | None) -> pd.Series:
    if cover is None:
        return pd.Series(True, index=df.index)
    if "account" in cover.columns and "account" in df.columns:
        keys = set(zip(cover.account, cover.date))
        return pd.Series([(a, d) in keys for a, d in zip(df.account, df.date)], index=df.index)
    return df.date.isin(set(cover.date))


def _clustered(diff: pd.Series, days: pd.Series) -> tuple[float, float]:
    """Mean and session-clustered SE."""
    n = len(diff)
    if n < 2:
        return (float(diff.mean()) if n else float("nan")), float("nan")
    m = diff.mean()
    g = (diff - m).groupby(days.values).sum()
    G = len(g)
    se = math.sqrt((g ** 2).sum() * G / max(G - 1, 1)) / n
    return float(m), float(se)


# ------------------------------------------------------------------------------------------------------------ scoring
def score(pred_trades_df: pd.DataFrame, cover=None, which: str = "holdout", scope: str = "all",
          seconds_per_setup_session: float | None = None, live: pd.DataFrame | None = None,
          min_n: int = MIN_N, per_setup: bool = True) -> dict:
    """Score a trade-level prediction against live. Returns a metrics dict (see module doc)."""
    L = (live if live is not None else load_live()).copy()
    P = pred_trades_df.copy()
    names = setups_for(which)
    L = L[L.setup.isin(names)]
    P = P[P.setup.isin(names)]
    P["entry_utc"] = _utc(P["entry_time"])
    P["date"] = P.entry_utc.dt.tz_convert(NY).dt.strftime("%Y-%m-%d")
    P["r"] = pd.to_numeric(P["r"], errors="coerce")
    if cover is None:
        lo, hi = P.date.min(), P.date.max()
        cover = pd.DataFrame({"date": sorted(d for d in L.date.unique() if lo <= d <= hi)})
    elif not isinstance(cover, pd.DataFrame):
        cover = pd.DataFrame(list(cover)) if cover and isinstance(next(iter(cover)), dict) else pd.DataFrame({"date": list(cover)})
    cover = cover.copy()
    cover["date"] = cover.date.astype(str).str[:10]
    L = L[_cover_mask(L, cover)]
    P = P[_cover_mask(P, cover)]
    if scope == "clean":
        bad = bound_setup_days()
        L = L[[(s, d) not in bad for s, d in zip(L.setup, L.date)]]
        P = P[[(s, d) not in bad for s, d in zip(P.setup, P.date)]]
    L = L.reset_index(drop=True)
    P = P.reset_index(drop=True)
    pairs = _match(L, P)
    li = [a for a, _ in pairs]
    pi = [b for _, b in pairs]
    n_l, n_p, n_m = len(L), len(P), len(pairs)
    out = {"which": which, "scope": scope, "setups": len(names), "sessions": int(cover.date.nunique()),
           "live_trades": n_l, "pred_trades": n_p, "matched": n_m,
           "match": n_m / n_l if n_l else float("nan"), "extra": (n_p - n_m) / n_l if n_l else float("nan")}
    if n_m:
        d = pd.Series(P.loc[pi, "r"].values - L.loc[li, "r"].values)
        m, se = _clustered(d, L.loc[li, "date"].reset_index(drop=True))
        out.update(r_bias=m, r_bias_ci=[m - 1.96 * se, m + 1.96 * se] if se == se else None,
                   trade_r_corr=float(np.corrcoef(P.loc[pi, "r"], L.loc[li, "r"])[0, 1]) if n_m > 2 else float("nan"))
    else:
        out.update(r_bias=float("nan"), r_bias_ci=None, trade_r_corr=float("nan"))
    # per-setup level (all trades in scope, matched or not)
    ls = L.groupby("setup").r.agg(["count", "mean", "sum"])
    ps = P.groupby("setup").r.agg(["count", "mean", "sum"])
    st = ls.join(ps, lsuffix="_live", rsuffix="_pred", how="outer")
    mt = pd.Series(1, index=li).groupby(L.loc[li, "setup"].values).sum() if n_m else pd.Series(dtype=float)
    st["matched"] = mt.reindex(st.index).fillna(0)
    ok = st[(st.count_live >= min_n) & (st.count_pred >= min_n)]
    out["level_bias_trade_weighted"] = (P.r.mean() - L.r.mean()) if n_l and n_p else float("nan")
    if len(ok) >= 3:
        out["setup_n"] = int(len(ok))
        out["setup_pearson"] = float(np.corrcoef(ok.mean_pred, ok.mean_live)[0, 1])
        out["setup_spearman"] = float(ok.mean_pred.rank().corr(ok.mean_live.rank()))
        out["setup_sign_agree"] = float((np.sign(ok.mean_pred) == np.sign(ok.mean_live)).mean())
        out["setup_mean_abs_err"] = float((ok.mean_pred - ok.mean_live).abs().mean())
        out["setup_level_bias"] = float((ok.mean_pred - ok.mean_live).mean())
    else:
        out.update(setup_n=int(len(ok)), setup_pearson=float("nan"), setup_spearman=float("nan"),
                   setup_sign_agree=float("nan"), setup_mean_abs_err=float("nan"), setup_level_bias=float("nan"))
    out["seconds_per_setup_session"] = seconds_per_setup_session
    out["bars"] = bars(out)
    if per_setup:
        st = st.reset_index().rename(columns={"index": "setup"})
        out["per_setup"] = st.round(4).replace({np.nan: None}).to_dict("records")
    return out


def bars(m: dict) -> dict:
    ci = m.get("r_bias_ci")
    b2 = (m.get("r_bias") == m.get("r_bias") and abs(m["r_bias"]) <= 0.01 and (ci is None or ci[0] <= 0))
    sp = m.get("seconds_per_setup_session")
    return {"B1_match_extra": bool(m["match"] >= 0.95 and m["extra"] <= 0.02),
            "B2_bias": bool(b2),
            "B3_setup_corr_sign": bool(m.get("setup_pearson", float("nan")) >= 0.9 and m.get("setup_sign_agree", 0) >= 0.9),
            "B4_speed": None if sp is None else bool(sp * 60 <= 3600)}


def score_setup_level(pred: pd.DataFrame, which: str = "holdout", live_window=None, min_n: int = MIN_N,
                      live: pd.DataFrame | None = None) -> dict:
    """For methods that give only a per-setup number: pred columns setup, avg_r (R after costs per trade).
    Compared with live avg R per setup (live_window = (first, last) date, default all live)."""
    L = (live if live is not None else load_live())
    L = L[L.setup.isin(setups_for(which))]
    if live_window:
        L = L[(L.date >= live_window[0]) & (L.date <= live_window[1])]
    ls = L.groupby("setup").r.agg(["count", "mean"])
    j = ls[ls["count"] >= min_n].join(pred.set_index("setup")["avg_r"], how="inner").dropna()
    o = {"which": which, "setup_n": int(len(j))}
    if len(j) >= 3:
        o.update(setup_pearson=float(np.corrcoef(j.avg_r, j["mean"])[0, 1]),
                 setup_spearman=float(j.avg_r.rank().corr(j["mean"].rank())),
                 setup_sign_agree=float((np.sign(j.avg_r) == np.sign(j["mean"])).mean()),
                 setup_level_bias=float((j.avg_r - j["mean"]).mean()),
                 setup_mean_abs_err=float((j.avg_r - j["mean"]).abs().mean()))
    o["per_setup"] = j.reset_index().rename(columns={"index": "setup", "mean": "live_avg_r", "count": "live_n",
                                                     "avg_r": "pred_avg_r"}).round(4).to_dict("records")
    return o


if __name__ == "__main__":
    # self-check: live scored against itself must give 100% / 0 / 0 / 1.0
    L = load_live()
    m = score(L[["setup", "symbol", "entry_time", "r", "account"]], which="calibration", per_setup=False,
              seconds_per_setup_session=1.0)
    print(json.dumps(m, indent=1, default=str))
