"""WK-09 item 3: pooled Live class board (family x side x gate x window) and the frozen top-third class list.

Source: Live (journal run kind paper/live, closed lots), every account EXCEPT the Graveyard, sessions 2026-12-02 ..
2026-12-31 (one rulebook: ARENA / U2; 21 sessions incl. the 12-24 half day), LR8 R after costs. Class = classes.py.
Columns: lots, setups, traded days, total R, avg R, avg R w/o best day, best-day share, avg R w/o top 2 days, day t
(t of the per-session mean R, mcf.analytics.robust.day_t).
Ranked classes: >= 40 lots AND >= 8 traded days (set from the lot / day counts only, before any R was looked at).
Rank = avg R w/o best day, descending. Top third = the first ceil(ranked / 3) classes.  Configurations: 1.
    python classboard.py <live.parquet> <config dir of the code branch> <outdir>
Educational only - not financial advice."""
import json, math, sys
from pathlib import Path
import pandas as pd
import classes as C
from mcf.analytics.robust import day_t

L = pd.read_parquet(sys.argv[1]); cfg = C.load_cfg(sys.argv[2]); O = Path(sys.argv[3]); O.mkdir(parents=True, exist_ok=True)
X = L[(L.date >= "2026-12-02") & (L.date <= "2026-12-31") & (L.acct != "graveyard") & ~L.dup].copy()
sd = X.groupby("strategy").side.agg(lambda s: 1 if (s > 0).mean() >= 0.5 else -1)
X["klass"] = [C.klass(s, sd[s], cfg) for s in X.strategy]


def stats(x):
    pd_ = x.groupby("date").R.agg(["sum", "size", "mean"]).sort_values("sum", ascending=False)
    n, tot = len(x), x.R.sum()
    wo = lambda k: (tot - pd_["sum"].iloc[:k].sum()) / (n - pd_["size"].iloc[:k].sum()) if len(pd_) > k else float("nan")
    return dict(lots=n, setups=x.strategy.nunique(), days=len(pd_), total_R=round(tot, 1), avg_R=round(tot / n, 3),
                avg_wo_best=round(wo(1), 3), best_day=pd_.index[0],
                best_share=round(pd_["sum"].iloc[0] / tot, 2) if tot > 0 else None,
                avg_wo_top2=round(wo(2), 3), day_t=round(day_t(pd_["mean"]), 2))


B = pd.DataFrame({k: stats(x) for k, x in X.groupby("klass")}).T.reset_index(names="klass")
B["ranked"] = (B.lots >= 40) & (B.days >= 8)
R = B[B.ranked].sort_values(["avg_wo_best", "klass"], ascending=[False, True]).reset_index(drop=True)
R["rank"] = R.index + 1
ntop = math.ceil(len(R) / 3)
R["group"] = ["TOP" if i < ntop else "REST" for i in range(len(R))]
U = B[~B.ranked].sort_values("lots", ascending=False); U["rank"] = None; U["group"] = "UNRANKED"
out = pd.concat([R, U], ignore_index=True)
out.to_csv(O / "class_board.csv", index=False)
(O / "TOP_THIRD_CLASSES.txt").write_text("\n".join(sorted(R[R.group == "TOP"].klass)) + "\n")
(O / "REST_CLASSES.txt").write_text("\n".join(sorted(R[R.group == "REST"].klass)) + "\n")
m = X.groupby("strategy").klass.first().reset_index().rename(columns={"strategy": "setup"})
m.sort_values("setup").to_csv(O / "setup_class_map.csv", index=False)
top, rest = X[X.klass.isin(R[R.group == "TOP"].klass)], X[X.klass.isin(R[R.group == "REST"].klass)]
summ = dict(window="2026-12-02..2026-12-31", sessions=int(X.date.nunique()), lots=int(len(X)), classes=int(len(B)),
            ranked=int(len(R)), top_third=int(ntop), in_sample_top=stats(top), in_sample_rest=stats(rest),
            unranked_lots=int(len(X) - len(top) - len(rest)))
(O / "class_board.json").write_text(json.dumps(summ, indent=1, default=str))
print(out.to_string()); print(json.dumps(summ, indent=1, default=str))
