"""B8 T3: the T1 regression on Live trades (LR8 R with the cost added back, minus the same-minute panel mean). Source: Live. Educational only - not financial advice."""
import json, numpy as np, pandas as pd
from lib import *
OUT = Path(__file__).parents[1] / "results"; P = Panel(); TR = Path(__file__).parents[2] / "2026-12-24-A-seat-use/data/trades.csv.gz"
TOP = json.load(open(Path(__file__).parents[4] / "docs/live/c20.json"))["top_c20"]; assert len(TOP) == 30   # exact ids, rank order
t = pd.read_csv(TR); t = t[t.date <= "2026-12-23"]; t["k"] = t.setup + "|" + t.symbol + "|" + t.entry_time.str[:16]; t = t.drop_duplicates("k")
e = pd.to_datetime(t.entry_time); m = e.dt.hour * 60 + e.dt.minute; t["bar"] = (m // 5 * 5 - 590) // 5
dk = {d: i for i, d in enumerate(P.days)}; sk = {s: i for i, s in enumerate(P.syms)}; lk = np.array([d >= "2026-10-06" for d in P.days])[P.day]; ix = np.flatnonzero(lk)
code = P.sym[ix].astype(np.int64) * 10**6 + P.slot[ix]; o = np.argsort(code); code, ix = code[o], ix[o]
rows, Zs, days_all = [], {}, []; rng = np.random.default_rng(20261227); W = rng.choice([-1., 1.], (5000, P.n_days))
for rank, key, fam, K, (D, sg), *_ in SU.S:
    x = t[t.setup == TOP[rank - 1]]; assert len(x), key; one = oneday(x.r, x.date)
    row = dict(rank=rank, setup=x.setup.iloc[0], fam=fam, live_n=one["n"], live_days=one["days"], live_avg=one["avg"], live_wo_best=one["wo_best"], live_best_share=one["best_share"], live_day_t=one["day_t"]); rows.append(row)
    if rank in SU.NOT_TESTABLE: continue
    # Live R is in stop distances, the panel in 0.25-ATR units: rescaled by STOP below (ADDENDUM 1)
    r = rule(key); s = x.symbol.map(sk); d = x.date.map(dk); q = (s * 10**6 + d * 63 + x.bar).fillna(-1).astype(np.int64).to_numpy(); j = np.clip(np.searchsorted(code, q), 0, len(code) - 1); hit = code[j] == q
    idx = ix[j[hit]]; good = P.keep[P.day[idx]]; idx = idx[good]; R = x.r.to_numpy()[hit][good] * STOP[r.geom]; row["matched"] = len(idx); row["match_share"] = len(idx) / len(x)
    if len(idx) < 15: continue
    g = np.asarray(P.a[f"g_{r.side}_{r.geom}"][idx], float); cost = g - P.net(r, idx); c = P.ctrl(r)[P.slot[idx]]; y = np.clip(R + np.nan_to_num(cost), -3, 3) - c; day = P.day[idx]
    b, se, tt, n, G, bo = dose(y, rk(sg * P.val(D, idx)), controls(P, idx, c, skip=(D,)), day); reading = n >= 30 and G >= 10
    row.update(n=n, days=G, b=b, se=se, t=tt, reading=reading, b_raw=slope(y, rk(sg * P.val(D, idx)), day)[0], market=np.nanmean(c), rest=np.nanmean(y))
    if reading: Zs[rank] = W[:, bo[0]] @ bo[1] / bo[2]
F = pd.DataFrame(rows).set_index("rank"); k = list(Zs); B = np.column_stack([Zs[i] for i in k]).mean(1); p = F.b[k].mean()
S = dict(readings=len(k), right=int((F.b[k] > 0).sum()), pooled=float(p), se=float(B.std()), t=float(p / B.std()), p=float((1 + (B >= p).sum()) / 5001), matched=float(F.matched.sum() / F.live_n[F.matched.notna()].sum()))
iv = 1 / F.se[k] ** 2; S['iv_pooled'] = float((F.b[k] * iv).sum() / iv.sum()); S['median'] = float(F.b[k].median()); F.to_csv(OUT / "t3_live.csv"); (OUT / "t3_summary.json").write_text(json.dumps(S, indent=1)); print(F.drop(columns="setup").round(3).to_string()); print(S)
