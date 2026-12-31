# Educational only — not financial advice
"""KH-05 freeze + holdout scorer (own code; does not import the analysts' scripts).

Source of every number: a bar study on 2-year history bars (DEV; first 88 HOLDOUT sessions) and Live session bars
(last 53 HOLDOUT sessions). Not Live trades, not a 2-year backtest. Trade-form rows (DEV only, reconciliation):
engine label "KH-04 bar-return event study with costs", 12:01 entry (the builder's columns; no simulator here).

  --mode dev      opens ONLY universe12_dev / aftlist_dev / daylist_dev. Reproduces the registered DEV numbers
                  (rankers fitted on DEV-fit, scored on DEV-score), refits the HOLDOUT rankers on all 280 DEV
                  sessions and writes them (frozen/ranker_coefs.json), writes the DEV column of every row the
                  holdout pass will print (frozen/dev_scores.csv, frozen/dev_per_session.csv). The holdout-only
                  rows (tiers, earnings, stored catalogue) are executed on DEV rows as a code-path check only;
                  their numbers are neither printed nor written.
  --mode holdout  opens *_holdout.parquet ONCE (refuses if holdout/holdout_scores.csv exists), scores the same
                  rows with the frozen coefficients (fits nothing; never loads a trade-R column), writes
                  holdout/ tables and holdout/verdict.json.

Run: /home/user/kh05-scratch/venv/bin/python code/freeze_holdout.py --mode dev|holdout
"""
import argparse, csv, hashlib, json, math, os, sys, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(RUN, "..", "..", "..", ".."))
DATA = "/home/user/kh05-scratch"
DISC = "# Educational only — not financial advice\n"
F9 = ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "rvol20", "fo20"]
F12 = ["rng_am", "rrng_am", "rng_60", "rng_30", "rvol_am", "rvol_60", "vshare_60", "mv_open", "mv_950", "mv_pc",
       "dist_ext", "vwap_dist"]
FEATS = {"R1200": F9 + F12, "R950": F9, "BCLK": ["atr_pct", "rr5", "ladv"]}
# ranker sets: name -> (target, row filter, rankers)
RSETS = {"main": ("y", None, ["R1200", "R950", "BCLK"]),
         "pct": ("y_pct", None, ["R1200", "R950"]),
         "nolev": ("y", "nolev", ["R1200", "R950"])}
DEV_T = math.sqrt(2 * math.log(49))   # 2.79
HOLD_T = math.sqrt(2 * math.log(8))   # 2.04
FROZEN_B1_DEV_SIGN = -1               # reversal; asserted against the DEV mean in --mode dev
BOOLS = ["y", "y_up", "y_dn", "y_pct", "fresh", "carried", "am_y", "lev", "fomc", "etb", "ssr12", "validcl",
         "earn_win", "hist_gap", "class_known"]
BASE_COLS = (["session", "symbol", "gidx", "split", "dev_part", "tier", "n_E12", "atr14", "adv20", "side12",
              "rng_am_q5", "atr_t3", "m_e", "p_e", "adjcl", "rawcl", "aft_mv_u_atr", "aft_mv_d_atr", "aft_extpx_u",
              "aft_extpx_d", "cost_lr8_bp", "cost_strict_bp", "cost_quote_bp", "cost_lr8_R", "cost_strict_R",
              "cost_quote_R", "hs_x_bp"] + BOOLS + F9 + F12 + [f + "_pr" for f in F9 + F12])
TRADE_COLS = [f"{d}_{k}" for d in ("tl", "ts") for k in ("valid", "gross_R", "R_lr8", "R_strict", "R_quote")]


# ----------------------------------------------------------------------------------------------- statistics
def day_t(x):  # same formula as mcf/analytics/robust.py day_t
    x = np.asarray(x, float); n = len(x)
    if n <= 2:
        return 0.0
    sd = x.std(ddof=1)
    return 0.0 if not sd > 0 else float(x.mean() / (sd / math.sqrt(n)))


def nw_t(x, L=5):  # carry t: Newey-West (Bartlett), 5 session lags, sessions in date order
    x = np.asarray(x, float); n = len(x)
    if n <= L + 2:
        return 0.0
    e = x - x.mean(); v = (e @ e) / n
    for l in range(1, L + 1):
        v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / math.sqrt(v / n)) if v > 0 else 0.0


def sstat(row, per_session, n=None, **extra):
    """Registered basis: one value a session, then the mean over sessions. 'Without best day' drops the HIGHEST
    session value(s) (PREREG section 6). For two-sided rows the sign-aware version (drops the day that helps the
    sign of the mean most) is printed beside it as wo_best_sa / wo_top2_sa."""
    v = pd.Series(per_session).dropna().astype(float).sort_index()
    out = dict(row=row, n=None if n is None else int(n), sessions=int(len(v)))
    if len(v) < 3:
        out.update(extra); return out
    s = np.sort(v.values)[::-1]; tot = s.sum(); avg = float(s.mean())
    sg = 1.0 if avg >= 0 else -1.0
    o = np.sort(sg * v.values)[::-1]
    out.update(avg=avg, wo_best=float(s[1:].mean()), wo_top2=float(s[2:].mean()),
               best_share=float(s[0] / tot) if tot > 0 else np.nan, day_t=day_t(v.values), carry_t=nw_t(v.values),
               pos_days=float((v > 0).mean()), wo_best_sa=float(sg * o[1:].mean()), wo_top2_sa=float(sg * o[2:].mean()),
               best_share_sa=float(o[0] / o.sum()) if o.sum() > 0 else np.nan)
    out.update(extra)
    return out


def estat(row, df, col, **extra):
    d = df[["session", col]].dropna()
    st = sstat(row, d.groupby("session")[col].mean(), n=len(d), **extra)
    st["event_avg"] = float(d[col].mean()) if len(d) else np.nan
    return st


# ----------------------------------------------------------------------------------------------- rankers
def fit_coefs(df, name, ycol):
    from sklearn.linear_model import LogisticRegression
    cols = [c + "_pr" for c in FEATS[name]]
    m = LogisticRegression(C=1.0, max_iter=2000, tol=1e-8)  # plain L2, C = 1.0, no search, no re-weighting
    m.fit(df[cols].values.astype(float), df[ycol].values.astype(int))
    return dict(intercept=float(m.intercept_[0]), coef={c: float(v) for c, v in zip(cols, m.coef_[0])},
                rows=int(len(df)), sessions=int(df.session.nunique()), positives=int(df[ycol].sum()))


def rset_rows(df, name):
    return df[~df.lev] if RSETS[name][1] == "nolev" else df


def fit_all(df):
    return {name: {k: fit_coefs(rset_rows(df, name), k, ycol) for k in kinds}
            for name, (ycol, _, kinds) in RSETS.items()}


def score_with(df, cf):
    cols = list(cf["coef"].keys())
    return df[cols].values.astype(float) @ np.array([cf["coef"][c] for c in cols]) + cf["intercept"]


def rank_in_session(df, score):
    """0-based rank within the session, highest score first, ties A-Z."""
    t = pd.DataFrame({"session": df.session.values, "symbol": df.symbol.values, "s": np.asarray(score, float)},
                     index=df.index)
    t = t.sort_values(["session", "s", "symbol"], ascending=[True, False, True], kind="mergesort")
    return t.groupby("session").cumcount().reindex(df.index)


def recall(df, rk, k, ycol="y", within=None):
    yy = df[ycol].astype(float)
    if within is not None:
        yy = yy * df[within].astype(float)
    tot = yy.groupby(df.session).sum()
    hit = yy[df[rk] < k].groupby(df.session[df[rk] < k]).sum().reindex(tot.index).fillna(0.0)
    return 100.0 * hit / tot.where(tot > 0), hit, tot


def prep(u):
    u = u.copy()
    u["session"] = u.session.astype(str)
    for c in BOOLS:
        u[c] = u[c].fillna(False).astype(bool)
    return u.sort_values(["session", "symbol"]).reset_index(drop=True)


# ----------------------------------------------------------------------------------------------- lane B events
def match_events(sc, top, excl=None):
    """PREREG section 6. Events = top-50 rows with entry, CLOSE exit and a non-zero side. Pool = rows of the same
    session outside the top 50 with entry and CLOSE exit, same rng_am quintile and atr_pct tercile; the 5 nearest by
    |mv_950 difference| (ties A-Z); fewer than 5 -> all; none -> dropped. The control takes the EVENT's side."""
    n = len(sc)
    valid = sc.validcl.to_numpy(bool) & (sc.p_e.to_numpy(float) > 0)
    if excl is not None:
        valid = valid & ~excl
    side = sc.side12.to_numpy(float)
    is_ev = top & valid & (side != 0)
    mv = sc.mv_950.to_numpy(float); adj = sc.adjcl.to_numpy(float); raw = sc.rawcl.to_numpy(float)
    sym = sc.symbol.to_numpy().astype(str)
    cell = sc.gidx.to_numpy().astype(np.int64) * 100 + sc.rng_am_q5.to_numpy().astype(np.int64) * 10 \
        + sc.atr_t3.to_numpy().astype(np.int64)
    nc = np.zeros(n, int); ca = np.full(n, np.nan); cr = np.full(n, np.nan); cpos = np.full(n, np.nan)
    for _, ix in pd.Series(np.arange(n)).groupby(cell).indices.items():
        ev = ix[is_ev[ix]]; pool = ix[valid[ix] & ~top[ix]]
        if not len(ev) or not len(pool):
            continue
        pool = pool[np.argsort(sym[pool], kind="stable")]
        D = np.abs(mv[ev][:, None] - mv[pool][None, :])
        order = np.argsort(D, axis=1, kind="stable")[:, :5]
        ok = np.isfinite(np.take_along_axis(D, order, axis=1))
        k = ok.sum(axis=1)
        nc[ev] = k
        with np.errstate(all="ignore"):
            ca[ev] = np.where(ok, adj[pool][order], 0.0).sum(axis=1) / k
            cr[ev] = np.where(ok, raw[pool][order], 0.0).sum(axis=1) / k
            cpos[ev] = np.where(ok, (side[ev][:, None] * adj[pool][order]) > 0, False).sum(axis=1) / k
    T = top
    p_e_ok = sc.p_e.to_numpy(float) > 0
    funnel = dict(top50_rows=int(T.sum()), dropped_no_entry=int((T & ~p_e_ok).sum()),
                  dropped_zero_side=int((T & p_e_ok & (side == 0)).sum()),
                  dropped_no_exit=int((T & p_e_ok & (side != 0) & ~sc.validcl.to_numpy(bool)).sum()),
                  events_before_match=int(is_ev.sum()), unmatched=int((is_ev & (nc == 0)).sum()))
    funnel["dropped_share"] = 1 - funnel["events_before_match"] / max(1, funnel["top50_rows"]) if excl is None else None
    funnel["unmatched_share"] = funnel["unmatched"] / max(1, funnel["events_before_match"])
    ev = sc[is_ev & (nc > 0)].copy()
    g = (is_ev & (nc > 0))
    ev["own_adj"] = side[g] * adj[g]; ev["own_raw"] = side[g] * raw[g]
    ev["ctl_adj"] = side[g] * ca[g]; ev["ctl_raw"] = side[g] * cr[g]
    ev["e"] = ev.own_adj - ev.ctl_adj
    ev["pos"] = 100.0 * (ev.own_adj > 0); ev["ctl_pos"] = 100.0 * cpos[g]
    funnel["events"] = int(len(ev)); funnel["sessions"] = int(ev.session.nunique())
    funnel["entries_before_1201"] = int((ev.m_e < 151).sum())
    return ev, funnel


# ----------------------------------------------------------------------------------------------- stored catalogue
def stored_rows():
    """Rows of research/bdi/moves/moves.csv to 2026-12-23, sets `all` and `lite-1m`, decided at or after 12:00."""
    rows = []
    with open(os.path.join(ROOT, "research", "bdi", "moves", "moves.csv"), newline="") as f:
        rd = csv.reader(f); hd = next(rd)
        ix = {k: hd.index(k) for k in ("date", "side", "symbol", "decision", "set")}
        for ln in rd:
            if ln[ix["date"]] > "2026-12-23":
                continue
            rows.append({k: ln[i] for k, i in ix.items()})
    mv = pd.DataFrame(rows)
    return mv[mv["set"].isin(["all", "lite-1m"]) & (mv.decision >= "12:00")]


def da16(df, mv):
    key = df.set_index(["session", "symbol"])[["rk_R1200", "rk_R950", "rk_BMOV"]]
    mv = mv[mv.date.isin(set(df.session.unique()))]
    j = mv.join(key, on=["date", "symbol"])
    out = {}
    for nm in ("R1200", "R950", "BMOV"):
        j["hit_" + nm] = 100.0 * (j["rk_" + nm] < 50).astype(float)   # a name outside E12 counts as a miss
    j["d"] = j.hit_R1200 - j.hit_R950
    j = j.rename(columns={"date": "session"})
    return j


# ----------------------------------------------------------------------------------------------- the scorer
def score_block(df, C, block, lists=None, stored=None, holdout_only=True):
    """Every row the holdout pass prints. df = the scored rows (DEV-score with DEV-fit coefficients, or HOLDOUT
    with the frozen ones). Returns rows, per-session table, funnel."""
    rows, PER = [], {}

    def add(st, cell, kind, **kw):
        st.update(cell=cell, kind=kind, block=block, **kw); rows.append(st); return st

    for nm in ("R1200", "R950", "BCLK"):
        df["rk_" + nm] = rank_in_session(df, score_with(df, C["main"][nm]))
    df["rk_BMOV"] = rank_in_session(df, df.rng_am.values.astype(float))
    for nm in ("R1200", "R950"):
        df["rkp_" + nm] = rank_in_session(df, score_with(df, C["pct"][nm]))
    nrow = len(df)
    g = df.groupby("session")
    nE = g.size(); movers = g.y.sum()
    rnd = 100.0 * 50 / nE
    R = {nm: recall(df, "rk_" + nm, 50)[0] for nm in ("R1200", "R950", "BCLK", "BMOV")}

    def gated(cell, label, d, lhs, rhs, floor, n=nrow, **kw):
        st = add(sstat(label, d, n, lhs=float(lhs.reindex(d.dropna().index).mean()),
                       rhs=float(rhs.reindex(d.dropna().index).mean()), size_floor=floor), cell, "gated", **kw)
        PER[cell] = d
        return st

    # ---- lane A gated cells
    gated("A1", "A1 P0-WHO recall@50 R1200 − R950, target y (points)", R["R1200"] - R["R950"], R["R1200"], R["R950"], 2.0)
    gated("A2", "A2 recall@50 R1200 − BMOV, already moving (points)", R["R1200"] - R["BMOV"], R["R1200"], R["BMOV"], 1.0)
    gated("A3", "A3 recall@50 R1200 − BCLK, clock-and-ATR (points)", R["R1200"] - R["BCLK"], R["R1200"], R["BCLK"], 2.0)
    p12, p95 = recall(df, "rkp_R1200", 50, "y_pct")[0], recall(df, "rkp_R950", 50, "y_pct")[0]
    gated("A4", "A4 recall@50 R1200 − R950, % label, both refitted on y_pct (points)", p12 - p95, p12, p95, 0.0)
    f12, _, ftot = recall(df, "rk_R1200", 50, within="fresh"); f95 = recall(df, "rk_R950", 50, within="fresh")[0]
    ok5 = ftot >= 5
    gated("A5", "A5 recall@50 over FRESH movers, R1200 − R950 (points; sessions with >= 5 fresh movers)",
          (f12 - f95)[ok5], f12, f95, 0.0, sessions_ge5_fresh=int(ok5.sum()), fresh_movers=int(df.fresh.sum()))

    # ---- DA1 / K1 / K2 levels
    for K in (50, 100, 200):
        for nm in ("R1200", "R950", "BMOV", "BCLK"):
            r, hit, _ = recall(df, "rk_" + nm, K)
            add(sstat(f"K1 recall@{K} {nm} (% of the afternoon list)", r, nrow, movers_flagged_a_session=float(hit.mean()),
                      movers_a_session=float(movers.mean()), random_level=float((100.0 * K / nE).mean())),
                f"K1-{nm}@{K}", "level")
            if K == 50:
                add(sstat(f"K2 precision@50 {nm} (%)", 100.0 * hit / 50, nrow, base_rate=float((100.0 * movers / nE).mean())),
                    f"K2-{nm}", "level")
                PER[f"recall50_{nm}"] = r
    add(sstat("DA1 recall@50 R1200 − random (points)", R["R1200"] - rnd, nrow, lhs=float(R["R1200"].mean()), rhs=float(rnd.mean())),
        "DA1-random", "descriptive")
    for K in (25, 100, 200):
        a_, b_ = recall(df, "rk_R1200", K)[0], recall(df, "rk_R950", K)[0]
        add(sstat(f"DA2 A1 at recall@{K} (points)", a_ - b_, nrow, lhs=float(a_.mean()), rhs=float(b_.mean())), f"DA2@{K}", "descriptive")

    # ---- DA6 carried vs fresh
    mvr = df[df.y].groupby("session")
    sh_f = 100.0 * mvr.fresh.mean()
    add(sstat("DA6 share of the afternoon 50 that are FRESH names (%)", sh_f, int(df.y.sum()),
              fresh_a_session=float(mvr.fresh.sum().mean()), carried_a_session=float(mvr.carried.sum().mean())), "DA6-fresh-share", "level")
    PER["fresh_share"] = sh_f; PER["fresh_movers"] = ftot; PER["movers"] = movers; PER["n_E12"] = nE
    c12 = recall(df, "rk_R1200", 50, within="carried")[0]; c95 = recall(df, "rk_R950", 50, within="carried")[0]
    cmv = recall(df, "rk_BMOV", 50, within="carried")[0]; fmv = recall(df, "rk_BMOV", 50, within="fresh")[0]
    add(sstat("DA6 recall@50 over CARRIED movers, R1200 − R950 (points)", c12 - c95, int(df.carried.sum()),
              lhs=float(c12.mean()), rhs=float(c95.mean()), bmov_level=float(cmv.mean())), "DA6-carried", "descriptive")
    add(sstat("DA6 recall@50 over FRESH movers, R1200 − BMOV (points)", (f12 - fmv)[ok5], int(df.fresh.sum()),
              lhs=float(f12[ok5].mean()), rhs=float(fmv[ok5].mean())), "DA6-fresh-vs-bmov", "descriptive")
    p_am = 100 * df[df.am_y].groupby("session").y.mean(); p_ot = 100 * df[~df.am_y].groupby("session").y.mean()
    add(sstat("DA6 P(y | on the morning list) − P(y | not on it) (points)", p_am - p_ot, int(df.am_y.sum()),
              lhs=float(p_am.mean()), rhs=float(p_ot.mean())), "DA6-am-members", "descriptive")
    t50 = df[df.rk_R1200 < 50].groupby("session")
    add(sstat("DA6 share of the top 50 of R1200 already on the morning list (%)", 100.0 * t50.am_y.mean(), None), "DA6-top50-am", "level")

    # ---- DA7 the afternoon list inside the whole day
    if lists is not None:
        al, dl = lists
        ss = set(df.session.unique())
        al = al[al.top25.astype(bool) & al.session.astype(str).isin(ss)]; dl = dl[dl.top25.astype(bool) & dl.session.astype(str).isin(ss)]
        on_day = 100.0 * ((al.wd_rank >= 1) & (al.wd_rank <= 25)).groupby(al.session).mean()
        early = 100.0 * (al.m_dec < 270).groupby(al.session).mean()
        add(sstat("DA7 share of the afternoon 50 on the whole-day top 25 of the same side (%)", on_day, len(al),
                  aft_median_move_atr=float(al.groupby("session").move_atr.median().mean()),
                  day_median_move_atr=float(dl.groupby("session").move_atr.median().mean()),
                  aft_median_move_pct=float(100 * al.groupby("session").move_pct.median().mean()),
                  day_median_move_pct=float(100 * dl.groupby("session").move_pct.median().mean()),
                  day_list_decided_from_1200_pct=float(100.0 * (dl.m_dec >= 150).groupby(dl.session).mean().mean())), "DA7-on-day", "level")
        add(sstat("DA7 share of afternoon-list moves decided 12:00-13:55 (%)", early, len(al)), "DA7-early", "level")

    # ---- DA8 FOMC
    fm = df.drop_duplicates("session").set_index("session").fomc
    a1 = R["R1200"] - R["R950"]
    for lab, msk in (("FOMC sessions", fm), ("other sessions", ~fm)):
        m_ = msk.reindex(a1.index).values
        add(sstat(f"DA8 A1 on {lab} (points)", a1[m_], None, lhs=float(R["R1200"][m_].mean()) if m_.any() else np.nan,
                  rhs=float(R["R950"][m_].mean()) if m_.any() else np.nan), "DA8-" + lab.split()[0], "descriptive")

    # ---- DA9 without leveraged / inverse funds (rows removed, percentiles unchanged, rankers of the nolev set)
    nl = df[~df.lev].copy()
    for nm in ("R1200", "R950"):
        nl["rk_" + nm] = rank_in_session(nl, score_with(nl, C["nolev"][nm]))
    nl["rk_BMOV"] = rank_in_session(nl, nl.rng_am.values.astype(float))
    n12, n95, nmv = (recall(nl, "rk_" + k, 50)[0] for k in ("R1200", "R950", "BMOV"))
    add(sstat("DA9 A1 without leveraged / inverse funds (points)", n12 - n95, len(nl), lhs=float(n12.mean()), rhs=float(n95.mean()),
              lev_rows=int(df.lev.sum()), lev_movers=int((df.lev & df.y).sum())), "DA9-A1", "condition")
    add(sstat("DA9 A2 without leveraged / inverse funds (points)", n12 - nmv, len(nl), lhs=float(n12.mean()), rhs=float(nmv.mean())),
        "DA9-A2", "descriptive")
    PER["DA9_A1"] = n12 - n95

    # ---- lane B
    top = (df.rk_R1200 < 50).to_numpy()
    ev, funnel = match_events(df, top)
    b1 = add(estat("B1 P0-WAY top 50 of R1200, 12:01 open to CLOSE, excess e over 5 matched controls (ATR; + = continuation)",
                   ev, "e", size_floor=0.05), "B1", "gated")
    b1["avg_R"] = b1.get("avg", np.nan) * 4
    PER["B1"] = ev.groupby("session").e.mean(); PER["B1_events"] = ev.groupby("session").size()
    PER["B1_own_adj"] = ev.groupby("session").own_adj.mean(); PER["B1_own_raw"] = ev.groupby("session").own_raw.mean()
    add(estat("DB3 event's own SPY-hedged move to CLOSE, no control (ATR)", ev, "own_adj"), "DB3-own-hedged", "condition")
    add(estat("DB3 event's own raw move to CLOSE, no control (ATR)", ev, "own_raw"), "DB3-own-raw", "condition")
    add(estat("DB3 beside: controls' hedged move on the event's side (ATR)", ev, "ctl_adj"), "DB3-control", "descriptive")
    ev["pos_m50"] = ev.pos - 50.0; ev["pos_m_ctl"] = ev.pos - ev.ctl_pos
    add(estat("DB1 continuation share (hedged move > 0) − 50% (points)", ev, "pos_m50", level=float(ev.groupby("session").pos.mean().mean())),
        "DB1-vs50", "descriptive")
    add(estat("DB1 continuation share − control share (points)", ev, "pos_m_ctl", level=float(ev.groupby("session").ctl_pos.mean().mean())),
        "DB1-vs-control", "descriptive")
    for lab, s_ in (("morning up", 1), ("morning down", -1)):
        add(estat(f"DB6 {lab} events, excess e (ATR)", ev[ev.side12 == s_], "e"), "DB6-" + lab.split()[1], "descriptive")
    ev7, _ = match_events(df, top & ~df.lev.to_numpy(), excl=df.lev.to_numpy())
    add(estat("DB7 B1 without leveraged / inverse funds, events and control pool (ATR)", ev7, "e"), "DB7", "descriptive")
    for lab, m_ in (("FOMC sessions", ev.fomc), ("other sessions", ~ev.fomc)):
        add(estat(f"DB8 B1 on {lab} (ATR)", ev[m_], "e"), "DB8-" + lab.split()[0], "descriptive")

    # ---- K3 side of flagged movers
    mm = df[df.y & (df.side12 != 0)].copy()
    both = mm.y_up & mm.y_dn
    ls = np.where(both, np.where(mm.aft_mv_u_atr.fillna(-1) >= mm.aft_mv_d_atr.fillna(-1), 1, -1), np.where(mm.y_up, 1, -1))
    mm["same"] = 100.0 * (ls == mm.side12)
    fl = mm[mm.rk_R1200 < 50].groupby("session").same.mean(); un = mm[mm.rk_R1200 >= 50].groupby("session").same.mean()
    add(sstat("K3 flagged movers: afternoon list side = morning side, − 50% (points)", fl - 50.0, int((mm.rk_R1200 < 50).sum()),
              level=float(fl.mean()), unflagged_level=float(un.mean())), "K3", "descriptive")

    # ---- K4 what is left to take (conditions on the outcome: size of the prize, not a trade result)
    fmv_ = df[df.y & (df.rk_R1200 < 50) & (df.p_e > 0)]
    parts = []
    for s_, sg, yc in (("u", 1, "y_up"), ("d", -1, "y_dn")):
        d = fmv_[fmv_[yc]]
        parts.append(pd.DataFrame({"session": d.session, "left_atr": sg * (d[f"aft_extpx_{s_}"] - d.p_e) / d.atr14,
                                   "left_pct": 100.0 * sg * (d[f"aft_extpx_{s_}"] - d.p_e) / d.p_e,
                                   "c_lr8": d.cost_lr8_R, "c_strict": d.cost_strict_R, "c_quote": d.cost_quote_R}))
    lm = pd.concat(parts)
    add(sstat("K4 flagged movers: 12:01 open to the best price of the list move, per-session median (ATR; hindsight)",
              lm.groupby("session").left_atr.median(), len(lm), median_left_atr=float(lm.left_atr.median()),
              median_left_R=float(4 * lm.left_atr.median()), median_left_pct=float(lm.left_pct.median()),
              median_cost_lr8_R=float(lm.c_lr8.median()), median_cost_strict_R=float(lm.c_strict.median()),
              median_cost_quote_R=float(lm.c_quote.median())), "K4", "level")

    # ---- K5 tradability of the top 50 vs all of E12
    scv = df[df.p_e > 0]
    tp = scv[scv.rk_R1200 < 50]
    for col, lab, scale in (("cost_lr8_bp", "LR8 cost (bp, round trip)", 1), ("cost_strict_bp", "LR8-strict cost (bp)", 1),
                            ("cost_quote_bp", "at-the-quote cost (bp; 11:21 half-spread table extrapolated)", 1),
                            ("cost_lr8_R", "LR8 cost (R)", 1), ("cost_strict_R", "LR8-strict cost (R)", 1),
                            ("cost_quote_R", "at-the-quote cost (R)", 1), ("ssr12", "short-sale-restricted proxy ssr12 (%)", 100),
                            ("etb", "easy to borrow (%)", 100), ("lev", "leveraged / inverse fund (%)", 100),
                            ("p_e", "entry price ($)", 1), ("adv20", "ADV20 ($M, minute-built)", 1e-6)):
        a_ = tp[col].astype(float) * scale; b_ = scv[col].astype(float) * scale
        add(sstat(f"K5 {lab}: top 50 − all E12 (per-session means)", a_.groupby(tp.session).mean() - b_.groupby(scv.session).mean(), len(tp),
                  top50_mean=float(a_.mean()), all_mean=float(b_.mean()), top50_median=float(a_.median()), all_median=float(b_.median())),
            "K5-" + col, "level")

    # ---- DEV only: trade forms, for the reconciliation with analyst C (never run on the holdout)
    if block == "dev" and "tl_R_strict" in df.columns:
        ok_short = ev.etb & ~ev.ssr12
        for form, sg in (("T-CONT", 1), ("T-REV", -1)):
            lng = (ev.side12 * sg) == 1
            for k, cl in (("gross_R", "before costs"), ("R_lr8", "LR8"), ("R_strict", "LR8-strict"), ("R_quote", "at the quote")):
                ev["_r"] = np.where(lng, ev["tl_" + k], ev["ts_" + k]).astype(float)
                d = ev[lng | ok_short]
                st = estat(f"{form} long + short (easy to borrow, not restricted), {cl} (R)", d, "_r")
                tot = d.groupby("session")._r.sum().sort_values(ascending=False); cnt = d.groupby("session")._r.count().reindex(tot.index)
                st["trade_wo_best"] = float(tot.iloc[1:].sum() / cnt.iloc[1:].sum()); st["trade_wo_top2"] = float(tot.iloc[2:].sum() / cnt.iloc[2:].sum())
                add(st, f"{form}-{k}", "dev-only trade form")

    # ---- holdout-pass rows: tiers (DA11, DB9), earnings (DA15), stored catalogue (DA16)
    hrows = []
    if holdout_only:
        tr = df.drop_duplicates("session").set_index("session").tier
        for tier, lab in (("2y", "2-year history bars"), ("live", "Live session bars")):
            m_ = (tr == tier)
            for cell, d in (("A1", R["R1200"] - R["R950"]), ("A2", R["R1200"] - R["BMOV"]), ("A3", R["R1200"] - R["BCLK"]),
                            ("A4", p12 - p95), ("A5", (f12 - f95)[ok5])):
                x = d[m_.reindex(d.index).values]
                hrows.append(dict(sstat(f"DA11 {cell} on {lab}", x, None), cell=f"DA11-{cell}-{tier}", kind="condition" if cell == "A1" else "descriptive", block=block))
            for nm in ("R1200", "R950", "BMOV"):
                x = R[nm][m_.reindex(R[nm].index).values]
                hrows.append(dict(sstat(f"DA11 level recall@50 {nm} on {lab} (%)", x, None), cell=f"DA11-level-{nm}-{tier}", kind="level", block=block))
            hrows.append(dict(estat(f"DB9 B1 on {lab} (ATR)", ev[ev.tier == tier], "e"), cell=f"DB9-{tier}", kind="condition", block=block))
        for lab, col in (("inside an earnings window", "earn_in"), ("outside an earnings window", "earn_out")):
            df[col] = df.earn_win if col == "earn_in" else ~df.earn_win
            e12, _, et = recall(df, "rk_R1200", 50, within=col); e95 = recall(df, "rk_R950", 50, within=col)[0]
            okk = et >= 1
            hits12 = (df.y & df[col] & (df.rk_R1200 < 50)).sum(); hits95 = (df.y & df[col] & (df.rk_R950 < 50)).sum(); tot_ = (df.y & df[col]).sum()
            hrows.append(dict(sstat(f"DA15 A1 over movers {lab} (points; sessions with >= 1 such mover)", (e12 - e95)[okk], int(df[col].sum()),
                                    lhs=float(e12[okk].mean()) if okk.any() else np.nan, rhs=float(e95[okk].mean()) if okk.any() else np.nan,
                                    movers=int(tot_), pooled_recall_R1200=float(100 * hits12 / max(1, tot_)),
                                    pooled_recall_R950=float(100 * hits95 / max(1, tot_)),
                                    p_y=float(100 * (df.y & df[col]).sum() / max(1, df[col].sum()))),
                              cell="DA15-" + col, kind="descriptive", block=block))
        if stored is not None:
            j = da16(df, stored)
            if len(j):
                per = j.groupby("session")[["hit_R1200", "hit_R950", "hit_BMOV", "d"]].mean()
                hrows.append(dict(sstat("DA16 stored Live Move Hunt catalogue rows decided at or after 12:00 (sets all + lite-1m): "
                                        "share in the top 50 of R1200 − share in the top 50 of R950 (points)", per.d, len(j),
                                        lhs=float(per.hit_R1200.mean()), rhs=float(per.hit_R950.mean()), bmov_level=float(per.hit_BMOV.mean()),
                                        pooled_R1200=float(j.hit_R1200.mean()), pooled_R950=float(j.hit_R950.mean()),
                                        pooled_BMOV=float(j.hit_BMOV.mean()), stored_rows_in_E12=int(j.rk_R1200.notna().sum())),
                                  cell="DA16", kind="descriptive", block=block))
    per = pd.DataFrame(PER)
    per.index.name = "session"
    return rows, hrows, per, funnel


def write_csv(rows, path):
    t = pd.DataFrame(rows)
    first = ["cell", "kind", "block", "row", "n", "sessions", "lhs", "rhs", "avg", "wo_best", "wo_top2", "best_share", "day_t",
             "carry_t", "pos_days", "wo_best_sa", "wo_top2_sa", "best_share_sa", "event_avg", "size_floor"]
    t = t[[c for c in first if c in t.columns] + [c for c in t.columns if c not in first]]
    with open(path, "w") as f:
        f.write(DISC); t.to_csv(f, index=False, float_format="%.5f")
    return t


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def show(t):
    pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 95); pd.set_option("display.max_rows", 300)
    cols = [c for c in ["cell", "row", "n", "sessions", "lhs", "rhs", "avg", "wo_best", "wo_top2", "best_share", "day_t", "carry_t", "pos_days"] if c in t.columns]
    print(t[cols].round(4).to_string(index=False))


# ----------------------------------------------------------------------------------------------- modes
def mode_dev():
    os.makedirs(os.path.join(RUN, "frozen"), exist_ok=True)
    f = os.path.join(DATA, "universe12_dev.parquet")
    u = prep(pd.read_parquet(f, columns=BASE_COLS + TRADE_COLS))
    assert set(u.split.unique()) == {"dev"} and u.session.min() >= "2025-04-07" and u.session.max() <= "2026-05-21"
    assert u.session.nunique() == 280
    fit, sc = u[u.dev_part == "fit"], u[u.dev_part == "score"].copy().reset_index(drop=True)
    assert fit.session.nunique() == 100 and sc.session.nunique() == 175 and fit.session.max() < "2025-09-02"
    lists = (pd.read_parquet(os.path.join(DATA, "aftlist_dev.parquet")), pd.read_parquet(os.path.join(DATA, "daylist_dev.parquet")))
    C_dev = fit_all(fit)
    # code-path check of the holdout-only rows on DEV rows with fake stored rows; numbers discarded unseen
    fake = sc[sc.y_up & (sc.session >= "2026-05-01")][["session", "symbol"]].rename(columns={"session": "date"}).assign(side="long", decision="12:30", set="all")
    rows, hrows, per, funnel = score_block(sc, C_dev, "dev", lists, stored=fake, holdout_only=True)
    assert len(hrows) >= 2 * 9 + 2 + 1, len(hrows)
    del hrows
    t = write_csv(rows, os.path.join(RUN, "frozen", "dev_scores.csv"))
    with open(os.path.join(RUN, "frozen", "dev_per_session.csv"), "w") as fh:
        fh.write(DISC); per.to_csv(fh, float_format="%.5f")
    b1 = t[t.cell == "B1"].iloc[0]
    assert np.sign(b1.avg) == FROZEN_B1_DEV_SIGN, "B1 DEV sign differs from the frozen constant"
    C_all = fit_all(u)
    out = {"note": "Educational only — not financial advice. Logistic regression, L2, C = 1.0, on per-session percentile "
                   "features (<f>_pr among E12(s)). dev_fit = fitted on DEV-fit (100 sessions), used for the DEV column. "
                   "holdout = fitted on all 280 DEV sessions (2025-04-07..2026-05-21), used for the single holdout pass.",
           "dev_fit": C_dev, "holdout": C_all, "b1_dev_sign": FROZEN_B1_DEV_SIGN, "c1_direction": "T-REV",
           "c1_scored_on_holdout": False,
           "data": {"universe12_dev.parquet": sha(f)[:12]}}
    p = os.path.join(RUN, "frozen", "ranker_coefs.json")
    json.dump(out, open(p, "w"), indent=1)
    json.dump({"note": "Educational only — not financial advice", "dev_funnel": funnel}, open(os.path.join(RUN, "frozen", "dev_funnel.json"), "w"), indent=1)
    show(t)
    print("funnel", funnel)
    print("ranker_coefs.json sha256", sha(p))
    print("rows", len(t))


def mode_holdout():
    out = os.path.join(RUN, "holdout")
    done = os.path.join(out, "holdout_scores.csv")
    if os.path.exists(done):
        sys.exit("holdout already scored: refusing a second run")
    assert os.path.exists(os.path.join(RUN, "FROZEN.md")), "FROZEN.md must exist before the holdout pass"
    os.makedirs(out, exist_ok=True)
    Z = json.load(open(os.path.join(RUN, "frozen", "ranker_coefs.json")))
    C = Z["holdout"]
    f = os.path.join(DATA, "universe12_holdout.parquet")
    u = prep(pd.read_parquet(f, columns=BASE_COLS))          # no trade-R column is loaded: C1 is not scored
    assert set(u.split.unique()) == {"holdout"} and u.session.min() >= "2026-06-01" and u.session.max() <= "2026-12-23"
    lists = (pd.read_parquet(os.path.join(DATA, "aftlist_holdout.parquet")), pd.read_parquet(os.path.join(DATA, "daylist_holdout.parquet")))
    rows, hrows, per, funnel = score_block(u, C, "holdout", lists, stored=stored_rows(), holdout_only=True)
    t = write_csv(rows + hrows, done)
    with open(os.path.join(out, "holdout_per_session.csv"), "w") as fh:
        fh.write(DISC); per.join(u.drop_duplicates("session").set_index("session")[["tier", "fomc"]]).to_csv(fh, float_format="%.5f")
    dv = pd.read_csv(os.path.join(RUN, "frozen", "dev_scores.csv"), comment="#")
    keep = ["cell", "row", "n", "sessions", "lhs", "rhs", "avg", "wo_best", "wo_top2", "best_share", "day_t", "carry_t", "pos_days"]
    sbs = t[keep].merge(dv[["cell"] + keep[2:]], on="cell", how="left", suffixes=("_holdout", "_dev"))
    with open(os.path.join(out, "side_by_side.csv"), "w") as fh:
        fh.write(DISC); sbs.to_csv(fh, index=False, float_format="%.5f")

    H = {r["cell"]: r for r in rows + hrows}
    D = {r.cell: r for r in dv.itertuples()}
    nS = int(u.session.nunique()); medE = float(u.groupby("session").size().median())

    def clears(r, floor, bar=HOLD_T):
        return bool(r["avg"] >= floor and r["day_t"] >= bar and r["carry_t"] >= bar)

    infra = {"holdout_sessions": nS, "sessions_ok": nS >= 120, "median_E12": medE, "median_E12_ok": medE >= 800,
             "A5_sessions_ge5_fresh": H["A5"]["sessions_ge5_fresh"], "A5_ok": H["A5"]["sessions_ge5_fresh"] >= 100,
             "events": funnel["events"], "events_ok": funnel["events"] >= 5000,
             "dropped_share": funnel["dropped_share"], "dropped_ok": funnel["dropped_share"] <= 0.10,
             "unmatched_share": funnel["unmatched_share"], "unmatched_ok": funnel["unmatched_share"] <= 0.20,
             "entries_before_1201": funnel["entries_before_1201"]}
    W = {}
    W["W1"] = clears(H["A1"], 2.0) and bool(D["A1"].avg > 0 and D["A1"].day_t >= DEV_T and D["A1"].carry_t >= DEV_T)
    W["W2"] = bool(H["A1"]["wo_best"] > 0 and H["A1"]["wo_top2"] > 0 and H["A1"]["best_share"] < 0.5)
    W["W3"] = bool(H["DA11-A1-2y"]["avg"] > 0 and H["DA11-A1-live"]["avg"] > 0)
    W["W4"] = clears(H["A2"], 1.0) and clears(H["A3"], 2.0) and bool(D["A2"].avg > 0 and D["A3"].avg > 0)
    W["W5"] = bool(D["A4"].avg > 0 and H["A4"]["avg"] > 0 and H["DA9-A1"]["avg"] > 0)
    W["W6"] = bool(infra["A5_ok"] and H["A5"]["avg"] > 0 and H["A5"]["day_t"] >= HOLD_T and H["A5"]["carry_t"] >= HOLD_T)
    lane_infra = not (infra["sessions_ok"] and infra["median_E12_ok"])
    if lane_infra:
        who = "INFRA"
    elif W["W1"] and W["W2"] and W["W3"]:
        if W["W4"] and W["W5"] and W["W6"]:
            who = "PASS"
        else:
            failed = [k for k in ("W4", "W5", "W6") if not W[k]]
            words = {"W4": "the afternoon list is this morning's movers", "W5": "units / funds", "W6": "carried names only"}
            who = "PROMISING — " + "; ".join(words[k] for k in failed)
    else:
        who = "FAIL"
        if H["A1"]["avg"] > 0 and H["A1"]["day_t"] >= HOLD_T and H["A1"]["carry_t"] >= HOLD_T and H["A1"]["avg"] < 2.0:
            who = "FAIL — real but too small for a 50-name list"
    b, db = H["B1"], D["B1"]
    sg = FROZEN_B1_DEV_SIGN
    Y = {}
    Y["Y1_dev"] = bool(abs(db.day_t) >= DEV_T and abs(db.carry_t) >= DEV_T)
    Y["Y1_holdout"] = bool(np.sign(b["avg"]) == sg and abs(b["day_t"]) >= HOLD_T and abs(b["carry_t"]) >= HOLD_T)
    Y["Y1"] = Y["Y1_dev"] and Y["Y1_holdout"]
    # "same sign without the best day": the day that helps the frozen sign most is dropped
    if np.sign(b["avg"]) == sg:
        Y["Y2"] = bool(np.sign(b["wo_best_sa"]) == sg and np.sign(b["wo_top2_sa"]) == sg and b["best_share_sa"] < 0.5)
    else:
        Y["Y2"] = False
    Y["Y3"] = bool(np.sign(H["DB9-2y"]["avg"]) == sg and np.sign(H["DB9-live"]["avg"]) == sg
                   and np.sign(H["DB3-own-hedged"]["avg"]) == sg and abs(H["DB3-own-hedged"]["day_t"]) >= 1.5
                   and np.sign(H["DB3-own-raw"]["avg"]) == sg)
    Y["Y4"] = bool(abs(b["avg"]) >= 0.05)
    way_infra = lane_infra or not (infra["events_ok"] and infra["dropped_ok"] and infra["unmatched_ok"])
    if way_infra:
        way = "INFRA"
    elif Y["Y1"] and Y["Y2"] and Y["Y3"] and Y["Y4"]:
        way = "PASS"
    elif Y["Y1"] and Y["Y2"] and Y["Y3"]:
        way = "PROMISING"
    else:
        way = "FAIL" + (" (the DEV part of Y1 failed: FAIL whatever the holdout shows)" if not Y["Y1_dev"] else "")
    trade = "FAIL (no direction to trade; no holdout R computed)" if not Y["Y1_dev"] else "NOT SCORED BY THIS SCRIPT"
    V = {"note": "Educational only — not financial advice. Bar study; HOLDOUT 2026-06-01..2026-12-23 scored once.",
         "holdout_t_bar": HOLD_T, "dev_t_bar": DEV_T, "infra": infra, "funnel": funnel, "WHO_conditions": W, "WHO": who,
         "WAY_conditions": Y, "WAY": way, "TRADE": trade, "headline": who,
         "data": {"universe12_holdout.parquet": sha(f)[:12]}, "coefs_sha256": sha(os.path.join(RUN, "frozen", "ranker_coefs.json")),
         "rows_printed": int(len(t))}
    json.dump(V, open(os.path.join(out, "verdict.json"), "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    show(t)
    print(json.dumps(V, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", required=True, choices=["dev", "holdout"])
    a = ap.parse_args()
    mode_dev() if a.mode == "dev" else mode_holdout()
