"""B3 ADDENDUM 1 (POST HOC): relative filters R1-R6 (top third inside each cell of BASE) on Q1, Q2, Q5, one-big-day, halves, LATE. 2-year screen.
Educational only - not financial advice.   relative.py <score dir> <results dir>"""
import json
import numpy as np, pandas as pd
import filters as B
from common import day_stats

N, S, X, days, side, cell, FIT, VAL = B.N, B.S, B.X, B.days, B.side, B.cell, B.FIT, B.VAL
KEYS = ["R1", "R2", "R3", "R4", "R5", "R6"]


def rel(base, fs, pos):
    """top third inside each cell; rank 1 = best"""
    q = pd.DataFrame({"R1": fs.share, "R2": -fs.eff, "R3": -fs.wo2, "R4": -fs["eq"], "R5": -pos})[base]
    c = cell[base]; r = q.groupby(c).rank(pct=True)
    r["R6"] = r[["R1", "R2", "R4"]].mean(axis=1); r["R6"] = r["R6"].groupby(c).rank(pct=True)
    out = {}
    for k in KEYS:
        f = np.zeros(len(base), bool); f[np.flatnonzero(base)] = (r[k] <= 1 / 3 + 1e-9).to_numpy(); out[k] = f
    return out


def make2(fs, nf):                                                       # same eligibility and BASE, relative filters
    el, base, _ = OLD(fs, nf); return el, base, rel(base, fs, CUR["pos"])


OLD, CUR = B.make, {}


def go(sel, out, W):
    n, s = N[:, sel], S[:, sel]; CUR["pos"] = pd.Series((s > 0).sum(1) / np.maximum((n > 0).sum(1), 1)); B.make = make2
    r = B.run(sel, out, W); B.make = OLD; return r


def leave(w, out, a, drop):
    m = ~np.isin(days[out], drop); return float(B.boot(w, N[:, out], a[:, out], m[None].astype(np.float32))[0])


if __name__ == "__main__":
    WV, WF = B.day_draws(VAL.sum(), 4000), B.day_draws(FIT.sum(), 4000)
    fwd, fs, base, F = go(FIT, VAL, WV)
    print("SMALLEST DETECTABLE LIFT (2.8 x SE) | R | excess"); [print(k, *(round(2.8 * fwd[k][q]["se"], 4) for q in ("Q1_R", "Q1_X"))) for k in KEYS]
    rev, vs, rbase, RF = go(VAL, FIT, WF)
    assert "2025-04-07" in days[FIT]
    LATE = days >= "2026-10-01"; late = LATE[VAL]; dd = days[LATE]; WL = B.day_draws(LATE.sum(), 4000)
    vst = day_stats(N[:, VAL], S[:, VAL]); sv = S[:, VAL]; gross = np.where(sv > 0, sv, 0); conc = gross.max(1) / np.maximum(gross.sum(1), 1e-9)
    rows, lev = [], []
    for k in KEYS:
        r, v, f = fwd[k], rev[k], F[k]; w, _ = B.q1w(base, f); w5, _ = B.q1w(rbase, RF[k])
        r["LATE"] = {q: B.report(w, N[:, LATE], a[:, LATE], WL, dd) for q, a in (("R", S), ("X", X))}
        v["no0407"] = {q: leave(w5, FIT, a, ["2025-04-07"]) for q, a in (("R", S), ("X", X))}
        p, q = base & f, base & ~f
        r["valid_conc"] = {g: {"n": int(m.sum()), "valid_avg_pos_share": float((vst.avg[m] > 0).mean()), "median_best_share_if_pos": float(vst.share[m].median()), "share_ge50_if_pos": float((vst.share[m].dropna() >= .5).mean()),
                               "median_best_of_gross_winning_days": float(np.median(conc[m])), "median_trades": float(vst.n[m].median()), "median_days": float(vst.days[m].median()), "median_t": float(vst.t[m].median()),
                               "fit_median": {c: float(fs[c][m].median()) for c in ("n", "days", "avg", "t", "share", "wo1", "wo2", "eq", "eff")}} for g, m in (("pass", p), ("fail", q))}
        # cell-weighted difference in the best-of-winning-days concentration
        r["valid_conc"]["cell_diff_gross_conc"] = float(w @ conc)
        a = {"filter": k, "pass": r["passers"], "fail": r["failers"], "cover": r["cell_cover"], "fit_t_pass": r["valid_conc"]["pass"]["fit_median"]["t"], "fit_t_fail": r["valid_conc"]["fail"]["fit_median"]["t"]}
        for L in "RX":
            z = r["Q1_" + L]; a |= {f"Q1_{L}": z["v"], f"se_{L}": z["se"], f"min_det_{L}": 2.8 * z["se"], f"lo_{L}": z["ci"][0], f"hi_{L}": z["ci"][1], f"p_{L}": z["p2"], f"wo1_{L}": z["wo_best"], f"best_{L}": z["best_day"], f"wo2_{L}": z["wo_top2"], f"h1_{L}": z["h1"], f"h2_{L}": z["h2"],
                                       f"late_{L}": r["LATE"][L]["v"], f"late_p_{L}": r["LATE"][L]["p2"]}
        for m in ("Q2", "Q2b"):
            z = r[m]; a |= {m + "_match": z["matched"]} | ({m + "_dt": z["dt"], m + "_X": z["X"]["v"], m + "_X_p1": z["X"]["p1"], m + "_X_se": z["X"]["se"], m + "_R": z["R"]["v"], m + "_R_p1": z["R"]["p1"]} if z["matched"] else {})
        for L in "RX": z = v["Q1_" + L]; a |= {f"rev_{L}": z["v"], f"rev_p_{L}": z["p2"], f"rev_wo1_{L}": z["wo_best"], f"rev_best_{L}": z["best_day"], f"rev_no0407_{L}": v["no0407"][L]}
        a |= {"rev_pass": v["passers"], "rev_cover": v["cell_cover"], "rev_drop_pass": v["drop_pass"], "drop_pass": r["drop_pass"], "drop_fail": r["drop_fail"]}; rows.append(a)
        for g in ("long", "short", "5050", "fail5050"):
            for L in "RX": z = r["Q4"][g][L]; lev.append({"filter": k, "group": g, "unit": "R" if L == "R" else "excess", "v": z["v"], "lo": z["ci"][0], "hi": z["ci"][1], "p1_gt0": z["p1"], "wo_best": z["wo_best"], "wo_top2": z["wo_top2"], "h1": z["h1"], "h2": z["h2"]})
    json.dump({"note": "POST HOC (ADDENDUM 1), 2-year screen", "forward": fwd, "reverse": rev}, open(B.OUT / "relative.json", "w"), indent=0)
    T = pd.DataFrame(rows).round(4); T.to_csv(B.OUT / "relative.csv", index=False); print(T.T.to_string())
    L = pd.DataFrame(lev).round(4); L.to_csv(B.OUT / "relative_levels.csv", index=False); print(L[L.unit == "R"].to_string()); print(L[(L.unit == "excess") & L.group.str.contains("5050")].to_string())
    C = pd.DataFrame([{"filter": k, "g": g, **{a: b for a, b in fwd[k]["valid_conc"][g].items() if a != "fit_median"}, **{"FIT_" + a: b for a, b in fwd[k]["valid_conc"][g]["fit_median"].items()}} for k in KEYS for g in ("pass", "fail")]).round(3)
    C.to_csv(B.OUT / "relative_concentration.csv", index=False); print(C.T.to_string()); print({k: round(fwd[k]["valid_conc"]["cell_diff_gross_conc"], 4) for k in KEYS})
    # pre-registered F1-F6 in one table, from filters.json
    J = json.load(open(B.OUT / "filters.json")); P = []
    for k in ("F1", "F2", "F3", "F4", "F5", "F6", "T15"):
        r, v = J["forward"][k], J["reverse"][k]; ok = r["cell_cover"] > 0; g = lambda z, a: z[a] if r["passers"] else np.nan
        P.append({"filter": k, "pass": r["passers"], "fail": r["failers"], "cell_cover": r["cell_cover"], **{f"Q1_{L}{a}": r["Q1_" + L][b] if ok else np.nan for L in "RX" for a, b in (("", "v"), ("_se", "se"), ("_p", "p2"), ("_wo1", "wo_best"), ("_h1", "h1"), ("_h2", "h2"))},
                  **{f"raw_{L}{a}": g(r["raw_" + L], b) for L in "RX" for a, b in (("", "v"), ("_p", "p2"), ("_se", "se"))}, "Q2_match": r["Q2"]["matched"], "Q2_dt": r["Q2"].get("dt"), **({f"Q2_{L}{a}": r["Q2"][L][b] for L in "RX" for a, b in (("", "v"), ("_p1", "p1"))} if r["Q2"]["matched"] else {}),
                  "Q2b_match": r["Q2b"]["matched"], "level5050_R": g(r["Q4"]["5050"]["R"], "v"), "level_p1": g(r["Q4"]["5050"]["R"], "p1"), "rev_pass": v["passers"], "rev_cover": v["cell_cover"], "rev_raw_X": v["raw_X"]["v"] if v["passers"] else np.nan, "rev_Q1_X": v["Q1_X"]["v"] if v["cell_cover"] else np.nan})
    P = pd.DataFrame(P).astype({"Q2_dt": float}).round(4); P.to_csv(B.OUT / "prereg_table.csv", index=False); print(P.T.to_string())
    i = np.flatnonzero(base & (fs.share < .2).to_numpy())
    for j in i: print("F2 passer", B.specs[j][2:], "\nFIT", fs.loc[j].round(3).to_dict(), "\nVALID", vst.loc[j].round(3).to_dict())
