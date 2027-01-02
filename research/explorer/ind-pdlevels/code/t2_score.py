"""Scoring half of t2.py for I16 (PREREG.md T2; I14's t2_score.py with the I16 versions, and usable while the fits are still running).
Called by `t2.py score` (env PACK, T2OUT, RES). The forward check is t2_forward.py. 2-year backtest bars. Educational only - not financial advice.
Primary:   PLUS over FULL and FULL over NOLEV (the verdict), each paired on the same test rows, 95% and 97.5% CI, day-clustered, with the day-and-ticker t,
           the value without the best day and without the top 2 days, the best day's share, log-loss next to Brier.
Control:   PLUS over PLACEBO and PLACEBO over FULL (PLUS beating FULL but not PLACEBO = "not told apart from scrambled columns").
Reference: FULL over the base rate (all sessions, and on I1's 332 sessions to 2026-12-24 next to I1's +0.3136%: printed, not a gate in I16's plan).
Bounce:    FULL, NOLEV, PLUS refitted on the first-minute label, scored only if those files exist (they are fitted only if a primary CI is above 0).
Partial runs: the months scored are those for which every version in env REQ (default "FULL,NOLEV,PLUS") has its file; a version without a file for each of those months is
left out and listed. The months covered are printed and written to t2_summary.json; nothing is extrapolated. REQ=FULL,NOLEV gives FULL over NOLEV before PLUS exists.
Writes RES/t2_paired.csv, t2_months.csv, t2_splits.csv, t2_hits.csv, t2_hit_gaps.csv, t2_folds.csv, t2_summary.json."""
import json, os
import numpy as np, pandas as pd
from ielib import bl, skill, ece, TOD
I1_FULL, I1_END, NMON = 0.3136, "2026-12-24", 16
V = ["FULL", "NOLEV", "PLUS", "PLACEBO"]
PRIMARY = [("PLUS", "FULL"), ("FULL", "NOLEV")]; CONTROL = [("PLUS", "PLACEBO"), ("PLACEBO", "FULL")]; DESCRIBED = []


def robust(g, z, day, tick):
    """for a skill = sum(g) / sum(z): the day-and-ticker t (two-way clustered: var_day + var_ticker - var_row, I1's skeptic_t1_score.py) and the skill without the top 2 days"""
    def cl(k):
        u, j = np.unique(k, return_inverse=True); a, b = np.bincount(j, g), np.bincount(j, z); s = a.sum() / b.sum(); e = a - s * b; G = len(u); return s, (e ** 2).sum() * G / max(G - 1, 1) / b.sum() ** 2, a, b
    s, vd, a, b = cl(day); _, vt, _, _ = cl(tick); vr = ((g - s * z) ** 2).sum() / z.sum() ** 2; w = np.argsort(-a)[2:]
    return dict(t_day_ticker=s / max(vd + vt - vr, 1e-30) ** .5, wo_top2_days=100 * a[w].sum() / b[w].sum() if len(w) else np.nan)


def paired(p, q, y, day, tick, **kw):
    a, b = bl(p.astype(float), y), bl(np.asarray(q, float), y); r = dict(kw)
    for k, n in enumerate(("brier", "logloss")):
        s = skill(a[k], b[k], day); r.update({f"{n}_{x}": s[x] for x in ("skill", "se", "t", "lo", "hi", "days_better", "wo_best_day", "best_day_share")}); r[f"{n}_lo975"], r[f"{n}_hi975"] = s["skill"] - 2.2414 * s["se"], s["skill"] + 2.2414 * s["se"]
        r.update({f"{n}_{x}": v for x, v in robust(b[k] - a[k], b[k], day, tick).items()})
    r.update(days=s["days"], n=s["n"]); return r


def rate(x, day):
    """mean of x in pp with a day-clustered SE, t, and without the best day"""
    u, k = np.unique(day, return_inverse=True); d, n = np.bincount(k, x), np.bincount(k); m = d.sum() / n.sum(); e = d - m * n; se = np.sqrt((e ** 2).sum() * len(u) / max(len(u) - 1, 1)) / n.sum(); j = np.argmax(d); return 100 * m, 100 * se, m / se if se > 0 else np.nan, 100 * (d.sum() - d[j]) / max(n.sum() - n[j], 1)


def top40(p, bar):
    c = np.abs(p - .5); o = np.lexsort((-c, bar)); b = bar[o]; f = np.r_[0, np.flatnonzero(b[1:] != b[:-1]) + 1]; r = np.arange(len(o)) - np.repeat(f, np.diff(np.r_[f, len(o)])); m = np.zeros(len(p), bool); m[o[r < 40]] = True; return m


def hits(p, y, day, **kw):
    """hit rate against the set's own majority side (picked in hindsight, so a hard bar)"""
    h = (p > .5) == (y > .5); up = y.mean(); maj = (y > .5) if up > .5 else (y < .5); e = rate(h.astype(float) - maj, day); return dict(kw, n=len(y), hit=100 * h.mean(), majority=100 * maj.mean(), edge_pp=e[0], edge_se=e[1], edge_t=e[2], edge_wo_best_day=e[3], up_rate=100 * up, ece=100 * ece(p, y))


def score(pk, OUT, RES):
    allm = [str(m) for m, _, _ in pk.folds()]; assert len(allm) == NMON; REQ = os.environ.get("REQ", "FULL,NOLEV,PLUS").split(","); assert {"FULL", "NOLEV"} <= set(REQ) <= set(V)
    mons = [m for m in allm if all((OUT / f"{v}_{m}.npy").exists() for v in REQ)]; assert mons, "no month has all of " + str(REQ); have = lambda v, pre="": all((OUT / f"{pre}{v}_{m}.npy").exists() for m in mons)
    Vh = [v for v in V if have(v)]; missing = [v for v in V if v not in Vh]; bounce_ok = len(mons) == NMON and all(have(v, "bc_") for v in V[:3]); PRIM = [x for x in PRIMARY if x[0] in Vh and x[1] in Vh]
    print(f"MONTHS SCORED: {len(mons)} of {NMON}:", mons, "| not yet fitted:", [m for m in allm if m not in mons] or "none"); print("versions scored on those months:", Vh, "| left out:", missing or "none", "| bounce refits present:", bounce_ok)
    meta = {m: json.load(open(OUT / f"meta_{m}.json")) for m in mons}; idx = np.concatenate([np.load(OUT / f"idx_{m}.npy") for m in mons]); L = lambda v: np.concatenate([np.load(OUT / f"{v}_{m}.npy") for m in mons])
    P = {v: L(v) for v in Vh}; y = pk.y[idx].astype(float); day = pk.dayof(idx); mon = pk.month[day]; tod = pk.tod(idx); bar = idx // len(pk.sym); tk = pk.s(idx)
    base = np.concatenate([np.full(meta[m]["test"], meta[m]["base"]) for m in mons]); assert all(np.isfinite(x).all() for x in P.values()) and len(y) == len(base) and np.isfinite(y).all()
    j = pk.sym.index("SPY"); c = np.load(pk.d / "raw_c.npy", mmap_mode="r")[:, :, j]; o = np.load(pk.d / "raw_o.npy", mmap_mode="r")[:, 0, j]; td = np.unique(day); rs = np.array([(lambda x: x[np.isfinite(x)][-1])(c[d]) / o[d] - 1 for d in td]); dt = np.full(len(pk.dates), -1); dt[td] = np.digitize(rs, np.quantile(rs, [1 / 3, 2 / 3])); dt = dt[day]; DT = ["SPY down day", "SPY flat day", "SPY up day"]
    pd.DataFrame(meta.values()).to_csv(RES / "t2_folds.csv", index=False)
    pairs = [(a, b, "primary") for a, b in PRIMARY] + [(a, b, "control") for a, b in CONTROL] + [(a, b, "described") for a, b in DESCRIBED]; pairs = [x for x in pairs if x[0] in P and x[1] in P]
    out = [paired(P[a], P[b], y, day, tk, cmp=f"{a} over {b}", label="M1", role=r) for a, b, r in pairs] + [paired(P[v], base, y, day, tk, cmp=f"{v} over base rate", label="M1", role="level") for v in Vh]
    k1 = pk.dates[day] <= I1_END; g1 = paired(P["FULL"][k1], base[k1], y[k1], day[k1], tk[k1], cmp="FULL over base rate", label=f"M1, I1's sessions (to {I1_END})", role="reference"); out.append(g1)
    ref = f"REFERENCE (not a gate): FULL over base rate on I1's {g1['days']} sessions {g1['brier_skill']:+.4f}% against I1's own +{I1_FULL:.4f}%; on all {len(td)} sessions {out[len(pairs)]['brier_skill']:+.4f}%"
    if bounce_ok:
        B = {v: L("bc_" + v) for v in V[:3]}; ok = np.isfinite(B["FULL"]); yb = (pk.skip[idx] > 0).astype(float); bb = np.concatenate([np.full(meta[m]["test"], json.load(open(OUT / f"bc_meta_{m}.json"))["base"]) for m in mons]); lb = "first-minute (bounce check)"
        out += [paired(B[a][ok], B[b][ok], yb[ok], day[ok], tk[ok], cmp=f"{a} over {b}", label=lb, role="primary") for a, b in PRIM] + [paired(B[v][ok], bb[ok], yb[ok], day[ok], tk[ok], cmp=f"{v} over base rate", label=lb, role="level") for v in V[:3]]
        Mb = pd.DataFrame([paired(B[a][ok & (mon == m)], B[b][ok & (mon == m)], yb[ok & (mon == m)], day[ok & (mon == m)], tk[ok & (mon == m)], cmp=f"{a} over {b}", label=lb, month=m) for a, b in PRIM for m in mons])
    R = pd.DataFrame(out); R.to_csv(RES / "t2_paired.csv", index=False, float_format="%.6f")
    sp, hh = [], []; T4 = {v: top40(P[v], bar) for v in Vh}
    S = [("all", "all", np.ones(len(y), bool))] + [("time", TOD[k], tod == k) for k in range(5)] + [("day type", DT[k], dt == k) for k in range(3)]
    for a, b, k in S:
        if a != "all":
            for u, w in PRIM: sp.append(paired(P[u][k], P[w][k], y[k], day[k], tk[k], cmp=f"{u} over {w}", split=a, value=b))
        for v in [x for x in V[:3] if x in Vh] if a != "all" else Vh:
            hh.append(hits(P[v][k], y[k], day[k], version=v, subset="all rows", split=a, value=b)); q = k & T4[v]; hh.append(hits(P[v][q], y[q], day[q], version=v, subset="top 40 per bar", split=a, value=b))
    SP = pd.DataFrame(sp); SP.to_csv(RES / "t2_splits.csv", index=False, float_format="%.6f"); H = pd.DataFrame(hh); H.to_csv(RES / "t2_hits.csv", index=False, float_format="%.4f")
    hit = lambda v: ((P[v] > .5) == (y > .5)).astype(float); g = []
    for a, b, _ in pairs:
        g.append(dict(cmp=f"{a} minus {b}", subset="all rows", **dict(zip(("pp", "se", "t", "wo_best_day"), rate(hit(a) - hit(b), day)))))
        u = T4[a] | T4[b]; da = np.where(T4[a], hit(a), 0.); db = np.where(T4[b], hit(b), 0.)                   # top 40 per bar: each version's own 40, same count per bar, so the gap of the hit counts / 40 per bar
        g.append(dict(cmp=f"{a} minus {b}", subset="top 40 per bar (each version's own 40)", **dict(zip(("pp", "se", "t", "wo_best_day"), rate((da - db)[u] * u.sum() / T4[a].sum(), day[u])))))
    G = pd.DataFrame(g); G.to_csv(RES / "t2_hit_gaps.csv", index=False, float_format="%.4f")
    M = pd.DataFrame([paired(P[a][mon == m], P[b][mon == m], y[mon == m], day[mon == m], tk[mon == m], cmp=f"{a} over {b}", label="M1", role=r, month=m) for a, b, r in pairs for m in mons]
                     + [paired(P["FULL"][mon == m], base[mon == m], y[mon == m], day[mon == m], tk[mon == m], cmp="FULL over base rate", label="M1", role="level", month=m) for m in mons])
    if bounce_ok: M = pd.concat([M, Mb])
    M.to_csv(RES / "t2_months.csv", index=False, float_format="%.6f")
    pd.set_option("display.width", 260, "display.max_columns", 60, "display.max_rows", 500); C = ["cmp", "label", "role", "brier_skill", "brier_lo", "brier_hi", "brier_lo975", "brier_hi975", "brier_t", "brier_t_day_ticker", "brier_wo_best_day", "brier_wo_top2_days", "brier_best_day_share", "logloss_skill", "logloss_lo", "logloss_hi", "n", "days"]
    print(ref); print(R[C].round(5).to_string()); print(SP[["cmp", "split", "value", "brier_skill", "brier_lo", "brier_hi", "brier_t_day_ticker", "logloss_skill", "n"]].round(5).to_string()); print(H.round(3).to_string()); print(G.round(4).to_string())
    print(M[M.label == "M1"].pivot(index="month", columns="cmp", values="brier_skill").round(5).to_string())
    summ = dict(months_scored=len(mons), months=mons, months_not_fitted=[m for m in allm if m not in mons], reference=ref, versions=Vh, missing=missing, bounce_complete=bool(bounce_ok), months_positive={}, months_positive_logloss={})
    for lab in sorted(set(M.label)):
        for cmp_, z in M[M.label == lab].groupby("cmp"): summ["months_positive"][f"{cmp_} | {lab}"] = f"{int((z.brier_skill > 0).sum())} of {len(z)}"; summ["months_positive_logloss"][f"{cmp_} | {lab}"] = f"{int((z.logloss_skill > 0).sum())} of {len(z)}"
    q = R[R.label == "M1"].set_index("cmp"); summ["primary_ci_above_0"] = {f"{a} over {b}": bool(q.loc[f"{a} over {b}"].brier_lo > 0) for a, b in PRIM}
    summ["bounce_versions"] = ("undecided: not all 16 months / both primaries scored yet" if len(mons) < NMON or len(PRIM) < 2 else "to run: a primary 95% CI is above 0" if any(summ["primary_ci_above_0"].values()) else "not run: no primary comparison has its 95% CI above 0 (PREREG: planned-conditional, 3 configurations not used)")
    if "PLACEBO" in P and "PLUS" in P:
        a, b = q.loc["PLUS over FULL"], q.loc["PLUS over PLACEBO"]
        if a.brier_lo > 0 and not b.brier_lo > 0: summ["placebo_rule"] = "PLUS beats FULL but is not told apart from scrambled columns"
        elif a.brier_lo > 0: summ["placebo_rule"] = "PLUS over FULL has its CI above 0 and PLUS over PLACEBO's CI is above 0 too"
        elif a.brier_skill < 0: summ["placebo_rule"] = "PLUS is below FULL; " + ("worse than scrambled columns too (CI below 0)" if b.brier_hi < 0 else "scrambled columns cost about the same (PLUS over PLACEBO CI includes 0): the cost of 9 extra columns, no evidence the readings mislead" if b.brier_lo <= 0 else "PLUS is above PLACEBO (CI above 0): the readings carry something, but less than the cost of adding 9 columns")
        else: summ["placebo_rule"] = "PLUS over FULL is not below 0 and its CI includes 0"
    json.dump(summ, open(RES / "t2_summary.json", "w"), indent=1); print(json.dumps(summ, indent=1))
