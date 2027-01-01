# Educational only — not financial advice
"""Educational only — not financial advice

KH-10 data builder (PREREG.md sections 2-5 and 9 "Builder"): news before 09:50 as a "who is in play" tag.

Research only.  Reads public 1-minute bar packs (GitHub Release assets: "2-year history bars" bars2y-YYYY-MM to
2026-10-05, "Live session bars" bars-YYYY-MM from 2026-10-06) and Alpaca news (GET only, KH-02's pull), and
writes ONLY to the scratch directory --out.  No orders, no config.  Prints COUNTS only, never an outcome
statistic (no recall, no membership rate by any fact).

REUSE (ENG1-A, no new simulator; no trade form is built here at all): imported unchanged
  build_kh04.py (B4): reduce_arrays (daily bar + the 09:30-09:49 facts + KH-04's catalogue to 15:00),
                      session_table, load_world, build_universe (E(s), the nine facts, y, y_pct), rank_desc,
                      pct_rank, load_classes, feature_cols
  build_kh05.py (B5): cat_raw (the catalogue with the last decision point as a parameter: KH-06's 15:30 form)
  build_kh06.py (B6): window_sessions / to_session (news -> session window), list_frame (KH-06's list files)
  build_kh03.py (K3): asset listing, download, footer check, grid loader
  KH-02 build_news.py (BN): the GET-only news pull and split (months limited to 2026-10..2026-12 here)
  KH-02 build_events.py: CLASSES (headline kinds);  research/earnings_cal_1222/build_calendar.py: REPORT,
  PERIOD, NOT_EVENT (results headline regexes; read from the source text, the module is not executed)
New here: the eight headline facts H1-H8, the shifted-day flag, the matching bins, s9 / t9, the block files.

Stages (resume-safe)
  list      release assets -> <out>/meta/assets.json
  reduce    per pack session 2025-03-03..2026-12-23: download, footer check BEFORE reading, write daily/,
            catraw/ (+ the 15:30 catalogue columns a950_* / a950p_*), spy/, meta/ and DELETE the raw pack
  universe  E(s) for every good session -> <out>/work/u_all.parquet (builder only), prelive_fit.parquet,
            kh06lists/ (reproduction of KH-06's list files), meta/extra_symbols.txt (names to pull news for)
  news      KH-02's pull + split (ONLY outside 09:25-16:05 ET; <= 130 requests a minute)
  assemble  headline facts + block files (universe10_*, movers10_*, news10_*), sessions.csv, count files
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
RUNS = os.path.join(ROOT, "research", "kestrel", "runs")
sys.path.insert(0, os.path.join(RUNS, "2026-12-31-KH-down-moves-up-days", "code"))
sys.path.insert(0, os.path.join(RUNS, "2026-12-28-KH-midsession-news", "code"))
import build_kh06 as B6  # noqa: E402

B5, B4, K3 = B6.B5, B6.B4, B6.K3
log = B4.log
BASE9 = list(B4.BASE9)
BPR = [f"{f}_pr" for f in BASE9]
LOCK = B6.LOCK
LAST_SESSION = "2026-12-23"                   # sessions after this are the reserved forward block: never opened
DEV10 = ("2026-10-20", "2026-11-10")
PURGE10 = ("2026-11-11", "2026-11-13")
HOLD10 = ("2026-11-16", "2026-12-23")
REPRO = "2026-10-19"                          # KH-06's first "live" session; part of its window is back-filled
LIVE_CUT = np.datetime64("2026-10-18T21:00:00")   # ET; every stamp before this was back-filled (KH-02 leak)
BACKFILL_IDS = (122_197_089, 122_438_048)
HALF_DAYS = {s for s, r in B4.FIXED_EXCL.items() if r == "half-day"}
NEWS_MONTHS = ["2026-10", "2026-11", "2026-12"]
NEWS_START = "2026-10-01T00:00:00Z"
COEF_FILE = os.path.join(RUNS, "2026-12-30-KH-repeat-movers", "frozen", "ranker_coefs.json")
COEF_SHA_PREFIX = "96fc00cb3c4a2aae"
KH06_LIST_SHA = {"dnlist950_dev": "2feacf78dd16", "dnlist950_holdout": "56b8fc672185", "dnlist950": "853e26bfc18e",
                 "uplist950_dev": "f186c4f366d3", "uplist950_holdout": "b049703e2ee8", "uplist950": "0960de3c35f5"}
A950 = [f"{t}{k}_{s}" for t in ("a950_", "a950p_") for k in ("mv", "mdec", "mext", "extpx", "decpx") for s in "ud"]


def sha(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def block10(s: str) -> str:
    if s == REPRO:
        return "repro1019"
    for name, (a, b) in (("dev", DEV10), ("purge", PURGE10), ("holdout", HOLD10)):
        if a <= s <= b:
            return name
    return "prelive" if s < REPRO else "none"


def assert_window(sessions) -> None:
    s = pd.Series(list(sessions)).astype(str).str[:10]
    B6.assert_unlocked(s)
    assert s.min() >= "2025-03-01", "a row before 2025-03-01"
    assert s.max() <= LAST_SESSION, f"a session after {LAST_SESSION} (reserved forward block)"


# ----------------------------------------------------------------------------------------------------------
# reduce
# ----------------------------------------------------------------------------------------------------------
def reduce_one(syms: np.ndarray, arr: dict):
    """(daily, cat, spy): KH-04's reduce + the 15:30 catalogue columns (KH-06's D25_950 / U25_950 inputs)."""
    daily, cat, _, spy = B4.reduce_arrays(syms, arr)
    x = {}
    x.update(B5.cat_raw(arr, B6.M950, B6.M_END, B6.M_CAP, False, "a950_"))
    x.update(B5.cat_raw(arr, B6.M950, B6.M_END, B6.M_CAP, True, "a950p_"))
    for k, v in x.items():
        cat[k] = v
    return daily, cat, spy


def reduce_session(day: dt.date, out: str, assets: dict, force: bool = False) -> None:
    meta_path = os.path.join(out, "meta", f"{day}.json")
    if os.path.exists(meta_path) and not force:
        return
    assert B4.FIRST_DAY <= day <= B4.LAST_DAY and str(B4.LAST_DAY) == LAST_SESSION and day >= B4.FOOTER_MIN
    assert_window([str(day)])
    t0 = time.time()
    tier, tag = K3.tier_tag(day)
    assert not tag.startswith("bars2y-2024")
    for sub in ("daily", "catraw", "spy", "raw"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    p1m = K3.download(assets, day, os.path.join(out, "raw", f"1min-{day}.parquet"))
    syms, arr, stats = K3.load_minute_grid(p1m, day)     # footer check (min ts on the session date) before reading
    os.remove(p1m)
    daily, cat, spy = reduce_one(syms, arr)
    daily.to_parquet(os.path.join(out, "daily", f"{day}.parquet"), index=False)
    cat.to_parquet(os.path.join(out, "catraw", f"{day}.parquet"), index=False)
    np.savez_compressed(os.path.join(out, "spy", f"{day}.npz"), **spy)
    pres = ~np.isnan(arr["close"])
    spy_bars = int(daily.n_bars[daily.symbol == "SPY"].sum())
    n_late = int(pres[:, 330:].any(axis=1).sum())
    meta = {"session": str(day), "tier": tier, "release_tag": tag, "full": bool(spy_bars >= 385 and n_late >= 2000),
            "spy_bars": spy_bars, "n_symbols": int(len(syms)), "n_late330": n_late, **stats}
    json.dump(meta, open(meta_path + ".tmp", "w"))
    os.replace(meta_path + ".tmp", meta_path)
    log(f"reduce {day} {tier} full={meta['full']} syms={len(syms)} {time.time() - t0:.1f}s")


# ----------------------------------------------------------------------------------------------------------
# universe (bars only)
# ----------------------------------------------------------------------------------------------------------
def prepare(out: str):
    assets = K3.list_assets(out)
    assert not any(t.startswith("bars2y-2024") for t in assets), "a 2024 release tag was listed"
    st = B4.session_table(out, assets)
    assert pd.to_datetime(st.footer_min_utc).min() >= pd.Timestamp("2025-03-01", tz="UTC")
    assert_window(st.session)
    good = st[st.good].session.tolist()
    W = B4.load_world(out, good)
    return assets, st, good, W


def load_s9():
    assert sha(COEF_FILE).startswith(COEF_SHA_PREFIX), "baseline file hash mismatch (INFRA)"
    b = json.load(open(COEF_FILE))["holdout"]["main"]["B"]
    assert list(b["coef"]) == BPR
    return float(b["intercept"]), np.array([b["coef"][k] for k in BPR], float)


def core_universe(W: dict, st: pd.DataFrame, classes) -> tuple[pd.DataFrame, dict]:
    """KH-04's E(s) with the nine facts and y (B4.build_universe, unchanged) + this study's bar-side columns.
    Everything except the label columns (LABELS) is known at 09:50:00 of the row's session."""
    good = st[st.good].session.tolist()
    u, counts = B4.build_universe(W, st, classes)
    u["block10"] = u.session.map(block10)
    u["common"] = u.kind == "STOCK"
    # matching bins: floor(k x per-session percentile), KH-04 / KH-06's rule (missing -> 0.5 -> the middle bin)
    u["gap_t3"] = np.minimum((u.gap_pr * 3).astype(int), 2)
    u["rvol_t3"] = np.minimum((u.rvol20_pr * 3).astype(int), 2)
    u["ladv_t3"] = np.minimum((u.ladv_pr * 3).astype(int), 2)
    b0, b = load_s9()
    s9 = np.full(len(u), b0, float)                 # column by column: the same bits whatever the frame's length
    for k, f in enumerate(BPR):                     # (a BLAS matrix product can differ in the last bit)
        s9 = s9 + u[f].to_numpy(float) * b[k]
    u["s9"] = s9
    u["s9_rank"] = _rank_in_session(u, "s9")
    # ---- KH-06's 15:30 lists (D25_950 / U25_950) from the a950_* columns, KH-06's formulas ----
    atr = u.atr14
    for s in "ud":
        u[f"a950_mv_{s}_atr"] = u[f"a950_mv_{s}"] / atr
        u[f"a950_mv_{s}_pct"] = u[f"a950_mv_{s}"] / u[f"a950_decpx_{s}"]
    gs = u.groupby("gidx", sort=False)
    sym = u.symbol.to_numpy().astype(str)
    allok = np.ones(len(u), bool)
    for col, src in (("dn950_rank", "a950_mv_d_atr"), ("up950_rank", "a950_mv_u_atr"),
                     ("dn950p_rank", "a950p_mv_d"), ("up950p_rank", "a950p_mv_u")):
        r = np.zeros(len(u), int)
        v = u[src].to_numpy(float)
        for _, ix in gs.indices.items():
            r[ix] = B4.rank_desc(v[ix], sym[ix], allok[ix])
        u[col] = r
    top = lambda cn: (u[cn] >= 1) & (u[cn] <= 25)  # noqa: E731
    u["y1530_dn"], u["y1530_up"] = top("dn950_rank"), top("up950_rank")
    u["y1530"] = u.y1530_dn | u.y1530_up
    u["y1530_pct"] = top("dn950p_rank") | top("up950p_rank")
    # ---- next good session's label of the same name (DA9); missing when not eligible there ----
    nxt = u[["gidx", "symbol", "y", "y1530"]].copy()
    nxt["gidx"] -= 1
    nxt = nxt.rename(columns={"y": "y_next", "y1530": "y1530_next"})
    u = u.merge(nxt, on=["gidx", "symbol"], how="left", validate="one_to_one")
    u["elig_next"] = u.y_next.notna()
    nb = (u.gidx + 1).map({i: block10(s) for i, s in enumerate(good)}).fillna("none")
    u["next_in_block"] = (nb == u.block10).to_numpy()
    for c in ("y_next", "y1530_next"):
        u[c] = u[c].astype("boolean")
    return u.sort_values(["gidx", "symbol"]).reset_index(drop=True), counts


def _rank_in_session(u: pd.DataFrame, col: str) -> np.ndarray:
    """1 = highest score of the session, ties A-Z (the recall@K order of PREREG section 4)."""
    t = u[["session", "symbol", col]].sort_values(["session", col, "symbol"], ascending=[True, False, True],
                                                  kind="mergesort")
    r = pd.Series(t.groupby("session").cumcount().to_numpy() + 1, index=t.index)
    return r.reindex(u.index).to_numpy()


FEATS_BAR = (["session", "gidx", "symbol", "block10", "tier", "n_E", "kind", "common", "class_known", "lev_inv", "etb",
              "hist_gap", "elig95", "n_daily", "prev_close", "atr14", "adv20", "vol20_mean20", "n20", "o930", "hi20",
              "lo20", "vol20", "c950", "gap_signed", "fo20_signed"] + BASE9 + BPR + [f"{f}_miss" for f in BASE9] +
             ["or20_q5", "gap_t3", "rvol_t3", "ladv_t3", "atr_t3", "s9", "s9_rank", "t9", "t9_rank"])
FEATS_NEWS = ["news_pulled", "hl_any", "hl_strict", "hl_on", "hl_pm", "hl_open", "hl_n", "n_items", "n_on", "n_pm",
              "n_open", "hl_res", "hl_other", "n_res", "hl_fresh", "fresh_defined", "hl_any_shift5", "shift5_defined",
              "hl_kind", "hl_first_ts", "hl_last_ts", "f3_kh06", "f3_n_kh06"]
LABELS = ["y", "y_up", "y_dn", "y_pct", "rank_u", "rank_d", "mv_u_atr", "mv_d_atr", "y1530", "y1530_up", "y1530_dn",
          "y1530_pct", "dn950_rank", "up950_rank", "a950_mv_u_atr", "a950_mv_d_atr", "y_next", "y1530_next",
          "elig_next", "next_in_block"]


def fit_t9(u: pd.DataFrame):
    """DA2's learner: KH-04's one fixed tree setting (skeptic_stats_2_baseline.py `G_B`: percentiles + raw values
    of the nine facts, rvol20 as log), fitted on KH-04's DEV sessions 2025-04-07..2026-05-21 only."""
    from sklearn.ensemble import HistGradientBoostingClassifier
    x = u[BPR + [f for f in BASE9 if f != "rvol20"]].copy()
    x["lrv"] = np.log(u.rvol20.clip(lower=1e-6))
    cols = BPR + ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "lrv", "fo20"]
    X = x[cols].to_numpy(float)
    fit = (u.split == "dev").to_numpy()
    assert u.session[fit].min() == "2025-04-07" and u.session[fit].max() == "2026-05-21"
    m = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=200,
                                       l2_regularization=1.0, early_stopping=False, random_state=0)
    m.fit(X[fit], u.y.to_numpy()[fit].astype(int))
    return m.decision_function(X), {"fit_rows": int(fit.sum()), "fit_sessions": int(u.session[fit].nunique()),
                                    "inputs": cols}


def refit_check(u: pd.DataFrame) -> dict:
    """Reproduce KH-04's published weights (fit_lr: L2, C = 1.0) on the same 280 sessions: coefficient gaps only."""
    from sklearn.linear_model import LogisticRegression
    fit = (u.split == "dev").to_numpy()
    m = LogisticRegression(C=1.0, max_iter=2000, tol=1e-8).fit(u.loc[fit, BPR].to_numpy(float),
                                                               u.y.to_numpy()[fit].astype(int))
    b0, b = load_s9()
    return {"fit_rows": int(fit.sum()), "max_abs_coef_gap": float(np.abs(m.coef_[0] - b).max()),
            "intercept_gap": float(abs(m.intercept_[0] - b0))}


def stage_universe(out: str) -> None:
    assets, st, good, W = prepare(out)
    u, counts = core_universe(W, st, B4.load_classes())
    t9, tinfo = fit_t9(u)
    u["t9"] = t9
    u["t9_rank"] = _rank_in_session(u, "t9")
    counts["t9"] = tinfo
    counts["s9_refit_check"] = refit_check(u)
    os.makedirs(os.path.join(out, "work"), exist_ok=True)
    keep = sorted(set(FEATS_BAR + LABELS + ["split", "dev_part", "m_o930", "has_late5", "beta"] +
                      [c for c in u.columns if c.startswith(("a950_", "a950p_"))] +
                      [f"{k}_{s}" for k in ("mv", "mdec", "mext", "extpx", "decpx") for s in "ud"] +
                      ["mv_u_pct", "mv_d_pct"]))
    u[[c for c in keep if c in u.columns]].to_parquet(os.path.join(out, "work", "u_all.parquet"), index=False)
    # ---- the pre-live fit file (builder only) ----
    f = u[u.split == "dev"]
    f[["session", "gidx", "symbol", "dev_part"] + BASE9 + BPR + ["s9", "t9", "y", "y_pct", "y1530"]].to_parquet(
        os.path.join(out, "prelive_fit.parquet"), index=False)
    # ---- KH-06's list files, rebuilt with KH-06's own list_frame (reproduction check by sha256) ----
    v = u.rename(columns={"n_E": "n_E950"})
    os.makedirs(os.path.join(out, "kh06lists"), exist_ok=True)
    rep = {}
    for stem, s in (("dnlist950", "d"), ("uplist950", "u")):
        lf = B6.list_frame(v, "950", s)
        for sp in ("", "dev", "holdout"):
            p = os.path.join(out, "kh06lists", f"{stem}{'_' + sp if sp else ''}.parquet")
            (lf if not sp else lf[lf.split == sp]).to_parquet(p, index=False)
            key = f"{stem}{'_' + sp if sp else ''}"
            rep[key] = {"rows": int(len(lf if not sp else lf[lf.split == sp])), "sha256_12": sha(p)[:12],
                        "kh06_sha256_12": KH06_LIST_SHA[key], "identical": sha(p)[:12] == KH06_LIST_SHA[key]}
    counts["kh06_list_reproduction"] = rep
    counts["kh04_rows_by_split"] = {k: int(v_) for k, v_ in u.split.value_counts().items()}
    counts["rows_all"] = int(len(u))
    counts["live_tier_holdout_rows"] = int(((u.split == "holdout") & (u.tier == "live")).sum())
    counts["rows_by_block10"] = {k: int(v_) for k, v_ in u.block10.value_counts().items()}
    counts["feature_missing_cells_scored_blocks"] = {
        f: int(u.loc[u.block10.isin(["dev", "holdout"]), f"{f}_miss"].sum()) for f in BASE9}
    counts["label_1500_vs_1530_rows_that_differ"] = {
        b: int((u.y != u.y1530)[u.block10 == b].sum()) for b in ("dev", "purge", "holdout")}
    json.dump(counts, open(os.path.join(out, "work", "universe_counts.json"), "w"), indent=1, default=str)
    names = sorted(set(u.symbol[u.session >= "2026-10-06"].astype(str)))
    open(os.path.join(out, "meta", "extra_symbols.txt"), "w").write("\n".join(names) + "\n")
    log("universe: " + json.dumps({k: counts[k] for k in ("rows_all", "kh04_rows_by_split", "rows_by_block10",
                                                           "live_tier_holdout_rows", "kh06_list_reproduction",
                                                           "s9_refit_check")}))
    log(f"news symbols to pull (E(s) names from 2026-10-06): {len(names)}")


# ----------------------------------------------------------------------------------------------------------
# news
# ----------------------------------------------------------------------------------------------------------
def stage_news(out: str, rpm: float) -> None:
    import build_news as BN
    now = dt.datetime.now(BN.ET)
    hm = now.hour * 60 + now.minute
    assert not (now.weekday() < 5 and 9 * 60 + 25 <= hm < 16 * 60 + 5), "news pull only outside 09:25-16:05 ET"
    assert rpm <= 130
    BN.MONTHS, BN.START = list(NEWS_MONTHS), NEWS_START       # 2026-10-01 .. 2026-12-24 (BN.END unchanged)
    a = argparse.Namespace(out=out, rpm=rpm, threads=6, extra=os.path.join(out, "meta", "extra_symbols.txt"))
    t0 = f"{now:%Y-%m-%d %H:%M}"
    BN.stage_pull(a)
    pulled = sorted(set(BN.universe()) | set(json.load(open(os.path.join(out, "news_raw", "x_symbols.json")))))
    json.dump(pulled, open(os.path.join(out, "news_raw", "pulled_symbols.json"), "w"))
    BN.stage_split(a)
    logs = [json.load(open(os.path.join(out, "news_raw", f))) for f in sorted(os.listdir(os.path.join(out, "news_raw")))
            if f.startswith("pull_log_")]
    json.dump({"started_et": t0, "finished_et": f"{dt.datetime.now(BN.ET):%Y-%m-%d %H:%M}", "rpm_limit": rpm,
               "requests": int(sum(x["requests_this_run"] for x in logs)), "n429": int(sum(x["n429"] for x in logs)),
               "runs": logs, "symbols_pulled": len(pulled), "months": NEWS_MONTHS},
              open(os.path.join(out, "meta", "news_pull.json"), "w"), indent=1)


def _regexes():
    """REPORT / PERIOD / NOT_EVENT from research/earnings_cal_1222/build_calendar.py (source text only) and
    CLASSES from KH-02's build_events.py."""
    src = open(os.path.join(ROOT, "research", "earnings_cal_1222", "build_calendar.py")).read()
    a, b = src.index("PERIOD = ("), src.index("def name_tokens")
    ns: dict = {"re": re}
    exec(compile(src[a:b].split("\n\n\n")[0], "build_calendar_regexes", "exec"), ns)  # noqa: S102 (repo source)
    import build_events as BE
    return ns["REPORT"], ns["PERIOD_RX"], ns["NOT_EVENT"], BE.classify, BE.CLASS_ORDER


def windows(st: pd.DataFrame):
    """Per pack session s (good or not), in ET: W0 = close of the prior pack session (16:00; 13:00 after a
    half-day), decision = s 09:50:00.  Also KH-06's window start (always 16:00) for the reproduction flag."""
    ses = sorted(st.session.astype(str))
    hi = np.array([np.datetime64(f"{s}T09:50:00") for s in ses])
    first = np.datetime64("1970-01-01T00:00:00")
    lo = np.array([first] + [np.datetime64(f"{s}T{'13' if s in HALF_DAYS else '16'}:00:00") for s in ses[:-1]])
    lo06 = np.array([first] + [np.datetime64(f"{s}T16:00:00") for s in ses[:-1]])
    return ses, lo, lo06, hi


def load_news(out: str) -> pd.DataFrame:
    nw = pd.read_parquet(os.path.join(out, "news_all.parquet"))
    nw["ts_et"] = nw.created_at.dt.tz_convert("America/New_York").dt.tz_localize(None).astype("datetime64[s]")
    B6.assert_unlocked(nw.ts_et.dt.strftime("%Y-%m-%d"))
    assert nw.created_at.min() >= pd.Timestamp(NEWS_START)
    return nw


def attach_news(nw: pd.DataFrame, st: pd.DataFrame) -> pd.DataFrame:
    """One row per (item, symbol) that falls in a session window [W0, 09:50) AND is live-ingested: the stamp and
    the whole window at or after 2026-10-18 21:00 ET.  Adds the sub-window, the results mark and the kind."""
    ses, lo, lo06, hi = windows(st)
    ts = nw.ts_et.to_numpy().astype("datetime64[s]")
    x = nw.copy()
    x["session"] = B6.to_session(ts, ses, lo, hi)
    x["session_kh06"] = B6.to_session(ts, ses, lo06, hi)        # KH-06's F3 window (16:00 even after a half-day)
    x = x[(x.session != "")].copy()                             # lo <= lo06: KH-06's window lies inside this one
    assert ((x.session_kh06 == "") | (x.session_kh06 == x.session)).all()
    live = (x.ts_et.to_numpy() >= LIVE_CUT) & (x.session.map(dict(zip(ses, lo))).to_numpy() >= LIVE_CUT)
    x["live"] = live
    d = pd.to_datetime(x.session).to_numpy().astype("datetime64[s]")
    t = x.ts_et.to_numpy().astype("datetime64[s]")
    x["w_on"] = t < d + np.timedelta64(4 * 3600, "s")
    x["w_pm"] = (t >= d + np.timedelta64(4 * 3600, "s")) & (t < d + np.timedelta64(9 * 3600 + 1800, "s"))
    x["w_open"] = t >= d + np.timedelta64(9 * 3600 + 1800, "s")
    assert (t < d + np.timedelta64(9 * 3600 + 3000, "s")).all(), "an attached stamp at or after 09:50:00"
    REPORT, PERIOD_RX, NOT_EVENT, classify, order = _regexes()
    h = x.headline.fillna("").astype(str)
    uh = pd.Series(h.unique())
    res = dict(zip(uh, [bool(REPORT.search(s) and PERIOD_RX.search(s) and not NOT_EVENT.search(s)) for s in uh]))
    knd = dict(zip(uh, [order[classify(s)] for s in uh]))
    x["is_res"] = h.map(res).to_numpy()
    x["kind_hl"] = h.map(knd).to_numpy()
    x["in_w10"] = True                                          # inside PREREG's window [W0, 09:50)
    return x


def news_flags(u: pd.DataFrame, x: pd.DataFrame, good: list[str], pulled: set) -> pd.DataFrame:
    """H1-H8 + the shifted-day flag for every row of u (sessions from 2026-10-19).  Facts are False on sessions
    that are not live-ingested; 2026-10-19 carries only KH-06's reproduction flag (f3_kh06)."""
    u = u.copy()
    sym, ses = u.symbol.to_numpy().astype(str), u.session.to_numpy().astype(str)
    key = pd.MultiIndex.from_arrays([sym, ses])
    u["news_pulled"] = np.isin(sym, sorted(pulled))
    # KH-06's F3 (reproduction only): any item in [prior pack session 16:00, 09:50), back-filled or not
    g6 = x[x.session_kh06 != ""].groupby(["symbol", "session_kh06"]).id.nunique()
    u["f3_n_kh06"] = g6.reindex(key).fillna(0).astype(int).to_numpy()
    u["f3_kh06"] = u.f3_n_kh06 > 0
    a = x[x.in_w10 & x.live].drop_duplicates(["symbol", "session", "id"]).sort_values(["ts_et", "id"])
    g = a.groupby(["symbol", "session"])
    agg = pd.DataFrame({"n_items": g.id.nunique(), "n_on": g.w_on.sum(), "n_pm": g.w_pm.sum(),
                        "n_open": g.w_open.sum(), "n_res": g.is_res.sum(), "hl_kind": g.kind_hl.first(),
                        "hl_first_ts": g.ts_et.min().dt.strftime("%Y-%m-%d %H:%M:%S"),
                        "hl_last_ts": g.ts_et.max().dt.strftime("%Y-%m-%d %H:%M:%S")})
    j = agg.reindex(key)
    for c in ("n_items", "n_on", "n_pm", "n_open", "n_res"):
        u[c] = j[c].fillna(0).astype(int).to_numpy()
    for c in ("hl_kind", "hl_first_ts", "hl_last_ts"):
        u[c] = j[c].fillna("").astype(str).to_numpy()
    u["hl_any"] = u.n_items > 0
    u["hl_strict"] = (u.n_on + u.n_pm) > 0
    u["hl_on"], u["hl_pm"], u["hl_open"] = u.n_on > 0, u.n_pm > 0, u.n_open > 0
    u["hl_n"] = np.minimum(u.n_items, 3)
    u["hl_res"] = u.n_res > 0
    u["hl_other"] = u.hl_any & ~u.hl_res
    # ---- H8 fresh and the shifted-day flag: the name's windows of the prior 5 GOOD sessions (from news alone) ----
    gpos = {s: i for i, s in enumerate(good)}
    have = set(agg.index)                                       # (symbol, session) with >= 1 live item in the window
    gi = np.array([gpos[s] for s in ses])
    prior = np.zeros(len(u), bool)
    for k in range(1, 6):
        sk = np.array([good[i - k] for i in gi])
        prior |= np.fromiter(((a_, b_) in have for a_, b_ in zip(sym, sk)), bool, len(u))
        if k == 5:
            s5 = sk
    first_live = DEV10[0]
    u["fresh_defined"] = u["shift5_defined"] = s5 >= first_live
    u["hl_fresh"] = u.hl_any & ~prior & u.fresh_defined
    u["hl_any_shift5"] = np.fromiter(((a_, b_) in have for a_, b_ in zip(sym, s5)), bool, len(u)) & u.shift5_defined
    u["session_shift5"] = s5
    return u


def movers_frame(u: pd.DataFrame) -> pd.DataFrame:
    out = []
    for target, cols in (("kh04_1500", {"u": ("rank_u", "mv_u_atr", "mv_u_pct", "mdec_u", "mext_u", "decpx_u", "extpx_u"),
                                        "d": ("rank_d", "mv_d_atr", "mv_d_pct", "mdec_d", "mext_d", "decpx_d", "extpx_d")}),
                         ("kh06_1530", {"u": ("up950_rank", "a950_mv_u_atr", "a950_mv_u_pct", "a950_mdec_u",
                                              "a950_mext_u", "a950_decpx_u", "a950_extpx_u"),
                                        "d": ("dn950_rank", "a950_mv_d_atr", "a950_mv_d_pct", "a950_mdec_d",
                                              "a950_mext_d", "a950_decpx_d", "a950_extpx_d")})):
        for s, side in (("u", "up"), ("d", "down")):
            r, mv, mp, md, me, dp, ep = cols[s]
            z = u[u[r].between(1, 25)]
            out.append(pd.DataFrame({"target": target, "block10": z.block10, "session": z.session, "symbol": z.symbol,
                                     "side": side, "rank": z[r], "move_atr": z[mv], "move_pct": z[mp], "m_dec": z[md],
                                     "m_ext": z[me], "dec_px": z[dp], "ext_px": z[ep], "atr14": z.atr14,
                                     "adv20": z.adv20, "kind": z.kind, "common": z.common, "n_E": z.n_E}))
    return pd.concat(out, ignore_index=True).sort_values(["target", "session", "side", "rank"]).reset_index(drop=True)


def stage_assemble(out: str) -> None:
    assets = K3.list_assets(out)
    st = B4.session_table(out, assets)
    assert_window(st.session)
    good = st[st.good].session.tolist()
    u = pd.read_parquet(os.path.join(out, "work", "u_all.parquet"))
    u = u[u.session >= REPRO].reset_index(drop=True)
    assert u.session.max() <= LAST_SESSION and set(u.block10) == {"repro1019", "dev", "purge", "holdout"}
    nw = load_news(out)
    pulled = set(json.load(open(os.path.join(out, "news_raw", "pulled_symbols.json"))))
    x = attach_news(nw, st)
    u = news_flags(u, x, good, pulled)
    live_ses = u.session >= DEV10[0]
    assert not u.loc[~live_ses, ["hl_any"]].to_numpy().any(), "a headline fact on a session that is not live-ingested"
    os.makedirs(os.path.join(out, "locked"), exist_ok=True)
    cols = [c for c in FEATS_BAR + FEATS_NEWS + ["session_shift5"] + LABELS]
    assert all(c in u.columns for c in cols), [c for c in cols if c not in u.columns]
    mv = movers_frame(u)
    files = {}
    for b, stem in (("dev", "universe10_dev"), ("purge", "universe10_purge"),
                    ("holdout", os.path.join("locked", "universe10_holdout")),
                    ("repro1019", os.path.join("locked", "universe10_repro1019"))):
        p = os.path.join(out, stem + ".parquet")
        u.loc[u.block10 == b, cols].to_parquet(p, index=False)
        files[stem + ".parquet"] = int((u.block10 == b).sum())
    for b, stem in (("dev", "movers10_dev"), ("holdout", os.path.join("locked", "movers10_holdout"))):
        mv[mv.block10 == b].to_parquet(os.path.join(out, stem + ".parquet"), index=False)
        files[stem + ".parquet"] = int((mv.block10 == b).sum())
    # ---- raw items: DEV = stamped before 2026-11-10 16:00 ET; locked = from then to 2026-12-23 09:50 ET ----
    nw["backfilled"] = (nw.ts_et.to_numpy() < LIVE_CUT) | nw.id.between(*BACKFILL_IDS).to_numpy()
    ncols = ["id", "created_at", "updated_at", "ts_et", "symbol", "n_symbols", "headline", "url", "source",
             "backfilled"]
    cut = np.datetime64(f"{DEV10[1]}T16:00:00")
    end = np.datetime64(f"{LAST_SESSION}T09:50:00")
    t = nw.ts_et.to_numpy()
    nw.loc[t < cut, ncols].to_parquet(os.path.join(out, "news10_dev.parquet"), index=False)
    nw.loc[(t >= cut) & (t < end), ncols].to_parquet(os.path.join(out, "locked", "news10_holdout.parquet"), index=False)
    files["news10_dev.parquet"] = int((t < cut).sum())
    files[os.path.join("locked", "news10_holdout.parquet")] = int(((t >= cut) & (t < end)).sum())
    # attached item rows (builder / check only)
    x.to_parquet(os.path.join(out, "work", "news_attached.parquet"), index=False)
    # ---- sessions.csv and counts (COUNTS only) ----
    ses, lo, lo06, hi = windows(st)
    st2 = st.copy()
    st2["block10"] = st2.session.map(block10)
    st2["w0_et"] = st2.session.map(dict(zip(ses, lo.astype(str))))
    st2["live_ingested"] = st2.good & (st2.session.map(dict(zip(ses, lo))) >= LIVE_CUT)
    g = u.groupby("session")
    per = pd.DataFrame({"n_E": g.size(), "n_y": g.y.sum(), "n_y1530": g.y1530.sum(), "n_hl_any": g.hl_any.sum(),
                        "n_hl_strict": g.hl_strict.sum(), "n_hl_res": g.hl_res.sum(), "n_f3_kh06": g.f3_kh06.sum(),
                        "n_not_pulled": g.news_pulled.apply(lambda v: int((~v).sum()))}).reset_index()
    st2 = st2.merge(per, on="session", how="left")
    st2.to_csv(os.path.join(out, "sessions.csv"), index=False)
    sc = st2[st2.block10.isin(["dev", "purge", "holdout"]) & st2.good]
    assert sc.live_ingested.all() and not bool(st2.loc[st2.session == REPRO, "live_ingested"].iloc[0])
    a = x[x.in_w10 & x.live & x.session.isin(set(sc.session))]
    ae = a.merge(u[["session", "symbol"]], on=["session", "symbol"])          # items on eligible name-sessions
    span44 = u.session >= REPRO
    cnt = {"files_rows": files,
           "sessions": {b: int(((st2.block10 == b) & st2.good).sum()) for b in ("repro1019", "dev", "purge", "holdout")},
           "live_ingested_sessions": int(st2.live_ingested.sum()),
           "not_good_sessions_in_span": st2.loc[(st2.session >= REPRO) & ~st2.good, ["session", "excluded"]].to_dict("records"),
           "rows": {b: int((u.block10 == b).sum()) for b in ("repro1019", "dev", "purge", "holdout")},
           "n_E_median": {b: float(per.n_E[per.session.map(block10) == b].median()) for b in ("dev", "holdout")},
           "n_E_min": {b: int(per.n_E[per.session.map(block10) == b].min()) for b in ("dev", "holdout")},
           "sessions_with_fewer_than_40_target_names": int((sc.n_y < 40).sum()),
           "target_names_min_max": [int(sc.n_y.min()), int(sc.n_y.max())],
           "target1530_names_min_max": [int(sc.n_y1530.min()), int(sc.n_y1530.max())],
           "label_1500_vs_1530_rows_that_differ": {b: int((u.y != u.y1530)[u.block10 == b].sum())
                                                   for b in ("dev", "purge", "holdout")},
           "f3_kh06_rows_44_sessions_from_2026-10-19": int(u.f3_kh06[span44].sum()),
           "kh06_count_same_44_sessions": 13570,
           "f3_kh06_rows_43_sessions_from_2026-10-20": int(u.f3_kh06[live_ses].sum()),
           "hl_any_rows_43_sessions": int(u.hl_any.sum()),
           "hl_any_minus_f3_kh06_by_session": {s: int(v) for s, v in
                                               (g.hl_any.sum() - g.f3_kh06.sum())[lambda z: z != 0].items()},
           "sessions_with_fewer_than_100_headline_names": int((sc.n_hl_any < 100).sum()),
           "headline_names_a_session_min_median_max": [int(sc.n_hl_any.min()), float(sc.n_hl_any.median()),
                                                       int(sc.n_hl_any.max())],
           "fact_rows": {b: {f: int(u.loc[u.block10 == b, f].sum()) for f in
                             ("hl_any", "hl_strict", "hl_on", "hl_pm", "hl_open", "hl_res", "hl_other", "hl_fresh",
                              "hl_any_shift5")} for b in ("dev", "purge", "holdout")},
           "hl_n_rows": {b: {str(k): int(v) for k, v in u.hl_n[u.block10 == b].value_counts().sort_index().items()}
                         for b in ("dev", "holdout")},
           "first_item_kind_rows": {b: {k: int(v) for k, v in
                                        u.hl_kind[(u.block10 == b) & u.hl_any].value_counts().items()}
                                    for b in ("dev", "holdout")},
           "fresh_defined_sessions": {b: int(u.session[(u.block10 == b) & u.fresh_defined].nunique())
                                      for b in ("dev", "holdout")},
           "rows_not_pulled": int((~u.news_pulled).sum()),
           "missing_fact_cells": {b: {f: int(u.loc[u.block10 == b, f"{f}_miss"].sum()) for f in BASE9}
                                  for b in ("dev", "holdout")},
           "flags_rows": {b: {f: int(u.loc[u.block10 == b, f].sum()) for f in
                              ("common", "class_known", "lev_inv", "etb", "hist_gap")} for b in ("dev", "holdout")},
           "next_label": {b: {"rows_next_in_block": int(u.next_in_block[u.block10 == b].sum()),
                              "of_them_eligible_next": int((u.next_in_block & u.elig_next)[u.block10 == b].sum())}
                          for b in ("dev", "holdout")},
           "news": {"items": int(nw.id.nunique()), "item_symbol_rows": int(len(nw)),
                    "first_stamp_et": str(nw.ts_et.min()), "last_stamp_et": str(nw.ts_et.max()),
                    "multi_symbol_items": int((nw.n_symbols > 1).sum()),
                    "updated_ne_created": int((nw.updated_at != nw.created_at).sum()),
                    "sources": {k: int(v) for k, v in nw.drop_duplicates("id").source.value_counts().items()},
                    "stamp_on_half_hour_grid_share": float(((nw.ts_et.dt.minute % 30) <= 5).mean()),
                    "items_in_backfill_id_block": int(nw.id.between(*BACKFILL_IDS).sum()),
                    "items_stamped_before_live_cut": int((nw.ts_et.to_numpy() < LIVE_CUT).sum()),
                    "symbols_pulled": len(pulled),
                    "attached_item_rows_43_sessions": int(len(a)),
                    "attached_item_rows_on_eligible_names": int(len(ae)),
                    "attached_ids_in_backfill_block": int(a.id.between(*BACKFILL_IDS).sum()),
                    "attached_earliest_stamp_et": str(a.ts_et.min()), "attached_latest_time_of_day": str(a.ts_et.dt.strftime("%H:%M:%S").max()),
                    "attached_by_subwindow_eligible": {"overnight": int(ae.w_on.sum()), "pre_market": int(ae.w_pm.sum()),
                                                       "first_20_min": int(ae.w_open.sum())},
                    "attached_0930_batch_stamped_0930_0935": int(((ae.ts_et.dt.hour == 9) & (ae.ts_et.dt.minute.between(30, 35))).sum()),
                    "results_items_eligible": int(ae.is_res.sum())}}
    feats = {"at_0950_bars": FEATS_BAR, "at_0950_news": FEATS_NEWS, "labels_NOT_known_at_0950": LABELS,
             "nine_facts": BASE9, "nine_percentiles": BPR, "match_bins": ["or20_q5", "gap_t3", "rvol_t3"],
             "kh06_match_bins": ["or20_q5", "atr_t3", "ladv_t3"]}
    uc = json.load(open(os.path.join(out, "work", "universe_counts.json")))
    json.dump({"note": "Educational only — not financial advice. COUNTS only; nothing scored.",
               "configurations_scored_so_far": 0, "feature_cols": feats, "counts": cnt,
               "universe": {k: uc[k] for k in uc if k != "break_list"},
               "news_pull": json.load(open(os.path.join(out, "meta", "news_pull.json")))},
              open(os.path.join(out, "build_counts.json"), "w"), indent=1, default=str)
    log("assemble: " + json.dumps({k: cnt[k] for k in ("sessions", "rows", "hl_any_rows_43_sessions",
                                                        "f3_kh06_rows_44_sessions_from_2026-10-19", "files_rows")}))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["list", "reduce", "universe", "news", "assemble"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--rpm", type=float, default=130.0)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "meta"), exist_ok=True)
    assert str(K3.LAST_DAY) == LAST_SESSION
    if a.stage == "list":
        K3.list_assets(a.out, refresh=True)
    elif a.stage == "reduce":
        assets = K3.list_assets(a.out)
        days = K3.pack_days(assets)
        i, n = map(int, a.shard.split("/"))
        days = [d for k, d in enumerate(days) if k % n == i]
        log(f"reduce: {len(days)} sessions (shard {a.shard})")
        for d in days:
            reduce_session(d, a.out, assets, a.force)
        log("reduce: shard finished")
    elif a.stage == "universe":
        stage_universe(a.out)
    elif a.stage == "news":
        stage_news(a.out, a.rpm)
    else:
        stage_assemble(a.out)


if __name__ == "__main__":
    main()
