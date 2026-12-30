# Educational only — not financial advice
"""Educational only — not financial advice

KH-04 skeptic LEAK, part 6: POST-HOC looks (labelled, counted in SKEPTIC_LEAK.md; none can pass a gate or become a
finalist).  All on the own rebuild (skeptic_leak_universe.parquet).  Bar study on 2-year history bars + Live
session bars; not Live trades.
 PH1 pipeline sanity: events signed by TODAY's catalogue side (uses the future on purpose; proves the sign / hedge
     chain can show an effect; not a result)
 PH2 far-lag placebo: member on lags 21..25 (and none on lags 1..5 / any) -> how much of A5 is "name type"
 PH3 pre-open ranker: 5 pre-open facts (atr_pct, ladv, prng, rr5, pdv) with and without the repeat flags
 PH4 clean-names cut: no hist_gap rows, no name that ever had a 1.5x overnight price jump in the sample
 PH5 rebuilt repeat flag against the STORED Live Move Hunt catalogue as today's target
 PH6 survivorship: A5 for names that are gone from the last 20 packs vs names still there (DEV)
 PH7 morning bar holes per session (win files)
 PH8 concentration: top-20 names' share of repeat rows
"""
import os, json, math, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
warnings.simplefilter("ignore")
S = "/home/user/kh04-scratch"
ROOT = "/home/user/MCF/.kh_wt"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skeptic_leak")
U = pd.read_parquet(f"{S}/skeptic_leak_universe.parquet")
st = pd.read_csv(f"{S}/sessions.csv"); good = st[st.good].session.tolist()
rows = []
def stat(name, v, n=None, block="", **kw):
    v = pd.Series(v).dropna().sort_values(ascending=False).to_numpy()
    m = v.mean(); sd = v.std(ddof=1); t = m / (sd / math.sqrt(len(v))) if sd > 0 else 0.0
    tot = v.sum()
    r = dict(look=name, block=block, n=n, sessions=len(v), avg=m, wo_best=v[1:].mean(), wo_top2=v[2:].mean(),
             best_share=(v[0] / tot if tot > 0 else np.nan), day_t=t); r.update(kw); rows.append(r); return r
def a5(d, flag="REP5", y="y"):
    base = d.groupby("session")[y].mean() * 100; r = d[d[flag]].groupby("session")[y].mean() * 100
    return r - base, r.mean(), base.mean()
BL = {"dev": "DEV", "holdout": "HOLDOUT"}
# PH1
for b in BL:
    x = U[(U.split == b) & U.valid90 & (U.y_up ^ U.y_dn)]
    sgn = np.where(x.y_up, 1, -1)
    stat("PH1 sanity: adj90 signed by TODAY's side (future; not a result)", (x.assign(v=sgn * x.adj90)).groupby("session").v.mean(), len(x), BL[b])
# PH2 far lags
U = U.sort_values(["symbol", "g"]).reset_index(drop=True)
mem = {(g, s) for g, s in zip(U.g[U.y], U.symbol[U.y])}
gg, ss = U.g.to_numpy(), U.symbol.to_numpy()
far = np.array([any((gg[i] - k, ss[i]) in mem for k in range(21, 26)) for i in range(len(U))])
U["FAR"] = far & (U.g >= 45)
for b in BL:
    x = U[(U.split == b) & (U.g >= 45)]
    d, r, base = a5(x, "FAR"); stat("PH2 member on lags 21-25 (any)", d, int(x.FAR.sum()), BL[b], rate=r, base=base, ratio=r / base)
    x2 = x.assign(F2=x.FAR & ~x.REP5); d, r, base = a5(x2, "F2"); stat("PH2 member on lags 21-25, none on lags 1-5", d, int(x2.F2.sum()), BL[b], rate=r, base=base, ratio=r / base)
    x3 = x.assign(F3=x.REP5 & ~x.FAR); d, r, base = a5(x3, "F3"); stat("PH2 REP5, not a member on lags 21-25", d, int(x3.F3.sum()), BL[b], rate=r, base=base, ratio=r / base)
    d, r, base = a5(x, "REP5"); stat("PH2 REP5 (same sessions, reference)", d, int(x.REP5.sum()), BL[b], rate=r, base=base, ratio=r / base)
# PH3 pre-open ranker
PRE = ["atr_pct", "ladv", "prng", "rr5", "pdv"]
def feats(d, R):
    X = [d[f + "_pr"].to_numpy(float) for f in PRE]
    if R: X += [d[f"mem_{k}"].to_numpy(float) for k in range(1, 6)] + [d.CNT5.to_numpy(float) / 5]
    return np.column_stack(X)
def recall(d, score, k=50):
    t = d[["session", "symbol", "y"]].assign(s=score).sort_values(["session", "s", "symbol"], ascending=[True, False, True])
    t["r"] = t.groupby("session").cumcount()
    return 100 * t[t.r < k].groupby("session").y.sum() / t.groupby("session").y.sum()
dev = U[U.split == "dev"]; hold = U[U.split == "holdout"]
for bn, tr, te in (("DEV", dev[dev.dev_part == "fit"], dev[dev.dev_part == "score"]), ("HOLDOUT", dev, hold)):
    m0 = LogisticRegression(C=1.0, max_iter=5000).fit(feats(tr, 0), tr.y.astype(int)); m1 = LogisticRegression(C=1.0, max_iter=5000).fit(feats(tr, 1), tr.y.astype(int))
    r0, r1 = recall(te, m0.decision_function(feats(te, 0))), recall(te, m1.decision_function(feats(te, 1)))
    stat("PH3 pre-open ranker (5 facts) + repeat flags minus without, recall@50 points", r1 - r0, len(te), bn, rate=r1.mean(), base=r0.mean())
    if bn == "HOLDOUT":
        for t_ in ("2y", "live"):
            ses = set(te[te.tier == t_].session); dd = r1 - r0
            stat("PH3 pre-open ranker + repeat flags minus without", dd[dd.index.isin(ses)], None, f"HOLDOUT {t_}")
# PH4 clean names
D = pd.read_parquet(f"{S}/skeptic_leak_daily_all.parquet", columns=["symbol", "session", "open", "close"])
D = D[D.session.isin(good)].sort_values(["symbol", "session"])
D["pc"] = D.groupby("symbol").close.shift()
brk_names = set(D.symbol[np.abs(np.log(D.open / D.pc)) >= math.log(1.5)])
for b in BL:
    x = U[(U.split == b) & ~U.hist_gap & ~U.symbol.isin(brk_names)]
    d, r, base = a5(x); stat("PH4 A5, no hist_gap rows, no name with a 1.5x overnight jump ever", d, int(x.REP5.sum()), BL[b], rate=r, base=base, ratio=r / base)
    ev = x[x.REP5 & x.e90.notna()]; stat("PH4 B1 e90, same cut (controls unchanged)", ev.groupby("session").e90.mean(), len(ev), BL[b])
print("names with a 1.5x overnight jump on good sessions:", len(brk_names), "| eligible ever among them:", len(brk_names & set(U.symbol)))
# PH5 stored catalogue as target
mv = pd.read_csv(f"{ROOT}/research/bdi/moves/moves.csv", usecols=["date", "symbol", "set", "decision"])
assert mv.date.min() >= "2026-06-01"
h = U[U.split == "holdout"]
for nm, sub in (("all-set dates", mv[mv.set == "all"]), ("all-set, decided 09:50 or later", mv[(mv.set == "all") & (mv.decision >= "09:50")])):
    keys = set(zip(sub.date, sub.symbol)); dates = sorted(set(sub.date) & set(h.session))
    x = h[h.session.isin(dates)].copy(); x["ys"] = [(a, b) in keys for a, b in zip(x.session, x.symbol)]
    d, r, base = a5(x, "REP5", "ys")
    stat(f"PH5 P(STORED mover today | rebuilt REP5) - base, {nm}", d, int(x.REP5.sum()), "HOLDOUT live", rate=r, base=base, ratio=r / base,
         note=f"stored names inside E(s): {x.ys.sum()} of {len([1 for k in keys if k[0] in dates])}")
    x1 = x.assign(L1=x.mem_1); d, r, base = a5(x1, "L1", "ys")
    stat(f"PH5 P(STORED mover today | on yesterday's rebuilt list) - base, {nm}", d, int(x1.L1.sum()), "HOLDOUT live", rate=r, base=base, ratio=r / base)
# PH6 survivorship
last20 = set(pd.read_parquet(f"{S}/skeptic_leak_daily_all.parquet", columns=["symbol", "session"]).query("session >= @good[-20]").symbol)
x = U[U.split == "dev"]
for nm, sub in (("names gone from the last 20 packs", x[~x.symbol.isin(last20)]), ("names still in the last 20 packs", x[x.symbol.isin(last20)])):
    rr, bb = sub[sub.REP5].y.mean() * 100, sub.y.mean() * 100
    rows.append(dict(look=f"PH6 pooled rate, {nm}", block="DEV", n=int(sub.REP5.sum()), sessions=sub.session.nunique(), rate=rr, base=bb, ratio=rr / bb,
                     note=f"rows {len(sub)}, names {sub.symbol.nunique()}, share of rows with REP5 {sub.REP5.mean():.3f}"))
# PH7 holes in the morning window (09:51..11:28) per session
hol = []
for s in good[25:]:
    z = np.load(f"{S}/win/{s}.npz"); pres = np.isfinite(z["L"]).mean(axis=0)
    hol.append((s, float(np.median(pres)), float(pres.min()), int(pres.argmin()) + 21))
hol = pd.DataFrame(hol, columns=["session", "median_minute_coverage", "min_minute_coverage", "worst_minute"])
hol.to_csv(f"{OUT}/morning_coverage.csv", index=False)
print("morning coverage: lowest min/median ratio\n", hol.assign(r=hol.min_minute_coverage / hol.median_minute_coverage).nsmallest(6, "r").to_string())
# PH8 concentration
for b in BL:
    x = U[(U.split == b) & U.REP5]; vc = x.symbol.value_counts()
    rows.append(dict(look="PH8 top-20 names' share of repeat rows", block=BL[b], n=len(x), avg=float(vc.head(20).sum() / len(x)), note=", ".join(vc.head(20).index)))
R = pd.DataFrame(rows); R.to_csv(f"{OUT}/posthoc.csv", index=False)
pd.set_option("display.width", 300); pd.set_option("display.max_colwidth", 90); pd.set_option("display.float_format", lambda v: f"{v:.4f}")
print(R.to_string())
