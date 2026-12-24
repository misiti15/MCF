"""[added] What the stop-only sample cannot see: journal-stop touches in full 1-min bars before the paper exit; bar holes near the worst lots; drift."""
import sys, os, json; import numpy as np, pandas as pd
D = sys.argv[1]; R = {}
t = pd.read_pickle(f"{D}/live.pkl").reset_index(drop=True); t = t[(t.acct != "mcf-data-graveyard") & ~t.meta.astype(str).str.contains("exit_parts")]
for c in ("entry_time", "exit_time"): t[c] = pd.to_datetime(t[c], utc=True, format="ISO8601")
out = []; hol = []
for d, g in t.groupby("date"):
    fr = [pd.read_parquet(p) for p in (f"{D}/bars/{d}.parquet", f"{D}/bars_extra/{d}.parquet") if os.path.exists(p)]
    b = pd.concat(fr).drop_duplicates(["symbol", "t"]); b["t"] = pd.to_datetime(b.t, utc=True); by = {k: v.sort_values("t") for k, v in b.groupby("symbol")}
    for r in g.itertuples():
        x = by.get(r.symbol)
        if x is None: out.append((r.Index, np.nan, np.nan)); continue
        m = x[(x.t >= r.entry_time.floor("min") + pd.Timedelta("1min")) & (x.t < r.exit_time.floor("min"))]
        h = (m.l <= r.stop - .01) if r.side > 0 else (m.h >= r.stop + .01)
        k = m.t[h]; out.append((r.Index, float(len(k) > 0), (r.exit_time - k.iloc[0]).total_seconds() if len(k) else np.nan))
        if (d, r.symbol) in {("2026-12-09", "BKE"), ("2026-12-09", "SYRE")} and r.exit_reason == "stop":
            gap = x.t.diff().dt.total_seconds() / 60; j = x[gap >= 5]
            hol.append((d, r.symbol, r.acct, str(r.exit_time), [f"{a} <- {q:.0f}m" for a, q in zip(j.t, gap[gap >= 5])]))
o = pd.DataFrame(out, columns=["i", "touch", "ago"]).set_index("i"); t = t.join(o); t["rk"] = (t.entry - t.stop).abs()
for k, g in t.groupby("exit_reason"):
    h = g[g.touch == 1]; R[k] = dict(n=len(g), with_bars=int(g.touch.notna().sum()), touched=len(h), avg_paper_r=round(h.r_multiple.mean(), 3), exits_ago_med_s=h.ago.median())
h = t[(t.touch == 1) & (t.exit_reason != "stop")]; n = len(t)
R["nonstop_missed"] = dict(lots=len(h), paper_minus_minus1R_sum=round((h.r_multiple + 1).sum(), 1), per_testing_lot=round((h.r_multiple + 1).sum() / n, 4), per_stop_lot=round((h.r_multiple + 1).sum() / 5466, 4), testing_lots=n)
R["holes"] = hol
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json"); z = json.load(open(p)); z["part2_added"] = R; json.dump(z, open(p, "w"), indent=1, default=float)
print(json.dumps(R, indent=0, default=float))
