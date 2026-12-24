"""B3 task 3 (POST HOC): BASE (selection-window winners) vs losers, split into gross and cost; count of later winners. 2-year screen.
Educational only - not financial advice.   carry_base.py <score dir> <results dir> <scratch dir>"""
from carry_why import *
R = {}
for lab, sel, out in (("forward", FIT, VAL), ("reverse", VAL, FIT)):
    W = day_draws(out.sum(), 2000); fs = day_stats(n_[:, sel], s_[:, sel]); el, base, _ = make(fs, sel.sum()); ok = el & okout(n_[:, out]); r = R[lab] = {}
    a, b = ok & base, ok & ~base; wc, _ = q1w(ok, base, cell[ids]); os_ = day_stats(n_[:, out], s_[:, out])
    for g, w in (("winners", a / a.sum()), ("losers", b / b.sum()), ("diff_in_cells", wc)):
        r[g] = {}
        for o_ in ("R", "GR", "K", "X", "KX", "GX", "XE", "DIR"): r[g][o_] = P1(Boot(np.flatnonzero(ok), n_[:, out], days[out], W, {o_: V[o_][:, out]})(w, o_))
    for g, m in (("winners", a), ("losers", b)): r[g]["sel"] = {o_: float((V[o_][m][:, sel].sum(1) / n_[m][:, sel].sum(1)).mean()) for o_ in ("R", "GR", "K", "X")}; r[g] |= {"specs": int(m.sum()), "out_R_pos": int((os_.avg[m] > 0).sum()), "out_t_ge2": int((os_.t[m] >= 2).sum()), "out_t_ge2.81": int((os_.t[m] >= 2.81).sum())}
    c = np.quantile(r_ := (V["K"][:, sel].sum(1) / np.maximum(n_[:, sel].sum(1), 1))[ok], [.1, .5, .9]); r["sel_cost_q10_50_90"] = c.tolist()
    print(lab, json.dumps(r))
json.dump(R, open(OUT / "carry_base.json", "w"), indent=0)
