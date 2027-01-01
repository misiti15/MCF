"""KH-16 lane B - analyst B, POST HOC rows on DEV (counted, never finalists) + an independent price check.
Educational only - not financial advice.  Source: bar study, 2-year history bars, DEV block only."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyst_b_stall as S

P = "/home/user/kh16-scratch/panel/"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "analyst_b")
ev0 = pd.read_parquet(P + "events_dev.parquet"); pr = pd.read_parquet(P + "pairs_dev.parquet")
ses = pd.read_csv(P + "sessions.csv", keep_default_na=False).set_index("session")
ev = S.add_outcomes(ev0)
pm, pp, pu = S.pair_table(pr, ev, "main", "dn"), S.pair_table(pr, ev, "placebo", "dn"), S.pair_table(pr, ev, "mirror", "up")
rows = []
for h in ("5", "15", "60", "cl"):
    rows.append(S.pair_row(f"PH-M{h}", f"POST HOC mirror pair value at h = {h}", pu, h)[0])
for h in ("5", "15", "60", "cl"):
    rows.append(S.pair_row(f"PH-P{h}", f"POST HOC placebo pair value at h = {h}", pp, h)[0])
for st in ("up", "flat", "down"):
    rows.append(S.pair_row(f"PH-S{st}", f"POST HOC B1 on S950 {st}-state sessions", pm[pm.session.map(ses.S950) == st], "30")[0])
# controls that do NOT trip within 30 minutes (defined by a future fact: description of contamination only)
notrip = ~((pm.c_t10 > pm.ctl_m) & (pm.c_t10 <= pm.ctl_m + 30))
rows.append(S.pair_row("PH-NT", "POST HOC B1, controls that do not trip within 30 min (future-defined)", pm[notrip], "30")[0])
rows.append(S.pair_row("PH-TR", "POST HOC B1, controls that DO trip within 30 min (future-defined)", pm[~notrip], "30")[0])
# winsorised pair values (1% / 99% of all X pair values), per-session mean
v = S.pair_values(pm, "30"); lo, hi = v.d_a.quantile([.01, .99]); v["w"] = v.d_a.clip(lo, hi)
rows.append(S.stat_row("PH-W", "POST HOC B1 winsorised 1/99%", v.groupby("session").w.mean(), len(v), v.w.mean()))
# B1 in bp as its own session series (full statistics)
g = v.groupby("session")
rows.append(S.stat_row("PH-BP", "POST HOC B1 in bp, full statistics", g.d_b.mean(), len(v), v.d_b.mean(), unit="bp"))
df = pd.DataFrame(rows); df.to_csv(os.path.join(OUT, "dev_posthoc.csv"), index=False, float_format="%.5f")
pd.set_option("display.width", 250, "display.max_columns", 40)
print(df[["row", "n", "sessions", "mean", "pooled", "wo_best_day", "wo_top2_days", "best_day_share", "day_t", "nw_t", "mean_bp", "x_level", "ctl_level"]].round(4).to_string(index=False))
print("post hoc rows:", len(df))

# independent price check (no statistic): c_30 of 400 main X and 400 controls rebuilt from the minute paths
px = pd.read_parquet(P + "paths_dev.parquet")
key = {(s, y): i for i, (s, y) in enumerate(zip(px.session, px.symbol))}
e = ev[(ev.side == "dn") & ev.line.isin(["1000", "0900"]) & (ev.m >= 20) & (ev.m <= 330) & ev.in_uliq].sample(800, random_state=7)
bad = chk = 0
for r in e.itertuples():
    i = key.get((r.session, r.symbol))
    if i is None: continue
    O = np.asarray(px.O.iloc[i], float); C = np.asarray(px.C.iloc[i], float)
    on = O[r.m + 1] if r.m + 1 < 390 else np.nan
    idx = np.where(np.isfinite(C[: r.m + 31]))[0]
    c30 = C[idx[-1]] if len(idx) else np.nan
    chk += 1
    for a, b in ((on, r.o_next), (c30, r.c30)):
        if np.isnan(a) and (b is None or np.isnan(b)): continue
        if not (abs(a - b) <= 1e-3 * max(1, abs(b))): bad += 1
print("price check events", chk, "mismatches", bad)
