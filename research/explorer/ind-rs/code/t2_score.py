"""Scoring half of t2.py for I5 (PREREG.md T2): the gate on FULL, paired skills (primary and described), splits, top-40 per bar, bounce check, tie check.
Called by `t2.py score` (env PACK, T2OUT, RES). The forward check is t2_forward.py. 2-year backtest bars. Educational only - not financial advice.
Primary:   PLUS over FULL, FULL over NO-RS (the verdict) and PLUS over PLACEBO (a one-directional over-fitting control: above 0 is never evidence of information),
           each paired, 95% and 97.5% CI, with the day-and-ticker t and the value without the top 2 days.
Described: PLACEBO over FULL; FULL over NO-RS-PAIR and over NO-RS-RANK; OWN950 over FULL; PLUS over PLUS-WRONGMKT; the four L-groups over L-FULL.
Qualifier: PLUS over FULL with its CI above 0 while PLUS over PLUS-WRONGMKT is not -> "not told apart from the same readings with another day's market leg".
Gate:      FULL over the base rate within +-0.0005 points of I1's +0.3136% (else: both FULL numbers in every T2 sentence, PREREG "Data").
Writes RES/t2_paired.csv, t2_splits.csv, t2_hits.csv, t2_hit_gaps.csv, t2_months.csv, t2_folds.csv, t2_gate.txt."""
import json, sys
import numpy as np, pandas as pd
from ielib import sig, logit, bl, skill, ece, TOD
import rslib as RL
FULL_MONTHS, I1_FULL, GATE_TOL = 15, 0.3136, 0.0005
V = ["FULL", "NO-RS", "PLUS", "NO-RS-PAIR", "NO-RS-RANK", "PLACEBO", "PLUS-WRONGMKT", "OWN950", "L-FULL", "L-950", "L-open", "L-recent", "L-event"]
PRIMARY = [("PLUS", "FULL"), ("FULL", "NO-RS"), ("PLUS", "PLACEBO")]
DESCRIBED = [("PLACEBO", "FULL"), ("FULL", "NO-RS-PAIR"), ("FULL", "NO-RS-RANK"), ("OWN950", "FULL"), ("PLUS", "PLUS-WRONGMKT")] + [(g, "L-FULL") for g in V[9:]]

def paired(p, q, y, day, tick, **kw):
    """skill of p over q (Brier and log-loss), 95% and 97.5% CI, day-clustered; Brier also with the day-and-ticker t and without the top 2 days"""
    a, b = bl(p.astype(float), y), bl(np.asarray(q, float), y); r = dict(kw)
    for k, n in enumerate(("brier", "logloss")):
        s = skill(a[k], b[k], day); r.update({f"{n}_{x}": s[x] for x in ("skill", "se", "t", "lo", "hi", "days_better", "wo_best_day", "best_day_share")}); r[f"{n}_lo975"], r[f"{n}_hi975"] = s["skill"] - 2.2414 * s["se"], s["skill"] + 2.2414 * s["se"]
        r.update({f"{n}_{x}": v for x, v in RL.robust(b[k] - a[k], b[k], day, tick).items()})
    r.update(days=s["days"], n=s["n"]); return r

def rate(x, day):
    """mean of x in pp with a day-clustered SE, t"""
    u, k = np.unique(day, return_inverse=True); d, n = np.bincount(k, x), np.bincount(k); m = d.sum() / n.sum(); e = d - m * n; se = np.sqrt((e ** 2).sum() * len(u) / max(len(u) - 1, 1)) / n.sum(); j = np.argmax(d); return 100 * m, 100 * se, m / se if se > 0 else np.nan, 100 * (d.sum() - d[j]) / max(n.sum() - n[j], 1)

def top40(p, bar):
    c = np.abs(p - .5); o = np.lexsort((-c, bar)); b = bar[o]; f = np.r_[0, np.flatnonzero(b[1:] != b[:-1]) + 1]; r = np.arange(len(o)) - np.repeat(f, np.diff(np.r_[f, len(o)])); m = np.zeros(len(p), bool); m[o[r < 40]] = True; return m

def hits(p, y, day, **kw):
    """hit rate against the set's own majority side (picked in hindsight, so a hard bar)"""
    h = (p > .5) == (y > .5); up = y.mean(); maj = (y > .5) if up > .5 else (y < .5); e = rate(h.astype(float) - maj, day); return dict(kw, n=len(y), hit=100 * h.mean(), majority=100 * maj.mean(), edge_pp=e[0], edge_se=e[1], edge_t=e[2], edge_wo_best_day=e[3], up_rate=100 * up, ece=100 * ece(p, y))

def score(pk, OUT, RES):
    mons = sorted(f.stem[4:] for f in OUT.glob("idx_*.npy")); meta = {m: json.load(open(OUT / f"meta_{m}.json")) for m in mons}; assert RL.DRY or len(mons) == 16; assert (OUT / "DONE_fit").exists() and (OUT / "DONE_bounce").exists()
    idx = np.concatenate([np.load(OUT / f"idx_{m}.npy") for m in mons]); L = lambda v: np.concatenate([np.load(OUT / f"{v}_{m}.npy") for m in mons])
    P = {v: L(v) for v in V}; y = pk.y[idx].astype(float); day = pk.dayof(idx); mon = pk.month[day]; tod = pk.tod(idx); bar = idx // len(pk.sym); tk = pk.s(idx); ncl = RL.name_class(pk)[tk]; lm = np.isfinite(pk.f("m_last_z", idx))
    base = np.concatenate([np.full(meta[m]["test"], meta[m]["base"]) for m in mons]); assert all(np.isfinite(x).all() for x in P.values())
    j = pk.sym.index("SPY"); c = np.load(pk.d / "raw_c.npy", mmap_mode="r")[:, :, j]; o = np.load(pk.d / "raw_o.npy", mmap_mode="r")[:, 0, j]; td = np.unique(day); rs = np.array([(lambda x: x[np.isfinite(x)][-1])(c[d]) / o[d] - 1 for d in td]); dt = np.full(len(pk.dates), -1); dt[td] = np.digitize(rs, np.quantile(rs, [1 / 3, 2 / 3])); dt = dt[day]; DT = ["SPY down day", "SPY flat day", "SPY up day"]
    pd.DataFrame(meta.values()).to_csv(RES / "t2_folds.csv", index=False)
    out = [paired(P[a], P[b], y, day, tk, cmp=f"{a} over {b}", label="M1", role="primary") for a, b in PRIMARY] + [paired(P[a], P[b], y, day, tk, cmp=f"{a} over {b}", label="M1", role="described") for a, b in DESCRIBED]
    out += [paired(P[v], base, y, day, tk, cmp=f"{v} over base rate", label="M1", role="level") for v in V]
    full = out[len(PRIMARY) + len(DESCRIBED)]["brier_skill"]; gate = abs(full - I1_FULL) <= GATE_TOL
    gtxt = f"GATE (PREREG Data): FULL over base rate {full:+.4f}% against I1's +{I1_FULL:.4f}% (tolerance +-{GATE_TOL}): {'PASS' if gate else 'FAIL - look for a build bug; if none, every T2 sentence carries both FULL numbers'}"; (RES / "t2_gate.txt").write_text(gtxt + "\n")
    B = {v: L("bc_" + v) for v in V[:3]}; ok = np.isfinite(B["FULL"]); yb = (pk.skip[idx] > 0).astype(float); bb = np.concatenate([np.full(meta[m]["test"], json.load(open(OUT / f"bc_meta_{m}.json"))["base"]) for m in mons])
    lb = "first-minute (bounce check)"; out += [paired(B[a][ok], B[b][ok], yb[ok], day[ok], tk[ok], cmp=f"{a} over {b}", label=lb, role="primary") for a, b in PRIMARY[:2]] + [paired(B[v][ok], bb[ok], yb[ok], day[ok], tk[ok], cmp=f"{v} over base rate", label=lb, role="level") for v in V[:3]]
    ch = pk.ret[1][idx] != 0; tb = np.concatenate([np.full(meta[m]["test"], np.load(OUT / f"tb_{m}.npy")[0]) for m in mons])                      # tie check (I3's, no refit): rows with a changed close, one logit shift per version and month
    def shift(p):
        o = np.full(len(p), np.nan)
        for m in mons:
            k = (mon == m) & ch; z, a = logit(p[k].astype(float)), 0.
            for _ in range(30): q = sig(z + a); a -= (q.mean() - tb[k][0]) / (q * (1 - q)).mean()
            o[k] = sig(z + a)
        return o[ch]
    C_ = {v: shift(P[v]) for v in V[:3]}; lt = "changed closes only (tie check)"
    out += [paired(C_[a], C_[b], y[ch], day[ch], tk[ch], cmp=f"{a} over {b}", label=lt, role="primary") for a, b in PRIMARY[:2]] + [paired(C_[v], tb[ch], y[ch], day[ch], tk[ch], cmp=f"{v} over base rate", label=lt, role="level") for v in V[:3]]
    R = pd.DataFrame(out); R.to_csv(RES / "t2_paired.csv", index=False, float_format="%.6f")
    sp, hh = [], []; T4 = {v: top40(P[v], bar) for v in V}
    S = [("all", "all", np.ones(len(y), bool))] + [("time", TOD[k], tod == k) for k in range(5)] + [("day type", DT[k], dt == k) for k in range(3)] + [("name class", RL.NC[k], ncl == k) for k in range(3)] + [("last minute", n, lm == bool(k)) for k, n in enumerate(["no trade in the bar's last minute", "traded in the bar's last minute"])]
    for a, b, k in S:
        if k.sum() < 2: continue
        for u, w in PRIMARY[:2]: sp.append(paired(P[u][k], P[w][k], y[k], day[k], tk[k], cmp=f"{u} over {w}", split=a, value=b))
        for v in V[:3] if a != "all" else V:
            hh.append(hits(P[v][k], y[k], day[k], version=v, subset="all rows", split=a, value=b)); q = k & T4[v]; hh.append(hits(P[v][q], y[q], day[q], version=v, subset="top 40 per bar", split=a, value=b))
    pd.DataFrame(sp).to_csv(RES / "t2_splits.csv", index=False, float_format="%.6f"); H = pd.DataFrame(hh); H.to_csv(RES / "t2_hits.csv", index=False, float_format="%.4f")
    g = [dict(cmp=f"{a} minus {b}", **dict(zip(("pp", "se", "t", "wo_best_day"), rate(((P[a] > .5) == (y > .5)).astype(float) - ((P[b] > .5) == (y > .5)), day)))) for a, b in PRIMARY[:2]]; pd.DataFrame(g).to_csv(RES / "t2_hit_gaps.csv", index=False, float_format="%.4f")   # paired hit-rate gaps on all rows
    M = pd.DataFrame([paired(P[a][mon == m], P[b][mon == m], y[mon == m], day[mon == m], tk[mon == m], cmp=f"{a} over {b}", month=m) for a, b in PRIMARY[:2] for m in mons]); M.to_csv(RES / "t2_months.csv", index=False, float_format="%.6f")
    if RL.DRY: print("ran (DRY):", len(R), "paired rows,", len(sp), "split rows,", len(H), "hit rows,", len(M), "month rows"); return
    pd.set_option("display.width", 250, "display.max_columns", 50); C = ["cmp", "label", "role", "brier_skill", "brier_lo", "brier_hi", "brier_lo975", "brier_hi975", "brier_t", "brier_t_day_ticker", "brier_wo_best_day", "brier_wo_top2_days", "brier_best_day_share", "logloss_skill", "logloss_lo", "logloss_hi", "n", "days"]
    print(gtxt); print(R[C].round(5).to_string()); print(pd.DataFrame(sp)[["cmp", "split", "value", "brier_skill", "brier_lo", "brier_hi", "brier_t_day_ticker", "logloss_skill", "n"]].round(5).to_string()); print(H.round(3).to_string()); print(g); print(M[["cmp", "month", "brier_skill", "brier_lo", "brier_hi", "logloss_skill"]].round(5).to_string())
    for a, b in PRIMARY[:2]: z = M[(M.cmp == f"{a} over {b}")].iloc[:FULL_MONTHS]; print(a, "over", b, "full months positive", (z.brier_skill > 0).sum(), "of", len(z))
    q = R[R.label == "M1"].set_index("cmp"); a, b = q.loc["PLUS over FULL"], q.loc["PLUS over PLUS-WRONGMKT"]
    if a.brier_lo > 0 and not b.brier_lo > 0: print("QUALIFIER: PLUS over FULL is not told apart from the same readings with another day's market leg")
    if not q.loc["PLUS over PLACEBO"].brier_lo > 0: print("CONTROL: PLUS is not told apart from scrambled columns (PLUS over PLACEBO CI not above 0)")
