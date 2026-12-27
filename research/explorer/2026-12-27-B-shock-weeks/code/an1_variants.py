"""B18 analyst 1, post hoc description: stricter shock definitions (subsets of the scored days). Variant 1.75 needs extra bars: NOT RUN. Educational only - not financial advice."""
import numpy as np, pandas as pd, lib, stats
S = {t: int(s) for t, s in pd.read_csv(f"{stats.HERE}/results/fit.csv")[["test", "sign"]].itertuples(index=False)}; O = []
base = {w: stats.load(w) for w in ("fit", "hold")}
for name, k, f in (("main", 2.0, 1.5), ("mult2.5", 2.5, 1.5), ("floor2.0", 2.0, 2.0)):
    q = lib.shock(k, f); q = q[q.shock].set_index("date").ep
    for w, r in base.items():
        s = r[r.use == "shock"]; full = lib.shock(k, f); full = full[full.shock & ~full.date.isin(lib.HALF) & (full.n >= 22) & (lib.period(full.date) == w.upper())]
        assert set(full.date) <= set(s.date), "variant needs days without bars"
        s = s[s.date.isin(q.index)].copy(); s["ep"] = s.date.map(q); x = pd.concat([s, r[r.use == "calm"]])
        for t, sg in S.items():
            o = stats.row(x, t, sg); own = int(np.sign(o["move"])) * sg; p = o if own == sg else stats.row(x, t, own)
            O.append(dict(variant=name, period=w, **o, own_sign=own, own_net=p["net"], own_moves_on=bool(w == "fit" and t != "I3" and abs(p["t_gross"]) >= 1.5 and p["net"] > 0 and p["net_wo_covid"] > 0)))
O = pd.DataFrame(O); O.to_csv(f"{stats.HERE}/results/an1_variants.csv", index=False, float_format="%.4f")
print(O["variant period test sign days eps move cost net t_gross t_net day_t p_net net_wo_day best_day best_share net_wo_ep net_wo_covid eps_pos own_sign own_net own_moves_on".split()].round(2).to_string())
