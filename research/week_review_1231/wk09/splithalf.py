"""WK-09 item 2: independent split-half re-run (separate script, same journals as the 12-31 week review).

Source: Live (journal run kind paper/live, closed lots, every account incl. the Graveyard, whole history 2026-10-06 ..
2026-12-31), R after costs on the one LR8 basis (load.py). Unit = setup id, pooled over accounts.
Eligible: >= 30 lots AND >= 10 traded days (the review's universe: 171 setups).
Splits (fixed before running):
  ODD/EVEN   session index of the date in the list of all Live sessions (1st session = odd).
  FIRST/SECOND   each setup's own traded days in date order, first floor(n/2) days vs the rest.
Per half: trade average (mean R per lot) and day average (mean of the per-day mean R).
Readings: Spearman rank correlation of half A vs half B (trade avg, day avg); P(other half > 0 | this half > 0) and
P(other half > 0 | this half <= 0), both directions pooled, on the trade average.
Pre-registered reading (WEEKEND_TASKS WK-09.2): the original finding STANDS if the trade-average rank correlation is
below +0.10 AND the two conditional rates are within 10 points of each other. Primary = ODD/EVEN (the original cut);
FIRST/SECOND is reported beside it. Configurations: 1 (2 splits, both reported). No simulator, no rule.
    python splithalf.py <live.parquet> <outdir>
Educational only - not financial advice."""
import json, sys
from pathlib import Path
import pandas as pd
from scipy.stats import spearmanr

L = pd.read_parquet(sys.argv[1]); O = Path(sys.argv[2]); O.mkdir(parents=True, exist_ok=True)
L = L[~L.dup]
sess = {d: i + 1 for i, d in enumerate(sorted(L.date.unique()))}
g = L.groupby("strategy").agg(n=("R", "size"), d=("date", "nunique"))
elig = g[(g.n >= 30) & (g.d >= 10)].index
X = L[L.strategy.isin(elig)].copy()
X["odd"] = X.date.map(sess) % 2 == 1
rk = X.groupby("strategy").date.transform(lambda s: s.rank(method="dense"))
nd = X.groupby("strategy").date.transform("nunique")
X["first"] = rk <= (nd // 2)


def halves(col):
    rows = []
    for s, x in X.groupby("strategy"):
        a, b = x[x[col]], x[~x[col]]
        if not len(a) or not len(b):
            continue
        rows.append(dict(setup=s, n_a=len(a), n_b=len(b), days_a=a.date.nunique(), days_b=b.date.nunique(),
                         tr_a=a.R.mean(), tr_b=b.R.mean(), day_a=a.groupby("date").R.mean().mean(),
                         day_b=b.groupby("date").R.mean().mean()))
    return pd.DataFrame(rows)


def read(h):
    pos = lambda a, b: (int(((h[a] > 0) & (h[b] > 0)).sum()), int((h[a] > 0).sum()),
                        int(((h[a] <= 0) & (h[b] > 0)).sum()), int((h[a] <= 0).sum()))
    p1, p2 = pos("tr_a", "tr_b"), pos("tr_b", "tr_a")
    pp, pn, np_, nn = p1[0] + p2[0], p1[1] + p2[1], p1[2] + p2[2], p1[3] + p2[3]
    d1, d2 = pos("day_a", "day_b"), pos("day_b", "day_a")
    r = dict(setups=int(len(h)), rho_trade=round(float(spearmanr(h.tr_a, h.tr_b)[0]), 3),
             rho_day=round(float(spearmanr(h.day_a, h.day_b)[0]), 3),
             pos_then_pos=f"{pp}/{pn}", pos_then_pos_pct=round(100 * pp / pn, 1),
             neg_then_pos=f"{np_}/{nn}", neg_then_pos_pct=round(100 * np_ / nn, 1),
             day_pos_then_pos_pct=round(100 * (d1[0] + d2[0]) / (d1[1] + d2[1]), 1),
             day_neg_then_pos_pct=round(100 * (d1[2] + d2[2]) / (d1[3] + d2[3]), 1),
             share_pos_half=round(100 * pn / (pn + nn), 1))
    r["gap_pts"] = round(r["pos_then_pos_pct"] - r["neg_then_pos_pct"], 1)
    r["stands"] = bool(r["rho_trade"] < 0.10 and abs(r["gap_pts"]) <= 10)
    return r


out = {"source": "Live, all accounts incl. Graveyard, 2026-10-06..2026-12-31, LR8 R after costs", "sessions": len(sess),
       "lots": int(len(X)), "eligible_setups": int(len(elig)), "configs": 1}
for name, col in (("odd_even", "odd"), ("first_second", "first")):
    h = halves(col); h.round(4).to_csv(O / f"splithalf_{name}.csv", index=False)
    out[name] = read(h)
    big = h[(h.n_a >= 30) & (h.n_b >= 30)]                       # descriptive: both halves >= 30 lots
    out[name + "_both_halves_30"] = read(big) if len(big) > 10 else None
out["verdict"] = "original finding STANDS" if out["odd_even"]["stands"] else "original finding does NOT stand as written"
(O / "splithalf.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
