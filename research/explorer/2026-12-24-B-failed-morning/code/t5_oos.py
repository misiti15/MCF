"""T5 out-of-sample: the two frozen finalists on FIT / TEST / pooled, every bar except the control difference. bp of price, one value per day.
Market mean = every common stock, same side, same minute, same borrow filter and cost. SPY cost = 2.3 bp + fees (+1.2 borrow when short).
Educational only - not financial advice"""
import json, lib, rules, numpy as np, pandas as pd
F = [tuple(int(x) if x.isdigit() and i == 1 else x for i, x in enumerate(s.split("|"))) for s in json.load(open(lib.RES + "/finalists.json"))["finalists"]]
EV = {p: rules.prep("ev", p) for p in ("FIT", "TEST")}; LT = {p: rules.prep("late", p) for p in ("FIT", "TEST")}
both = lambda T, r, w=1.: pd.concat([rules.rule(T[p], r, w) for p in ("FIT", "TEST")])
rows = []; days = {}; S = lambda v, **k: rows.append({**k, **lib.stats(v)})
info = pd.concat(EV.values()).groupby("day").agg(s=("s", "first"), k=("k", "first"), spyc=("spyc", "first"), spy_px=("spy_px", "first"))
spy_g = info.s * info.spyc; spy = spy_g - [2.3 + lib.fees_bp(d, p) + 1.2 * (s < 0) for d, p, s in zip(info.index, info.spy_px, info.s)]
allT = {p: t.assign(qF1=9) for p, t in EV.items()}; mk = both(allT, ("F1", 9, "out", "c", "with"))
def cuts(v, name, what):
    d = v.index; s = info.s.reindex(d).to_numpy()
    for c, m in dict(FIT=d <= "2025-12-31", TEST=d >= "2026", POOLED=d > "", TEST_to_1005=(d >= "2026") & (d < "2026-10-06"), TEST_from_1006=d >= "2026-10-06",
        POOLED_long_downfail=s > 0, POOLED_short_upfail=s < 0, FIT_long=(s > 0) & (d < "2026"), FIT_short=(s < 0) & (d < "2026"), TEST_long=(s > 0) & (d >= "2026"), TEST_short=(s < 0) & (d >= "2026")).items():
        S(v[m], series=name, what=what, cut=c)
for r in F:
    n = "|".join(map(str, r)); a = both(EV, r); days[n] = a.net
    for w, v in dict(net=a.net, gross=a.gross, late_net=both(LT, r).net, wide2_net=both(EV, r, 2.).net, minus_market=a.net - mk.net, minus_market_gross=a.gross - mk.gross, minus_spy=a.net - spy).items(): cuts(v, n, w)
for w, v in dict(net=mk.net, gross=mk.gross).items(): cuts(v, "ALL_COMMON", w)
for w, v in dict(net=spy, gross=spy_g).items(): cuts(v, "SPY", w)
R = pd.DataFrame(rows); R.to_csv(lib.RES + "/t5_oos.csv", index=False); pd.set_option("display.width", 220, "display.max_rows", 500); print(R.to_string())
X = pd.DataFrame(days); X["ALL"], X["SPY"], X["s"], X["k"] = mk.net, spy, info.s, info.k; X.round(2).to_csv(lib.RES + "/t5_oos_days.csv")
print(X.drop(columns=["s", "k"]).corr().round(3).to_string())
for p, t in EV.items():
    u, w = (t["q" + F[0][0]] == F[0][1]), (t["q" + F[1][0]] == F[1][1]); g = t.assign(u=u, w=w, b=u & w).groupby("day")[["u", "w", "b"]].sum()
    print(p, "names/day", g.mean().round(1).to_dict(), "overlap of picks", round((g.b / g.u).mean(), 3), "beta picks/all", [round(t.beta[q].mean(), 2) for q in (u, w)], round(t.beta.mean(), 2))
for n in days:
    z = X.sort_values(n); print(n, "\nWORST\n", z.head(5).round(1).to_string(), "\nBEST\n", z.tail(5)[::-1].round(1).to_string())
q = X.copy(); q.index = q.index.str[:7]; M = q.groupby(level=0)[list(days) + ["ALL", "SPY"]].agg("mean"); M["n"] = q.groupby(level=0).size(); M.round(1).to_csv(lib.RES + "/t5_oos_months.csv"); print(M.round(1).to_string())
