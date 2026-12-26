"""GY-REVIEW classification (1226 copy of 1219; roster = Graveyard as of the 12-26 trunk config, gy-guests excluded, ROT-B8 arrivals of 12-28 listed not scored; + day-clustered t and avg R w/o top 2 days, mcf/analytics/robust.py) on the Graveyard-period record (research/workbench/GY_REVIEW.md). Educational only."""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
LIVE = Path(sys.argv[1]); LOTS = sys.argv[2]; OUT = sys.argv[3]
sys.path.insert(0, str(LIVE))
from mcf.report import winning_setups as WS
from mcf.analytics import robust as RB
RJ = json.load(open(sys.argv[4])); roster = RJ["roster"]; RET = set(RJ["incoming_1228"])
t = pd.read_parquet(LOTS)
t = t.rename(columns={"strategy": "setup"})
gy = t[t.account == "graveyard"]
rows = []
for s in roster:
    g = gy[gy.setup == s].sort_values(["date", "entry_et"])
    oth = t[(t.setup == s) & (t.account != "graveyard")]
    first = g.date.min() if len(g) else None
    pre = oth[oth.date < first] if first else oth
    r = dict(setup=s, n=len(g), pre_n=len(pre), preR=round(pre.r.sum(), 1) if len(pre) else None,
             pre_exbest=None, first=first, other_acct_since=", ".join(sorted(oth[oth.date >= first].account.unique())) if first else "")
    if len(pre):
        ps = WS.setup_stats(pre.assign(setup=s)[["setup", "date", "r"]]).iloc[0]
        r["pre_exbest"] = round(ps.exbest_avg_r, 3) if np.isfinite(ps.exbest_avg_r) else None
        r["pre_avg"] = round(pre.r.mean(), 3)
    if len(g):
        st = WS.setup_stats(g[["setup", "date", "r"]]).iloc[0]
        lv = WS.levels(WS.setup_stats(g[["setup", "date", "r"]])).iloc[0]
        d = g.groupby("date").r.sum()
        def _c20(x):
            sx = WS.setup_stats(x[["setup", "date", "r"]]).iloc[0]
            return bool(sx.n >= 20 and sx.total_r > 0 and np.isfinite(sx.exbest_avg_r) and sx.exbest_avg_r > 0)
        ever_c20 = any(_c20(g[g.date <= dd]) for dd in d.index)
        ever_cont = any(WS.levels(WS.setup_stats(g[g.date <= dd][["setup", "date", "r"]])).iloc[0]["contender"] for dd in d.index)
        r.update(sess=int(st.days), gyR=round(st.total_r, 1), avg=round(st.total_r / st.n, 3),
                 exbest=round(st.exbest_avg_r, 3) if np.isfinite(st.exbest_avg_r) else None,
                 share=round(st.best_share, 2) if np.isfinite(st.best_share) else None, green=round(st.green_rate, 2),
                 last5=round(d.tail(5).sum(), 1), last10=round(d.tail(10).sum(), 1), worst_day=round(d.min(), 1),
                 ever_contender_3015=bool(ever_cont), ever_c20=bool(ever_c20),
                 day_t=(lambda v: round(v, 2) if v is not None else None)(RB.day_t_daily({k: [int(c), float(v)] for k, (c, v) in g.groupby("date").r.agg(["count", "sum"]).iterrows()})),
                 wo_top2=(lambda v: round(v, 3) if v is not None else None)(RB.wo_top_days({k: [int(c), float(v)] for k, (c, v) in g.groupby("date").r.agg(["count", "sum"]).iterrows()}, 2)),
                 last_date=g.date.max(),
                 level={"primary": "P", "winning": "W", "contender": "C", "rated": "R"}.get(
                     next((k for k in ("primary", "winning", "contender", "rated") if lv[k]), None), "-"))
        promise = []
        if st.total_r > 0 and st.n >= 10: promise.append("total>0 on >=10")
        if d.tail(5).sum() > 3: promise.append("last5>+3R")
        if ever_c20: promise.append("Contender in GY")  # GY_REVIEW.md definition: >= 20 trades, total R > 0, avg R w/o best day > 0
        r["why"] = "; ".join(promise)
        if promise:
            r["cls"] = "Promise"
        elif st.n < 20 or st.days < 5:
            r["cls"] = "Still learning"
        else:
            arch = dict(tot=st.total_r <= 0, exb=(st.exbest_avg_r < 0) if np.isfinite(st.exbest_avg_r) else False,
                        l10=d.tail(10).sum() <= 0, nc=not ever_c20)
            if all(arch.values()):
                r["cls"] = "Archive candidate"; r["why"] = "all archive tests met (pending step-3 screen)"
            else:
                r["cls"] = "Still learning"; r["why"] = "misses archive test: " + ", ".join(k for k, v in arch.items() if not v)
    else:
        r.update(cls="Still learning", why="no Graveyard trades yet", level="-")
    if s in RET:
        r["cls"] = "Incoming 12-28 (not scored)"; r["why"] = "ROT-B8 Graveyard floor move, first Graveyard session 12-28; no Graveyard record yet"
    rows.append(r)
df = pd.DataFrame(rows)
df = df.sort_values(["cls", "gyR"], ascending=[True, False])
cols = ["setup", "cls", "why", "n", "sess", "gyR", "avg", "exbest", "share", "day_t", "wo_top2", "green", "last5", "last10", "worst_day",
        "ever_c20", "ever_contender_3015", "level", "first", "last_date", "pre_n", "preR", "pre_avg", "pre_exbest", "other_acct_since"]
df[cols].to_csv(OUT, index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30); pd.set_option("display.max_colwidth", 40)
print(df[cols].drop(columns=["other_acct_since"]).to_string(index=False))
print(df.cls.value_counts().to_dict())
