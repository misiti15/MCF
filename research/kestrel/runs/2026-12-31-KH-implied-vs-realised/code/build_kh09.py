# Educational only — not financial advice
"""Educational only — not financial advice

KH-09 data builder, STOCK side (PREREG.md sections 2-4, 8).  Research only.  Prints COUNTS only.

Reads the public 1-minute bar packs (GitHub Release assets: "2-year history bars" bars2y-YYYY-MM to 2026-10-05,
"Live session bars" bars-YYYY-MM from 2026-10-06) and writes ONLY to the scratch directory --out.  No Alpaca
request is made by this file (the option pull is opt_kh09.py).  No orders, no config.

Stages
  list      release assets -> <out>/meta/assets.json                       (KH-03 helper, unchanged)
  reduce    per pack session: KH-04's reduce_arrays unchanged (daily/, catraw/, spy/) + this run's r09/<day>.npz
            (minute closes 09:40..10:29, 11:20..11:29, 15:45..15:59; S0 = close of the bar STARTING 09:49;
            S_close = close of the last bar starting 15:50..15:59; high / low extremes 09:50..15:59), then the
            raw pack is deleted.
  universe  KH-04's session table and build_universe unchanged (row counts asserted against KH-04 BUILD),
            ranker "B" (nine percentile facts, logistic C = 1.0): DEV weights fitted on the 100 DEV-fit sessions,
            HOLDOUT weights = the frozen KH-04 file; rank per session (ties A-Z); L50 / buffer / unflagged.
            -> <out>/base09.parquet (features + rank + catalogue y; one row per eligible name-session).

The locked block 2024-11-01..2025-02-28 is never read: every pack is footer-checked (min stamp on its own
session date, >= 2025-03-01) before it is opened, and no bars2y-2024-* tag is listed.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
RUNS = os.path.join(ROOT, "research", "kestrel", "runs")
sys.path.insert(0, os.path.join(RUNS, "2026-12-30-KH-repeat-movers", "code"))
import build_kh04 as B4  # noqa: E402   (imports build_kh03 as K3)

K3 = B4.K3
log = K3.log
LOCK = ("2024-11-01", "2025-02-28")
FROZEN = os.path.join(RUNS, "2026-12-30-KH-repeat-movers", "frozen", "ranker_coefs.json")
KH04_ROWS = {"dev": 296363, "holdout": 164756}
BPR = [f"{f}_pr" for f in B4.BASE9]
M949 = 19
SEG = {"a": (10, 60), "c": (110, 120), "x": (375, 390)}      # minute ranges kept in r09 (09:40-10:29, 11:20-29, 15:45-59)
SEAM_COLS = ["n20", "has_late5", "m_o930", "o930", "hi20", "lo20", "vol20", "c950"]   # reduced facts known at 09:50


def assert_unlocked(day: str) -> None:
    assert not (LOCK[0] <= str(day)[:10] <= LOCK[1]), f"{day} is inside the locked block"
    assert str(day)[:10] >= "2025-03-01", f"{day} is before 2025-03-01"


def reduce09(syms: np.ndarray, arr: dict, daily: pd.DataFrame) -> dict:
    """This run's extra per-symbol facts, for names with 09:50 coverage (n20 >= 15 and a bar in 09:45..09:49:
    a necessary condition of KH-04's eligible universe) plus SPY and QQQ."""
    H, L, C = arr["high"], arr["low"], arr["close"]
    pres = ~np.isnan(C)
    keep = ((daily.n20.to_numpy() >= 15) & daily.has_late5.to_numpy()) | np.isin(syms, ["SPY", "QQQ"])
    ix = np.flatnonzero(keep)
    last = K3.last_index(pres[ix])
    r = np.arange(len(ix))
    Cx, px = C[ix], pres[ix]
    li = last[:, 389]
    ok = li >= 380                                                    # last bar starting 15:50..15:59
    with np.errstate(all="ignore"):
        hmax = np.max(np.where(px[:, 20:], H[ix][:, 20:], -np.inf), axis=1)
        lmin = np.min(np.where(px[:, 20:], L[ix][:, 20:], np.inf), axis=1)
    out = {"syms": syms[ix].astype("U"),
           "s0": Cx[:, M949].astype("f8"),                           # NaN when no bar STARTS at 09:49
           "s_close": np.where(ok, Cx[r, np.maximum(li, 0)], np.nan).astype("f8"),
           "m_close": np.where(ok, li, -1).astype("i2"),
           "c1559": Cx[:, 389].astype("f8"),
           "hmax": np.where(np.isfinite(hmax), hmax, np.nan).astype("f8"),
           "lmin": np.where(np.isfinite(lmin), lmin, np.nan).astype("f8")}
    for k, (a, b) in SEG.items():
        out[f"C{k}"] = Cx[:, a:b].astype("f8")
    return out


def reduce_session(day: dt.date, out: str, assets: dict, force: bool = False, truncate: bool = False,
                   sub: str = "") -> None:
    """truncate=True is the seam check: every bar starting at or after 09:50 is removed before the reduce and
    the result goes to <out>/seam/ (never used by the build)."""
    base = os.path.join(out, sub) if sub else out
    meta_path = os.path.join(base, "meta", f"{day}.json")
    if os.path.exists(meta_path) and not force:
        return
    assert B4.FIRST_DAY <= day <= B4.LAST_DAY and day >= B4.FOOTER_MIN, f"{day} out of the allowed window"
    assert_unlocked(str(day))
    t0 = time.time()
    tier, tag = K3.tier_tag(day)
    assert not tag.startswith("bars2y-2024")
    for s in ("daily", "catraw", "spy", "r09", "raw", "meta"):
        os.makedirs(os.path.join(base, s), exist_ok=True)
    p1m = K3.download(assets, day, os.path.join(base, "raw", f"1min-{day}.parquet"))
    syms, arr, stats = K3.load_minute_grid(p1m, day)     # footer check (min ts on the session date) before reading
    os.remove(p1m)
    if truncate:
        for k in arr:
            arr[k][:, 20:] = np.nan
    daily, cat, _win, spy = B4.reduce_arrays(syms, arr)
    r09 = reduce09(syms, arr, daily)
    daily.to_parquet(os.path.join(base, "daily", f"{day}.parquet"), index=False)
    cat.to_parquet(os.path.join(base, "catraw", f"{day}.parquet"), index=False)
    np.savez_compressed(os.path.join(base, "spy", f"{day}.npz"), **spy)
    np.savez_compressed(os.path.join(base, "r09", f"{day}.npz"), **r09)
    pres = ~np.isnan(arr["close"])
    spy_bars = int(daily.n_bars[daily.symbol == "SPY"].sum())
    n_late = int(pres[:, 330:].any(axis=1).sum())
    meta = {"session": str(day), "tier": tier, "release_tag": tag, "full": bool(spy_bars >= 385 and n_late >= 2000),
            "spy_bars": spy_bars, "n_symbols": int(len(syms)), "n_late330": n_late, "n_win": 0,
            "n_r09": int(len(r09["syms"])), **stats}
    json.dump(meta, open(meta_path + ".tmp", "w"))
    os.replace(meta_path + ".tmp", meta_path)
    log(f"reduce {day} {tier} full={meta['full']} syms={len(syms)} r09={meta['n_r09']} {time.time() - t0:.1f}s")


# ----------------------------------------------------------------------------------------------------------
# universe + ranker B
# ----------------------------------------------------------------------------------------------------------
def fit_lr(X, y):
    """KH-04 analyst_a_who.fit_lr, verbatim."""
    from sklearn.linear_model import LogisticRegression
    m = LogisticRegression(C=1.0, max_iter=2000, tol=1e-8)  # plain L2, C = 1.0, lbfgs, no re-weighting
    m.fit(X, y)
    return m


def rank_in_session(u: pd.DataFrame, score: np.ndarray) -> np.ndarray:
    t = pd.DataFrame({"session": u.session.to_numpy(), "symbol": u.symbol.to_numpy().astype(str), "s": score,
                      "i": np.arange(len(u))})
    t = t.sort_values(["session", "s", "symbol"], ascending=[True, False, True], kind="mergesort")
    r = np.zeros(len(u), int)
    r[t.i.to_numpy()] = t.groupby("session").cumcount().to_numpy() + 1
    return r


def add_ranker(u: pd.DataFrame, fixed_dev: dict | None = None) -> dict:
    """score_B / rank per session.  DEV (all 280 sessions, the 5 warm-up-2 and 5 purge sessions too): weights
    fitted on the 100 DEV-fit sessions (so DEV-fit ranks are in-sample: history only).  HOLDOUT: frozen."""
    fit = u[(u.split == "dev") & (u.dev_part == "fit")]
    m = fit_lr(fit[BPR].to_numpy(float), fit.y.to_numpy().astype(int))
    if fixed_dev:                       # seam check on a DEV-fit session: the committed DEV-fit weights are held
        m.coef_ = np.array([[fixed_dev["coef"][c] for c in BPR]])           # (the refit would use that session's
        m.intercept_ = np.array([fixed_dev["intercept"]])                   # truncated target: in-sample by design)
    fr = json.load(open(FROZEN))
    hb = fr["holdout"]["main"]["B"]
    hw = np.array([hb["coef"][c] for c in BPR])
    s_dev = m.decision_function(u[BPR].to_numpy(float))
    s_hold = hb["intercept"] + u[BPR].to_numpy(float) @ hw
    ish = (u.split == "holdout").to_numpy()
    u["score_B"] = np.where(ish, s_hold, s_dev)
    u["rank"] = rank_in_session(u, u.score_B.to_numpy())
    u["flag"] = u["rank"] <= 50
    u["buffer"] = (u["rank"] > 50) & (u["rank"] <= 100)
    u["unflag"] = u["rank"] > 100
    u["rank_weights"] = np.where(ish, "frozen holdout.main.B", "DEV-fit refit")
    # comparison with KH-04's frozen DEV-fit weights (same data, same code: should agree to solver tolerance)
    dv = fr.get("dev_fit", {}).get("main", {}).get("B")
    info = {"dev_fit_rows": int(len(fit)), "dev_fit_sessions": int(fit.session.nunique()),
            "coef_dev_fit": dict(zip(BPR, map(float, m.coef_[0]))), "intercept_dev_fit": float(m.intercept_[0])}
    if dv:
        info["max_abs_diff_vs_kh04_dev_fit"] = float(max(abs(m.intercept_[0] - dv["intercept"]),
                                                         max(abs(m.coef_[0][i] - dv["coef"][c])
                                                             for i, c in enumerate(BPR))))
        s_old = dv["intercept"] + u[BPR].to_numpy(float) @ np.array([dv["coef"][c] for c in BPR])
        r_old = rank_in_session(u, s_old)
        dsc = ((u.split == "dev") & (u.dev_part == "score")).to_numpy()
        info["dev_score_L50_rows"] = int((dsc & (u["rank"] <= 50)).sum())
        info["dev_score_L50_rows_same_under_kh04_dev_fit_weights"] = int((dsc & (u["rank"] <= 50) & (r_old <= 50)).sum())
    return info


def build_base(out: str, sub: str = "", patch_days: list[str] | None = None,
               fixed_dev: dict | None = None) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """KH-04 universe + ranker.  patch_days: seam check, the reduced files of these sessions are taken from
    <out>/seam/ (bars from 09:50 removed)."""
    assets = K3.list_assets(out)
    st = B4.session_table(out, assets)
    assert pd.to_datetime(st.footer_min_utc).min() >= pd.Timestamp("2025-03-01", tz="UTC")
    good = st[st.good].session.tolist()
    W = B4.load_world(out, good)
    for d in patch_days or []:
        W["daily"][d] = pd.read_parquet(os.path.join(out, "seam", "daily", f"{d}.parquet"))
        W["cat"][d] = pd.read_parquet(os.path.join(out, "seam", "catraw", f"{d}.parquet"))
    u, counts = B4.build_universe(W, st, B4.load_classes())
    feats = B4.feature_cols(u)
    info = add_ranker(u, fixed_dev)
    counts.pop("break_list", None)
    return u, st, {"feature_cols": feats, "counts": counts, "ranker": info}


KEEP_TARGET = ["y", "y_up", "y_dn", "rank_u", "rank_d", "mv_u_atr", "mv_d_atr", "mdec_u", "mdec_d"]


def stage_universe(out: str) -> None:
    u, st, info = build_base(out)
    st.to_csv(os.path.join(out, "sessions.csv"), index=False)
    n = u.split.value_counts().to_dict()
    log("universe rows by block: " + json.dumps({k: int(v) for k, v in n.items()}))
    for k, v in KH04_ROWS.items():
        assert int(n.get(k, 0)) == v, f"KH-04 row count not reproduced: {k} {n.get(k)} != {v}"
    feats = info["feature_cols"]
    cols = feats + ["score_B", "rank", "flag", "buffer", "unflag", "rank_weights"] + KEEP_TARGET
    cols = [c for c in dict.fromkeys(cols) if c in u.columns]
    u[cols].to_parquet(os.path.join(out, "base09.parquet"), index=False)
    info["rows"] = {k: int(v) for k, v in n.items()}
    info["sessions"] = st.groupby(["block", "dev_part", "tier", "good"]).size().rename("n").reset_index().to_dict("records")
    info["base_feature_cols"] = feats + ["score_B", "rank", "flag", "buffer", "unflag", "rank_weights"]
    info["base_target_cols"] = KEEP_TARGET
    json.dump(info, open(os.path.join(out, "base_counts.json"), "w"), indent=1)
    log(f"base09: {len(u)} rows, {len(cols)} columns; ranker " + json.dumps(
        {k: v for k, v in info["ranker"].items() if not k.startswith("coef")}))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["list", "reduce", "universe"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "meta"), exist_ok=True)
    if a.stage == "list":
        K3.list_assets(a.out, refresh=True)
        return
    assets = K3.list_assets(a.out)
    assert not any(t.startswith("bars2y-2024") for t in assets)
    if a.stage == "reduce":
        days = K3.pack_days(assets)
        i, n = map(int, a.shard.split("/"))
        days = [d for k, d in enumerate(days) if k % n == i]
        log(f"reduce: {len(days)} sessions (shard {a.shard})")
        for d in days:
            reduce_session(d, a.out, assets, a.force)
        log("reduce: shard finished")
    else:
        stage_universe(a.out)


if __name__ == "__main__":
    main()
