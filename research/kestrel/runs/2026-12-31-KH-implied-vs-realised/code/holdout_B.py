# Educational only — not financial advice
"""KH-09 lane B (WHO) — frozen scorer. Prints every registered lane-B number with NO free parameter left.

Question: does the 09:50 option-implied move, added to the nine frozen 09:50 facts, put more of the day's
catalogue movers into the list, inside the optionable universe OPTV(s)?

Source of every number: BAR STUDY (2-year history bars + Live session bars + Alpaca option bars, OPRA 1-minute
trade bars). Not Live trades, not a 2-year backtest, not Shadow, not Session replay. Recall / precision only:
no trade, no R, no cost line in this lane. Prior carried: options as an MCF overlay 0 of 206 cells.

Everything fixed in ../results/frozen_B.json (written by analyst_b.py from DEV only): ranker weights, the DB6
median, list sizes, seeds, the rules below. This script fits nothing.

  HOLDOUT (ONE run, by the holdout agent only, after the freeze commit):
      PY=/home/user/kh09-scratch/venv/bin/python
      $PY research/kestrel/runs/2026-12-31-KH-implied-vs-realised/code/holdout_B.py \
          --data /home/user/kh09-scratch \
          --frozen research/kestrel/runs/2026-12-31-KH-implied-vs-realised/results/frozen_B.json \
          --out research/kestrel/runs/2026-12-31-KH-implied-vs-realised/holdout
  DEV end-to-end test (reads *_dev files only, DEV-fit weights, DEV-score sessions; must reproduce analyst_b):
      ... holdout_B.py --dev-test --data ... --frozen ... --out .../results/holdout_B_devtest

Rules (PREREG section 5, lane B; choices not spelled out there are marked CHOICE and were fixed before scoring):
  * Sub-universe = OPTV(s) (valid 09:50 straddle) for BOTH rankers. Nine facts keep their E950-wide percentile
    ranks; im_atr / im_rel are percentile-ranked inside OPTV(s) with KH-04's pct_rank, missing -> 0.5.
  * Movers = catalogue names (y = 1) inside OPTV(s). Sessions with fewer than 5 are left out (counted).
  * B1 = recall@50 of F9o+IM minus F9o, points. B2 = the same at K(s) = max(5, floor(50 x OPTV(s) / E950(s) + 0.5)).
  * Top-K ties A-Z. CHOICE: when K >= OPTV(s) every name is listed (recall 100 for both, difference 0).
  * DB9 / DB10 CHOICE: same frozen weights; the excluded rows are removed from OPTV(s) BEFORE ranking; percentile
    ranks of the option facts are NOT recomputed; K(s) and the >= 5 movers rule are recomputed on what is left.
  * DB7 noise feature: the session's own im_atr percentiles, permuted among its OPTV names (seeded per session).
"""
import argparse, hashlib, json, math, os, sys
import numpy as np
import pandas as pd

F9 = ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "rvol20", "fo20"]
F9P = [f + "_pr" for f in F9]
IMF = ["im_atr_o", "im_rel_o"]
STF = ["im_atr_stale_o", "im_rel_stale_o"]
EMF = ["mark", "im_atr_e", "im_rel_e"]
N_SEEDS = 20
MIN_MOVERS = 5
LIST_N = 50
DEV_T_BAR = math.sqrt(2 * math.log(41))   # 2.72
HOLD_T_BAR = 2.50
FLOOR_PTS = 2.0
UCOLS = (["session", "symbol", "split", "dev_part", "tier", "rank", "flag", "cand", "optv", "n_E", "im_atr", "im_rel",
          "im_atr_stale", "im_rel_stale", "lev_inv", "common", "earn_cal_covered", "earn_today"] + F9P)


# ------------------------------------------------------------------------------------------------- statistics
def day_t(x):  # identical to mcf/analytics/robust.py day_t
    x = np.asarray(x, float); n = len(x)
    if n <= 2:
        return 0.0
    sd = x.std(ddof=1)
    return 0.0 if not sd > 0 else float(x.mean() / (sd / math.sqrt(n)))


def nw_t(x, L=5):  # "carry t": Newey-West (Bartlett), 5 session lags
    x = np.asarray(x, float); x = x[~np.isnan(x)]; n = len(x)
    if n <= 2:
        return 0.0
    e = x - x.mean(); v = (e @ e) / n
    for l in range(1, L + 1):
        v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / math.sqrt(v / n)) if v > 0 else 0.0


def stats(per_session, n=None, cell="", unit="pts", **extra):
    v = per_session.dropna().astype(float).sort_index()
    if len(v) == 0:
        return dict(cell=cell, unit=unit, n=0, sessions=0, **extra)
    s = v.sort_values(ascending=False, kind="mergesort")
    tot = v.sum()
    d = dict(cell=cell, unit=unit, n=None if n is None else int(n), sessions=int(len(v)), mean=float(v.mean()),
             wo_best=float(s.iloc[1:].mean()) if len(v) > 1 else float("nan"),
             wo_top2=float(s.iloc[2:].mean()) if len(v) > 2 else float("nan"), best_day=str(s.index[0]),
             best_day_share=float(s.iloc[0] / tot) if tot > 0 else float("nan"), day_t=day_t(v.values),
             carry_t=nw_t(v.values), pos_days=float((v > 0).mean()), zero_days=float((v == 0).mean()),
             median=float(v.median()), worst_day=float(v.min()), sd=float(v.std(ddof=1)) if len(v) > 1 else float("nan"))
    d.update(extra)
    return d


# ------------------------------------------------------------------------------------------------- data
def pct_rank(v):  # KH-04 build_kh04.pct_rank: (average rank - 0.5) / n among non-missing; missing -> 0.5
    n = v.notna().sum()
    return ((v.rank(method="average") - 0.5) / max(n, 1)).fillna(0.5)


def load(data, suffix):
    """Join universe09<suffix> (09:50 facts, no outcome) with the catalogue target y from outcomes09<suffix>."""
    fu = os.path.join(data, f"universe09{suffix}.parquet"); fo = os.path.join(data, f"outcomes09{suffix}.parquet")
    assert suffix in ("_dev", "_holdout")
    u = pd.read_parquet(fu, columns=UCOLS)
    o = pd.read_parquet(fo, columns=["session", "symbol", "y", "in_E950"])
    o = o[o.in_E950.astype(bool)][["session", "symbol", "y"]]
    df = u.merge(o, on=["session", "symbol"], how="left", validate="1:1")
    assert df.y.notna().all(), "catalogue target missing on E950 rows"
    df["y"] = df.y.astype(int)
    for c in ["flag", "cand", "optv", "lev_inv", "common"]:
        df[c] = df[c].astype(bool)
    df["earn_today"] = df.earn_today.fillna(False).astype(bool)
    df["earn_cal_covered"] = df.earn_cal_covered.fillna(False).astype(bool)
    df["session"] = df.session.astype(str); df["symbol"] = df.symbol.astype(str)
    assert df.session.min() >= "2025-04-07", "locked block / warm-up guard"   # locked block 2024-11-01..2025-02-28
    assert not ((df.session >= "2024-11-01") & (df.session <= "2025-02-28")).any()
    assert (df.groupby("session").symbol.transform("size") == df.n_E).all()
    df = df.sort_values(["session", "symbol"], kind="mergesort").reset_index(drop=True)
    return add_features(df), dict(universe=sha(fu), outcomes=sha(fo))


def add_features(df):
    g = df[df.optv].groupby("session", sort=False)
    for raw, name in [("im_atr", "im_atr_o"), ("im_rel", "im_rel_o"), ("im_atr_stale", "im_atr_stale_o"),
                      ("im_rel_stale", "im_rel_stale_o")]:
        df[name] = g[raw].transform(pct_rank).reindex(df.index)
    df["mark"] = df.optv.astype(float)
    df["im_atr_e"] = df.im_atr_o.fillna(0.5)   # DB4: names without a straddle get the neutral 0.5
    df["im_rel_e"] = df.im_rel_o.fillna(0.5)
    df["n_optv"] = df.groupby("session").optv.transform("sum").astype(int)
    return df


def noise_col(o, seed):
    """DB7: per session, the session's im_atr percentiles permuted among its OPTV names (rows sorted A-Z)."""
    out = np.empty(len(o))
    pos = 0
    for s, g in o.groupby("session", sort=True):
        rng = np.random.default_rng([int(seed), int(s.replace("-", ""))])
        out[pos:pos + len(g)] = rng.permutation(g.im_atr_o.to_numpy())
        pos += len(g)
    return out


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ------------------------------------------------------------------------------------------------- scoring
def lin(df, w):
    return float(w["intercept"]) + sum(float(w["coef"][c]) * df[c].to_numpy(float) for c in w["cols"])


def k_prop(n_optv, n_E):
    return np.maximum(MIN_MOVERS, np.floor(LIST_N * n_optv / n_E + 0.5)).astype(int)


def topk_hits(o, score, k):
    """Per session: movers among the k highest scores (ties A-Z). k = int or a per-session Series."""
    t = pd.DataFrame({"session": o.session.values, "symbol": o.symbol.values, "y": o.y.values.astype(float),
                      "s": np.asarray(score, float)})
    assert t.s.notna().all()
    t = t.sort_values(["session", "s", "symbol"], ascending=[True, False, True], kind="mergesort")
    t["r"] = t.groupby("session").cumcount()
    kk = t.session.map(k) if isinstance(k, pd.Series) else k
    return t[t.r < kk].groupby("session").y.sum().reindex(sorted(t.session.unique())).fillna(0.0)


def frame(o):
    """Per-session counts of a sub-universe o (already filtered): names, movers, K(s), kept (>= 5 movers)."""
    g = o.groupby("session")
    f = pd.DataFrame({"n": g.size(), "movers": g.y.sum(), "n_E": g.n_E.first()})
    f["K"] = k_prop(f.n.values, f.n_E.values)
    f["keep"] = f.movers >= MIN_MOVERS
    return f


def diff_cell(o, f, s_new, s_base, k, cell, **extra):
    """Recall difference new - base at list size k (points of the session's movers), kept sessions only."""
    hn, hb = topk_hits(o, s_new, k), topk_hits(o, s_base, k)
    keep = f.index[f.keep]
    mv = f.movers.loc[keep]
    rn, rb = 100 * hn.loc[keep] / mv, 100 * hb.loc[keep] / mv
    kk = (f.K.loc[keep] if isinstance(k, pd.Series) else pd.Series(k, index=keep)).clip(upper=f.n.loc[keep])
    d = stats(rn - rb, n=mv.sum(), cell=cell, recall_new=float(rn.mean()), recall_base=float(rb.mean()),
              precision_new=float((100 * hn.loc[keep] / kk).mean()), precision_base=float((100 * hb.loc[keep] / kk).mean()),
              hits_new=int(hn.loc[keep].sum()), hits_base=int(hb.loc[keep].sum()),
              pooled_diff=float(100 * (hn.loc[keep].sum() - hb.loc[keep].sum()) / mv.sum()),
              sessions_dropped_lt5=int((~f.keep).sum()), median_list=float(kk.median()), **extra)
    return d, (rn - rb)


def level_row(o, f, score, k, name, kname):
    keep = f.index[f.keep]; mv = f.movers.loc[keep]
    kk = (f.K.loc[keep] if isinstance(k, pd.Series) else pd.Series(k, index=keep)).clip(upper=f.n.loc[keep])
    if score is None:  # random list: expected recall = K / n, expected precision = movers / n
        rec = 100 * kk / f.n.loc[keep]; prec = 100 * mv / f.n.loc[keep]; hits = float((kk * mv / f.n.loc[keep]).sum())
    else:
        h = topk_hits(o, score, k).loc[keep]
        rec = 100 * h / mv; prec = 100 * h / kk; hits = float(h.sum())
    return dict(ranker=name, list=kname, sessions=int(len(keep)), movers=int(mv.sum()), hits=hits,
                recall=float(rec.mean()), recall_wo_best=float(rec.sort_values().iloc[:-1].mean()),
                recall_day_t=day_t(rec.values), precision=float(prec.mean()), median_list=float(kk.median()))


def score_block(df, W, frozen, label, by_tier=False, earnings=False):
    """All lane-B cells on one block (rows of the sessions to score). W = the weight set to use."""
    rows, per_sess, levels, R = [], {}, [], {}
    o = df[df.optv].copy()
    f = frame(o)
    R["sessions_scored_block"] = int(df.session.nunique())
    R["sessions_with_option_universe"] = int(len(f))
    R["sessions_ge5_movers_in_OPTV"] = int(f.keep.sum())
    R["median_OPTV"] = float(f.n.median()); R["min_OPTV"] = int(f.n.min())
    R["median_K_prop"] = float(f.K.median())
    R["sessions_50_ge_OPTV"] = int((f.n <= LIST_N).sum())
    R["list_too_large_rule"] = bool(f.n.median() < 200)
    R["verdict_cell"] = "B2" if R["list_too_large_rule"] else "B1"
    R["missing_to_0.5"] = {c: float(o[c].isna().mean()) for c in ["im_atr", "im_rel", "im_atr_stale", "im_rel_stale"]}
    s9, sim, sst = lin(o, W["F9o"]), lin(o, W["F9o_IM"]), lin(o, W["F9o_STALE"])

    # ---- DB7 first (the MDE line is printed before any cell mean)
    seeds = []
    for sd in range(N_SEEDS):
        o["noise"] = noise_col(o, sd)
        sn = lin(o, W["NOISE"][str(sd)])
        d50, _ = diff_cell(o, f, sn, s9, LIST_N, f"DB7 seed {sd} @50")
        dK, _ = diff_cell(o, f, sn, s9, f.K, f"DB7 seed {sd} @K")
        seeds.append(dict(seed=sd, mean50=d50["mean"], sd50=d50["sd"], t50=d50["day_t"], meanK=dK["mean"],
                          sdK=dK["sd"], tK=dK["day_t"]))
    sdf = pd.DataFrame(seeds); nS = int(f.keep.sum())
    R["DB7"] = dict(seeds=N_SEEDS, sessions=nS,
                    at50=dict(mean_of_seed_means=float(sdf.mean50.mean()), min=float(sdf.mean50.min()),
                              max=float(sdf.mean50.max()), sd_of_seed_means=float(sdf.mean50.std(ddof=1)),
                              mean_session_sd=float(sdf.sd50.mean()), max_abs_t=float(sdf.t50.abs().max()),
                              MDE=float(2.49 * sdf.sd50.mean() / math.sqrt(nS))),
                    atK=dict(mean_of_seed_means=float(sdf.meanK.mean()), min=float(sdf.meanK.min()),
                             max=float(sdf.meanK.max()), sd_of_seed_means=float(sdf.meanK.std(ddof=1)),
                             mean_session_sd=float(sdf.sdK.mean()), max_abs_t=float(sdf.tK.abs().max()),
                             MDE=float(2.49 * sdf.sdK.mean() / math.sqrt(nS))), per_seed=seeds)

    def add(o_, f_, sn, sb, k, cell, **kw):
        d, ps = diff_cell(o_, f_, sn, sb, k, cell, **kw)
        rows.append(d); per_sess[cell] = ps
        return d

    # ---- gated
    b1 = add(o, f, sim, s9, LIST_N, "B1 recall@50 F9o+IM - F9o", gated=True)
    b2 = add(o, f, sim, s9, f.K, "B2 recall@K(s) F9o+IM - F9o", gated=True)
    # ---- DB1 (2): each option fact ranked alone, against F9o
    for c, nm in [("im_atr_o", "DB1a im_atr alone"), ("im_rel_o", "DB1b im_rel alone")]:
        add(o, f, o[c].to_numpy(float), s9, LIST_N, f"{nm} - F9o @50")
        add(o, f, o[c].to_numpy(float), s9, f.K, f"{nm} - F9o @K")
    # ---- DB3 stale
    d3a = add(o, f, sst, s9, LIST_N, "DB3 F9o+STALE - F9o @50")
    d3b = add(o, f, sst, s9, f.K, "DB3 F9o+STALE - F9o @K")
    R["DB3_share_of_lift"] = {"at50": (d3a["mean"] / b1["mean"]) if b1["mean"] > 0 else None,
                              "atK": (d3b["mean"] / b2["mean"]) if b2["mean"] > 0 else None}
    # ---- DB4 whole universe E950, recall@50 of all movers
    fe = frame(df); fe["keep"] = fe.movers > 0
    add(df, fe, lin(df, W["E_MARK_IM"]), lin(df, W["E_MARK"]), LIST_N, "DB4 E950: F9+mark+IM - F9+mark @50")
    d4b, _ = diff_cell(df, fe, lin(df, W["E_MARK"]), lin(df, W["E_F9"]), LIST_N, "DB4 side: F9+mark - F9 @50 (E950)")
    rows.append(d4b)
    # ---- DB5 levels
    for k, kn in [(LIST_N, "50"), (f.K, "K(s)")]:
        levels.append(level_row(o, f, s9, k, "F9o", kn))
        levels.append(level_row(o, f, sim, k, "F9o+IM", kn))
        levels.append(level_row(o, f, o.im_atr_o.to_numpy(float), k, "im_atr alone", kn))
        levels.append(level_row(o, f, o.im_rel_o.to_numpy(float), k, "im_rel alone", kn))
        levels.append(level_row(o, f, sst, k, "F9o+STALE", kn))
        levels.append(level_row(o, f, None, k, "random (expected)", kn))
    # ---- DB6 reverse: inside L50 n OPTV, P(y) for im_atr above - below the frozen DEV-score median
    med = float(frozen["db6_im_atr_median"])
    L = o[o.flag].copy(); L["hi"] = L.im_atr >= med
    g = L.groupby(["session", "hi"]).y.agg(["mean", "size"]).unstack("hi")
    ok = g[("size", True)].notna() & g[("size", False)].notna()
    v6 = 100 * (g[("mean", True)] - g[("mean", False)])[ok]
    rows.append(stats(v6, n=len(L[L.session.isin(v6.index)]), cell="DB6 L50 n OPTV: P(y | im_atr >= median) - P(y | below)",
                      level_hi=float(100 * L[L.hi].y.mean()), level_lo=float(100 * L[~L.hi].y.mean()),
                      n_hi=int(L.hi.sum()), n_lo=int((~L.hi).sum()), median_used=med,
                      sessions_dropped_one_side=int((~ok).sum())))
    per_sess["DB6"] = v6
    # ---- DB9 without leveraged / inverse funds
    o9 = o[~o.lev_inv]; f9 = frame(o9); i9 = (~o.lev_inv).to_numpy()
    add(o9, f9, sim[i9], s9[i9], LIST_N, "DB9 B1 without leveraged / inverse funds", removed_rows=int((~i9).sum()))
    add(o9, f9, sim[i9], s9[i9], f9.K, "DB9 B2 without leveraged / inverse funds", removed_rows=int((~i9).sum()))
    # ---- DB8 by tier (holdout only)
    if by_tier:
        for tr in sorted(df.tier.astype(str).unique()):
            it = (o.tier.astype(str) == tr).to_numpy(); ot = o[it]; ft = frame(ot)
            add(ot, ft, sim[it], s9[it], LIST_N, f"DB8 B1 tier {tr}")
            add(ot, ft, sim[it], s9[it], ft.K, f"DB8 B2 tier {tr}")
    else:
        R["DB8"] = "holdout only (DEV is one bar tier: 2-year history bars)"
    # ---- DB10 without earn_today names (holdout only)
    if earnings:
        ie = (~o.earn_today).to_numpy(); oe = o[ie]; fx = frame(oe)
        cov = o.groupby("session").earn_cal_covered.max()
        add(oe, fx, sim[ie], s9[ie], LIST_N, "DB10 B1 without earn_today names", removed_rows=int((~ie).sum()),
            sessions_calendar_covered=int(cov.sum()))
        add(oe, fx, sim[ie], s9[ie], fx.K, "DB10 B2 without earn_today names", removed_rows=int((~ie).sum()))
    else:
        R["DB10"] = "holdout only (no earnings calendar on DEV)"
    # ---- capture (description; post-hoc, counted in ANALYST_B.md): the day's catalogue movers in 3 buckets
    cap = capture(df, o, f, sim, s9)
    R.update(label=label, rows=rows, levels=levels, capture=cap)
    return R, per_sess


def capture(df, o, f, sim, s9):
    """The day's catalogue movers (all of E950): bucket 1 = no weekly options, 2 = weekly-capable but no valid
    09:50 straddle, 3 = valid straddle (OPTV). 'Flagged in advance' = in the frozen L50 (rank <= 50)."""
    m = df[df.y == 1]
    b = np.where(m.optv, "3 valid 09:50 straddle (OPTV)", np.where(m.cand, "2 weekly options, no valid straddle",
                                                                 "1 no weekly options"))
    nS = df.session.nunique()
    t = m.assign(bucket=b).groupby("bucket").agg(movers=("y", "size"), flagged_L50=("flag", "sum"))
    t["per_session"] = t.movers / nS; t["share_of_movers"] = 100 * t.movers / len(m)
    t["flagged_per_session"] = t.flagged_L50 / nS; t["pct_flagged"] = 100 * t.flagged_L50 / t.movers
    out = dict(sessions=int(nS), movers=int(len(m)), movers_per_session=float(len(m) / nS),
               flagged_L50=int(m.flag.sum()), recall_L50_all=float(100 * m.flag.sum() / len(m)),
               optionable_any=float(100 * (m.cand | m.optv).mean()), optionable_valid=float(100 * m.optv.mean()),
               buckets=t.reset_index().to_dict("records"))
    fl = df[df.flag]
    out["L50_precision"] = dict(all=float(100 * fl.y.mean()), n_all=int(len(fl)),
                                in_OPTV=float(100 * fl[fl.optv].y.mean()), n_in_OPTV=int(fl.optv.sum()),
                                weekly_no_straddle=float(100 * fl[fl.cand & ~fl.optv].y.mean()),
                                no_weekly=float(100 * fl[~fl.cand & ~fl.optv].y.mean()))
    # per-session: OPTV movers per session, how many the option-aware list adds
    hK9, hKi = topk_hits(o, s9, f.K), topk_hits(o, sim, f.K)
    h9, hi = topk_hits(o, s9, LIST_N), topk_hits(o, sim, LIST_N)
    out["OPTV_movers_per_session_all_sessions"] = float(f.movers.mean())
    out["OPTV_hits_per_session_all_sessions"] = {"F9o@K": float(hK9.mean()), "F9o+IM@K": float(hKi.mean()),
                                                 "F9o@50": float(h9.mean()), "F9o+IM@50": float(hi.mean()),
                                                 "L50_in_OPTV": float(o[o.flag].groupby("session").y.sum().reindex(f.index).fillna(0).mean())}
    return out


# ------------------------------------------------------------------------------------------------- output
def fmt(v, p=2):
    if v is None or (isinstance(v, float) and not np.isfinite(v)):
        return "n/a"
    return f"{v:+.{p}f}"


def print_block(R, t_bar):
    print(f"\n=== {R['label']} ===")
    print(f"sessions in block {R['sessions_scored_block']}; with >= 5 catalogue movers in OPTV {R['sessions_ge5_movers_in_OPTV']}; "
          f"median OPTV {R['median_OPTV']:.0f} (min {R['min_OPTV']}); median K(s) {R['median_K_prop']:.0f}; "
          f"sessions where 50 >= OPTV {R['sessions_50_ge_OPTV']}; list-too-large rule {R['list_too_large_rule']} -> "
          f"verdict cell {R['verdict_cell']}")
    d = R["DB7"]
    print(f"MDE line (DB7, {d['seeds']} seeds, {d['sessions']} sessions): @50 MDE {d['at50']['MDE']:.2f} pts "
          f"(session sd {d['at50']['mean_session_sd']:.2f}); @K MDE {d['atK']['MDE']:.2f} pts (session sd {d['atK']['mean_session_sd']:.2f})")
    print(f"DB7 noise placebo: @50 mean of seed means {fmt(d['at50']['mean_of_seed_means'])} (range {fmt(d['at50']['min'])}..{fmt(d['at50']['max'])}); "
          f"@K {fmt(d['atK']['mean_of_seed_means'])} (range {fmt(d['atK']['min'])}..{fmt(d['atK']['max'])})")
    print(f"t bar {t_bar:.2f} (day-clustered; the carry t must clear it too); floor {FLOOR_PTS:+.1f} points on the verdict cell")
    hdr = "cell | n movers | sessions | new | base | mean diff | w/o best | w/o top2 | best-day share | day t | carry t | pooled"
    print(hdr)
    for r in R["rows"]:
        if r.get("sessions", 0) == 0:
            print(f"{r['cell']} | no sessions"); continue
        a, b = r.get("recall_new", r.get("level_hi")), r.get("recall_base", r.get("level_lo"))
        bs = r["best_day_share"]
        print(f"{r['cell']} | {r['n']} | {r['sessions']} | {a:.2f} | {b:.2f} | {fmt(r['mean'])} | {fmt(r['wo_best'])} | "
              f"{fmt(r['wo_top2'])} | {'n/a' if not np.isfinite(bs) else f'{100 * bs:.0f}%'} | {fmt(r['day_t'])} | {fmt(r['carry_t'])} | "
              f"{fmt(r.get('pooled_diff'))}")
    print("DB5 levels: ranker | list | sessions | movers | hits | recall % | precision % | median list")
    for l in R["levels"]:
        print(f"{l['ranker']} | {l['list']} | {l['sessions']} | {l['movers']} | {l['hits']:.0f} | {l['recall']:.2f} | {l['precision']:.2f} | {l['median_list']:.0f}")
    c = R["capture"]
    print(f"Capture: {c['movers_per_session']:.1f} catalogue movers a session ({c['movers']} in {c['sessions']}); frozen L50 flags "
          f"{c['recall_L50_all']:.1f}% of them; with weekly options at all {c['optionable_any']:.1f}%; with a valid 09:50 straddle {c['optionable_valid']:.1f}%")
    for b in c["buckets"]:
        print(f"  bucket {b['bucket']}: {b['per_session']:.1f} a session ({b['share_of_movers']:.1f}% of movers); flagged by L50 "
              f"{b['flagged_per_session']:.2f} a session ({b['pct_flagged']:.1f}%)")
    print(f"  L50 precision: all {c['L50_precision']['all']:.1f}% | in OPTV {c['L50_precision']['in_OPTV']:.1f}% | weekly, no straddle "
          f"{c['L50_precision']['weekly_no_straddle']:.1f}% | no weekly {c['L50_precision']['no_weekly']:.1f}%")
    print(f"  OPTV movers a session {c['OPTV_movers_per_session_all_sessions']:.2f}; caught: {c['OPTV_hits_per_session_all_sessions']}")
    print(f"DB3 share of the B lift given by yesterday's implied move: {R['DB3_share_of_lift']}")
    for k in ("DB8", "DB10"):
        if k in R:
            print(f"{k}: {R[k]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="/home/user/kh09-scratch")
    ap.add_argument("--frozen", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--dev-test", action="store_true", help="read *_dev files, DEV-fit weights, DEV-score sessions")
    a = ap.parse_args()
    frozen = json.load(open(a.frozen))
    os.makedirs(a.out, exist_ok=True)
    if a.dev_test:
        df, shas = load(a.data, "_dev")
        assert df.session.max() <= "2026-05-21" and set(df.split.unique()) == {"dev"}
        blk = df[df.dev_part == "score"].reset_index(drop=True)
        assert blk.session.min() >= "2025-09-09" and blk.session.nunique() == 175
        W, label, t_bar = frozen["weights"]["dev_fit"], "DEV-score (weights fitted on DEV-fit) — end-to-end test", DEV_T_BAR
        R, ps = score_block(blk, W, frozen, label, by_tier=False, earnings=False)
    else:
        df, shas = load(a.data, "_holdout")
        assert df.session.min() >= "2026-06-01" and df.session.max() <= "2026-12-23" and set(df.split.unique()) == {"holdout"}
        blk = df.reset_index(drop=True)
        W, label, t_bar = frozen["weights"]["all280"], "HOLDOUT (weights fitted on all 280 DEV sessions, frozen)", HOLD_T_BAR
        R, ps = score_block(blk, W, frozen, label, by_tier=True, earnings=True)
        R["INFRA_WHO"] = dict(sessions_ge5=R["sessions_ge5_movers_in_OPTV"], floor=100,
                              infra_fail=bool(R["sessions_ge5_movers_in_OPTV"] < 100 or R["median_OPTV"] < 100))
    R["source"] = ("bar study: 2-year history bars + Live session bars + Alpaca option bars (OPRA 1-minute trade bars); "
                   "not Live trades, not a 2-year backtest; recall only, no trade and no cost line in lane B")
    R["note"] = "Educational only — not financial advice"
    R["input_sha256"] = shas; R["frozen_sha256"] = sha(a.frozen); R["script_sha256"] = sha(os.path.abspath(__file__))
    R["t_bar"] = t_bar
    print("Educational only — not financial advice")
    print(R["source"])
    print_block(R, t_bar)
    if "INFRA_WHO" in R:
        print(f"INFRA (WHO): {R['INFRA_WHO']} -> if infra_fail the lane is 'not measurable' (PREREG section 7), numbers are description")
    json.dump(R, open(os.path.join(a.out, "holdout_B.json" if not a.dev_test else "devtest_B.json"), "w"), indent=1, default=str)
    pd.DataFrame(ps).to_csv(os.path.join(a.out, "holdout_B_per_session.csv" if not a.dev_test else "devtest_B_per_session.csv"))
    pd.DataFrame([{k: v for k, v in r.items()} for r in R["rows"]]).to_csv(
        os.path.join(a.out, "holdout_B_rows.csv" if not a.dev_test else "devtest_B_rows.csv"), index=False)


if __name__ == "__main__":
    main()
