"""B16 skeptic 1: 10 random recorded E10 DOWN events re-worked bar by bar from the raw parquet file with plain Python; also recounts the verdict table from the PREREG words.
python sk1_hand.py . Educational only - not financial advice."""
import os, pickle
from pathlib import Path
import pandas as pd, numpy as np
D = Path(os.environ["B16_DATA"]); RES = Path(__file__).resolve().parents[1] / "results"; out = []
f = pd.read_parquet(D / "factor.parquet").set_index(["symbol", "date"]).f
for rg, seed in (("old", 11), ("new", 12)):
    e = pd.read_parquet(D / f"ev_{rg}.parquet"); x = pd.read_parquet(D / f"OUT_{rg}.parquet", columns=["h60", "h120"]); sym = pickle.load(open(D / f"meta_{rg}.pkl", "rb"))["sym"]
    k = (e.ev == 10) & (e.dir == -1) & (e.date >= ("2021-04-01" if rg == "old" else "2025-05-28")) & (e.date <= ("2024-09-30" if rg == "old" else "2026-12-23")); p = e[k].sample(5, random_state=seed)
    spy = pd.read_parquet(D / f"5Min_{rg}/SPY.parquet").set_index("ts").open
    for r in p.itertuples():
        s = sym[r.i]; b = pd.read_parquet(D / f"5Min_{rg}/{s}.parquet"); b["day"] = b.ts.dt.strftime("%Y-%m-%d"); b["hm"] = b.ts.dt.strftime("%H:%M"); dd = sorted(b.day.unique()); i = dd.index(r.date)
        tr = []
        for j in range(i - 20, i):                                     # 20 prior sessions, one at a time
            q, y = b[b.day == dd[j]], b[b.day == dd[j - 1]]; pc = float(y.close.iloc[-1]); tr.append(max(float(q.high.max()), pc) - min(float(q.low.min()), pc))
        atr = sum(tr) / 20; pv = vol = 0.; trig = None; stretch = []
        day = b[b.day == r.date]
        for z in day.itertuples():
            pv += (z.high + z.low + z.close) / 3 * z.volume; vol += z.volume; g = (z.close - pv / vol) / atr; stretch.append(round(g, 3))
            if g <= -.75: trig = z; break
        t0 = trig.ts + pd.Timedelta(minutes=5); px = day.set_index("ts").open; ret = {}
        for h in (60, 120): t1 = t0 + pd.Timedelta(minutes=h); ret[h] = 1e4 * ((float(px[t1]) / float(px[t0]) - 1) - r.beta * (float(spy[t1]) / float(spy[t0]) - 1))
        bar = 570 + 5 * r.k; out.append(dict(symbol=s, date=r.date, recorded_bar=f"{bar//60:02d}:{bar%60:02d}", hand_bar=trig.hm, stretch_before=stretch[-2], stretch_at=stretch[-1], entry=float(px[t0]), rec60=x.h60[r.Index], hand60=ret[60], rec120=x.h120[r.Index], hand120=ret[120], raw_over_adj=f[(s, dd[i-1])]))
o = pd.DataFrame(out); pd.set_option("display.width", 220, "display.max_columns", 30); print(o.round(3).to_string()); o.to_csv(RES / "sk1_hand.csv", index=False, float_format="%.4f")
v = pd.read_csv(RES / "verdicts.csv"); a = v[v.ev > 0]; full = v.verdict.str.startswith("RULED"); print("all rows", v.verdict.value_counts().to_dict(), "| cells", len(a), a.verdict.value_counts().to_dict())
m = lambda a: np.maximum.reduce([a.lo.abs(), a.hi.abs(), a.excess_lo.abs(), a.excess_hi.abs()]) < a.cost_day; mine = m(a) & (a.trade_avg.abs() < a.cost) & (a.days >= 60)
print("ruled out by my reading", mine.sum(), "agree", (mine == a.verdict.str.startswith("RULED")).all()); s = np.sign(a.move); sv = (a.t.abs() > a.crit) & (a.move.abs() > a.cost_day) & (s * a.trade_avg > a.cost) & (s * a.excess_t >= 2) & (s * a.excess > a.cost_day); print("survivors", a[sv][["ev", "dir", "min"]].values.tolist())
print("undecided and not judged (<60 days)", (a.days < 60).sum()); u = a[a.verdict == "UNDECIDED"]; print(u.groupby(["ev", "dir"]).size().to_dict()); print("beat day-average cost and t line but not event-average cost:", a[(a.t.abs() > a.crit) & (a.move.abs() > a.cost_day) & ~sv][["ev", "dir", "min", "move", "trade_avg", "cost"]].round(1).values.tolist())
