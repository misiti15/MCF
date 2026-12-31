"""Educational only — not financial advice.
KH-05 statistics skeptic, part 3: regime concentration, name concentration (two-way clustering), decision-time
buckets, a next-session placebo, list turnover, pooled A5. EVERY row is POST-HOC (counted in SKEPTIC_STATS.md).
Bar study (2-year history bars + Live session bars). 0 Alpaca requests."""
import sys, json
sys.path.insert(0, __import__("os").path.dirname(__file__))
from skeptic_stats_common import *

dev = load("dev"); hold = load("holdout")
S3 = F9 + ["rng_am", "rrng_am", "rng_60", "rng_30"]
rows = []; names = []; per = {}


def short(v, label, **kw):
    v = pd.Series(v).dropna().astype(float); a = v.values
    if len(a) < 3:
        return dict(row=label, sessions=len(a), avg=float(a.mean()) if len(a) else np.nan, **kw)
    s = np.sort(a)[::-1]
    return dict(row=label, sessions=len(a), avg=float(a.mean()), wo_best=float(s[1:].mean()), wo_top2=float(s[2:].mean()) if len(a) > 3 else np.nan,
                best_share=float(s[0] / s.sum()) if s.sum() > 0 else np.nan, day_t=tstat(a), carry_t5=nw(a, 5) if len(a) > 8 else np.nan,
                pos_share=float((a > 0).mean()), **kw)


for blk, fitdf, df in (("DEV-score", dev[dev.dev_part == "fit"], dev[dev.dev_part == "score"].reset_index(drop=True)),
                       ("HOLDOUT", dev, hold.copy())):
    m12, m95, m3 = fit(fitdf, F9 + F12), fit(fitdf, F9), fit(fitdf, S3)
    s12, s95 = score(df, m12), score(df, m95)
    df["r12"] = rank(df, s12); df["r95"] = rank(df, s95); df["rbm"] = rank(df, df.rng_am.values); df["r3"] = rank(df, score(df, m3))
    A = {"A1": rec(df, df.r12)[0] - rec(df, df.r95)[0], "A2": rec(df, df.r12)[0] - rec(df, df.rbm)[0],
         "A5": rec(df, df.r12, within="fresh")[0] - rec(df, df.r95, within="fresh")[0],
         "vsS3": rec(df, df.r12)[0] - rec(df, df.r3)[0]}
    per[blk] = A
    g = df.groupby("session")
    ses = pd.DataFrame(dict(month=g.session.first().str[:7], fomc=g.fomc.first(), tier=g.tier.first(),
                            breadth=g.rng_am.median(), carried=g.carried.sum(), movers=g.y.sum(),
                            dow=pd.to_datetime(g.session.first()).dt.dayofweek))
    # ---- regimes
    for c in ("A1", "A2", "A5", "vsS3"):
        v = A[c]
        for mth, ix in ses.groupby("month").groups.items():
            rows.append(short(v.reindex(ix), f"{c} month {mth}", block=blk, cut="month"))
        ix = v.index; half = len(ix) // 2
        rows.append(short(v.iloc[:half], f"{c} first half by date", block=blk, cut="half"))
        rows.append(short(v.iloc[half:], f"{c} second half by date", block=blk, cut="half"))
        for nm, col in (("morning breadth (median range / ATR of all names)", "breadth"), ("carried movers that session", "carried")):
            q = pd.qcut(ses[col].rank(method="first"), 3, labels=["low", "mid", "high"])
            for lab in ("low", "mid", "high"):
                rows.append(short(v.reindex(q.index[q == lab]), f"{c} by {nm}: {lab} third", block=blk, cut=col))
        rows.append(short(v.reindex(ses.index[ses.fomc]), f"{c} FOMC sessions", block=blk, cut="fomc"))
        rows.append(short(v.reindex(ses.index[~ses.fomc]), f"{c} other sessions", block=blk, cut="fomc"))
        for dw in range(5):
            rows.append(short(v.reindex(ses.index[ses.dow == dw]), f"{c} weekday {dw} (0 = Monday)", block=blk, cut="weekday"))
    mm = pd.Series({m: A["A1"].reindex(ix).mean() for m, ix in ses.groupby("month").groups.items()})
    names.append(dict(block=blk, item="A1 months positive / months", value=f"{int((mm > 0).sum())} / {len(mm)}", lo=float(mm.min()), hi=float(mm.max())))
    mm5 = pd.Series({m: A["A5"].reindex(ix).mean() for m, ix in ses.groupby("month").groups.items()})
    names.append(dict(block=blk, item="A5 months positive / months", value=f"{int((mm5 > 0).sum())} / {len(mm5)}", lo=float(mm5.min()), hi=float(mm5.max())))

    # ---- name concentration and two-way clustering of the extra hits
    t12, t95 = (df.r12.values < 50), (df.r95.values < 50)
    d = df.y.values * (t12.astype(int) - t95.astype(int))
    tot_movers = df.y.sum(); D = d.sum()
    by_s = pd.Series(d).groupby(df.session.values).sum(); by_n = pd.Series(d).groupby(df.symbol.values).sum()

    def cl_se(x):
        G = len(x); return math.sqrt(G / (G - 1) * float((x ** 2).sum() - 0 * G))
    # variance of the TOTAL D under H0 (mean 0), clustered
    v_s = float((by_s ** 2).sum()); v_n = float((by_n ** 2).sum()); v_i = float((d ** 2).sum())
    names += [dict(block=blk, item="pooled extra hits (R1200 − R950) / movers, points", value=100 * D / tot_movers),
              dict(block=blk, item="z clustered by session (H0: 0)", value=D / math.sqrt(v_s)),
              dict(block=blk, item="z clustered by name (H0: 0)", value=D / math.sqrt(v_n)),
              dict(block=blk, item="z two-way session + name (H0: 0)", value=D / math.sqrt(max(v_s + v_n - v_i, 1e-9))),
              dict(block=blk, item="names with any mover row", value=int(df[df.y].symbol.nunique())),
              dict(block=blk, item="share of R1200's flagged movers from its 20 most-flagged names (%)",
                   value=100 * float(df[df.y & t12].symbol.value_counts().head(20).sum() / (df.y & t12).sum())),
              dict(block=blk, item="share of all movers from the 20 most frequent mover names (%)",
                   value=100 * float(df[df.y].symbol.value_counts().head(20).sum() / tot_movers)),
              dict(block=blk, item="share of positive extra hits from the 20 names that gain most (%)",
                   value=100 * float(by_n.sort_values(ascending=False).head(20).sum() / by_n[by_n > 0].sum()))]
    for N in (20, 50, 100):
        drop = set(df[t12].symbol.value_counts().head(N).index)
        d2 = df[~df.symbol.isin(drop)].reset_index(drop=True)   # names removed from universe AND target
        v = rec(d2, rank(d2, score(d2, m12)))[0] - rec(d2, rank(d2, score(d2, m95)))[0]
        rows.append(short(v, f"A1 without the {N} names most often in R1200's top 50 (rankers not refitted)", block=blk, cut="names"))
    # ---- by the mover's decision time
    mdec = np.where(df.y_up.values & df.y_dn.values, np.minimum(df.aft_mdec_u.values, df.aft_mdec_d.values),
                    np.where(df.y_up.values, df.aft_mdec_u.values, df.aft_mdec_d.values)).astype(float)
    for lab, lo, hi in (("12:00-12:25", 150, 179), ("12:30-13:55", 180, 269), ("14:00-15:30", 270, 999)):
        df["_b"] = df.y.values & (mdec >= lo) & (mdec <= hi)
        r = {k: rec(df, df[k], within="_b")[0] for k in ("r12", "r95", "rbm", "r3")}
        rows.append(short(r["r12"] - r["r95"], f"A1 on movers whose best move is decided {lab}", block=blk, cut="decision time",
                          lhs=float(r["r12"].mean()), rhs=float(r["r95"].mean()), bmov=float(r["rbm"].mean()), s3=float(r["r3"].mean()),
                          share_of_movers=float(df._b.sum() / tot_movers)))
    # ---- next-session placebo: today's 12:00 list against the NEXT session's afternoon list of the same names
    nxt = df[["symbol", "gidx", "y"]].rename(columns={"y": "y_next"}); nxt["gidx"] = nxt.gidx - 1
    dn = df.merge(nxt, on=["symbol", "gidx"], how="left"); dn = dn[dn.y_next.notna()].reset_index(drop=True); dn["y_next"] = dn.y_next.astype(bool)
    a, b, c = rec(dn, dn.r12, ycol="y_next")[0], rec(dn, dn.r95, ycol="y_next")[0], rec(dn, dn.rbm, ycol="y_next")[0]
    rows.append(short(a - b, "PLACEBO: today's top 50, NEXT session's afternoon movers, R1200 − R950", block=blk, cut="placebo",
                      lhs=float(a.mean()), rhs=float(b.mean()), bmov=float(c.mean())))
    # ---- list turnover
    for k in ("r12", "r95", "rbm"):
        top = df[df[k] < 50][["symbol", "gidx"]]; prev = top.assign(gidx=top.gidx + 1, was=1)
        j = top.merge(prev, on=["symbol", "gidx"], how="left")
        names.append(dict(block=blk, item=f"share of today's top 50 ({k}) that were in the previous session's top 50 (%)", value=100 * float(j.was.notna().mean())))
    yy = df[df.y][["symbol", "gidx"]]; j = yy.merge(yy.assign(gidx=yy.gidx + 1, was=1), on=["symbol", "gidx"], how="left")
    names.append(dict(block=blk, item="share of today's afternoon movers that were afternoon movers the session before (%) [description of the target]", value=100 * float(j.was.notna().mean())))

# pooled A5 over DEV-score + HOLDOUT (316 sessions; post-hoc; cannot rescue W6)
a5 = pd.concat([per["DEV-score"]["A5"], per["HOLDOUT"]["A5"]]).sort_index()
r = full(a5, "A5 pooled DEV-score + HOLDOUT (different weights per block)")
rows.append(dict(row=r["row"], block="BOTH", cut="pooled", sessions=r["sessions"], avg=r["avg"], wo_best=r["wo_best"], wo_top2=r["wo_top2"],
                 best_share=r["best_share"], day_t=r["day_t"], carry_t5=r["carry_t5"], pos_share=r["pos"] / r["sessions"]))
d = write(rows, "regime_rows.csv"); n = write(names, "name_concentration.csv")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_colwidth", 95); pd.set_option("display.max_rows", 600)
print(d[~d.cut.isin(["weekday"])][["block", "row", "sessions", "avg", "wo_best", "wo_top2", "best_share", "day_t", "carry_t5", "pos_share", "lhs", "rhs", "bmov", "s3", "share_of_movers"]].to_string())
print(d[d.cut == "weekday"][["block", "row", "sessions", "avg", "day_t"]].to_string())
print(n.to_string())
