"""B15 skeptic 3 (meaning): does each named cause mean what the analysts say? Source: Live, LR8 R. Reuses a3_trading.prep for the entry/exit pieces. Truncated bar days (12-02, 12-15) are left out of any table that uses bars, kept for net R. Every cell counted; description only, no filter, switch or exit change.
Educational only - not financial advice."""
import numpy as np, pandas as pd
import lib15, a3_trading as a3
R = []
def add(t, lab, v, d): R.append(dict(table=t, cell=lab, **lib15.stat(v, d)))
def diff(t, lab, a, b): R.append(dict(table=t, cell=lab, n=a["n"] + b["n"], days=a["days"] + b["days"], avg=a["avg"] - b["avg"], t=(a["avg"] - b["avg"]) / np.hypot(a["se"], b["se"]), eq_day=a["eq_day"] - b["eq_day"]))
if __name__ == "__main__":
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); x = a3.prep(); x = x[x.bid.notna()].copy(); x["bad"] = x.date.isin(a3.BAD); x["per"] = np.where(x.arena, "ARENA", "PRE"); x["sd"] = np.where(x.side == 1, "long", "short")
    x["paper"] = x.gross; x["model"] = -x.cost; x["paid"] = x.friction + x.cost; x["before"] = x.r - x.friction; x["bounce"] = x.drift_in; x["pg"] = x.pick + x.group; x["pg1"] = x.pick1 + x.group; x["mg"] = x.market + x.group
    c = x[~x.bad]
    # 1 what is inside 'trading', and what is left without it
    for (s, p), g in c.groupby(["sd", "per"]):
        for k in ("r", "paper", "model", "paid", "friction", "timing", "before", "pg", "pg1"): add("1 pieces", f"{s} {p} {k}", g[k], g.date)
    L = c[c.side == 1]; g = L; [add("1 pieces", f"long ALL {k}", g[k], g.date) for k in ("r", "paper", "friction", "before")]
    # 2 does trading tell losers from winners? (outcome-sorted, so description only)
    for p, g in L.groupby("per"):
        dn = g.groupby("date").r.transform("sum"); k = g.groupby("setup").r.transform("sum")
        for l, q in (("winning days", g[dn > 0]), ("losing days", g[dn <= 0]), ("winning setups", g[k > 0]), ("losing setups", g[k <= 0])): [add("2 same in winners", f"{p} {l} {v}", q[v], q.date) for v in ("r", "friction", "trading1", "before")]
        D = g.groupby("date")[["r", "friction", "trading", "before", "mg", "pick"]].mean(); R.append(dict(table="2 day corr with net", cell=p, n=len(D), days=len(D), **{f"c_{v}": D.r.corr(D[v]) for v in ("friction", "trading", "before", "mg", "pick")}, sd_net=D.r.std(), sd_fric=D.friction.std()))
        W = g.groupby(["setup"]).filter(lambda q: len(q) >= 20 and q.date.nunique() >= 5); neg = [(q.trading.sum() < 0) for _, q in W.groupby("setup")]; R.append(dict(table="2 setups with negative trading", cell=p, n=len(neg), avg=np.mean(neg)))
    # 3 bid-ask bounce at entry by whether the stock was falling or rising into the signal, and stale closes
    for (s, p), g in c.groupby(["sd", "per"]):
        for l, q in (("all", g), ("last30 fell", g[g.last30 < 0]), ("last30 rose", g[g.last30 >= 0]), ("wide spread top fifth", g[g.spr_D >= g.spr_D.quantile(.8)])): add("3 bounce", f"{s} {p} {l}", q.bounce, q.date)
        q = g[g.c0 == g.c0n]; add("3 stale-ish entry (next close identical)", f"{s} {p}", q.pick, q.date)
    # 4 PRE v ARENA: lot weighting, and the -2R stop (later lots of a bad setup-day vanish). First-k lots are untouched by it
    x = x.sort_values(["date", "setup", "es"]); x["k"] = x.groupby(["date", "setup", "side", "account"]).cumcount(); A = x[x.side == 1]
    for l, q in (("all lots", A), ("first lot of setup-day", A[A.k == 0]), ("first 3", A[A.k < 3]), ("lot 4+", A[A.k >= 3]), ("no 11-25", A[A.date != "2026-11-25"]), ("sens days out", A[~A.date.isin(lib15.EXCL)])):
        s = {p: lib15.stat(g.r, g.date) for p, g in q.groupby("per")}; [R.append(dict(table="4 net", cell=f"{l} {p}", **v)) for p, v in s.items()]; diff("4 net ARENA-PRE", l, s["ARENA"], s["PRE"])
        q = q[~q.bad]; s = {p: lib15.stat(g.pick1, g.date) for p, g in q.groupby("per")}; [R.append(dict(table="4 pick1", cell=f"{l} {p}", **v)) for p, v in s.items()]; diff("4 pick1 ARENA-PRE", l, s["ARENA"], s["PRE"])
    # 5 same setup: was the PRE record selected? compare with other longs on the SAME days, and early v late half of PRE
    n = A.groupby(["setup", "per"]).size().unstack().fillna(0); P8 = n.index[(n.PRE >= 10) & (n.ARENA >= 10)]; A = A.assign(p8=A.setup.isin(P8)); print("P8 setups", len(P8))
    for p, g in A.groupby("per"):
        [add("5 kept v others", f"{p} {'kept' if f else 'others'}", q.r, q.date) for f, q in g.groupby("p8")]
        m = g.groupby(["date", "p8"]).r.agg(["sum", "size"]).unstack().dropna(); d = m["sum"][True] / m["size"][True] - m["sum"][False] / m["size"][False]; w = 1 / (1 / m["size"][True] + 1 / m["size"][False]); a = (d * w).sum() / w.sum(); se = np.sqrt(((d - a) ** 2 * w ** 2).sum()) / w.sum(); R.append(dict(table="5 same-day kept minus others", cell=p, n=int(m["size"].sum().sum()), days=len(d), avg=a, t=a / se))
    n10 = A[~A.arena].groupby("setup").r.agg(["mean", "size"]); n10 = n10[n10["size"] >= 10]; top = n10.index[n10["mean"] > 0]; ar = set(A[A.arena].setup); print("PRE setups >=10 lots", len(n10), "| PRE-positive kept trading in ARENA", np.mean([s in ar for s in top]).round(2), len(top), "| PRE-negative", np.mean([s in ar for s in n10.index[n10["mean"] <= 0]]).round(2), int((n10["mean"] <= 0).sum()))
    # 6 long v short in ARENA: day-paired difference of net (is there a long-only fault?)
    for p, g in x.groupby("per"):
        z = g.groupby(["date", "sd"]).r.sum().unstack().fillna(0); N = g.groupby("sd").size(); v = z.long / N.long - z.short / N.short; e = v - v.mean(); R.append(dict(table="6 long minus short net", cell=p, n=len(g), days=len(v), avg=v.sum(), t=v.mean() / (v.std(ddof=1) / len(v) ** .5), p=lib15.flip_p(v.to_numpy(), v.index)))
    # 7 pick: concentration by stock and by stock-day, later-exit reading
    P = L[L.arena]; q = P.groupby("symbol").pick1.sum().sort_values(ascending=False); print("pick1 total", q.sum().round(1), "top 5 names", q.head(5).round(1).to_dict(), "names", len(q))
    for l, v in (("pick1", P.pick1), ("pick1 equal per symbol-day", None), ("pick1 w/o top 5 names", P[~P.symbol.isin(q.index[:5])].pick1), ("pick1+group", P.pg1), ("pick1 clip3", P.pick1.clip(-3, 3))):
        if v is None: h = P.groupby(["date", "symbol"]).pick1.mean().reset_index(); add("7 pick", l, h.pick1, h.date); R[-1]["p"] = lib15.flip_p(h.pick1, h.date)
        else: add("7 pick", l, v, P.loc[v.index].date); R[-1]["p"] = lib15.flip_p(v, P.loc[v.index].date)
    o = pd.DataFrame(R); o.to_csv(lib15.RES / "sk3_meaning.csv", index=False); print(o[["table", "cell", "n", "days", "avg", "t", "eq_day", "day_t", "wo_best", "best_share", "p"]].round(3).to_string()); print(o[o.table.eq("2 day corr with net")].dropna(axis=1).round(2).to_string()); print("cells", len(o))
