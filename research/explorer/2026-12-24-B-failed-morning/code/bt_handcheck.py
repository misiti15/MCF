"""Re-walk 8 stored finalist trades straight from the panel arrays (no engine code) and rebuild their cost from the PREREG text.
Also ties the picks back to t5_fit.csv (FIT only). Run after bt_engine.py. Educational only - not financial advice."""
import lib, numpy as np, pandas as pd
T = pd.read_parquet(lib.DATA + "/bt_trades.parquet"); rows = []
S = pd.concat([T[(T.why == w) & (T.side == s) & (T.period == p)].sample(1, random_state=5) for w in ("stop", "time") for s in (1, -1) for p in ("FIT", "TEST")] + [T.loc[[T.gR.idxmin(), T.gR.idxmax()]], T[T.why == "eod"]])
for r in S.itertuples():
    z = np.load(f"{lib.DATA}/panel/{r.day}.npz"); i = list(z["sym"]).index(r.sym); o, h, l, c = (z[q][i].astype(float) for q in "ohlc"); e = r.k + 2; risk = .5 * z["atr"][i]; stop = o[e] - r.side * risk; x, why, at = None, None, None
    for b in range(e, 77):
        if np.isnan(o[b]): continue
        if (l[b] <= stop) if r.side > 0 else (h[b] >= stop):
            x = o[b] if b > e and r.side * (o[b] - stop) < 0 else stop; why, at = "stop", b; break
    if x is None: x, why, at = (o[77], "time", 77) if np.isfinite(o[77]) else (c[np.isfinite(c)][-1], "eod", 77)
    px, adv = o[e], z["adv"][i]; spread = max(8 if adv >= 1e9 else 10 if adv >= 1e8 else 12 if adv >= 5e7 else 16, 100 / px)
    sec = .278 if r.day < "2025-05-14" else 0 if r.day < "2026-04-04" else .206; taf = .000195 if r.day >= "2026-01-01" else .000166
    cost = 1 + spread + (max(4, 200 / px) if why == "stop" else max(1, 100 / px)) + sec + (taf + .0001) / px * 1e4 + 1.2 * (r.side < 0); R = r.side * (x - px) / risk
    rows.append(dict(day=r.day, sym=r.sym, side=r.side, entry_bar=e, entry=px, stop=stop, exit=x, why=why, exit_bar=at, hand_R=R, engine_R=r.gR, hand_net=R - cost / 1e4 * px / risk, engine_net=r.netR, same=why == r.why and abs(R - r.gR) < 1e-4 and abs(R - cost / 1e4 * px / risk - r.netR) < 1e-4))
H = pd.DataFrame(rows).round(4); H.to_csv(lib.RES + "/bt_handcheck.csv", index=False); print(H.to_string())
F = T[T.period == "FIT"]; print((F.side * F.rc - F.cost_mkt).groupby([F.finalist, F.day]).mean().groupby("finalist").mean().round(3).to_dict(), "expected 21.232 / 20.855")
print("median 1R bp", (5e3 * T.atr / T.px).median().round(1)); D = T.groupby(["finalist", T.day.ge("2026-10-06"), "period", "day"]).netR.mean(); print(D.groupby(level=[0, 1, 2]).agg(["size", "mean"]).round(3))
a, b = (T[T.finalist == f][["day", "sym"]] for f in T.finalist.unique()); print("overlap", len(a.merge(b)) / len(a)); print("day corr", T.groupby(["day", "finalist"]).netR.mean().unstack().corr().iloc[0, 1])
G = T.groupby(["finalist", "day"]).netR.mean(); print(G.groupby("finalist").nlargest(3).round(2)); print(T.groupby("finalist").apply(lambda g: g[g.day != "2025-04-09"].groupby("day").netR.mean().pipe(lib.stats)))
