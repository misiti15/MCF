"""Checks decide.py with the project's own setup_stats and by rebuilding the crossings from lots. Educational only."""
import json, pandas as pd
from mcf.report.footrace import setup_stats
from decide import T, KN, rows, state, past
bad = 0
for e in rows:
    acc = ["gen"] if (e["rule"] == "GEN-GRADUATE" or e["setup"].startswith("GEN-261021-04")) else None
    g = T[(T.setup == e["setup"]) & (T.date <= e["cutoff"])]; g = g[g.account.isin(acc)] if acc else g
    r = setup_stats(g.rename(columns={"setup": "strategy"})).iloc[0]; l = e["live"]
    bad += any(abs(a - b) > 2e-4 for a, b in ((r.avg_r, l["avg"]), (r.wo_avg_r, l["wo"]), (r.t_day, l["t"]), (r.last10_r, l["last10"]), (r.n, l["n"]), (r.days, l["days"])))
print("rows", len(rows), "disagree with setup_stats", bad, "| knife days in table", len(KN["main"]))
C = pd.read_csv("../t2_sim/changed_lots.csv")
def alt(s, cut, date, ver):
    g = T[(T.setup == s) & (T.date <= cut)][["setup", "date", "symbol", "r"]]; c = C[(C.setup == s) & (C.date == date) & (C.version == ver)]
    for x in c[c.change == "removed"].itertuples(): g = g.drop(g[(g.date == date) & (g.symbol == x.symbol) & ((g.r - x.r).abs() < 2e-4)].index[0])
    a = c[c.change == "added"][["setup", "date", "symbol", "r"]]; g = pd.concat([g, a]); r = setup_stats(g.rename(columns={"setup": "strategy"})).iloc[0]
    d = g.groupby("date").r.agg(["sum", "size"]).tail(5)
    return dict(setup=s[:24], cut=cut, n=int(r.n), days=int(r.days), avg=round(r.avg_r, 4), wo=round(r.wo_avg_r, 4), t=round(r.t_day, 3), last10=round(r.last10_r, 2), shrunk=round(r.total_r / (r.n + 20), 4), last5=round(d["sum"].sum() / d["size"].sum(), 4))
print(alt("NM-AR-AM-gapdown-capitulation-long", "2026-12-14", "2026-12-10", "S1-")); print(alt("NM-AR-AM-gapdown-capitulation-long", "2026-12-18", "2026-12-10", "S1-")); print(alt("NM-HL-T75-pm-long", "2026-12-18", "2026-12-10", "S1+"))
app = [e for e in rows if e["kind"] in ("exit", "retired", "floor move")]
print("applied threshold moves", len(app), "setups", len({e["setup"] for e in app}), "with knife day", sum(e["knife_days"] > 0 for e in app), "cross", [e["setup"] for e in app if e.get("crosses_ends")], "with uncovered", sum(e["knife_no_r"] > 0 for e in app))
for n, p in {**state, **past}.items():
    if "detail_can_change" in p:
        for e in p["detail_can_change"]: print(n, e["setup"], e["account"], "live", e["live"], "low", e["low"], "high", e["high"], e["draw_share_other_answer"], e["knife_no_r"])
