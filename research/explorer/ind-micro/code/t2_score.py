"""Scoring half of t2.py for I12 (PREREG.md T2): parity gate on FULL, paired skills (primary, control, described), months, splits, top-40 per bar, bounce check, tie check.
Called by `t2.py score` (env PACK, T2OUT, RES). The forward check is t2_forward.py. 2-year backtest bars. Educational only - not financial advice.
Primary:   PLUS over FULL and FULL over NOMICRO (the verdict), each paired on the same test rows, 95% and 97.5% CI, day-clustered, with the day-and-ticker t,
           the value without the best day and without the top 2 days, the best day's share, log-loss next to Brier.
Control:   PLUS over PLACEBO and PLACEBO over FULL (over-fitting or real harm, PREREG rule; PLUS over PLACEBO above 0 is never evidence of information).
Described: FULL over NOMICRO-WIDE; L-3bar / L-streak / L-pattern over L-FULL.
Gate:      FULL over the base rate on I1's 332 sessions (to 2026-12-24) within +-0.0005 points of I1's +0.3136%.
Bounce:    FULL, NOMICRO, PLUS refitted on the first-minute label: the same two paired skills.
Ties:      the two primaries on rows whose next close changed: (1) the plain split of the same predictions (PREREG), (2) companion as I3/I5: one logit shift per version and
           month to the training up-rate among changed closes (no refit).
A version whose 16 monthly files are not all there is left out and listed (partial runs stay usable); nothing is extrapolated.
Writes RES/t2_paired.csv, t2_months.csv, t2_splits.csv, t2_hits.csv, t2_hit_gaps.csv, t2_folds.csv, t2_gate.txt, t2_summary.json."""
import json
import numpy as np, pandas as pd
from ielib import sig, logit, bl, skill, ece, TOD
I1_FULL, GATE_TOL, I1_END, NMON = 0.3136, 0.0005, "2026-12-24", 16
V = ["FULL", "NOMICRO", "PLUS", "PLACEBO", "NOMICRO-WIDE", "L-FULL", "L-3bar", "L-streak", "L-pattern"]
PRIMARY = [("PLUS", "FULL"), ("FULL", "NOMICRO")]; CONTROL = [("PLUS", "PLACEBO"), ("PLACEBO", "FULL")]; DESCRIBED = [("FULL", "NOMICRO-WIDE"), ("L-3bar", "L-FULL"), ("L-streak", "L-FULL"), ("L-pattern", "L-FULL")]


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
    mons = [m for m, _, _ in pk.folds()]; assert len(mons) == NMON; have = lambda v, pre="": all((OUT / f"{pre}{v}_{m}.npy").exists() for m in mons)
    Vh = [v for v in V if have(v)]; missing = [v for v in V if v not in Vh]; assert {"FULL", "NOMICRO", "PLUS"} <= set(Vh), "the primary stage is not complete"; bounce_ok = all(have(v, "bc_") for v in V[:3])
    print("versions complete for all 16 months:", Vh, "| not complete, left out:", missing or "none", "| bounce refits complete:", bounce_ok)
    meta = {m: json.load(open(OUT / f"meta_{m}.json")) for m in mons}; idx = np.concatenate([np.load(OUT / f"idx_{m}.npy") for m in mons]); L = lambda v: np.concatenate([np.load(OUT / f"{v}_{m}.npy") for m in mons])
    P = {v: L(v) for v in Vh}; y = pk.y[idx].astype(float); day = pk.dayof(idx); mon = pk.month[day]; tod = pk.tod(idx); bar = idx // len(pk.sym); tk = pk.s(idx)
    base = np.concatenate([np.full(meta[m]["test"], meta[m]["base"]) for m in mons]); assert all(np.isfinite(x).all() for x in P.values()) and len(y) == len(base)
    j = pk.sym.index("SPY"); c = np.load(pk.d / "raw_c.npy", mmap_mode="r")[:, :, j]; o = np.load(pk.d / "raw_o.npy", mmap_mode="r")[:, 0, j]; td = np.unique(day); rs = np.array([(lambda x: x[np.isfinite(x)][-1])(c[d]) / o[d] - 1 for d in td]); dt = np.full(len(pk.dates), -1); dt[td] = np.digitize(rs, np.quantile(rs, [1 / 3, 2 / 3])); dt = dt[day]; DT = ["SPY down day", "SPY flat day", "SPY up day"]
    pre_rows = pk.valid[pk.valid < idx.min()]; tq = np.nanquantile(pk.f("tick_bp", pre_rows[:: max(1, len(pre_rows) // 1000000)]), [1 / 3, 2 / 3]); tb_ = pk.f("tick_bp", idx); tz = np.where(np.isfinite(tb_), np.digitize(tb_, tq), -1); TZ = [f"tick size small (one cent <= {tq[0]:.2f} bp of price)", "tick size middle", f"tick size large (one cent > {tq[1]:.2f} bp of price)"]   # cut-offs from the rows before the first test month (inputs only)
    pd.DataFrame(meta.values()).to_csv(RES / "t2_folds.csv", index=False)
    pairs = [(a, b, "primary") for a, b in PRIMARY] + [(a, b, "control") for a, b in CONTROL] + [(a, b, "described") for a, b in DESCRIBED]; pairs = [x for x in pairs if x[0] in P and x[1] in P]
    out = [paired(P[a], P[b], y, day, tk, cmp=f"{a} over {b}", label="M1", role=r) for a, b, r in pairs] + [paired(P[v], base, y, day, tk, cmp=f"{v} over base rate", label="M1", role="level") for v in Vh]
    k1 = pk.dates[day] <= I1_END; g1 = paired(P["FULL"][k1], base[k1], y[k1], day[k1], tk[k1], cmp="FULL over base rate", label=f"M1, I1's sessions (to {I1_END})", role="parity"); out.append(g1); full = g1["brier_skill"]; gate = abs(full - I1_FULL) <= GATE_TOL
    gtxt = f"GATE (PREREG Data): FULL over base rate on I1's {g1['days']} sessions {full:+.4f}% against I1's +{I1_FULL:.4f}% (tolerance +-{GATE_TOL}): {'PASS' if gate else 'FAIL - look for a build bug; if none, every T2 sentence carries both FULL numbers'}; on all {len(td)} sessions {out[len(pairs)]['brier_skill']:+.4f}%"; (RES / "t2_gate.txt").write_text(gtxt + "\n")
    for a, b in PRIMARY: out.append(paired(P[a][k1], P[b][k1], y[k1], day[k1], tk[k1], cmp=f"{a} over {b}", label=f"M1, I1's sessions (to {I1_END})", role="split"))
    if bounce_ok:
        B = {v: L("bc_" + v) for v in V[:3]}; ok = np.isfinite(B["FULL"]); yb = (pk.skip[idx] > 0).astype(float); bb = np.concatenate([np.full(meta[m]["test"], json.load(open(OUT / f"bc_meta_{m}.json"))["base"]) for m in mons]); lb = "first-minute (bounce check)"
        out += [paired(B[a][ok], B[b][ok], yb[ok], day[ok], tk[ok], cmp=f"{a} over {b}", label=lb, role="primary") for a, b in PRIMARY] + [paired(B[v][ok], bb[ok], yb[ok], day[ok], tk[ok], cmp=f"{v} over base rate", label=lb, role="level") for v in V[:3]]
        Mb = pd.DataFrame([paired(B[a][ok & (mon == m)], B[b][ok & (mon == m)], yb[ok & (mon == m)], day[ok & (mon == m)], tk[ok & (mon == m)], cmp=f"{a} over {b}", label=lb, month=m) for a, b in PRIMARY for m in mons])
    ch = pk.ret[1][idx] != 0; tb = np.concatenate([np.full(meta[m]["test"], np.load(OUT / f"tb_{m}.npy")[0]) for m in mons]); l1, l2 = "changed closes only (tie check, plain split)", "changed closes only (tie check, shifted to the changed-close rate)"
    out += [paired(P[a][ch], P[b][ch], y[ch], day[ch], tk[ch], cmp=f"{a} over {b}", label=l1, role="primary") for a, b in PRIMARY]
    def shift(p):
        o = np.full(len(p), np.nan)
        for m in mons:
            k = (mon == m) & ch; z, a = logit(p[k].astype(float)), 0.
            for _ in range(30): q = sig(z + a); a -= (q.mean() - tb[k][0]) / (q * (1 - q)).mean()
            o[k] = sig(z + a)
        return o[ch]
    C_ = {v: shift(P[v]) for v in V[:3]}
    out += [paired(C_[a], C_[b], y[ch], day[ch], tk[ch], cmp=f"{a} over {b}", label=l2, role="primary") for a, b in PRIMARY] + [paired(C_[v], tb[ch], y[ch], day[ch], tk[ch], cmp=f"{v} over base rate", label=l2, role="level") for v in V[:3]]
    R = pd.DataFrame(out); R.to_csv(RES / "t2_paired.csv", index=False, float_format="%.6f")
    sp, hh = [], []; T4 = {v: top40(P[v], bar) for v in Vh}
    S = [("all", "all", np.ones(len(y), bool))] + [("time", TOD[k], tod == k) for k in range(5)] + [("day type", DT[k], dt == k) for k in range(3)] + [("tick size", TZ[k], tz == k) for k in range(3)]
    for a, b, k in S:
        if a != "all":
            for u, w in PRIMARY: sp.append(paired(P[u][k], P[w][k], y[k], day[k], tk[k], cmp=f"{u} over {w}", split=a, value=b))
        for v in V[:3] if a != "all" else Vh:
            hh.append(hits(P[v][k], y[k], day[k], version=v, subset="all rows", split=a, value=b)); q = k & T4[v]; hh.append(hits(P[v][q], y[q], day[q], version=v, subset="top 40 per bar", split=a, value=b))
    SP = pd.DataFrame(sp); SP.to_csv(RES / "t2_splits.csv", index=False, float_format="%.6f"); H = pd.DataFrame(hh); H.to_csv(RES / "t2_hits.csv", index=False, float_format="%.4f")
    hit = lambda v, k: ((P[v][k] > .5) == (y[k] > .5)).astype(float); g = []
    for a, b in PRIMARY + [x for x in CONTROL if x[0] in P and x[1] in P]:
        g.append(dict(cmp=f"{a} minus {b}", subset="all rows", **dict(zip(("pp", "se", "t", "wo_best_day"), rate(hit(a, slice(None)) - hit(b, slice(None)), day)))))
        u = T4[a] | T4[b]; da = np.where(T4[a], hit(a, slice(None)), 0.); db = np.where(T4[b], hit(b, slice(None)), 0.)                   # top 40 per bar: each version's own 40, same count per bar, so the gap of the hit counts / 40 per bar
        g.append(dict(cmp=f"{a} minus {b}", subset="top 40 per bar (each version's own 40)", **dict(zip(("pp", "se", "t", "wo_best_day"), rate((da - db)[u] * u.sum() / T4[a].sum(), day[u])))))
    G = pd.DataFrame(g); G.to_csv(RES / "t2_hit_gaps.csv", index=False, float_format="%.4f")
    M = pd.DataFrame([paired(P[a][mon == m], P[b][mon == m], y[mon == m], day[mon == m], tk[mon == m], cmp=f"{a} over {b}", label="M1", month=m) for a, b, _ in pairs for m in mons])
    if bounce_ok: M = pd.concat([M, Mb])
    M.to_csv(RES / "t2_months.csv", index=False, float_format="%.6f")
    pd.set_option("display.width", 260, "display.max_columns", 60, "display.max_rows", 500); C = ["cmp", "label", "role", "brier_skill", "brier_lo", "brier_hi", "brier_lo975", "brier_hi975", "brier_t", "brier_t_day_ticker", "brier_wo_best_day", "brier_wo_top2_days", "brier_best_day_share", "logloss_skill", "logloss_lo", "logloss_hi", "n", "days"]
    print(gtxt); print(R[C].round(5).to_string()); print(SP[["cmp", "split", "value", "brier_skill", "brier_lo", "brier_hi", "brier_t_day_ticker", "logloss_skill", "n"]].round(5).to_string()); print(H.round(3).to_string()); print(G.round(4).to_string())
    print(M[M.label == "M1"].pivot(index="month", columns="cmp", values="brier_skill").round(5).to_string())
    summ = dict(gate=gtxt, versions=Vh, missing=missing, bounce_complete=bool(bounce_ok), months_positive={})
    for lab in sorted(set(M.label)):
        for cmp_, z in M[M.label == lab].groupby("cmp"): summ["months_positive"][f"{cmp_} | {lab}"] = f"{int((z.brier_skill > 0).sum())} of {len(z)}"
    q = R[R.label == "M1"].set_index("cmp")
    if "PLACEBO" in P:
        a, b, c_ = q.loc["PLUS over FULL"], q.loc["PLUS over PLACEBO"], q.loc["PLACEBO over FULL"]
        if a.brier_skill < 0: summ["overfit_rule"] = "worse than scrambled columns: real harm" if b.brier_hi < 0 else ("costs skill the way scrambled columns do: over-fitting, no evidence the readings mislead" if b.brier_hi >= 0 else "")
        elif a.brier_lo > 0 and not b.brier_lo > 0: summ["overfit_rule"] = "not told apart from scrambled columns"
        else: summ["overfit_rule"] = "PLUS over FULL is not below 0" + ("; its CI is above 0 and PLUS over PLACEBO's CI is above 0 too" if a.brier_lo > 0 else " and its CI includes 0")
    json.dump(summ, open(RES / "t2_summary.json", "w"), indent=1); print(json.dumps(summ, indent=1))
