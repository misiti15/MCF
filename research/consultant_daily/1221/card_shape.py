"""CARD-SHAPE-1221 (consultant daily check-in 2026-12-21; research only, no live change, report-only card).
Educational only - not financial advice.
Pre-registered, 1 configuration. Both books rebuilt walk-forward (no hindsight, lots BEFORE each session only), N=10,
closed live lots of non-Graveyard accounts (run 1, LR8 R after costs, identical signals once, c20.lots_frame):
  BASE  = the card's rule (>= 20 lots, avg R w/o best day > 0, ranked by C20, not Graveyard-origin by today's assignments;
          the "live now" filter cannot be applied back in time).
  SHAPE = BASE + >= 8 active days (W1-BAR session floor) + best-day share < 50% (C3-BAR2 share rule); next by C20 fills.
Pass (fixed before scoring): paired daily difference SHAPE - BASE > 0 since ARENA (12-02..) AND over 11-16.. ,
difference w/o its best day > 0, and SHAPE's R w/o its best day > BASE's.
Usage: python card_shape.py <code_dir> <lots.pkl> <assignments.json> <out.csv>"""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, sys.argv[1])
from mcf.report import primary_candidates as PC
lots = pd.read_pickle(sys.argv[2]); ent = json.load(open(sys.argv[3]))["setups"]
every = sorted(lots.date.unique()); dates = [d for d in every if d >= "2026-11-16"]
rows = []
for d in dates:
    prior = lots[lots.date < d]
    b = PC.per_setup(prior)
    b = b[(b.n >= PC.MIN_TRADES) & (b.exbest_avg_r > 0)].sort_values(["c20", "n"], ascending=[False, False], kind="mergesort")
    b = b[[not PC.graveyard_origin(ent.get(s)) for s in b.index]]
    act = prior.groupby("setup").date.nunique().reindex(b.index)
    base = list(b.index[:10]); shape = list(b[(act >= 8) & (b.best_share < 0.5)].index[:10])
    today = lots[lots.date == d]
    rb = today[today.setup.isin(base)].r; rs = today[today.setup.isin(shape)].r
    rows.append(dict(date=d, base=rb.sum(), base_n=len(rb), shp=rs.sum(), shape_n=len(rs), n_shape=len(shape),
                     overlap=len(set(base) & set(shape))))
r = pd.DataFrame(rows); r["diff"] = r.shp - r.base
r.to_csv(sys.argv[4], index=False)
def s(x):
    t = x.mean() / (x.std() / np.sqrt(len(x))) if x.std() > 0 else np.nan
    return f"{x.sum():+.1f}R, {int((x > 0).sum())}/{len(x)} green, median {x.median():+.2f}, w/o best {x.sum() - x.max():+.1f}, worst {x.min():+.1f}, day t {t:+.2f}"
for lab, w in (("11-16..", r), ("ARENA 12-02..", r[r.date >= "2026-12-02"])):
    print(lab, "| BASE", s(w.base), "| SHAPE", s(w.shp), "| DIFF", s(w["diff"]), "| members", w.n_shape.min(), "-", w.n_shape.max(), "overlap", round(w.overlap.mean(), 1))
a = r[r.date >= "2026-12-02"]
ok = (a["diff"].sum() > 0) and (r["diff"].sum() > 0) and (a["diff"].sum() - a["diff"].max() > 0) and \
     (a.shp.sum() - a.shp.max() > a.base.sum() - a.base.max())
print("PASS" if ok else "FAIL")
