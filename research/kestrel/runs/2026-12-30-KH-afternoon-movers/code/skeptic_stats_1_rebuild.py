"""Educational only — not financial advice.
KH-05 statistics skeptic, part 1: rebuild the gated cells with own code and put every carry / few-day / sign
statistic beside them. Bar study (2-year history bars + Live session bars); not Live trades. 0 Alpaca requests.
Run after the single holdout pass; the holdout was already scored, nothing here can change a verdict upward."""
import sys, json
sys.path.insert(0, __import__("os").path.dirname(__file__))
from skeptic_stats_common import *

dev = load("dev"); hold = load("holdout")
chk = {}

# ---- 1. own target, own fresh / carried, own percentiles
def top25(df, col):
    return rank(df, df[col].values) < 25
for nm, df in (("dev", dev), ("holdout", hold)):
    yu, yd = top25(df, "aft_mv_u_atr"), top25(df, "aft_mv_d_atr")
    my_y = yu | yd
    am = top25(df, "am_mv_u_atr") | top25(df, "am_mv_d_atr")
    pu, pd_ = top25(df, "aft_mv_u_pct"), top25(df, "aft_mv_d_pct")
    chk[nm] = dict(rows=len(df), sessions=int(df.session.nunique()), y_diff=int((my_y != df.y.values).sum()),
                   y_pct_diff=int(((pu | pd_) != df.y_pct.values).sum()), am_diff=int((am != df.am_y.values).sum()),
                   fresh_diff=int(((my_y & ~am) != df.fresh.values).sum()), movers=int(my_y.sum()))
    mx = 0.0
    for f in F9 + F12:
        x = df[f]
        pr = (x.groupby(df.session).rank(method="average") - 0.5) / df.groupby("session")[f].transform("size")
        pr = pr.fillna(0.5)
        dd = (pr - df[f + "_pr"]).abs()
        mx = max(mx, float(dd.max())); chk[nm]["pr_cells_diff_gt_1e-6_" + f] = int((dd > 1e-6).sum())
    chk[nm]["pr_max_abs_diff"] = mx

# ---- 2. own fits; compare with the frozen weights
FZ = json.load(open(os.path.join(RUN, "frozen", "ranker_coefs.json")))
fitrows = dev[dev.dev_part == "fit"]; scorerows = dev[dev.dev_part == "score"].reset_index(drop=True)
SETS = {"R1200": F9 + F12, "R950": F9, "BCLK": ["atr_pct", "rr5", "ladv"]}
M = {"dev": {k: fit(fitrows, v) for k, v in SETS.items()}, "holdout": {k: fit(dev, v) for k, v in SETS.items()}}
MP = {"dev": {k: fit(fitrows, SETS[k], "y_pct") for k in ("R1200", "R950")},
      "holdout": {k: fit(dev, SETS[k], "y_pct") for k in ("R1200", "R950")}}
nl = dev[~dev.lev]
MN = {"holdout": {k: fit(nl, SETS[k]) for k in ("R1200", "R950")}, "dev": {k: fit(nl[nl.dev_part == "fit"], SETS[k]) for k in ("R1200", "R950")}}
cd = 0.0
for k in SETS:
    fz = FZ["holdout"]["main"][k]; cols, w, b = M["holdout"][k]
    cd = max(cd, abs(b - fz["intercept"]), max(abs(w[i] - fz["coef"][c]) for i, c in enumerate(cols)))
chk["max_abs_coef_diff_vs_frozen"] = cd


def own_events(df, top):
    """Own B1: hedged move from prices; 5 nearest controls by |mv_950| in the same session x rng_am quintile x
    ATR% tercile, outside the top 50, ties A-Z; control takes the event's side."""
    ok = df.validcl.values & (df.p_e.values > 0) & np.isfinite(df.pxcl.values)
    adj = (np.log(df.pxcl.values / df.p_e.values) - df.beta.values * df.spy_lrcl.values) * df.p_e.values / df.atr14.values
    side = df.side12.values.astype(float)
    t = pd.DataFrame(dict(session=df.session.values, symbol=df.symbol.values.astype(str), q=df.rng_am_q5.values,
                          a=df.atr_t3.values, mv=df.mv_950.values, adj=adj, side=side, top=top, ok=ok,
                          lev=df.lev.values, tier=df.tier.values, fomc=df.fomc.values, me=df.m_e.values,
                          builder_adj=df.adjcl.values))
    out = []
    for _, g in t[t.ok].groupby(["session", "q", "a"], sort=False):
        ev = g[g.top & (g.side != 0)]; pool = g[~g.top].sort_values("symbol")
        if not len(ev) or not len(pool):
            continue
        pm, pa = pool.mv.values, pool.adj.values
        for r in ev.itertuples():
            o = np.argsort(np.abs(pm - r.mv), kind="stable")[:5]
            out.append((r.session, r.symbol, r.side * r.adj, r.side * pa[o].mean(), r.side, r.lev, r.tier, r.fomc, r.me,
                        abs(r.adj - r.builder_adj)))
    e = pd.DataFrame(out, columns=["session", "symbol", "own", "ctl", "side", "lev", "tier", "fomc", "m_e", "adjdiff"])
    e["e"] = e.own - e.ctl
    return e


rows = []; per = {}
for blk, df, key in (("DEV-score", scorerows, "dev"), ("HOLDOUT", hold, "holdout")):
    df = df.copy()
    rk = {k: rank(df, score(df, M[key][k])) for k in SETS}
    rk["BMOV"] = rank(df, df.rng_am.values)
    R = {k: rec(df, v)[0] for k, v in rk.items()}
    rkp = {k: rank(df, score(df, MP[key][k])) for k in MP[key]}
    P = {k: rec(df, v, ycol="y_pct")[0] for k, v in rkp.items()}
    f12, _, ftot = rec(df, rk["R1200"], within="fresh"); f95 = rec(df, rk["R950"], within="fresh")[0]
    cells = {"A1": R["R1200"] - R["R950"], "A2": R["R1200"] - R["BMOV"], "A3": R["R1200"] - R["BCLK"],
             "A4": P["R1200"] - P["R950"], "A5": (f12 - f95)[ftot >= 5]}
    lv = {"A1": (R["R1200"], R["R950"]), "A2": (R["R1200"], R["BMOV"]), "A3": (R["R1200"], R["BCLK"]),
          "A4": (P["R1200"], P["R950"]), "A5": (f12, f95)}
    for c, v in cells.items():
        rows.append(full(v, c, block=blk, lhs=float(lv[c][0].mean()), rhs=float(lv[c][1].mean()), n=len(df)))
        per[(blk, c)] = v
    # pooled (mover-weighted) recall, an alternative basis to the per-session mean
    for c, (a, b) in (("A1", ("R1200", "R950")), ("A2", ("R1200", "BMOV"))):
        ha, hb, tt = rec(df, rk[a])[1], rec(df, rk[b])[1], rec(df, rk[a])[2]
        rows.append(dict(row=c + " pooled over movers (not per session)", block=blk, avg=100 * float((ha.sum() - hb.sum()) / tt.sum()),
                         lhs=100 * float(ha.sum() / tt.sum()), rhs=100 * float(hb.sum() / tt.sum()), n=int(tt.sum())))
    # no leveraged funds (W5)
    d2 = df[~df.lev].reset_index(drop=True)
    a = rec(d2, rank(d2, score(d2, MN[key]["R1200"])))[0]; b = rec(d2, rank(d2, score(d2, MN[key]["R950"])))[0]
    rows.append(full(a - b, "DA9 A1 without leveraged / inverse funds", block=blk, lhs=float(a.mean()), rhs=float(b.mean()), n=len(d2)))
    # tiers (W3)
    if blk == "HOLDOUT":
        tier = df.groupby("session").tier.first()
        for tname in ("2y", "live"):
            for c in ("A1", "A2", "A4", "A5"):
                v = cells[c]; v = v[tier.reindex(v.index) == tname]
                rows.append(full(v, f"{c} tier {tname}", block=blk))
    # B1
    ev = own_events(df, rk["R1200"] < 50)
    d = ev.groupby("session").e.mean()
    rows.append(full(d, "B1 excess over 5 matched controls (ATR)", block=blk, n=len(ev), event_avg=float(ev.e.mean()),
                     own=float(ev.groupby("session").own.mean().mean()), own_t=tstat(ev.groupby("session").own.mean())))
    per[(blk, "B1")] = d
    chk[blk + "_B1"] = dict(events=len(ev), max_adj_diff_vs_builder=float(ev.adjdiff.max()), entries_before_1201=int((ev.m_e < 151).sum()))
    write_indexed(pd.DataFrame({**{c: v for c, v in cells.items()}, "B1": d, "rec_R1200": R["R1200"], "rec_R950": R["R950"], "rec_BMOV": R["BMOV"],
                  "rec_BCLK": R["BCLK"], "fresh_R1200": f12, "fresh_R950": f95, "movers": rec(df, rk["R1200"])[2], "fresh_movers": ftot,
                  "n_E12": df.groupby("session").size(), "tier": df.groupby("session").tier.first(),
                  "fomc": df.groupby("session").fomc.first()}), f"per_session_{key}.csv")

d = write(rows, "rebuild_rows.csv")
# compare with the holdout script's per-session table
hp = pd.read_csv(os.path.join(RUN, "holdout", "holdout_per_session.csv"), comment="#").set_index("session")
for c in ("A1", "A2", "A3", "A4", "A5", "B1"):
    mine = per[("HOLDOUT", c)]
    chk[f"holdout_{c}_max_abs_session_diff"] = float((mine - hp[c].reindex(mine.index)).abs().max())
json.dump(chk, open(os.path.join(OUT, "rebuild_checks.json"), "w"), indent=1)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
print(json.dumps({k: v for k, v in chk.items() if not isinstance(v, dict)}, indent=1))
for k in ("dev", "holdout"):
    print(k, {a: b for a, b in chk[k].items() if not a.startswith("pr_cells") or b})
print(d[["block", "row", "sessions", "avg", "median", "wo_best", "wo_top2", "wo_top5", "wo_top10", "trim10", "best_share", "top5_share"]].to_string())
print(d[["block", "row", "day_t", "carry_t5", "carry_t10", "carry_t20", "boot_t", "boot_lo", "boot_hi", "ac1", "pos", "neg", "zero", "sign_p", "wilcoxon_p", "flip_p"]].to_string())
