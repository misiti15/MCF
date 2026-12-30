# Educational only — not financial advice
"""KH-04 freeze + holdout scorer (own code; does not import the analysts' scripts).

Source of every number: a bar study on 2-year history bars (DEV; first 88 HOLDOUT sessions) and Live session bars
(last 53 HOLDOUT sessions). Not Live trades, not a 2-year backtest. Trade-form rows: engine label
"KH-04 bar-return event study with costs" (the builder's columns; no simulator is written here).

  --mode dev      opens ONLY universe_dev / controls_dev / catalogue_dev. Reproduces the P0 numbers, checks the
                  builder's flags and excess against an own rebuild, fits the HOLDOUT rankers on all 280 DEV
                  sessions and writes them (frozen/ranker_coefs.json), and writes the DEV column of every row the
                  holdout pass will print (frozen/dev_scores.csv).
  --mode holdout  opens *_holdout.parquet ONCE (refuses if holdout/holdout_scores.csv exists), scores the same
                  rows with the frozen coefficients, writes holdout/ tables and holdout/verdict.json.

Run: /home/user/kh04-scratch/venv/bin/python code/freeze_holdout.py --mode dev|holdout
"""
import argparse, hashlib, json, math, os, sys, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
DATA = "/home/user/kh04-scratch"
DISC = "# Educational only — not financial advice\n"
BASE = ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "rvol20", "fo20"]
BPR = [f + "_pr" for f in BASE]
MEM = [f"mem_{k}" for k in range(1, 6)]
KINDS = {"B": BPR, "BR": BPR + MEM + ["cnt5_5"], "BH": BPR + ["H_pr"], "BHR": BPR + ["H_pr"] + MEM + ["cnt5_5"]}
# ranker sets: name -> (target column, row filter, kinds)
RSETS = {"main": ("y", None, ["B", "BR", "BH", "BHR"]),
         "pct": ("y_pct", None, ["B", "BR"]),
         "nolev": ("y", "nolev", ["B", "BR"])}
HOLD_T = 1.67
FROZEN_WAY_SIGN = +1  # continuation; asserted against the DEV mean in --mode dev


# ----------------------------------------------------------------------------------------------- statistics
def day_t(x):
    x = np.asarray(x, float); n = len(x)
    if n <= 2:
        return 0.0
    sd = x.std(ddof=1)
    return 0.0 if not sd > 0 else float(x.mean() / (sd / math.sqrt(n)))


def sstat(row, per_session, n=None, **extra):
    """Registered basis: one value a session, then the mean over sessions. Best days = highest session values."""
    v = pd.Series(per_session).dropna().astype(float)
    if len(v) == 0:
        return dict(row=row, n=n, sessions=0, **extra)
    s = np.sort(v.values)[::-1]
    tot = s.sum()
    return dict(row=row, n=None if n is None else int(n), sessions=int(len(v)), avg=float(s.mean()),
                wo_best=float(s[1:].mean()) if len(s) > 1 else np.nan,
                wo_top2=float(s[2:].mean()) if len(s) > 2 else np.nan,
                best_share=float(s[0] / tot) if tot > 0 else np.nan, day_t=day_t(v.values), **extra)


def estat(row, df, col, **extra):
    """Event rows: session-mean basis (registered) plus the per-trade average with best days by total (robust.py)."""
    d = df[["session", col]].dropna()
    g = d.groupby("session")[col]
    st = sstat(row, g.mean(), n=len(d), **extra)
    tot = g.sum().sort_values(ascending=False); cnt = g.count().reindex(tot.index)
    if len(d):
        st["trade_avg"] = float(d[col].mean())
        st["trade_wo_best"] = float(tot.iloc[1:].sum() / cnt.iloc[1:].sum()) if len(tot) > 1 else np.nan
        st["trade_wo_top2"] = float(tot.iloc[2:].sum() / cnt.iloc[2:].sum()) if len(tot) > 2 else np.nan
    return st


# ----------------------------------------------------------------------------------------------- rankers
def X_of(df, kind):
    return np.column_stack([df[c].values.astype(float) for c in KINDS[kind]])


def fit_coefs(df, ycol, kind):
    from sklearn.linear_model import LogisticRegression
    m = LogisticRegression(C=1.0, max_iter=5000, tol=1e-9)  # plain L2, C = 1.0, no search, no re-weighting
    m.fit(X_of(df, kind), df[ycol].values.astype(int))
    return dict(intercept=float(m.intercept_[0]), coef={c: float(v) for c, v in zip(KINDS[kind], m.coef_[0])})


def score_with(df, kind, cf):
    return X_of(df, kind) @ np.array([cf["coef"][c] for c in KINDS[kind]]) + cf["intercept"]


def recall_tab(df, score, ycol, k):
    t = pd.DataFrame({"session": df.session.values, "symbol": df.symbol.values, "y": df[ycol].values.astype(int),
                      "s": score})
    t = t.sort_values(["session", "s", "symbol"], ascending=[True, False, True], kind="mergesort")
    t["r"] = t.groupby("session").cumcount()
    tot = t.groupby("session").y.sum()
    hit = t[t.r < k].groupby("session").y.sum().reindex(tot.index).fillna(0)
    return 100.0 * hit / tot, hit, tot


def rset_rows(df, name):
    if RSETS[name][1] == "nolev":
        return df[~df.lev_inv.astype(bool)]
    return df


def fit_all(df):
    out = {}
    for name, (ycol, _, kinds) in RSETS.items():
        d = rset_rows(df, name)
        out[name] = {k: fit_coefs(d, ycol, k) for k in kinds}
    return out


# ----------------------------------------------------------------------------------------------- cells
def a5_cell(df, flag="REP5", ycol="y"):
    base = df.groupby("session")[ycol].mean() * 100
    r = df[df[flag].astype(bool)].groupby("session")[ycol].mean() * 100
    return r - base, r, base, int(df[flag].sum())


def a6_cell(df, ycol="y"):
    d = df.assign(rep=(df.CNT5 >= 1), yy=df[ycol].astype(float))
    keys = ["session", "rr5_q5", "or20_q5", "atr_t3"]
    r = d[d.rep].groupby(keys).yy.agg(["sum", "count"]).rename(columns={"sum": "sr", "count": "nr"})
    o = d[~d.rep].groupby(keys).yy.agg(["sum", "count"]).rename(columns={"sum": "so", "count": "no"})
    c = r.join(o, how="left").fillna(0)
    ok = c[(c.nr >= 1) & (c["no"] >= 3)].copy()
    ok["pr"] = ok.sr; ok["po"] = ok.so / ok["no"] * ok.nr
    s = ok.groupby("session")[["pr", "po", "nr"]].sum()
    rr = 100 * s.pr / s.nr; ro = 100 * s.po / s.nr
    return rr - ro, rr, ro, int(ok.nr.sum()), float(1 - ok.nr.sum() / c.nr.sum())


def prep(u):
    u = u.copy()
    u["session"] = u.session.astype(str)
    u["cnt5_5"] = u.CNT5 / 5.0
    for c in ["y", "y_up", "y_dn", "y_pct", "y95", "REP5", "REP5_95", "lev_inv", "hist_gap", "elig95", "etb", "ssr",
              "valid90", "valid90_5", "tl_valid", "ts_valid", "earn_win"] + MEM:
        u[c] = u[c].astype(bool)
    return u.sort_values(["session", "symbol"]).reset_index(drop=True)


def own_excess(u, c):
    """e90 rebuilt from the control PAIRS (not the builder's ctrl_adj90 / e90 columns)."""
    ck = c[c.key.astype(str) == "90"][["session", "symbol", "ctrl_symbol"]].copy()
    ck["session"] = ck.session.astype(str)
    a = u[["session", "symbol", "adj90", "y_up", "y_dn"]].rename(columns={"symbol": "ctrl_symbol", "adj90": "cadj",
                                                                         "y_up": "c_up", "y_dn": "c_dn"})
    ck = ck.merge(a, on=["session", "ctrl_symbol"], how="left")
    g = ck.groupby(["session", "symbol"])
    m = g.agg(own_ctrl=("cadj", "mean"), own_nc=("cadj", "count"), c_up=("c_up", "mean"), c_dn=("c_dn", "mean")).reset_index()
    return u.merge(m, on=["session", "symbol"], how="left")


def score_block(u, coefs, label, rank_mask=None, by_tier=False):
    """All frozen rows on one block of sessions. rank_mask: rows on which the ranker cells are scored."""
    R, PS = [], {}

    def add(st, cell, kind, **kw):
        st.update(cell=cell, kind=kind, block=label, **kw); R.append(st)

    sc = u if rank_mask is None else u[rank_mask]
    nsc = len(sc)

    # ---------------- WHO rankers
    def rk(name, k1, k0, K=50, d=None, ycol=None):
        d = rset_rows(sc, name) if d is None else d
        ycol = ycol or RSETS[name][0]
        r1, h1, tot = recall_tab(d, score_with(d, k1, coefs[name][k1]), ycol, K)
        r0, h0, _ = recall_tab(d, score_with(d, k0, coefs[name][k0]), ycol, K)
        return r1 - r0, r1, r0, h1, h0, tot, len(d)

    d, r1, r0, h1, h0, tot, n = rk("main", "BR", "B")
    PS["A1"] = d; PS["recall50_B"] = r0; PS["recall50_BR"] = r1
    add(sstat("A1 = P0-WHO: recall@50 B+R minus B, points", d, n), "A1", "gated P0", level=float(r1.mean()), base=float(r0.mean()))
    nE = sc.groupby("session").size()
    add(sstat("C2 precision@50: movers in the top 50 of B+R minus B, names a session", h1 - h0, n), "C2", "capture",
        level=float((h1 / 50 * 100).mean()), base=float((h0 / 50 * 100).mean()), base_rate=float((100 * tot / nE).mean()))
    d3, r1, r0, *_ , n = rk("main", "BHR", "BH")
    add(sstat("A3 (supporting, wording of a PASS only): recall@50 B+H+R minus B+H", d3, n), "A3", "supporting",
        level=float(r1.mean()), base=float(r0.mean()))
    d4, r1, r0, *_ , n = rk("pct", "BR", "B")
    PS["A4"] = d4
    add(sstat("A4 (supporting, WHO rule 5): recall@50 B+R minus B, % label", d4, n), "A4", "supporting",
        level=float(r1.mean()), base=float(r0.mean()))
    d9, r1, r0, *_ , n = rk("nolev", "BR", "B")
    add(sstat("DA9 A1 without leveraged / inverse funds (refit)", d9, n), "DA9-A1", "supporting",
        level=float(r1.mean()), base=float(r0.mean()))
    ng = sc[~sc.hist_gap]
    dg, r1, r0, *_ , n = rk("main", "BR", "B", d=ng)
    add(sstat("POST-HOC A1 without hist_gap rows (frozen coefficients, rows removed)", dg, n), "PH-A1-nogap", "post-hoc")

    # ---------------- WHO rates (all sessions of the block)
    def rate_rows(df, tag, cellp, kind):
        d, r, b, n = a5_cell(df)
        add(sstat(f"A5{tag}: P(mover | REP5) minus P(mover | all eligible), points", d, n), cellp + "A5", kind,
            level=float(r.mean()), base=float(b.mean()), ratio=float(r.mean() / b.mean()))
        return d
    PS["A5"] = rate_rows(u, " = WHO finalist", "", "gated finalist")
    d6, rr, ro, n6, out6 = a6_cell(u)
    PS["A6"] = d6
    add(sstat("A6 (supporting, WHO rule 5): matched repeat rate minus matched no-history rate, points", d6, n6), "A6",
        "supporting", level=float(rr.mean()), base=float(ro.mean()), ratio=float(rr.mean() / ro.mean()), outside_cells=out6)
    nl = u[~u.lev_inv]
    rate_rows(nl, " without leveraged / inverse funds", "DA9-", "supporting")
    d6n, rr, ro, n6, _ = a6_cell(nl)
    add(sstat("DA9 A6 without leveraged / inverse funds", d6n, n6), "DA9-A6", "supporting", level=float(rr.mean()),
        base=float(ro.mean()), ratio=float(rr.mean() / ro.mean()))
    rate_rows(u[~u.hist_gap], " POST-HOC without hist_gap rows", "PH-nogap-", "post-hoc")
    # DA6: A5 on CAT95
    u95 = u[u.elig95]
    d, r, b, n = a5_cell(u95, "REP5_95", "y95")
    add(sstat("DA6 A5 on CAT95 ($95M universe, CAT95 flags and target)", d, n), "DA6-A5", "descriptive",
        level=float(r.mean()), base=float(b.mean()), ratio=float(r.mean() / b.mean()))
    # DA1 by lag, DA2 by count
    base = u.groupby("session").y.mean() * 100
    for k in range(1, 6):
        m = u[u[f"mem_{k}"]]
        r = m.groupby("session").y.mean() * 100
        add(sstat(f"DA1 member at lag {k}: rate minus base, points", r - base, len(m)), f"DA1-lag{k}", "descriptive",
            level=float(r.mean()), base=float(base.mean()), ratio=float(r.mean() / base.mean()))
    for nm, msk in (("0", u.CNT5 == 0), ("1", u.CNT5 == 1), ("2", u.CNT5 == 2), ("3+", u.CNT5 >= 3)):
        m = u[msk]
        r = m.groupby("session").y.mean() * 100
        add(sstat(f"DA2 CNT5 = {nm}: rate minus base, points", (r - base).dropna(), len(m)), f"DA2-cnt{nm}", "descriptive",
            level=float(r.mean()), base=float(base.mean()), ratio=float(r.mean() / base.mean()))
    # DA3: share of today's movers on the REP5 list / on yesterday's list
    mov = u[u.y].groupby("session")
    nEa = u.groupby("session").size()
    for nm, col in (("REP5", "REP5"), ("lag-1", "mem_1")):
        sh = 100 * mov[col].mean(); size = u.groupby("session")[col].sum()
        add(sstat(f"DA3 share of today's movers that are {nm} names minus the list's share of E, points",
                  sh - 100 * size / nEa, int(u[col].sum())), f"DA3-{nm}", "descriptive", level=float(sh.mean()),
            base=float((100 * size / nEa).mean()), list_size=float(size.mean()))

    # ---------------- WHICH WAY
    ev = u[u.REP5 & u.valid90 & (u.ctrl_n90 > 0) & u.e90.notna()].copy()
    ev["s_adj"] = ev.side_sign * ev.adj90; ev["s_raw"] = ev.side_sign * ev.raw90
    ev["s_ctrl"] = ev.side_sign * ev.ctrl_adj90
    PS["B1"] = ev.groupby("session").e90.mean()
    add(estat("B1 = P0-WAY: excess e_90 of all repeats, ATR (positive = continuation)", ev, "e90",
              avg_R=float(4 * ev.groupby("session").e90.mean().mean())), "B1", "gated P0")
    if "own_ctrl" in ev:
        ev["e90_own"] = ev.side_sign * (ev.adj90 - ev.own_ctrl)
        add(estat("B1 rebuilt from the control pairs (own code; check)", ev, "e90_own"), "B1-own", "check",
            max_abs_diff=float((ev.e90_own - ev.e90).abs().max()))
    add(estat("DB3 event's own SPY-hedged move on last_side, no control, ATR", ev, "s_adj"), "DB3-adj", "descriptive")
    add(estat("DB3 event's own raw move on last_side, no control, ATR", ev, "s_raw"), "DB3-raw", "descriptive")
    add(estat("DB3 matched controls' hedged move on the event's side, ATR", ev, "s_ctrl"), "DB3-ctrl", "descriptive")
    ev["cont"] = (ev.s_adj > 0).astype(float) * 100
    add(estat("DB1 continuation share (own hedged move > 0), %, minus 50", ev.assign(c50=ev.cont - 50), "c50"), "DB1", "descriptive",
        level=float(ev.groupby("session").cont.mean().mean()))
    for k in range(1, 6):
        add(estat(f"DB5 lag_last = {k}: e_90", ev[ev.lag_last == k], "e90"), f"DB5-lag{k}", "descriptive")
    for nm, msk in (("1", ev.CNT5 == 1), ("2", ev.CNT5 == 2), ("3+", ev.CNT5 >= 3)):
        add(estat(f"DB6 CNT5 = {nm}: e_90", ev[msk], "e90"), f"DB6-cnt{nm}", "descriptive")
    # DB8 ordinary-move control (CNT5 = 0 names, side = their own larger move on the lag session; lag-weighted like the events)
    o = u[(u.CNT5 == 0) & u.valid90 & (u.ctrl_n90 > 0)].copy()
    o["x"] = o.adj90 - o.ctrl_adj90
    w = ev.groupby(["session", "lag_last"]).size().unstack(fill_value=0).reindex(columns=range(1, 6), fill_value=0)
    om = {}; on = 0
    for k in range(1, 6):
        b = o[f"bside_{k}"]; ok = o[f"elig_{k}"].astype(bool) & b.isin([1, -1])
        om[k] = (b * o.x)[ok].groupby(o.session[ok]).mean(); on += int(ok.sum())
    om = pd.DataFrame(om).reindex(w.index).fillna(0)
    ordinary = pd.Series((om.values * w.values).sum(1) / w.values.sum(1), index=w.index)
    add(sstat("DB8 ordinary-move names (CNT5 = 0, own larger side on the lag session): excess, ATR", ordinary, on), "DB8-ord", "descriptive")
    add(sstat("DB8 repeats minus ordinary-move names, ATR (WAY rule 4)", PS["B1"] - ordinary, len(ev)), "DB8", "supporting")
    e5 = u[u.REP5 & u.valid90_5 & (u.ctrl_n90_5 > 0) & u.e90_5.notna()]
    add(estat("DB9 entry at the 09:55 open: e_90, ATR (WAY rule 4)", e5, "e90_5"), "DB9", "supporting")
    add(estat("DB11 B1 without leveraged / inverse funds", ev[~ev.lev_inv], "e90"), "DB11", "descriptive")
    for t in sorted(ev.cost_tier.astype(str).unique()):
        add(estat(f"DB13 B1, LR8-strict cost tier {t}", ev[ev.cost_tier.astype(str) == t], "e90"), f"DB13-{t}", "descriptive")
    add(estat("POST-HOC B1 without hist_gap rows", ev[~ev.hist_gap], "e90"), "PH-B1-nogap", "post-hoc")

    # ---------------- trade form T-CONT (frozen direction: continuation), engine "KH-04 bar-return event study with costs"
    lg = ev[(ev.last_side == 1) & ev.tl_valid]; sh = ev[(ev.last_side == -1) & ev.ts_valid]
    shok = sh[sh.etb & ~sh.ssr]
    for nm, d, p in (("long", lg, "tl"), ("short, easy to borrow and not restricted", shok, "ts"), ("short, all names (beside)", sh, "ts")):
        for bn, col in (("before costs", f"{p}_gross_R"), ("after LR8", f"{p}_R_lr8"), ("after LR8-strict", f"{p}_R_strict")):
            add(estat(f"T-CONT {nm}, {bn}, R", d, col, stopped=float(d[f"{p}_stopped"].mean()) if len(d) else np.nan,
                      cost_lr8_R=float((d[f"{p}_gross_R"] - d[f"{p}_R_lr8"]).mean()) if len(d) else np.nan,
                      cost_strict_R=float((d[f"{p}_gross_R"] - d[f"{p}_R_strict"]).mean()) if len(d) else np.nan,
                      cost_lr8_bp_median=float(d.cost_lr8_bp.median()) if len(d) else np.nan,
                      cost_strict_bp_median=float(d.cost_strict_bp.median()) if len(d) else np.nan),
                f"TCONT-{nm.split(',')[0].split(' ')[0]}{'-all' if 'all' in nm else ''}-{bn.split(' ')[-1]}", "trade form")

    # ---------------- capture C1
    mv = pd.concat([u[u.y_up][["session", "symbol", "REP5", "last_side"]].assign(ms=1),
                    u[u.y_dn][["session", "symbol", "REP5", "last_side"]].assign(ms=-1)])
    mv["rep"] = mv.REP5.astype(float) * 100
    mv["rep_cont"] = (mv.REP5 & (mv.ms == mv.last_side)).astype(float) * 100
    mv["rep_rev"] = (mv.REP5 & (mv.ms == -mv.last_side)).astype(float) * 100
    g = mv.groupby("session")
    size = u.groupby("session").REP5.sum()
    add(sstat("C1 share of the day's 50 catalogue moves on REP5 names, %", g.rep.mean(), len(mv)), "C1-share", "capture",
        list_size=float(size.mean()), chance_random_list=float((100 * size / nEa).mean()))
    add(sstat("C1 share of the 50 moves on REP5 names with the move on the frozen (continuation) side, %", g.rep_cont.mean(), len(mv)), "C1-cont", "capture")
    add(sstat("C1 continuation-side share minus reversal-side share, points", g.rep_cont.mean() - g.rep_rev.mean(), len(mv)), "C1-cont-rev", "capture")
    ev["hit_same"] = np.where(ev.side_sign > 0, ev.y_up, ev.y_dn).astype(float) * 100
    add(estat("C1 per repeat name: P(mover today on the frozen side), %", ev, "hit_same"), "C1-hit", "capture")
    if "c_up" in ev:
        ev["c_same"] = np.where(ev.side_sign > 0, ev.c_up, ev.c_dn).astype(float) * 100
        add(estat("C1 chance line: matched controls, P(mover on the event's side), %", ev, "c_same"), "C1-chance", "capture")
        add(estat("C1 repeat name minus matched controls, same side, points", ev.assign(dd=ev.hit_same - ev.c_same), "dd"), "C1-lift", "capture")

    # ---------------- tiers and earnings (DA12; holdout pass)
    if by_tier:
        for t in sorted(u.tier.astype(str).unique()):
            ut = u[u.tier.astype(str) == t]; st_ = sc[sc.tier.astype(str) == t]; et = ev[ev.tier.astype(str) == t]
            tn = {"2y": "2-year history bars", "live": "Live session bars"}.get(t, t)
            d, *_ , n = rk("main", "BR", "B", d=st_)
            add(sstat(f"DA12 A1 on {tn}", d, n), f"DA12-A1-{t}", "supporting")
            d, r, b, n = a5_cell(ut)
            add(sstat(f"DA12 A5 on {tn}", d, n), f"DA12-A5-{t}", "supporting", level=float(r.mean()), base=float(b.mean()),
                ratio=float(r.mean() / b.mean()))
            d, rr, ro, n6, _ = a6_cell(ut)
            add(sstat(f"DA12 A6 on {tn}", d, n6), f"DA12-A6-{t}", "descriptive", ratio=float(rr.mean() / ro.mean()))
            add(estat(f"DA12 B1 on {tn}", et, "e90"), f"DA12-B1-{t}", "supporting")
        for nm, msk in (("inside an earnings window", u.earn_win), ("outside an earnings window", ~u.earn_win)):
            ue = u[msk]
            d, r, b, n = a5_cell(ue)
            add(sstat(f"DA12 A5 {nm} (rate of repeats minus rate of all names in that group)", d.dropna(), n),
                f"DA12-A5-earn{'in' if 'inside' in nm else 'out'}", "descriptive", level=float(r.mean()), base=float(b.mean()),
                ratio=float(r.mean() / b.mean()))
            add(estat(f"DA12 B1 {nm}", ev[ev.earn_win == (nm.startswith('inside'))], "e90"),
                f"DA12-B1-earn{'in' if 'inside' in nm else 'out'}", "descriptive")
    return pd.DataFrame(R), pd.DataFrame(PS)


def da13_stored(u):
    """Raw repeat rate on the STORED Live Move Hunt catalogue (names only), holdout pass only."""
    m = pd.read_csv(os.path.join(RUN, "..", "..", "..", "bdi", "moves", "moves.csv"), usecols=["date", "symbol", "set"], dtype=str)
    excl = {"2026-11-27", "2026-12-02", "2026-12-15", "2026-12-24"}
    m = m[~m.date.isin(excl) & (m.date <= "2026-12-23")]
    lists = {}
    for d, g in m.groupby("date"):
        g2 = g[g["set"] == "all"] if (g["set"] == "all").any() else g
        lists[d] = set(g2.symbol)
    ds = sorted(lists)
    rows = []
    for i in range(5, len(ds)):
        s = ds[i]; e = u[u.session == s]
        if not len(e):
            continue
        prior = set().union(*[lists[x] for x in ds[i - 5:i]])
        mem = e.symbol.isin(lists[s]); rep = e.symbol.isin(prior)
        if rep.sum() == 0:
            continue
        rows.append(dict(session=s, rate=100 * mem[rep].mean(), base=100 * mem.mean(), n_rep=int(rep.sum()),
                         all_set=bool((m[m.date == s]["set"] == "all").any())))
    t = pd.DataFrame(rows)
    st = sstat("DA13 stored Live Move Hunt catalogue: P(stored mover | on a stored list in the prior 5 stored sessions) minus base, points",
               t.set_index("session").rate - t.set_index("session").base, int(t.n_rep.sum()), level=float(t.rate.mean()),
               base=float(t.base.mean()), ratio=float(t.rate.mean() / t.base.mean()))
    st.update(cell="DA13", kind="descriptive", block="holdout", stored_sessions=len(ds), sets=json.dumps(m["set"].value_counts().to_dict()))
    return st, t


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def write_csv(df, p):
    with open(p, "w") as f:
        f.write(DISC); df.to_csv(f, index=False)


def load(split):
    u = pd.read_parquet(f"{DATA}/universe_{split}.parquet")
    c = pd.read_parquet(f"{DATA}/controls_{split}.parquet", columns=["split", "session", "key", "symbol", "ctrl_symbol"])
    assert set(u.split.astype(str).unique()) == {split} and set(c.split.astype(str).unique()) == {split}
    s = u.session.astype(str)
    if split == "dev":
        assert s.min() >= "2025-04-07" and s.max() <= "2026-05-21"
    else:
        assert s.min() >= "2026-06-01" and s.max() <= "2026-12-23"
    return own_excess(prep(u), c)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--mode", required=True, choices=["dev", "holdout"])
    a = ap.parse_args()
    fz = os.path.join(RUN, "frozen"); ho = os.path.join(RUN, "holdout")
    if a.mode == "dev":
        os.makedirs(fz, exist_ok=True)
        u = load("dev")
        print("DEV rows", len(u), "sessions", u.session.nunique())
        # --- own rebuild of the repeat flags from the catalogue lists (sessions 6..280 of DEV; warm-up lists not in the dev file)
        cat = pd.read_parquet(f"{DATA}/catalogue_dev.parquet")
        assert set(cat.split.astype(str).unique()) == {"dev"}
        cat["session"] = cat.session.astype(str); cat = cat[cat.top25.astype(bool)]
        ds = sorted(u.session.unique()); idx = {s: i for i, s in enumerate(ds)}
        best = cat.sort_values("move_atr", ascending=False).drop_duplicates(["session", "symbol"])
        best["i"] = best.session.map(idx); best["sd"] = np.where(best.side == "up", 1, -1)
        chk = u[["session", "symbol", "CNT5", "lag_last", "last_side", "REP5", "y"]].copy(); chk["i"] = chk.session.map(idx)
        cnt = np.zeros(len(chk), int); ll = np.zeros(len(chk), int); ls = np.zeros(len(chk), int)
        for k in range(1, 6):
            b = best[["i", "symbol", "sd"]].assign(i=best.i + k)
            mk = chk.merge(b, on=["i", "symbol"], how="left").sd.values
            hit = ~np.isnan(mk); cnt += hit
            first = hit & (ll == 0); ll[first] = k; ls[first] = mk[first].astype(int)
        ok = (chk.i >= 5).values
        ymine = chk.merge(best[["session", "symbol"]].assign(m=True), on=["session", "symbol"], how="left").m.fillna(False).values
        flagchk = dict(rows_checked=int(ok.sum()), sessions_checked=int(len(ds) - 5),
                       cnt5_mismatch=int((cnt[ok] != chk.CNT5.values[ok]).sum()),
                       lag_last_mismatch=int((ll[ok] != chk.lag_last.values[ok])[cnt[ok] > 0].sum()),
                       last_side_mismatch=int((ls[ok] != chk.last_side.values[ok])[cnt[ok] > 0].sum()),
                       target_mismatch_all_rows=int((ymine != chk.y.values).sum()))
        print("flag rebuild check", flagchk)
        # --- DEV numbers as registered: rankers fitted on DEV-fit, scored on DEV-score
        cf_fit = fit_all(u[u.dev_part == "fit"])
        T, PS = score_block(u, cf_fit, "dev", rank_mask=(u.dev_part == "score"))
        b1 = float(T.loc[T.cell == "B1", "avg"].iloc[0])
        assert np.sign(b1) == FROZEN_WAY_SIGN, "DEV sign of B1 differs from the frozen direction"
        # --- HOLDOUT rankers: refit on all 280 DEV sessions
        cf = fit_all(u)
        json.dump(dict(note="Educational only — not financial advice. Logistic regression, L2 C=1.0, per-session percentile "
                            "features; fitted on all 280 DEV sessions (2-year history bars). Used once on the HOLDOUT.",
                       holdout=cf, dev_fit=cf_fit, flag_rebuild_check=flagchk), open(os.path.join(fz, "ranker_coefs.json"), "w"), indent=1)
        write_csv(T, os.path.join(fz, "dev_scores.csv")); write_csv(PS.reset_index(), os.path.join(fz, "dev_per_session.csv"))
        pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 70)
        print(T[["cell", "n", "sessions", "avg", "wo_best", "wo_top2", "best_share", "day_t", "level", "base", "ratio"]].round(4).to_string())
        print("coef sha256", sha(os.path.join(fz, "ranker_coefs.json")))
        return
    # ------------------------------------------------------------------ HOLDOUT (once)
    os.makedirs(ho, exist_ok=True)
    out = os.path.join(ho, "holdout_scores.csv")
    assert not os.path.exists(out), "the holdout was already scored; no second run"
    cj = json.load(open(os.path.join(fz, "ranker_coefs.json")))
    u = load("holdout")
    print("HOLDOUT rows", len(u), "sessions", u.session.nunique())
    T, PS = score_block(u, cj["holdout"], "holdout", by_tier=True)
    st13, t13 = da13_stored(u)
    T = pd.concat([T, pd.DataFrame([st13])], ignore_index=True)
    write_csv(T, out); write_csv(PS.reset_index(), os.path.join(ho, "holdout_per_session.csv"))
    write_csv(t13, os.path.join(ho, "da13_stored_per_session.csv"))
    D = pd.read_csv(os.path.join(fz, "dev_scores.csv"), comment="#")
    cols = ["n", "sessions", "avg", "wo_best", "wo_top2", "best_share", "day_t", "level", "base", "ratio", "trade_avg", "trade_wo_best", "trade_wo_top2"]
    S = T[["cell", "kind", "row"] + [c for c in cols if c in T]].merge(D[["cell"] + [c for c in cols if c in D]], on="cell", how="left", suffixes=("_holdout", "_dev"))
    order = ["cell", "kind", "row"] + [f"{c}_{s}" for c in cols for s in ("dev", "holdout") if f"{c}_{s}" in S]
    write_csv(S[order], os.path.join(ho, "side_by_side.csv"))

    # ------------------------------------------------------------------ verdict by PREREG section 7 (readings fixed in FROZEN.md)
    g = lambda cell, col="avg", t=T: float(t.loc[t.cell == cell, col].iloc[0])
    gd = lambda cell, col="avg": g(cell, col, D)
    def who(cell, size_ok, da9):
        c = {"1_value>0_and_t>=1.67": g(cell) > 0 and g(cell, "day_t") >= HOLD_T,
             "2_>0_wo_best_and_wo_top2": g(cell, "wo_best") > 0 and g(cell, "wo_top2") > 0,
             "3_>0_on_DEV_and_both_tiers": gd(cell) > 0 and g(f"DA12-{cell}-2y") > 0 and g(f"DA12-{cell}-live") > 0,
             "4_size": bool(size_ok),
             "5_A6>0_t>=1.5_and_A4>0_and_DA9>0": g("A6") > 0 and g("A6", "day_t") >= 1.5 and g("A4") > 0 and g(da9) > 0}
        return c
    wa1 = who("A1", g("A1") >= 1.0, "DA9-A1"); wa5 = who("A5", g("A5", "ratio") >= 1.25, "DA9-A5")
    s = FROZEN_WAY_SIGN
    tc = {k: (g(f"TCONT-{k}-LR8-strict"), g(f"TCONT-{k}-LR8-strict", "wo_best"), g(f"TCONT-{k}-LR8-strict", "trade_avg"),
              g(f"TCONT-{k}-LR8-strict", "trade_wo_best")) for k in ("long", "short")}
    way = {"1_DEV_|t|>=1.5_and_holdout_t>=1.67_in_DEV_sign": abs(gd("B1", "day_t")) >= 1.5 and s * g("B1", "day_t") >= HOLD_T,
           "1a_DEV_|t|>=1.5": abs(gd("B1", "day_t")) >= 1.5, "1b_holdout_t>=1.67_in_DEV_sign": s * g("B1", "day_t") >= HOLD_T,
           "2_same_sign_wo_best_wo_top2_and_share<50%": s * g("B1", "wo_best") > 0 and s * g("B1", "wo_top2") > 0 and g("B1", "best_share") < 0.5,
           "3_both_tiers_own_adj_t>=1.5_raw_sign": s * g("DA12-B1-2y") > 0 and s * g("DA12-B1-live") > 0 and s * g("DB3-adj", "day_t") >= 1.5 and s * g("DB3-raw") > 0,
           "4_beats_DB8_and_holds_DB9": s * g("DB8") > 0 and s * g("DB9") > 0,
           "5_tradable_LR8strict>0_and_wo_best>0_one_side": any(v[0] > 0 and v[1] > 0 and v[2] > 0 and v[3] > 0 for v in tc.values())}
    p_a1 = all(wa1.values()); p_a5 = all(wa5.values())
    if p_a1:
        vw = "PASS (P0-WHO meets 1-5)"
    elif all(list(wa1.values())[:3]):
        vw = "PROMISING (P0-WHO meets 1-3, fails 4 or 5)"
    else:
        vw = "FAIL — absorbed: repeats are real, the 09:50 facts already carry them" + (
            " (finalist A5 meets its five conditions on the holdout as a measurement)" if p_a5 else " (finalist A5 does NOT meet its five conditions on the holdout)")
    w = list(way.values())
    if w[0] and all(w[3:]):
        vy = "PASS"
    elif w[0] and w[3] and w[4] and (w[5] != w[6]):
        vy = "PROMISING"
    else:
        vy = "FAIL — a repeat mover moves again, in no particular direction"
    V = dict(note="Educational only — not financial advice", holdout_bar_t=HOLD_T, WHO_A1=wa1, WHO_A5_finalist=wa5, WAY_B1=way,
             WAY_direction="continuation (+)", verdict_WHO=vw, verdict_WAY=vy, A5_meets_1_to_5=p_a5,
             coef_sha256=sha(os.path.join(fz, "ranker_coefs.json")), script_sha256=sha(os.path.abspath(__file__)),
             infra=dict(holdout_sessions=int(u.session.nunique()), b1_events=int(g("B1", "n")),
                        rep5_median=float(u.groupby("session").REP5.sum().median()), E_median=float(u.groupby("session").size().median())))
    json.dump(V, open(os.path.join(ho, "verdict.json"), "w"), indent=1)
    pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 60); pd.set_option("display.max_rows", 500)
    print(S[order].round(4).to_string())
    print(json.dumps(V, indent=1))


if __name__ == "__main__":
    main()
