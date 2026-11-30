"""SOLO-1130 POST-HOC addendum (coordinator / owner 2026-11-30, received after scoring): pile-up days.
Pile-up setup-day = lots that day > 3 x that setup's median lots per traded day, or > 20.
(1) Live leaderboard (same rule as candidates.py, data to 11-27) re-ranked (a) per setup-day: shrunk mean daily R =
    total R / (days + 20) ... i.e. mean daily R x days / (days + 20); (b) with pile-up days excluded: score = avg R x n / (n + 20)
    on the remaining lots (>= 20 trades). Which candidates lead only because of pile-up days.
(2) Solo bench books (WORK/solo_lots.parquet): R/week with and without pile-up days, per split.
Usage: python research/solo_1130/posthoc_pileup.py WORK OUTDIR. Educational only - not financial advice."""
import sys
import numpy as np, pandas as pd
from mcf.report.footrace import live_trades

W, OUT = sys.argv[1], sys.argv[2]
NOTE = "# Educational only - not financial advice. SOLO-1130 POST-HOC pile-up addendum (posthoc_pileup.py).\n"
C = pd.read_csv("research/solo_1130/candidates.csv", comment="#", index_col=0)


def flag(t, key="strategy"):
    n = t.groupby([key, "date"]).size().rename("lots").reset_index()
    med = n.groupby(key).lots.median()
    n["pile"] = (n.lots > 3 * n[key].map(med)) | (n.lots > 20)
    return t.merge(n[[key, "date", "lots", "pile"]], on=[key, "date"])


t = live_trades()
t = t[(t.account != "graveyard") & (t.date <= "2026-11-27")]
t = flag(t)
pile_days = t[t.pile].groupby(["strategy", "date"]).size()
print("live: pile-up setup-days", len(pile_days), "of", t.groupby(["strategy", "date"]).ngroups,
      "| lots share %.2f | R on pile-up days %.1f of %.1f" % (t.pile.mean(), t[t.pile].r.sum(), t.r.sum()))
rows = []
for s, g in t.groupby("strategy"):
    n = len(g); d = g.groupby("date").r.sum(); x = g[~g.pile]; nx = len(x)
    rows.append(dict(setup=s, n=n, days=len(d), score=g.r.mean() * n / (n + 20) if n else np.nan,
                     day_score=d.mean() * len(d) / (len(d) + 20), pile_days=int(g[g.pile].date.nunique()),
                     pile_lots=int(g.pile.sum()), pile_r=round(g[g.pile].r.sum(), 1), total_r=round(g.r.sum(), 1),
                     n_ex=nx, r_ex=round(x.r.sum(), 1), score_ex=x.r.mean() * nx / (nx + 20) if nx else np.nan))
L = pd.DataFrame(rows).set_index("setup")
el = L[L.n >= 20]
L["rank"] = el.score.rank(ascending=False)
L["rank_day"] = el.day_score.rank(ascending=False)
L["rank_ex"] = L[L.n_ex >= 20].score_ex.rank(ascending=False)
top_ex = set(L[L.rank_ex <= 25].index); top_day = set(L[L.rank_day <= 25].index)
D = L.loc[C.index].copy()
D["group"] = C.group
D["in_top25_ex_pileup"] = D.index.isin(top_ex)
D["in_top25_per_day"] = D.index.isin(top_day)
D["leads_only_by_pileup"] = (D.group == "TOP25") & ~D.in_top25_ex_pileup & (D.r_ex <= 0)
open(f"{OUT}/posthoc_live_rank.csv", "w").write(NOTE + D.round(3).to_csv())
new = L[(L.rank_ex <= 25) & ~L.index.isin(C.index)].sort_values("rank_ex")
open(f"{OUT}/posthoc_new_ex_pileup_top25.csv", "w").write(NOTE + new.round(3).to_csv())
pd.set_option("display.width", 250)
print(D[["group", "n", "days", "total_r", "pile_days", "pile_lots", "pile_r", "n_ex", "r_ex", "rank", "rank_day", "rank_ex",
         "in_top25_ex_pileup", "leads_only_by_pileup"]].round(2).to_string())
print("candidates leading only by pile-up days:", int(D.leads_only_by_pileup.sum()), "| TOP25 still top-25 ex pile-up:",
      int(D[D.group == "TOP25"].in_top25_ex_pileup.sum()), "| still top-25 per setup-day:", int(D[D.group == "TOP25"].in_top25_per_day.sum()))
print("non-candidates entering top 25 ex pile-up:", len(new))
print(new[["n", "n_ex", "r_ex", "score_ex", "rank", "rank_ex"]].round(3).to_string())

# (2) solo bench
S = pd.read_parquet(f"{W}/solo_lots.parquet")
S = flag(S, key="setup")
import json
R = json.load(open("research/solo_1130/out/results.json"))
wk = {sp: R["weeks"][sp] for sp in R["weeks"]}
rows = []
for s, g in S.groupby("setup"):
    r = {"setup": s}
    for sp in ("T2", "FIT", "CHECK"):
        x = g[g.split == sp]
        r[f"{sp}_r_wk"] = round(x.r.sum() / wk[sp], 2)
        r[f"{sp}_r_wk_ex_pile"] = round(x[~x.pile].r.sum() / wk[sp], 2)
        r[f"{sp}_pile_days"] = int(x[x.pile].date.nunique())
        r[f"{sp}_pile_lot_share"] = round(float(x.pile.mean()), 3) if len(x) else 0.0
    rows.append(r)
P = pd.DataFrame(rows).set_index("setup").loc[C.index]
open(f"{OUT}/posthoc_solo_pileup.csv", "w").write(NOTE + P.to_csv())
print(P.to_string())
print("positive CHECK & T2: with pile-ups", int(((P.CHECK_r_wk > 0) & (P.T2_r_wk > 0)).sum()), "| ex pile-ups",
      int(((P.CHECK_r_wk_ex_pile > 0) & (P.T2_r_wk_ex_pile > 0)).sum()))
