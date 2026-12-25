"""B12 counts for the frozen plan: writes piles20 / bars_all, then how often, when, which side, and how well pile days can be matched. No return after a pile is computed.
Usage: MCF_ROOT=.. B12_DATA=.. python counts.py. Educational only - not financial advice."""
import numpy as np, pandas as pd, lib
E = pd.concat([lib.piles(r, 20) for r in ("old", "new")], ignore_index=True); E.to_parquet(lib.DATA / "piles20.parquet"); B = pd.concat([lib.bars(r) for r in ("old", "new")], ignore_index=True); B.to_parquet(lib.DATA / "bars_all.parquet")
ALL = ("FIT", "CHECK", "RECENT"); out = []; print("sessions", B.groupby("period").date.nunique().to_dict(), "| stocks >= $20M", B.groupby(B.date.str[:4]).n20.median().to_dict(), "| any", B.groupby(B.date.str[:4]).n.median().to_dict())
def row(name, V):
    for p, g in V.groupby("period"): out.append(dict(event=name, period=p, days=len(g), long=(g.side > 0).sum(), short=(g.side < 0).sum(), ran_with=(g.ran > 0).sum(), ran_against=(g.ran < 0).sum(), flat=(g.ran == 0).sum(), med_time=int(g.minute.median()) // 60 * 100 + int(g.minute.median()) % 60, before11=(g.minute < 660).mean().round(2), med_n=g.n.median(), med_share=g.share.median().round(3), rules=g.id.nunique(), top_rule=g.id.value_counts(normalize=True).iloc[0].round(2)))
for n in (20, 50, 100): row(f"fresh >= {n}", lib.events(E, n, periods=ALL))
row("fresh >= 5% of eligible", lib.events(E, minshare=.05, periods=ALL)); [row(f"{k} >= 50 (shown apart)", lib.events(E, 50, kind=k, periods=ALL)) for k in ("gate", "window")]
O = pd.DataFrame(out); O.to_csv("../results/counts.csv", index=False); print(O.to_string())
V = lib.events(E); print("years", V.year.value_counts().sort_index().to_dict(), "| side x class", V.groupby(["side", "mech"]).size().to_dict()); S = lib.events(E, unit="side")
e = E[(E.n >= 50) & (E.kind == "fresh") & (E.minute <= lib.LASTPILE) & E.period.isin(lib.MAIN)]; f = e[e.bar == e.groupby("date").bar.transform("min")].groupby(["date", "side"]).n.max().unstack()
b = E[(E.n >= 50) & (E.kind != "fresh")].groupby(["date", "side"]).bar.min().to_dict(); print("days with piles on both sides", int(S.groupby("date").size().eq(2).sum()), "| both sides in the first bar", int(f.notna().all(axis=1).sum()), "exact ties dropped", e.date.nunique() - len(V), "| event after an earlier window or gate pile of its side", sum(b.get((v.date, v.side), 99) < v.bar for v in V.itertuples()))
Q = lib.pool(E, B); W = lib.with_match_vars(V, B); C, G = lib.controls(W, Q); k = G.dist <= lib.MAXDIST
print("control pool", len(Q), "bars on", Q.date.nunique(), "days | match distance median, 90%, max", G.dist.quantile([.5, .9, 1]).round(2).tolist(), "| left out", (~k).groupby(V.period).sum().to_dict(), "| remaining gap (event minus controls, in spreads)", G[k][lib.MATCH].mean().round(3).to_dict())
print("signed by side", (G[k][lib.MATCH].mul(V.side[k], axis=0)).mean().round(3).to_dict(), "| control days", C[k.to_numpy()[C.ev]].date.nunique(), "most used", C[k.to_numpy()[C.ev]].groupby("date").size().max())
for p, n in V.period.value_counts().items(): print(p, n, "80% power bp at sd 35, t 1.96 / 2.24 / 2.23:", [round((z + .84) * 35 / n ** .5, 1) for z in (1.96, 2.24, 2.23)])
print("both", len(V), [round((z + .84) * 35 / len(V) ** .5, 1) for z in (1.96, 2.24)])
