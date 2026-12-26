"""Rank of the recompute-only names minute by minute (is the trigger on the edge of the top-N cut?), final bars; plus Live's late list."""
from t4_lib import *
R = []
for a, n, d, s, N in [("livelab", "orb20_a-WB3", "2026-12-18", "STAG", 10), ("livelab", "orb20_a-WB3", "2026-12-10", "AVL", 10), ("livelab", "orb20_a-WB3", "2026-12-03", "LSCC", 10), ("testing", "orb20_a", "2026-12-02", "MVLL", 20), ("testingf", "BEG-ORB-orb15-inplay-stopOR", "2026-12-07", "FFIV", 20), ("testingf", "BEG-ORB-orb15-inplay-stopOR", "2026-12-17", "COR", 20)]:
    b = Book(a, d, [n]); i = b.pos()[s]; o = []
    for cut in (20, 21, 22, 23, 24, 25, 30):
        k, r, rk = b.ranks(b.counts(cut)); v = np.sort(-r[np.isfinite(r)])[:N + 1] * -1; o.append((f"{(570+cut)//60:02d}:{(570+cut)%60:02d}", rk.get(s), round(float(b.R[i, 19]), 2), "cut value", round(float(v[N - 1]), 2)))
    P_ = [p for p in polls(a, d) if "09:49" <= p["lm"] <= "09:56"][:3]; pr = [(p["t"], p["lm"], b.ranks(b.counts(hm(p["lm"]) + 1, {x: int(m[:2]) * 60 + int(m[2:]) - 570 for m, L in p["late"].items() for x in L}))[2].get(s)) for p in P_]
    c = b.st[s]; R.append(dict(setup=n, date=d, symbol=s, top_n=N, adv_m=round(c.avg_dollar_volume / 1e6, 1), rank_by_minute=o, rank_at_real_polls=pr)); print(R[-1])
json.dump(R, open("rank_edge.json", "w"), indent=1, default=str)
