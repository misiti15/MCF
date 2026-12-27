"""B17 an2, second look (POST HOC, Live, description only): the -0.10R line re-read by width alone, and setups grouped by stop in daily ATR. Reads an2_live_r.py output.
Pure arithmetic: wo_best x (own median stop / common stop), i.e. "the same move per share, had the setup used the common stop". Educational only - not financial advice."""
import os, sys
from pathlib import Path
import numpy as np, pandas as pd
RES = Path(__file__).resolve().parents[1] / "results"; LIVE = Path(os.environ["AN2_LIVE"]); sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from mcf.analytics.robust import day_t
pd.set_option("display.width", 220, "display.max_columns", 40); p = pd.read_csv(RES / "an2_setups.csv"); u = pd.read_parquet(LIVE / "an2_lots.parquet"); u = u[u.strategy.isin(p.setup)]; O, F = [], []
rep = (p.days >= 20) & (p.n >= 150)
for w in ("stop_bp", "stop_atr"):
    for nm, c in (("median setup", p[w].median()),) + ((("0.25 ATR", .25), ("0.50 ATR", .5), ("1.00 ATR", 1.)) if w == "stop_atr" else ()):
        q = p[p[w].notna()]; z = q.wo_best * q[w] / c; a, b = q.wo_best <= -.1, z <= -.1; r = rep[q.index]
        O.append(dict(width=w, common=nm, value=c, setups=len(q), at_line=a.sum(), at_line_common=b.sum(), in_only_because_tight=(a & ~b).sum(), out_only_because_wide=(~a & b).sum(), reps_ok=r.sum(), reps_at_line=(a & r).sum(), reps_in_because_tight=(a & ~b & r).sum(), reps_out_because_wide=(~a & b & r).sum()))
        if nm == "median setup": F.append(q[a != b].assign(width=w, wo_best_common=z[a != b])[["width", "setup", "n", "days", "stop_bp", "stop_atr", "wo_best", "wo_best_common", "day_t", "last10"]])
O, F = pd.DataFrame(O), pd.concat(F); O.to_csv(RES / "an2_line.csv", index=False, float_format="%.4f"); F.to_csv(RES / "an2_line_flips.csv", index=False, float_format="%.4f"); print(O.to_string()); print(F.round(3).to_string())
R = []
for nm, lo, hi in (("under 0.20 ATR", 0, .2), ("0.20-0.35 ATR (house)", .2, .35), ("over 0.35 ATR", .35, 9)):
    q = p[(p.stop_atr >= lo) & (p.stop_atr < hi)]; x = u[u.strategy.isin(q.setup)]; d = x.groupby("date").r.agg(["mean", "sum"]); R.append(dict(group=nm, setups=len(q), losers=(q.avgR < 0).sum(), n=len(x), days=len(d), stop_atr=q.stop_atr.median(), setup_avgR=q.avgR.mean(), setup_costR=q.costR.mean(), setup_net_atr=q.net_atr.mean(), lot_avgR=x.r.mean(), day_t=day_t(d["mean"]), wo_best=x[x.date != d["sum"].idxmax()].r.mean(), loser_avgR=q[q.avgR < 0].avgR.mean(), loser_net_atr=q[q.avgR < 0].net_atr.mean()))
R = pd.DataFrame(R); R.to_csv(RES / "an2_groups.csv", index=False, float_format="%.4f"); print(R.round(3).to_string())
q = p[p.stop_atr.notna()]; print("share of setups with median stop 0.20-0.35 ATR", q.stop_atr.between(.2, .35).mean(), "| variance of log bp stop explained by ATR of the names", np.corrcoef(np.log(q.stop_bp), np.log(q.stop_bp / q.stop_atr))[0, 1] ** 2)
for a, b in (("all", ""), ("before 12-02", "<"), ("from 12-02", ">=")): x = u if not b else u[u.date < "2026-12-02"] if b == "<" else u[u.date >= "2026-12-02"]; print(a, "lots", len(x), "stop bp", round(x.stop_bp.median(), 1), "stop ATR", round(x.stop_atr.median(), 3), "cost R", round(x.cost.mean(), 4), "avg R", round(x.r.mean(), 4))
