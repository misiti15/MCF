"""B16 skeptic 1: compare the rebuild (sk1_rebuild.py) with the recorded events, event by event and as day averages.
python sk1_compare.py old|new -> results/sk1_match_*.csv, sk1_table_*.csv . Educational only - not financial advice."""
import glob, os, pickle, sys
from pathlib import Path
import numpy as np, pandas as pd
D = Path(os.environ["B16_DATA"]); T = Path(os.environ["B16_TMP"]) / os.environ.get("SK1_DIR", "sk1"); SFX = os.environ.get("SK1_SFX", ""); RES = Path(__file__).resolve().parents[1] / "results"; rg = sys.argv[1]
LO, HI = {"old": ("2021-04-01", "2024-09-30"), "new": ("2025-05-28", "2026-12-23")}[rg]; H = (15, 30, 60, 120)
ev, days, items = [], None, []
for f in sorted(glob.glob(str(T / f"{rg}_*.pkl"))):
    a, o, days = pickle.load(open(f, "rb")); ev.append(a); items.append((f, list(o)))
    for s, (t, p, A) in o.items(): globals().setdefault("PCT", {})[s] = pd.Series(p, index=t)
    del o
if rg == "new": assert days[60] == LO, days[60]
P = pd.DataFrame(PCT); q1, q2 = P.quantile(1 / 3, axis=1), P.quantile(2 / 3, axis=1); TER = (P.gt(q1, axis=0).astype(int) + P.gt(q2, axis=0)).where(P.notna())
S = np.zeros((3, 4, len(days), 48)); N = S.copy()                       # average eligible stock by day, bar, ATR% third
for f, _ in items:
    for s, (t, p, A) in pickle.load(open(f, "rb"))[1].items():
        g = TER[s].reindex(t).to_numpy()
        for k in range(3): j = g == k; x = A[:, j]; w = np.isfinite(x); S[k][:, t[j]] += np.where(w, x, 0); N[k][:, t[j]] += w
B = S / np.where(N >= 10, N, np.nan); me = pd.concat(ev); me = me[me.date.between(LO, HI)].reset_index(drop=True)
ti = pd.Series(range(len(days)), index=days); t = me.date.map(ti).to_numpy(); g = np.array([TER.at[a, b] for a, b in zip(t, me.symbol)]).astype(int)
for j, h in enumerate(H): me[f"x{h}"] = me[f"h{h}"] - B[g, j, t, me.k - 4]
sy = pickle.load(open(D / f"meta_{rg}.pkl", "rb"))["sym"]; e = pd.read_parquet(D / f"ev_{rg}.parquet", columns=["ev", "dir", "i", "k", "date", "beta", "atrp", "gap", "pf", "entry_ref", "ter"]); keep = (e.ev.isin([1, 5, 9, 10, 15]) & e.date.between(LO, HI) & (e.ter >= 0)).to_numpy()
r = pd.concat([e, pd.read_parquet(D / f"OUT_{rg}.parquet", columns=[f"h{h}" for h in H] + [f"b{h}" for h in H])], axis=1)[keep]; r = r[r[[f"h{h}" for h in H]].notna().all(axis=1)].copy(); r["symbol"] = np.array(sy)[r.i]; r["cost"] = np.where(r.gap.abs() >= .2, 3, 1) * (1 + np.where(r.k < 11, 1.4, 1)) * (100 / (r.pf * r.entry_ref) + 1) + 1.4
print(rg, "symbols mine", P.shape[1], "recorded", r.symbol.nunique(), "only one side:", sorted(set(P.columns[P.notna().any()]) ^ set(r.symbol))[:10])
K = ["ev", "dir", "symbol", "date"]; z = me.merge(r, on=K, how="outer", suffixes=("_m", "_r"), indicator=True); R1, R2 = [], []; ex = []
for (a, b), x in z.groupby(["ev", "dir"]):
    b2 = x[x._merge == "both"]; same = b2[b2.k_m == b2.k_r]; d60 = (same.h60_m - same.h60_r).abs()
    R1.append(dict(ev=a, dir=b, mine=(x._merge != "right_only").sum(), recorded=(x._merge != "left_only").sum(), both=len(b2), same_bar=len(same), matched_share=len(same) / len(x), only_mine=(x._merge == "left_only").sum(), only_rec=(x._merge == "right_only").sum(), other_bar=len(b2) - len(same), med_abs_diff60=d60.median(), p99_diff60=d60.quantile(.99), mean_diff60=(same.h60_m - same.h60_r).mean(), over1bp=(d60 > 1).mean(), no_print_mine=same.h60_m.isna().sum(), beta_diff=(same.beta_m - same.beta_r).abs().median(), atr_diff=(same.atr / same.yc / same.atrp - 1).abs().max(), cost_m=same.cost_m.mean(), cost_r=same.cost_r.mean()))
    ex.append(pd.concat([x[x._merge != "both"].head(3), b2[b2.k_m != b2.k_r].head(2)]))
def dayavg(x, col): g = x[np.isfinite(x[col])].groupby("date")[col].agg(["mean", "size"]); y = g["mean"][g["size"] >= 3]; return y
def st(y): return y.mean(), y.mean() / (y.std() / len(y) ** .5)
main = pd.read_csv(RES / ("main.csv" if rg == "old" else "recent.csv")).set_index(["ev", "dir", "min"])
for (a, b), x in me.groupby(["ev", "dir"]):
    for h in H:
        c = "up" if b > 0 else "down"; y = dayavg(x.assign(v=x[f"h{h}"] * b), "v"); v = dayavg(x.assign(v=x[f"x{h}"] * b), "v"); l = dayavg(x.assign(v=x[f"d{h}"] * b), "v"); m, tt = st(y); s = np.sign(m); w = np.sort(y * s)[::-1]; q = main.loc[(a, c, h)]; gc = x.groupby("date").cost.agg(["mean", "size"])
        R2.append(dict(ev=a, dir=c, min=h, n=int(np.isfinite(x[f"h{h}"]).sum()), n_rec=int(q.n), days=len(y), days_rec=int(q.days), move=m, move_rec=q.move, t=tt, t_rec=q.t, trade_avg=(x[f"h{h}"] * b).mean(), trade_avg_rec=q.trade_avg, excess=st(v)[0], excess_rec=q.excess, excess_t=st(v)[1], excess_t_rec=q.excess_t, late=l.mean(), late_rec=q.late, wo_best=s * w[1:].mean(), best_share=w[0] / w.sum(), cost_day=gc["mean"][gc["size"] >= 3].mean(), cost_day_rec=q.cost_day, cost=x.cost.mean(), cost_rec=q.cost))
pd.set_option("display.width", 280, "display.max_columns", 40, "display.max_rows", 99); R1, R2 = pd.DataFrame(R1), pd.DataFrame(R2)
print(R1.round(4).to_string()); print(R2.round(2).to_string()); c = R2.move - R2.move_rec; print("largest |move| gap", c.abs().max(), "excess gap", (R2.excess - R2.excess_rec).abs().max())
print(pd.concat(ex)[K + ["k_m", "k_r", "close", "yc", "beta_m", "beta_r", "gap", "_merge"]].to_string())
R1.to_csv(RES / f"sk1_match_{rg}{SFX}.csv", index=False, float_format="%.4f"); R2.to_csv(RES / f"sk1_table_{rg}{SFX}.csv", index=False, float_format="%.3f")
z.loc[(z._merge != "both") | (z.k_m != z.k_r), K + ["k_m", "k_r", "close", "yc", "atr", "_merge"]].to_parquet(T / f"diff_{rg}.parquet")
