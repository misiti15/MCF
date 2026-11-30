"""VPRIMARY-1130 Part 3: "one setup is enough?" Every setup with >= 20 live trades 10-23..11-27 (non-Graveyard accounts,
run 1, LR8 after costs, identical signals once): green traded-day rate, green rolling 3-traded-session rate, green-week
rate (weeks it traded), max losing streak (traded sessions), avg R w/o best day, best-day share, day-clustered t; plus the
committed bench10 summaries (FIT / CHECK / T2; locked block never read). Descriptive: 0 configs.
Usage: python singles.py WORK OUTDIR. Educational only - not financial advice."""
import json, sys
import numpy as np, pandas as pd

W, OUT = sys.argv[1], sys.argv[2]
J = pd.read_parquet(f"{W}/lots.parquet")
wk = lambda d: pd.Timestamp(d).to_period("W-FRI").strftime("%m-%d")
BM = json.load(open("research/ultimate_1119/top10/benchmark.json"))["setups"]
VA = json.load(open("research/ultimate_1119/top10/variants.json"))["variants"]
bench = {}
for k, v in BM.items():
    bench[k] = v["home"]
for k, v in VA.items():
    for e in v.get("entries", []):
        bench.setdefault(e, {kk: v[kk] for kk in ("T1_fit", "T1_check", "T2") if kk in v})
rows = []
for s, x in J.groupby("strategy"):
    if len(x) < 20:
        continue
    dr = x.groupby("date").r.sum().sort_index(); v = dr.to_numpy(); n = len(x); tot = v.sum(); bd = v.max()
    g3 = [v[i:i + 3].sum() > 0 for i in range(len(v) - 2)]
    w = dr.groupby([wk(d) for d in dr.index]).sum()
    streak = mx = 0
    for a in v:
        streak = streak + 1 if a < 0 else 0; mx = max(mx, streak)
    bdn = (x.date == dr.idxmax()).sum()
    t = v.mean() / (v.std(ddof=1) / np.sqrt(len(v))) if len(v) > 2 and v.std() > 0 else np.nan
    b = bench.get(s, {})
    rows.append(dict(setup=s, accts="/".join(sorted(x.acct.unique())), side="L" if x.side.mean() > 0 else "S", trades=n,
                     days=len(v), total_r=round(tot, 1), avg_r=round(tot / n, 3),
                     avg_r_wobd=round((tot - bd) / (n - bdn), 3) if n > bdn else None,
                     best_share=round(bd / tot, 2) if tot > 0 else None, tag="1 day" if tot > 0 and bd / tot >= 0.5 else "",
                     t_day=round(t, 2), green_day=round((v > 0).mean(), 2), green_3s=round(np.mean(g3), 2) if g3 else None,
                     green_wk=f"{(w > 0).sum()}/{len(w)}", green_wk_rate=round((w > 0).mean(), 2), max_red_streak=mx,
                     shrunk=round(n / (n + 150) * (tot / n) + 150 / (n + 150) * -0.10, 3),
                     bench_check=(b.get("T1_check") or {}).get("avg_r"), bench_t2=(b.get("T2") or {}).get("avg_r"),
                     bench_fit=(b.get("T1_fit") or {}).get("avg_r"),
                     bench_check_rps=(b.get("T1_check") or {}).get("total_r_per_session"),
                     bench_t2_rps=(b.get("T2") or {}).get("total_r_per_session")))
D = pd.DataFrame(rows).sort_values(["green_wk_rate", "green_3s", "total_r"], ascending=False)
D.to_csv(f"{OUT}/singles.csv", index=False)
print("setups", len(D), "| green in >= 4 of 5+ weeks:", ((D.green_wk_rate >= 0.8) & (D.green_wk.str.split("/").str[1].astype(int) >= 5)).sum())
print("green weeks > 50%:", (D.green_wk_rate > 0.5).sum(), "| total R > 0:", (D.total_r > 0).sum(), "| wobd > 0:", (D.avg_r_wobd > 0).sum(),
      "| wobd>0 & no 1-day tag:", ((D.avg_r_wobd > 0) & (D.tag == "")).sum())
pd.set_option("display.width", 250)
print(D.head(25).drop(columns=["accts"]).to_string(index=False))
print(D[D.bench_check.notna()].drop(columns=["accts"]).to_string(index=False))
